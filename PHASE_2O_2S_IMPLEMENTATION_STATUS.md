# Phase 2O–2S Implementation Status

| Component | Status | Evidence |
|---|---|---|
| Overall activity specialist | COMPLETE for retrospective source evidence | Reuses pinned four forecasts and two anomaly methods in `ml_engine/models/specialists.py` |
| Emerging-substance specialist | COMPLETE as unlabeled descriptive analysis | Thirteen-week `suspected_class` frequency comparison |
| Geographic specialist | COMPLETE as unlabeled descriptive analysis | Jurisdiction and `area_id` support comparison |
| Polysubstance specialist | COMPLETE as unlabeled co-occurrence analysis | Encounter-level screen-field combinations |
| Common specialist contract | COMPLETE | `specialist_contracts.py` with metadata and explicit statuses |
| Central ensemble | COMPLETE as no-score evidence aggregation | Identity validation, provenance preservation, explicit missing states |
| Evidence publication | PRESERVED | Existing pinned Phase 2G artifacts are read-only inputs |
| FastAPI assessment | COMPLETE | Retrospective specialist evidence and as-of masking |
| Static frontend | PARTIALLY COMPLETE | Renders available evidence and missing states; browser runtime still requires separate smoke verification |
| Qwen agent | PARTIALLY COMPLETE | New specialist tool is registered and mocked-tool tested; live Ollama remains unverified |
| Supervised threat models | BLOCKED | No authoritative event-to-threat linkage |
| Production alert decisions | NOT IMPLEMENTED | Explicitly outside the approved methodology |
