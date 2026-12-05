# Phase 2O–2S Methodology

## Overall activity

The overall specialist preserves the four Phase 2G forecast components and two
empirical anomaly components separately. Forecast signed error remains
`prediction - actual`; a negative value means the observed count exceeded the
forecast. Empirical upper-tail scores remain experimental surprise scores, not
probabilities or p-values.

## Emerging substances

The implementation compares `suspected_class` frequencies in the selected week
with the preceding thirteen weeks. It reports current frequency, historical
frequency, weekly reference mean, support, and a descriptive novelty indicator.
First observed in this dataset is not treated as real-world emergence.

## Geographic monitoring

The implementation compares jurisdiction totals and `area_id` counts with the
preceding thirteen-week reference. It reports absolute support, historical mean,
current share, and coverage limitations. No population-adjusted rate is used
because no valid population denominator is available.

## Polysubstance monitoring

The implementation normalizes positive values in the five available screening
fields and counts encounter-level combinations of at least two indicators. It
reports support and historical support. These are descriptive co-occurrence
statistics, not causal, clinical, or threat conclusions.

## Leakage and labels

Retrospective specialist output may use the selected target week because it is
explicitly retrospective. As-of mode returns no target-derived specialist
output. All source access goes through the existing development-copy allowlist.
No event-to-threat labels are created or used.
