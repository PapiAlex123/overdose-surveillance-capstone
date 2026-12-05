# Phase 2M Status

## Completed

- Audited the permitted codebase and identified the current frontend as the
  FastAPI-served static application in `frontend/index.html`.
- Added read-only assessment rendering to the current frontend.
- Preserved the Phase 2L assessment API, provenance, missing-specialist state,
  and no-score semantics.
- Completed the ground-truth investigation as classification C: no authoritative
  event-to-threat linkage was found.
- Added the required inventory, ground-truth findings, and organization-plan
  documents.
- Ran the focused Phase 2B–2L regression suite before frontend changes.

## Verification results

- Pre-change focused regression suite: 101 passed, 1 skipped, and 0 failed.
- Post-change focused regression suite: 102 passed, 1 skipped, and 0 failed.
- Node.js was unavailable, so JavaScript runtime syntax verification was not
  performed.
- The backend was not started and no browser smoke test was run in Phase 2M.

## Partially completed

- Frontend assessment integration is complete for the current missing-evidence
  contract, but there are no specialist outputs to display.
- Agent verification is mocked/deterministic only; live Ollama/Qwen was not run.
- Numeric preservation is tested at the tool-result boundary, but an automated
  final natural-language numeric-grounding verifier is not implemented.

## Blocked

- Supervised threat specialist models and final evaluation remain blocked by the
  missing authoritative event-to-threat mapping.
- True stateful multi-turn agent persistence remains unverified.

## Not attempted

- No holdout evaluation.
- No Ollama startup or live model call.
- No Streamlit integration; Streamlit is not the current frontend.
- No file or folder moves.

## Approval required

Approval and authoritative generator documentation are required before creating
labels, training supervised threat models, adding a score/probability, or
restructuring legacy files.
