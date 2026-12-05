# Phase 2T Regression Report

The permitted Phase 2B–2S focused regression command, extended with the new
Phase 2T module, ran 114 tests: 113 passed, 1 skipped, 0 failed, 0 errors,
exit code 0, using `D:\Capstonr\.venv\Scripts\python.exe`.

The first restricted-sandbox run showed eight `WinError 5` temporary-directory
errors. A read-only rerun with normal Windows temporary permissions completed
successfully. No source, database, alert, publication, or dataset files were
changed by test execution.

The suite covers source-path security, weekly aggregation and leakage guards,
forecasting and anomaly baselines, evidence alignment and diagnostics,
published-reader integrity, ensemble validation, read-only API behavior,
frontend contract references, specialist smoke tests, and Phase 2T boundary
flows. No replay was started. The temporary browser backend was stopped and
port 8001 was confirmed free afterward.
