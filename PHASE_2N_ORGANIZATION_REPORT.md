# Phase 2N Organization Report

## Result

The project received one low-risk physical organization change. The historical
report bundle was moved into `docs/legacy_reports/`. Executable root modules,
datasets, databases, generated evidence, and package directories remain in
place because their import and path dependencies are not bounded well enough for
a safe move.

## Inventory and accounting

- Full accessible recursive inventory before the move: 25,795 files. This
  includes the local virtual environment and generated caches.
- Managed inventory excluding `.venv`, Python caches, generated `processed`
  output, and reserved holdout-copy directories: 5,920 files before changes;
  5,923 after the three Phase 2N documentation additions.
- Files physically moved: 13.
- Folders created: 1, `docs/legacy_reports/`.
- Original managed files left in place: 5,907.
- Files renamed: 0.
- Compatibility references updated: 27 Markdown links in the moved historical
  inspection report.
- Files or folders deleted: 0.

The original `capstone_report_draft/` directory remains present and empty. Its
contents were moved without overwriting destination files. Hashes for the
moved bundle were checked after the move; all binary and unchanged text files
matched their pre-move hashes. The inspection report hash changed only because
its relative links were updated for the new location.

## Resulting top-level organization

```text
D:\Capstonr\
├── api_server.py                  FastAPI entry point
├── frontend\index.html           Current static frontend
├── ml_engine\                    Evidence, model contracts, evaluation, tests
├── investigation_agent.py         Local Qwen/Ollama investigation layer
├── replay_engine.py               Legacy chronological replay
├── alert_*.py / detector_*.py     Legacy alert and detector implementation
├── synthetic_data\                Frozen synthetic-data releases
├── docs\
│   ├── legacy_reports\            Preserved historical report bundle
│   └── project documents/assets
├── capstone_report_draft\         Preserved empty source directory
├── PHASE_2N_MOVE_MANIFEST.md
├── PHASE_2N_ORGANIZATION_REPORT.md
├── PROJECT_CODE_INVENTORY.md
├── CODEBASE_ORGANIZATION_PLAN.md
├── README.md
└── requirements.txt
```

## Verification

In-memory syntax compilation passed for 103 permitted Python files using
`D:\Capstonr\.venv\Scripts\python.exe`.

The focused regression command completed successfully:

```text
Ran 102 tests in 17.619s
OK (skipped=1)
Exit code: 0
```

The current source started successfully on temporary local port 8001. These
read-only requests all returned HTTP 200:

- `/`
- `/api/status`
- `/api/evidence/options`
- `/api/evidence/assessment`
- `/api/evidence/weekly`

The pre-existing process on port 8000 returned 200 for the first four legacy
routes checked except `/api/evidence/assessment`, which returned 404. It was
owned by PID 28068 and was not modified. The current source was therefore
verified separately on port 8001 and that temporary process was stopped.

No browser automation was performed. Node.js was unavailable, so JavaScript
runtime validation was not performed.

## Preservation boundary

No files, folders, datasets, databases, alerts, or Phase 2B–2M publication
artifacts were deleted or regenerated. Copies 16–20 were excluded from every
inventory and verification operation. No Ollama investigation was executed.

See [PHASE_2N_MOVE_MANIFEST.md](./PHASE_2N_MOVE_MANIFEST.md) for the complete
move accounting and intentionally preserved paths.
