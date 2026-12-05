# Phase 2U Evaluation Methodology

This phase evaluates existing methods only. It does not alter production inference, alert behavior, publications, or the central assessment contract.

## Data and reproducibility

The run used the validated weekly development dataset for copies 01-15, jurisdictions Allegheny, CT, and SD, with Monday week boundaries. The observed weekly manifest SHA-256 was `60acfd3ba66afd99e0c7e02f1bb64fb6871806b4a3760160bcc2c2efde1d01ac`. No holdout copy was accessed. Evaluation run ID: `phase2u-dev-copies-01-15-validation-every-13th`.

The existing chronological periods were preserved: fit 2000-2014, tuning 2015-2019, and internal validation 2020-2024. Forecast origins precede targets and the existing 13-complete-prior-week minimum is retained. Forecast evaluation used the existing rolling-origin evaluator over all eligible records. Specialist evaluation used every 13th validation target week for each of 45 copy/jurisdiction series: 900 targets total.

## Metrics and methods

Forecast metrics are MAE, RMSE, signed bias (`forecast - actual`), MASE, and MAPE only for nonzero actuals. Zero-actual rows remain in MAE/RMSE/bias/MASE and are reported separately; they are excluded from MAPE's denominator.

The evaluated forecasting methods are exactly the four registered methods: historical mean, historical median, moving average over four weeks, and moving average over thirteen weeks. No seasonal-naive method is registered or evaluated.

The two existing anomaly references are expanding history and trailing 13 weeks. The empirical upper-tail score remains `-log10((1 + count(reference >= observed)) / (n + 1))`; the scored week and future observations are excluded. Distribution summaries and hypothetical threshold-sensitivity rows are diagnostic only. No threshold, alert, probability, or p-value is introduced.

Emerging-substance, geographic, and polysubstance results are descriptive specialist outputs evaluated for availability, identity alignment, evidence volume, and observed ranges. They are not supervised detection metrics because no authoritative event-to-threat linkage exists.

## Outputs

The evaluator is [phase2u.py](ml_engine/evaluation/phase2u.py). It writes only to `ml_engine/evaluation_outputs/phase2u/`: `benchmark.json`, `forecast_comparison.csv`, `anomaly_comparison.csv`, `anomaly_threshold_sensitivity.csv`, and `specialist_summary.csv`.

