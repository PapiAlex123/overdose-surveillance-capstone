# Phase 2N Move Manifest

## Scope and safety boundary

The inventory was performed from `D:\Capstonr` while excluding `.venv`, Python
cache directories, generated `processed` outputs, and all reserved holdout-copy
directories. No holdout data was accessed.

## Proposed and executed moves

| Original path | Destination path | Purpose | Dependencies | Risk | Action |
|---|---|---|---|---|---|
| `capstone_report_draft/` | `docs/legacy_reports/` | Group the self-contained historical report bundle under documentation | `create_deliverables.py` resolves its output directory from `__file__`; Markdown links require one extra parent traversal after the move | Low | Move and update verified relative links |

The bundle contains 13 files and 3,288,038 bytes. Its file hashes were captured
before the move and will be compared after the move.

## Intentionally left in place

- `api_server.py`, `investigation_agent.py`, `replay_engine.py`, and all root
  replay/alert modules: imported directly by the current entry point and legacy
  tests.
- `ml_engine/`: already has package boundaries for configuration, preprocessing,
  evidence, models, evaluation, and tests.
- `frontend/index.html`: served through the existing FastAPI root route.
- `synthetic_data/`: dataset paths and source-root validation depend on the
  current layout; holdout copies remain outside the inspection scope.
- Root legacy scripts, backups, databases, generated artifacts, and tests:
  their path/import dependencies were not safe to change without compatibility
  wrappers or broader regression work.

No files are renamed, overwritten, merged, or deleted.
