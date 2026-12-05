# Phase 2M Ground-Truth Findings

## Classification: C — No authoritative linkage found

The permitted development inspection found no generator source, mapping table,
or documented procedure that assigns an event-level `encounter_id` to a
threat-level `threat_id`.

## Direct evidence inspected

- `synthetic_data/frozen_stage4_v1/copy_01_train/FROZEN_G3_V1.txt`
- `checksums.json`
- `era_events.json`
- `handoff/handoff_2024.json`
- Development Copy 01 `threats.parquet`
- Development Copy 01 `preliminary_view/year=2024.parquet`
- Permitted project source and documentation searches

The development event table has `encounter_id`; the threat table has
`threat_id`. Their only shared columns are `jurisdiction` and `pilot_label`.
Handoff metadata contains threat IDs and area footprints but no encounter IDs.
`era_events.json` contains temporal scenario windows and evaluation notes, not an
event-to-threat mapping.

## Consequence

Dates, jurisdiction, footprints, planted row counts, pilot labels, or similar
values cannot safely reconstruct linkage. No labels were generated, no
supervised models were trained, and no threat metadata was added to operational
features.

## Required information before labels

An authoritative generator-side specification must identify the exact function
or persisted mapping that assigns events to threat episodes, including stable
keys, inclusion rules, timing, and copy/split semantics. It must be reviewed and
approved before any label construction or supervised evaluation.

Copies 16–20 were not accessed.
