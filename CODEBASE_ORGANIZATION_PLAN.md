# Codebase Organization Plan — Phase 2M

## Principles

No files or folders are deleted. Existing entry points, imports, relative paths,
legacy implementations, datasets, databases, reports, and generated artifacts
remain in place.

## Current safe organization

The workspace already has a usable conceptual split:

- FastAPI/static application: root `api_server.py` and `frontend/`.
- ML/evidence implementation: `ml_engine/`.
- Agent: root `investigation_agent.py`.
- Replay/detector/alerts: root legacy modules.
- Documentation: `docs/`, `docs/legacy_reports/`, and root status files.
- Tests: root legacy tests and `ml_engine/tests/unit/`.
- Data/artifacts: root datasets, `synthetic_data/`, databases, and
  `ml_engine/processed/`.

## Changes applied

The self-contained historical report bundle was moved from
`capstone_report_draft/` into `docs/legacy_reports/`. Its generator resolves
outputs relative to its own file, and its Markdown links were updated. The
original empty source directory remains because folders may not be deleted.

No executable root modules, datasets, databases, or generated outputs were
moved: they are imported directly by the FastAPI application and Streamlit
prototype, and database/data paths are relative. Moving them without a complete
compatibility migration would create unnecessary architectural risk.

The Phase 2L assessment was integrated at the existing API/evidence seam and
the current static frontend, without restructuring directories.

## Deferred organization work

Future grouping of legacy experiments, backups, and generated reports should be
handled only after a reference scan, import-path plan, compatibility tests, and
user approval. Apparent duplication is documented in
`PROJECT_CODE_INVENTORY.md`; it was not treated as permission to delete or move.

## Verification requirement

Any future move must record original path, new path, updated imports/configuration,
and regression results. No Git cleanup or destructive filesystem utility is
permitted.
