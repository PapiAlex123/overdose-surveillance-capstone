# Phase 2U Anomaly Results

Both existing anomaly references were evaluated descriptively. They are empirical surprise scores, not calibrated probabilities or conventional statistical p-values.

| Reference | Period | n | Mean | Median | P90 | P95 | Max | Reference size |
|---|---|---:|---:|---:|---:|---:|---:|---|
| expanding_history | fit | 34,650 | 0.5269 | 0.3873 | 1.2165 | 1.5463 | 2.8938 | 13-782 |
| expanding_history | tuning | 11,745 | 0.9246 | 0.8315 | 1.7390 | 2.0899 | 3.0187 | 783-1043 |
| expanding_history | validation | 11,700 | 1.0304 | 0.9299 | 1.8257 | 2.1423 | 3.1136 | 1044-1303 |
| trailing_13w | fit | 34,650 | 0.3649 | 0.2430 | 0.8451 | 1.1461 | 1.1461 | 13 |
| trailing_13w | tuning | 11,745 | 0.3805 | 0.3010 | 0.8451 | 1.1461 | 1.1461 | 13 |
| trailing_13w | validation | 11,700 | 0.3749 | 0.2430 | 0.8451 | 1.1461 | 1.1461 | 13 |

Expanding-reference scores increase across the chronological periods and have finer resolution as history grows. The trailing-13-week score has a small-reference maximum of 1.1461 and is more bounded. All groups report prior-only references. Threshold-sensitivity rows are available in `anomaly_threshold_sensitivity.csv`; they are hypothetical diagnostic counts only and do not select an operating threshold or emit alerts. No valid independent labels exist for precision, recall, F1, PR-AUC, or detection delay.

