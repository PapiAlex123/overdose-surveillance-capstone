# Real-Time Overdose Surveillance & Early Drug Threat Detection System

This project contains a synthetic overdose-surveillance prototype, a read-only
published-evidence workflow, specialist model contracts, a central assessment
contract, and a local Qwen3:4B investigation layer.

## Current architecture

- FastAPI backend: `api_server.py`
- Current browser frontend: `frontend/index.html`
- ML package: `ml_engine/`
- Published evidence, specialist models, and ensemble contracts:
  `ml_engine/evidence/`, `ml_engine/models/specialists.py`, and
  `ml_engine/models/ensemble/`
- Local investigation agent: `investigation_agent.py`
- Synthetic development data: `synthetic_data/` (copies 01–15 only for
  development work)
- Historical reports: `docs/legacy_reports/`
- Legacy replay, detector, alert, and Streamlit prototype modules remain at the
  project root for compatibility and historical preservation.

## Running the backend and frontend

From `D:\Capstonr`, use the project interpreter:

```powershell
D:\Capstonr\.venv\Scripts\python.exe -m uvicorn api_server:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000/`. The frontend is served by FastAPI; it is not a
Streamlit application.

## Running tests

The focused regression suite is run with the same interpreter, for example:

```powershell
D:\Capstonr\.venv\Scripts\python.exe -B -m unittest ml_engine.tests.unit.test_specialist_contracts ml_engine.tests.unit.test_ensemble_assessment ml_engine.tests.unit.test_anomaly_scoring ml_engine.tests.unit.test_forecasting_baselines ml_engine.tests.unit.test_source_paths ml_engine.tests.unit.test_weekly_pipeline ml_engine.tests.unit.test_evidence_alignment ml_engine.tests.unit.test_evidence_diagnostics ml_engine.tests.unit.test_ensemble_stage_a ml_engine.tests.unit.test_published_evidence_integration ml_engine.tests.unit.test_api_evidence_readonly ml_engine.tests.unit.test_frontend_assessment_integration
```

## Local Qwen/Ollama agent

The existing agent in `investigation_agent.py` uses the local Ollama service and
the configured Qwen3:4B model when that service is available. It is an
explanation and investigation layer, not the source of model results. Do not
start it for tests that require only deterministic mocks.

## Limitations and blockers

- No authoritative encounter-to-threat mapping has been verified.
- Supervised threat labels and final independent evaluation remain blocked by
  that missing linkage.
- The current assessment contract preserves missing specialist evidence and does
  not manufacture a score or probability.
- Retrospective specialist evidence is descriptive and source-preserving; as-of
  mode masks target-derived specialist output.
- Live Ollama interaction, browser smoke testing, and JavaScript runtime
  validation require separate controlled verification.

See `PROJECT_CODE_INVENTORY.md`, `PHASE_2M_STATUS.md`, and
`PHASE_2N_MOVE_MANIFEST.md` for current status and organization decisions.

## Phase 2U evaluation

The evaluation-only workflow is [ml_engine/evaluation/phase2u.py](ml_engine/evaluation/phase2u.py).
Run it with:

```powershell
D:\Capstonr\.venv\Scripts\python.exe -B -m ml_engine.evaluation.phase2u
```

It evaluates the four registered forecasting baselines, the two empirical
anomaly references, and sampled unlabeled specialist evidence using development
copies 01-15 only. Results are written to
`ml_engine/evaluation_outputs/phase2u/`. See the `PHASE_2U_*.md` reports for
methods, measured results, and limitations. This workflow does not create
labels, thresholds, probabilities, or alerts.

## Phase 2T verification

Controlled integration verification is documented in
`PHASE_2T_INITIAL_AUDIT.md`, `PHASE_2T_INTEGRATION_TEST_REPORT.md`,
`PHASE_2T_AGENT_VERIFICATION.md`, `PHASE_2T_FRONTEND_VERIFICATION.md`,
`PHASE_2T_REGRESSION_REPORT.md`, and `PHASE_2T_IMPLEMENTATION_STATUS.md`.
The extended regression run completed with 114 tests, 113 passed, 1 skipped,
and 0 failed under normal Windows temporary-directory permissions. Live
Ollama/Qwen3:4B interaction remains unverified.
