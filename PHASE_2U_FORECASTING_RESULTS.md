# Phase 2U Forecasting Results

The existing four forecasting baselines were evaluated with chronological rolling origins. All 232,380 forecast records had an origin before the target. Results below are the internal validation period (2020-2024), with 11,700 samples per method.

| Method | MAE | RMSE | Signed bias | MASE | MAPE, nonzero actuals |
|---|---:|---:|---:|---:|---:|
| historical_mean | 51.8756 | 72.6532 | -48.0317 | 2.9813 | 0.5814 |
| historical_median | 58.5506 | 80.7217 | -56.3525 | 3.3190 | 0.5793 |
| moving_average_4w | 25.8623 | 42.5443 | -0.1662 | 1.4196 | 0.5383 |
| moving_average_13w | 26.6358 | 41.6428 | -0.5502 | 1.4652 | 0.5613 |

On this synthetic internal validation, the four-week moving average has the lowest MAE, MASE, and nonzero-actual MAPE. The thirteen-week moving average has the lowest RMSE. Both moving averages have near-zero signed bias, while the historical mean and median substantially underpredict in validation. These are comparisons within the approved synthetic development data, not evidence of real-world performance.

The fit-period samples were 34,650 per method and tuning-period samples were 11,745 per method. Validation had 17 zero-actual rows per method; MAPE was calculated on 11,683 nonzero rows. Full machine-readable results are in `ml_engine/evaluation_outputs/phase2u/forecast_comparison.csv`.

