# Capstone Test Inventory

Last reviewed: November 29, 2026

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

## Known Test Limitations

- Legacy tests use detector_integration_backup.py.
- Some legacy tests primarily print results instead of using strict assertions.
- test_tool_call.py evaluates tool selection and arguments, but does not automatically score final natural-language answer correctness.
- test_long_replay.py uses an accumulated event buffer and repeated DataFrame construction; this approach may not scale to a multi-million-row dataset.
- Synthetic-data results are software-test results, not evidence of real-world detection effectiveness.
- Test database files are separate and should not be deleted unless their ownership and purpose are confirmed.
- Current detector behavior and thresholds may need recalibration when the larger dataset is integrated.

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

