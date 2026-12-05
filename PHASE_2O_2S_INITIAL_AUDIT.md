# Phase 2O–2S Initial Audit

## Existing working components

- `ml_engine/preprocessing/weekly_pipeline.py` validates development source
  partitions, Monday–Sunday weeks, encounter uniqueness, copy identity, and
  count reconciliation.
- `ml_engine/models/forecasting/baselines.py` provides historical mean, median,
  four-week moving average, and thirteen-week moving average forecasts.
- `ml_engine/models/anomaly_scoring/empirical_upper_tail.py` provides expanding
  and trailing-13-week empirical upper-tail surprise scores.
- `ml_engine/models/ensemble/published_reader.py` verifies the pinned Phase 2G
  publication before returning evidence.
- `ml_engine/models/ensemble/assessment.py` provides a no-score assessment
  contract with explicit missing-specialist handling.
- `api_server.py` serves the FastAPI backend and `frontend/index.html` is the
  current static frontend. `dashboard.py` remains a legacy Streamlit prototype.
- `investigation_agent.py` provides the local Ollama/Qwen evidence agent with
  validated read-only tools.

## Gaps found before Phase 2O–2S

The four specialist contracts existed, but only the overall published forecast
and anomaly vector had actual source evidence. Emerging-substance, geographic,
and polysubstance behavior was not implemented as a shared runtime contract.
The central assessment therefore returned all specialists as missing, even for
retrospective requests.

## Available features and granularity

Permitted preliminary-view partitions provide encounter dates, jurisdictions,
area IDs, suspected substance class, and five screening indicators. Encounter-
level screen co-occurrence is available for descriptive polysubstance analysis.
The trusted source path allows development copies 01–15 only. No population
denominators or verified encounter-to-threat mapping are available.

## Implementation plan and gates

1. Reuse the pinned forecast/anomaly vector for overall activity.
2. Add read-only descriptive substance, geographic, and co-occurrence evidence.
3. Preserve the common specialist contract and reject identity mismatches.
4. Integrate retrospective evidence into the no-score assessment and mask all
   target-derived specialists in as-of mode.
5. Add a validated specialist evidence tool and frontend rendering.
6. Evaluate descriptive coverage only; do not compute supervised threat metrics.

Supervised models, labels, production thresholds, probabilities, and alert
decisions remain blocked by the Phase 2M ground-truth finding.
