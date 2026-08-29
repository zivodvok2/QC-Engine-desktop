# micro1 Agentic Workflows Hackathon submission

## Project

**SurveyGuard by Servallab — Agentic multimodal survey quality control**

## User and bottleneck

Research data-quality analysts must interpret a questionnaire, inspect captured survey data, and manually listen to completed recordings. The evidence is fragmented, semantic contradictions pass ordinary range checks, and manual listening does not scale.

## Solution

SurveyGuard creates an auditable rule specification from the questionnaire, delegates objective checks to Python, aligns completed recordings to questions, compares spoken and captured meaning, independently verifies broad semantic candidates, and presents only evidence-backed findings for human decision.

## Purposeful agent choices

- Questionnaire agent creates reusable structured constraints.
- Alignment agent connects recording timestamps to the relevant question.
- Semantic detector finds meaning-level cross-source candidates.
- Independent verifier uses a stricter evidence threshold and can reject the detector.
- Report agent assembles reviewer evidence.
- Transcription is intentionally a tool, not an agent.

## Measured improvement

On the same 20 synthetic ground-truth cases: baseline F1 0.500; final F1 1.000; unverified detector false positives 2; final false positives 0. The audio-review-window proxy falls from 491 seconds to 240 seconds (51.1%). This is a workload proxy, not a human timing claim.

## End-to-end output

The React interface returns KPIs, filterable verdicts, timestamp evidence, verifier reasons, human decision buttons, component trajectory, recording summary, and a formatted Excel export.

## Reproducibility

```bash
docker build -t surveyguard .
docker run --rm -p 8000:8000 surveyguard
```

Use the three files in `demo/`. No key is required. Run `python -m evaluation.run_eval` to regenerate metrics.

## Insight

Agent count is a poor proxy for reliability. The measurable gain came from **different decision thresholds and independent evidence**, not from asking another agent to agree with the first one.
