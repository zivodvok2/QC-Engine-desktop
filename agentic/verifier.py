from __future__ import annotations

from .models import CandidateFinding, VerifiedFinding


def verify_finding(candidate: CandidateFinding) -> VerifiedFinding:
    evidence = candidate.evidence
    category = candidate.category
    verdict, confidence, reason = "review", 0.7, "The evidence is suggestive but requires a human listener."
    if category in {"audio_unreadable", "recording_too_short"}:
        verdict, confidence, reason = "confirmed", candidate.detector_confidence, "The technical measurement directly supports the finding."
    elif category in {"audio_data_mismatch", "verbatim_contradicts_audio"}:
        left = evidence.get("spoken_direction")
        right = evidence.get("captured_direction") or evidence.get("verbatim_direction")
        if left and right and left != right:
            verdict, confidence, reason = "confirmed", 0.98, f"Independent direction comparison found {left!r} versus {right!r}."
        else:
            verdict, confidence, reason = "rejected", 0.86, "The original evidence does not prove opposite meanings."
    elif category in {"question_not_detected", "consent_not_detected"}:
        similarity = float(evidence.get("similarity", 0))
        if similarity < 0.18:
            verdict, confidence, reason = "confirmed", round(1 - similarity, 3), "No sufficiently similar administration segment was found."
        elif similarity >= 0.28:
            verdict, confidence, reason = "rejected", 0.78, "A plausible paraphrase is present in the recording."
        else:
            reason = "A weak possible match exists; a reviewer should listen to the timestamp."
    elif category == "required_wording_changed":
        similarity = float(evidence.get("similarity", 0))
        if similarity >= 0.58:
            verdict, confidence, reason = "rejected", 0.84, "The wording similarity meets the read-exactly threshold."
        else:
            confidence, reason = 0.76, "Meaning may be preserved despite wording changes, so a reviewer should decide."
    elif category == "verbatim_audio_mismatch":
        similarity = float(evidence.get("semantic_similarity", 0))
        if similarity >= 0.25:
            verdict, confidence, reason = "rejected", 0.8, "The captured verbatim has sufficient lexical-semantic overlap."
        else:
            reason = "Low overlap alone cannot prove a mismatch because paraphrases are possible."
    elif category in {"possible_leading_question", "insufficient_probing"}:
        reason = "Administration quality is contextual and should not be auto-confirmed."
    return VerifiedFinding(**candidate.model_dump(), verdict=verdict, confidence=round(confidence, 3), verifier_reason=reason)
