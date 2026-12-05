# Phase 2U Initial Audit

## Scope and restrictions

This audit inspected the required Phase 2O–2T documentation, the specialist
contracts and implementations, the approved weekly pipeline, the existing
forecast and anomaly evaluators, the ensemble assessment, and the relevant
tests. Evaluation is restricted to development copies 01–15. Copies 16–20,
restricted views, threat archives, and original source partitions are not used.
No production specialist, alert behavior, or pinned publication is changed by
Phase 2U.

## Verified methods

The source code contains exactly four forecast models in
`ml_engine/models/forecasting/baselines.py`:

- `historical_mean`
- `historical_median`
- `moving_average_4w`
- `moving_average_13w`

The source contains exactly two empirical anomaly references in
`ml_engine/evaluation/anomaly_scoring.py`:

- `expanding_history`
- `trailing_13w`

No seasonal-naive method is present in the production forecast registry, so it
is not evaluated or claimed as an existing method.

## Existing reusable evaluation infrastructure

- `ml_engine/evaluation/rolling_origin.py` loads the fixed validated weekly run,
  enforces copies 01–15, contiguous Monday weeks, and evaluates only targets
  after the common 13-week history.
- `ml_engine/evaluation/metrics.py` already calculates MAE, RMSE, signed bias,
  and MASE where its denominator is defined.
- `ml_engine/evaluation/anomaly_scoring.py` evaluates both references using only
  prior observations.
- `ml_engine/evaluation/anomaly_reporting.py` provides score summaries and
  hypothetical threshold sensitivity without selecting an operating threshold.
- `ml_engine/models/specialists.py` provides four unlabeled descriptive
  specialists, but no prior Phase 2U benchmark consolidates their outputs over
  development copies and validation weeks.

## Runtime facts from the approved development run

Using `D:\Capstonr\.venv\Scripts\python.exe` and the fixed Phase 2C weekly
output:

- Development copies: 01–15.
- Jurisdictions: Allegheny, CT, and SD.
- Series: 45.
- Forecast records: 232,380.
- Anomaly records: 116,190.
- Forecast periods: fit 2000–2014, tuning 2015–2019, validation 2020–2024.
- Forecast records by period: 138,600 fit; 46,980 tuning; 46,800 validation.
- Weekly manifest SHA-256 observed by the evaluator:
  `60acfd3ba66afd99e0c7e02f1bb64fb6871806b4a3760160bcc2c2efde1d01ac`.

These counts describe evaluated synthetic recorded-event counts. They are not
real-world overdose performance and do not use threat labels.

## Evaluation gaps identified

1. Forecast and anomaly methods have reusable evaluators, but Phase 2U needs a
   consolidated, machine-readable benchmark with period, method, sample, and
   exclusion details.
2. The three non-overall specialists need reproducible descriptive summaries
   across development copies and validation target weeks.
3. Cross-specialist evidence availability and identity alignment need an
   explicit evaluation report without combining incompatible scales.
4. Existing reports do not yet provide one Phase 2U limitations document that
   separates measured diagnostics from unsupported detection claims.

## Proposed experimental procedure

1. Reuse the fixed weekly run and existing rolling-origin evaluators in memory.
2. Summarize forecasts by method and approved period, including MAE, RMSE,
   signed bias, MASE availability, zero-actual share, and sample count.
3. Summarize both anomaly references by period and development copy, including
   score distributions, reference sizes, zero-observation share, and
   hypothetical sensitivity only.
4. Evaluate descriptive specialists on a deterministic validation-week sample:
   every 13th eligible 2020–2024 target week for every development copy and
   jurisdiction. Preserve exact identity and method metadata, then summarize
   availability, evidence counts, frequency changes, geographic support, and
   co-occurrence support.
5. Write only Phase 2U evaluation outputs under
   `ml_engine/evaluation_outputs/phase2u/`; never write to pinned Phase 2B–2G
   publication directories or any holdout location.
6. Add calculation and leakage tests using small in-memory fixtures.

The sampling choice is an evaluation setting, not a model-selection rule and
not a threshold-selection procedure.
