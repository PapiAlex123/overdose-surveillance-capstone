# Capstone Test Inventory

Last reviewed: December 3, 2026

## Project Scope

This project is a prototype for real-time overdose surveillance and early drug-threat detection. Current development and evaluation use synthetic and/or historical data only. The tests below validate software behavior and architecture; they do not establish real-world surveillance effectiveness.

## Current Core Regression Tests

| File | Purpose | Implementation | Classification |
|---|---|---|---|
| test_alert_schema.py | Alert creation, fields, ID, status, serialization | alert_schema.py | Schema smoke test |
| test_alert_database.py | SQLite save/load and metadata behavior | alert_database.py | Database test |
| test_alert_manager.py | Alert creation, matching, episode updates, separation, summaries/history | Current AlertManager | Core regression |
| test_alert_persistence.py | Alert restoration after restart | Current AlertManager + SQLite | Persistence regression |
| test_alert_resolution.py | Stale episode resolution and persistence | Current AlertManager | Lifecycle regression |
| test_detector_integration.py | Detector-to-alert integration and SQLite restoration | Current detector_integration.py | Integration regression |
| test_detector_lifecycle.py | Creation, ongoing updates, stale resolution, restoration | Current DetectorIntegration | Lifecycle regression |
| test_new_episode_after_resolution.py | New episode ID after previous episode resolves | Current AlertManager | Episode lifecycle regression |
| test_current_replay_integration.py | Full chronological replay using current integration, alert lifecycle, and SQLite restart verification | Current DetectorIntegration + SQLite | End-to-end integration regression |
| test_api_replay_restart.py | API startup/restart keeps replay progress session-specific while restoring persisted alerts; explicit reset clears history and progress | FastAPI state + SQLite | API restart/reset regression |

## Legacy / Baseline Tests

| File | Purpose | Implementation | Classification |
|---|---|---|---|
| test_alert_episode_update.py | Two evaluations to inspect alert episode updates | detector_integration_backup.py | Legacy diagnostic |
| test_long_replay.py | Long chronological replay and detector/alert counts | detector_integration_backup.py | Legacy replay baseline |

These tests are retained for historical comparison. They do not use the current SQLite-backed integration implementation and should not be treated as authoritative regression tests for current lifecycle behavior.

## Proof-of-Concept Tests

| File | Purpose | Classification |
|---|---|---|
| test_ollama.py | Checks local Ollama/Qwen response | LLM connectivity smoke test |
| test_tool_call.py | Demonstrates LLM tool selection, Python tool execution, tool-result handoff, and Agent V0 questions | Tool-calling POC / Agent V0 evaluation |
| test_streamlit.py | Experiments with Streamlit counter, session state, and mock chat | UI/session-state POC |

## Current Regression Coverage

The current test suite covers:

- Alert schema creation and serialization
- SQLite database operations
- Alert matching and episode updates
- Detector separation
- Region and substance separation
- Source-mode separation
- Alert persistence across restart
- Stale episode resolution
- Persistence of resolved status
- Creation of a new episode after resolution
- Detector integration with the alert manager
- Full chronological replay through the current integration
- Alert lifecycle resolution during replay
- SQLite restoration after full replay and restart
- API restart with zero current-session events and persisted alert episodes
- Explicit API reset clears persisted episodes and resets replay progress

## Known Test Limitations

- Legacy tests use detector_integration_backup.py.
- Some legacy tests primarily print results instead of using strict assertions.
- test_tool_call.py evaluates tool selection and arguments, but does not automatically score final natural-language answer correctness.
- test_long_replay.py uses an accumulated event buffer and repeated DataFrame construction; this approach may not scale to a multi-million-row dataset.
- Synthetic-data results are software-test results, not evidence of real-world detection effectiveness.
- Test database files are separate and should not be deleted unless their ownership and purpose are confirmed.
- Current detector behavior and thresholds may need recalibration when the larger dataset is integrated.

## Phase 2H Controlled Verification

Phase 2H verification was documentation-only and used the pinned Phase 2G
publication. It did not modify Python source, frontend code, databases,
detector or alert behavior, Phase 2B–2G outputs, or upstream evaluation data.
Copies 16–20, restricted data, original source partitions, and live Ollama
were not accessed.

### Reported test results

| Verification group | Result | Notes |
|---|---:|---|
| Phase 2H integrity, evidence-reader, API, as-of, and mocked-agent checks | 8/8 passed | Included pinned publication identity, read-only evidence access, request validation, strict as-of/prior filtering, and approved-tool isolation. |
| Phase 2H focused API/security checks | 12/12 passed | Included valid and invalid identities, copy/jurisdiction/date/week validation, duplicate and unexpected query parameters, integrity-failure handling, and read-only behavior. |
| Temporary-directory cleanup case | Not an assertion failure | One test encountered a temporary-directory permission error during cleanup. It was recorded as an environment/cleanup issue, not as a failed integrity assertion. |
| Controlled browser smoke verification | Passed | The FastAPI-served dashboard loaded successfully; the Historical Weekly Evidence panel, retrospective/as-of modes, selectors, component displays, provenance, limitations, and evidence chat controls were verified. |

The verified read-only evidence routes were `GET /api/evidence/options`,
`GET /api/evidence/weekly`, `GET /api/evidence/forecasts`,
`GET /api/evidence/anomalies`, and `GET /api/evidence/prior`. The browser
smoke check also verified `GET /`, `GET /api/status`, replay-related read-only
routes, and separation between historical evidence and replay alerts.

The documented Phase 2H test interpreter is:

`D:\Capstonr.venv\Scripts\python.exe`

Live Ollama/Qwen interaction has **not** yet been tested as part of this
controlled verification. Mocked agent/tool checks passed, but final model
responses do not have an automated numeric-grounding verifier. This remains a
known limitation: prompt and tool-call controls do not by themselves prove
that a generated final response is numerically grounded in the retrieved
evidence.

## Development Direction

The current development path remains:

1. Maintain the existing alert architecture.
2. Preserve the current core regression tests.
3. Keep legacy and POC tests for reference.
4. Improve test isolation and repeatability.
5. Integrate the larger dataset through a controlled loader/schema mapping.
6. Add teammate ML models as modular detector components.
7. Continue toward dashboard integration.
8. Add the investigation agent after the detection and alert pipeline is stable.

## Test Database Files

Each active SQLite test should use its own database file and, where appropriate, reset that test database before execution. Database cleanup should be restricted to known test-owned files.


