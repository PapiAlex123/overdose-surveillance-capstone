# Phase 2I–2K implementation status

## Ground-truth decision gate

The inspected Development Copy 01 data contains `encounter_id` in
`preliminary_view` and `threat_id` in `threats.parquet`. No event-level key or
documented mapping between those identifiers was verified. Shared
`jurisdiction` and `pilot_label` fields do not establish linkage. Threat rows
therefore remain descriptive scenario metadata and were not converted into
event labels or runtime features.

## Safe implementation completed

- Added typed contracts for all four specialist objectives in
  `ml_engine/models/specialist_contracts.py`.
- Added a source-preserving central assessment contract in
  `ml_engine/models/ensemble/assessment.py`. It reports available and missing
  specialists, preserves original evidence and provenance, and intentionally
  emits no combined score or confirmed threat classification.
- Added descriptive hypothetical threshold-sensitivity reporting for empirical
  anomaly scores. It does not select an alert threshold or emit alerts.
- Added the missing runtime dependency manifest in `requirements.txt`.

## Still blocked or not implemented

- No specialist threat classifier is trained or evaluated because verified
  event-level labels are unavailable.
- Seasonal-naive forecasting was not added without evidence of defensible
  seasonality and an approved model decision.
- The live evidence-tool registry and Streamlit interface remain unchanged;
  central-assessment routing requires an explicit integration decision.
- Live Ollama/Qwen interaction remains unverified, and final responses do not
  have an automated numeric-grounding verifier.

All implementation and tests remain scoped to Development Copies 01–15. Final
holdout copies are reserved for a separately approved evaluation stage.

## Phase 2L additions

- Ground-truth investigation found no authoritative encounter-to-threat mapping
  in the inspected development generator metadata or event schemas. No labels
  were created.
- Added `GET /api/evidence/assessment`, a read-only identity-scoped endpoint.
  It validates the pinned Phase 2G identity, preserves publication hashes and
  timestamp metadata, and reports all four specialist components as missing
  until real specialist outputs are supplied.
- Added `get_ensemble_assessment` to the approved read-only evidence tools. It
  returns the same no-score assessment and cannot write alerts or modify model
  output.
- The Streamlit replay and legacy alert-investigation UI remain unchanged. The
  new endpoint is the documented integration seam; end-to-end Streamlit and
  live Qwen integration have not been tested.
- Mocked API/tool-loop tests cover missing assessments, malformed requests,
  provenance preservation, and exact status/category values.
