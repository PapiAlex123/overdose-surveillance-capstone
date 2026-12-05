# Phase 2T Integration Test Report

## Commands and results

Focused Phase 2T command:

```powershell
D:\Capstonr\.venv\Scripts\python.exe -B -m unittest ml_engine.tests.unit.test_phase2t_integration
```

Result: 6 tests passed, 0 failures, 0 errors, exit code 0.

The full permitted Phase 2B–2S regression command, extended with
`ml_engine.tests.unit.test_phase2t_integration`, ran 114 tests: 113 passed, 1
skipped, 0 failures, 0 errors, exit code 0. The restricted sandbox initially
produced eight temporary-fixture permission errors; a normal elevated
read-only rerun completed successfully. Those were environment errors, not
integrity assertion failures.

## Boundary coverage

- Retrospective Copy 01 / CT / 2024-12-23 produced four available specialist
  results and a complete no-score assessment.
- As-of mode produced four missing specialist results with no target-derived
  evidence and an `insufficient_evidence` assessment.
- Partial evidence remained missing rather than being imputed.
- Duplicate specialist submissions and mismatched copy identity were rejected.
- The mocked agent retrieved the central assessment through the approved tool
  path and preserved `threat_category = undetermined`.
- FastAPI `/api/status` returned paused, retrospective assessment returned
  HTTP 200/`complete`, and as-of assessment returned HTTP
  200/`insufficient_evidence`.

## Local timing observations

One local run took approximately 2060.76 ms for specialist construction, 0.06
ms for ensemble construction, and 140.71 ms for a repeated cached specialist
call. These are local observations, not production-scale claims. Live model
latency was not measured.

No holdout copies, labels, alert writes, replay start, or publication
regeneration were used. The temporary Uvicorn server on port 8001 was stopped
after the browser test.
