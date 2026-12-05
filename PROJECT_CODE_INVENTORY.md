# Project Code Inventory — Phase 2M

Inventory date: 2026-12-03. This inventory covers the permitted workspace and
does not inspect or index reserved holdout copies 16–20.

## Actual application entry points

- Backend: `api_server.py`, FastAPI object `app`.
- Current frontend: `frontend/index.html`, served by `GET /` from FastAPI.
- ML/evidence package: `ml_engine/`.
- Legacy Streamlit prototype: `dashboard.py`; it is not the current frontend.
- Local agent: `investigation_agent.py`, using Ollama `qwen3:4b` when available.

## Directory tree and purposes

```text
D:\Capstonr\
├── api_server.py                         FastAPI backend, replay and evidence routes
├── frontend\index.html                  Current static frontend and browser logic
├── investigation_agent.py                Legacy alert and Phase 2H evidence agent
├── replay_engine.py                      Synthetic event-time replay
├── detector_integration.py               Legacy detector/alert adapter
├── alert_database.py                     Alert persistence helper
├── alert_manager.py                      Legacy alert lifecycle manager
├── alert_schema.py                       Legacy alert contract
├── analytics_tools.py                    Legacy agent analytics helpers
├── dashboard.py                          Streamlit legacy prototype
├── dashboard_*                            Legacy dashboard variants/backups
├── *_detector.py                         Legacy detector implementations
├── train_*.py                            Legacy model-training experiments
├── evaluate_*.py                         Legacy detector evaluation scripts
├── inspect_*.py                          Legacy inspection utilities
├── synthetic_overdose_events_v1.csv      Legacy replay dataset
├── seed_01.csv                           Legacy seed dataset
├── synthetic_data\                       Frozen synthetic-data releases and local metadata
├── ml_engine\                            Phase 2B–2L pipeline and evidence implementation
├── docs\                                 Architecture and roadmap documents
├── capstone_report_draft\                Draft reports and screenshots
├── test_*.py                             Legacy application tests
├── ml_engine\tests\unit\                Phase 2B–2L unit/integration tests
├── *evaluation_results.csv               Legacy detector outputs
├── *replay.db, test_*.db                 Existing replay/alert databases
└── requirements.txt                      Runtime dependency manifest
```

## ML engine organization

Phase 2N physical organization adds `docs/legacy_reports/` for the historical
report bundle. The original empty `capstone_report_draft/` directory remains
because folders may not be deleted.

- `config/`: trusted source, forecast, anomaly, evidence, ensemble, and pinned
  publication configuration.
- `preprocessing/`: source-path security and weekly aggregation.
- `models/forecasting/`: four offline forecasting baselines.
- `models/anomaly_scoring/`: empirical upper-tail scoring.
- `models/ensemble/`: source-preserving vectors, pinned reader, evidence tools,
  Phase 2L no-score assessment contract, and Phase 2O–2S specialist assessment
  integration.
- `models/specialists.py`: four read-only unlabeled specialist implementations.
- `evaluation/specialist_evaluation.py`: availability and coverage summaries
  without unsupported supervised metrics.
- `evidence/`: standardized evidence alignment and diagnostics.
- `evaluation/`: rolling-origin, anomaly, ensemble, and publication workflows.
- `tests/unit/`: Phase 2B–2L tests.
- `processed/`: generated Phase 2B–2G publication outputs; preserved in place.
- `PHASE_2T_*.md`: controlled integration, agent, frontend, regression, and
  implementation-status reports.
- `ml_engine/tests/unit/test_phase2t_integration.py`: read-only boundary tests
  for specialist, ensemble, API, and mocked-agent flow.
- `ml_engine/evaluation/phase2u.py`: evaluation-only rolling-origin, anomaly,
  and sampled specialist benchmark; it does not alter production inference.
- `ml_engine/tests/unit/test_phase2u_evaluation.py`: Phase 2U metric and
  chronological-fixture tests.
- `ml_engine/evaluation_outputs/phase2u/`: machine-readable Phase 2U benchmark
  outputs and comparison tables, kept separate from published production
  evidence.

## Phase 2U evaluation reports

`PHASE_2U_INITIAL_AUDIT.md`, `PHASE_2U_EVALUATION_METHODOLOGY.md`,
`PHASE_2U_FORECASTING_RESULTS.md`, `PHASE_2U_ANOMALY_RESULTS.md`,
`PHASE_2U_EMERGING_SUBSTANCE_RESULTS.md`, `PHASE_2U_GEOGRAPHIC_RESULTS.md`,
`PHASE_2U_POLYSUBSTANCE_RESULTS.md`, `PHASE_2U_ENSEMBLE_ANALYSIS.md`,
`PHASE_2U_LIMITATIONS.md`, and `PHASE_2U_IMPLEMENTATION_STATUS.md` document
the reproducible development-only evaluation. No holdout copies were accessed.

## Current frontend/backend communication

`frontend/index.html` calls the FastAPI backend with relative `/api/...` URLs
when served by FastAPI and `http://127.0.0.1:8000` when opened as a file. It
uses replay routes, alert/analytics routes, Phase 2H evidence routes, the Phase
2L assessment route, and the evidence-agent route. The browser has separate
historical-evidence and replay/alert sections.

## Integration gaps

- The current frontend now displays the Phase 2L assessment availability state,
  and now displays source-preserving retrospective specialist outputs or
  explicit as-of missing states.
- The legacy Streamlit dashboard remains a separate prototype and is not wired
  to the current static frontend or central assessment.
- Live Ollama/Qwen interaction and true stateful multi-turn persistence remain
  unverified.
- No verified event-to-threat mapping exists, so supervised threat models and
  final evaluation remain blocked.

## Legacy and duplicate-looking files

Current historical report location: `docs/legacy_reports/` (13 preserved
files). The original `capstone_report_draft/` directory is retained empty as a
non-deleted compatibility marker.

Backups, alternate dashboards, legacy detectors, training scripts, evaluation
CSV files, databases, and prior documentation were inventoried but not deleted,
renamed, or moved. Their behavior and paths are preserved.

## Restricted data boundary

The implementation is configured for development copies 01–15. Copies 16–20,
restricted views, archives, threat records outside the permitted development
inspection, and original source partitions were not accessed by this phase.
