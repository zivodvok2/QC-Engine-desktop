from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any

import pandas as pd

# Support both ``python -m evaluation.run_eval`` and direct script execution.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from agentic.alignment import align_questions, text_similarity
from agentic.data_qc import semantic_data_findings
from agentic.detector import detect_interview_issues, direction
from agentic.models import TranscriptSegment
from agentic.questionnaire import parse_questionnaire
from agentic.verifier import verify_finding
from evaluation.cases import CASES


ROOT = Path(__file__).resolve().parent


def key(question_id: str | None, category: str) -> str:
    return f"{question_id or '-'}::{category}"


def baseline_predict(case: dict[str, Any]) -> set[str]:
    """Reasonable single-pass lexical reviewer with no rule spec or verifier."""
    predictions: set[str] = set()
    lines = case["questionnaire"].splitlines()
    question_lines = [line for line in lines if line.strip().upper().startswith("Q") and "." in line]
    transcript = " ".join(segment["text"] for segment in case["segments"])
    for line in question_lines:
        question_id, text = line.split(".", 1)
        if text_similarity(text, transcript) < 0.12:
            predictions.add(key(question_id.strip().upper(), "question_not_detected"))
    row = case["row"]
    reason = str(row.get("Q1A", "") or "")
    if reason and len(reason.split()) <= 2:
        predictions.add(key("Q1", "low_information_verbatim"))
    code_map = {"1": "increase", "2": "same", "3": "decrease"}
    coded = code_map.get(str(row.get("Q1", "")))
    observed = direction(reason)
    if coded and observed and coded != observed:
        predictions.add(key("Q1", "audio_data_mismatch"))
    if any(marker in transcript.lower() for marker in ("right?", "isn't it", "i'll put")):
        predictions.add(key("Q1", "possible_leading_question"))
    return predictions


def final_predict(case: dict[str, Any]) -> tuple[set[str], list[dict[str, Any]], set[str], set[str]]:
    questions = parse_questionnaire(case["questionnaire"])
    frame = pd.DataFrame([case["row"]])
    transcript = [TranscriptSegment(**segment) for segment in case["segments"]]
    alignments = align_questions(questions, transcript)
    data_candidates = semantic_data_findings(frame, questions, {}, "respondent_id")
    candidates = data_candidates + detect_interview_issues(str(case["row"]["respondent_id"]), questions, transcript, alignments, case["row"], {}, {"duration_seconds": transcript[-1].end, "status": "transcript_provided"})
    verified = [verify_finding(candidate) for candidate in candidates]
    predictions = {key(finding.question_id, finding.category) for finding in verified if finding.verdict != "rejected"}
    unverified = {key(finding.question_id, finding.category) for finding in candidates}
    data_only = {key(finding.question_id, finding.category) for finding in data_candidates}
    return predictions, [finding.model_dump(mode="json") for finding in verified], unverified, data_only


def metrics(records: list[dict[str, Any]], prediction_field: str) -> dict[str, float | int]:
    tp = fp = fn = 0
    for record in records:
        truth, predicted = set(record["ground_truth"]), set(record[prediction_field])
        tp += len(truth & predicted)
        fp += len(predicted - truth)
        fn += len(truth - predicted)
    precision = tp / (tp + fp) if tp + fp else 1.0
    recall = tp / (tp + fn) if tp + fn else 1.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"true_positives": tp, "false_positives": fp, "false_negatives": fn, "precision": round(precision, 4), "recall": round(recall, 4), "f1": round(f1, 4)}


def run() -> dict[str, Any]:
    records: list[dict[str, Any]] = []
    trajectory_examples: list[dict[str, Any]] = []
    baseline_ms = final_ms = 0.0
    baseline_audio = final_audio = 0.0
    for case in CASES:
        ground_truth = {key(item["question_id"], item["category"]) for item in case["ground_truth"]}
        started = time.perf_counter()
        baseline = baseline_predict(case)
        baseline_ms += (time.perf_counter() - started) * 1000
        started = time.perf_counter()
        final, verified, unverified, data_only = final_predict(case)
        final_ms += (time.perf_counter() - started) * 1000
        duration = float(case["segments"][-1]["end"])
        baseline_audio += duration
        final_audio += min(duration, 12 * len(final))
        records.append({"case_id": case["id"], "ground_truth": sorted(ground_truth), "baseline_predictions": sorted(baseline), "data_only_predictions": sorted(data_only), "unverified_predictions": sorted(unverified), "final_predictions": sorted(final)})
        if len(trajectory_examples) < 5 and (ground_truth or final):
            trajectory_examples.append({"case_id": case["id"], "ground_truth": sorted(ground_truth), "verified_findings": verified})
    output = {
        "evaluation_version": "1.0",
        "cases": len(CASES),
        "primary_metric": "issue-detection F1",
        "baseline": metrics(records, "baseline_predictions"),
        "data_only": metrics(records, "data_only_predictions"),
        "multimodal_without_verifier": metrics(records, "unverified_predictions"),
        "final": metrics(records, "final_predictions"),
        "runtime_ms": {"baseline_total": round(baseline_ms, 2), "final_total": round(final_ms, 2)},
        "review_audio_seconds_requested": {"baseline_full_recordings": round(baseline_audio, 1), "surveyguard_flag_windows": round(final_audio, 1), "reduction_pct": round((1 - final_audio / baseline_audio) * 100, 1) if baseline_audio else 0},
        "records": records,
    }
    results_dir = ROOT / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    (results_dir / "latest.json").write_text(json.dumps(output, indent=2), encoding="utf-8")
    (ROOT / "trajectories.json").write_text(json.dumps(trajectory_examples, indent=2), encoding="utf-8")
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the reproducible SurveyGuard baseline/final evaluation")
    parser.parse_args()
    result = run()
    print(json.dumps({"cases": result["cases"], "baseline": result["baseline"], "final": result["final"], "review_audio_seconds_requested": result["review_audio_seconds_requested"]}, indent=2))
