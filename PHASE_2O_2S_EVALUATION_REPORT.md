# Phase 2O–2S Evaluation Report

The new evaluation helper reports specialist availability and evidence coverage
without calculating supervised threat metrics. Precision, recall, F1, PR-AUC,
false-alert rate, and detection delay are not reported because verified labels do
not exist.

For the tested Development Copy 01, Connecticut, target week 2024-12-23:

- Overall activity returned 6 source-preserving components.
- Emerging-substance analysis returned 5 observed substance categories.
- Geographic analysis returned jurisdiction and area-level evidence.
- Polysubstance analysis returned supported normalized screen combinations.
- As-of mode returned all four specialists as missing with zero target evidence.

These are execution observations from read-only tests, not performance claims.
Forecast MAE/RMSE/signed-bias/MASE and anomaly descriptive diagnostics remain in
the existing Phase 2B–2H evaluation modules and published artifacts.
