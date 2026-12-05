# Phase 2T Initial Audit and Proposed Test Plan

## Scope and safeguards

This audit covers the existing Phase 2O–2S implementation. It uses only
development-copy paths already permitted by the project configuration and does
not inspect copies 16–20, create labels, write alerts, or modify published
Phase 2B–2G artifacts.

## Existing implementation

| Boundary | Existing implementation | Current verification state |
|---|---|---|
| Data/evidence source | `ml_engine/models/ensemble/published_reader.py` and trusted source-path configuration | Pinned publication and development-copy restrictions covered by prior regression tests |
| Overall activity | `ml_engine/models/specialists.py::build_overall_activity` preserves four forecasts and two anomaly methods | Read-only specialist smoke and focused tests previously passed |
| Emerging substances | `build_emerging_substance` compares target frequency with the prior 13 weeks | Unlabeled descriptive method; no supervised performance claim |
| Geographic monitoring | `build_geographic` compares jurisdiction and area support with prior 13 weeks | Unlabeled descriptive method; no population-rate claim |
| Polysubstance monitoring | `build_polysubstance` normalizes encounter-level screening fields and counts combinations | Descriptive co-occurrence only |
| Contract | `ml_engine/models/specialist_contracts.py` | Explicit available/missing/insufficient/invalid/failed states and metadata |
| Ensemble | `ml_engine/models/ensemble/assessment.py::build_unified_assessment` | Identity validation, duplicate rejection, provenance preservation, no score/probability |
| API | `api_server.py` | Read-only evidence and assessment routes; replay routes remain separate |
| Agent | `investigation_agent.py` plus `evidence_tools.py` | Deterministic mocked-tool coverage; live Ollama not verified |
| Frontend | `frontend/index.html` served by FastAPI | Static integration assertions exist; browser-level verification is a Phase 2T task |

## Known limitations carried forward

- No authoritative encounter-to-threat linkage has been established, so
  supervised threat models and threat-detection performance remain blocked.
- Retrospective specialist evidence is target-aware by design; as-of mode must
  mask target-derived evidence.
- The assessment intentionally remains `undetermined` and does not produce a
  combined risk score, probability, threshold, or alert decision.
- The agent is an explanation layer and must not calculate or write ML results.
- Live Qwen/Ollama interaction has not been executed in the existing reports.

## Proposed controlled test plan

1. Run the focused Phase 2B–2S regression modules plus new Phase 2T boundary
   tests with `D:\Capstonr\.venv\Scripts\python.exe`.
2. Exercise all four specialists on Development Copy 01, Connecticut, and a
   published target week; verify identity, metadata, provenance, repeatability,
   and as-of masking.
3. Exercise the ensemble with all, partial, duplicate, mismatched, malformed,
   and as-of inputs.
4. Exercise FastAPI with `TestClient` and a temporary Uvicorn port, checking
   retrospective/as-of assessment responses, invalid identities, replay pause,
   and read-only behavior.
5. Exercise approved agent tools using deterministic mocks only unless a local
   Qwen3:4B service is already available and can be tested without external
   calls. Record live and mocked results separately.
6. Inspect the served frontend in a browser when available; otherwise report
   the strongest static/API verification and the browser limitation.
7. Measure local specialist, ensemble, API, and mocked-agent timings where
   feasible. Treat them as local observations, not production benchmarks.

## Acceptance interpretation

Phase 2T may be marked complete for the controlled local path only when the
component boundaries and regression tests pass. Any unavailable live Ollama or
browser path remains explicitly partial or blocked; it must not be reported as
verified by inference.
