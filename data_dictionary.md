# Synthetic Overdose Event Dataset — Data Dictionary

**Dataset:** `synthetic_overdose_events_v1.csv`  
**Generator version:** v1  
**Seed:** 42  
**Dataset type:** Synthetic  
**Records:** 15,361  
**Time coverage:** January 1, 2023 – December 31, 2023  
**Purpose:** Development and evaluation of the Early Drug Threat Detection Prototype

---

## 1. Dataset Overview

This dataset contains synthetic overdose-related event records covering the year 2023. It is used for prototype development, simulation, analytics, detector testing, and evaluation.

The dataset contains 19 columns. The runtime dataset contains 18 columns because the `injected_label` column is kept separate for evaluation to prevent ground-truth leakage.

### Dataset characteristics

| Property | Value |
|---|---|
| Total records | 15,361 |
| Original columns | 19 |
| Runtime columns | 18 |
| Evaluation-label columns | 2 |
| Dataset year | 2023 |
| Synthetic | Yes |
| Generator version | v1 |
| Seed | 42 |

---

## 2. Column Definitions

| Column | Data type | Description | Role |
|---|---|---|---|
| `event_id` | Integer | Unique identifier assigned to an event record. | Identifier |
| `event_time` | Datetime | Timestamp representing when the event occurred. | Temporal / runtime |
| `hour_of_day` | Integer | Hour of the day associated with the event. | Temporal feature |
| `day_of_week` | Integer | Day-of-week value associated with the event. Exact encoding should be confirmed from the generator. | Temporal feature |
| `hour_of_week` | Integer | Hour position within a week, likely representing a value from 0–167. Exact encoding should be confirmed from the generator. | Temporal feature |
| `sex` | String | Sex category associated with the event record. Categories and encoding should be confirmed from the generator. | Demographic |
| `age` | Integer | Age associated with the event. | Demographic |
| `age_bin` | String | Age group or bin assigned to the age value. Exact boundaries should be confirmed from the generator. | Demographic feature |
| `source_region` | String | Geographic or regional category associated with the event. | Geographic feature |
| `acuity` | String | Severity or acuity category assigned to the event. | Clinical/severity feature |
| `is_fatal` | Integer | Indicator representing whether the event is classified as fatal. Expected binary encoding should be confirmed. | Outcome |
| `substance_flags` | String | Substance-related category or flag information associated with the event. Format and individual flag meanings should be confirmed. | Substance feature |
| `confirmation_delay_hours` | Float | Delay, in hours, associated with confirmation of the event. | Confirmation metadata |
| `confirmation_time` | Datetime / String before parsing | Timestamp associated with event confirmation. | Confirmation metadata |
| `n_substances` | Integer | Number of substances associated with the event. | Substance feature |
| `is_synthetic` | Integer | Indicator identifying whether the record is synthetic. | Dataset provenance |
| `generator_version` | String | Version of the synthetic data generator used to create the record. | Dataset provenance |
| `seed` | Integer | Random seed associated with generation of the record. | Dataset provenance |
| `injected_label` | String | Label identifying an injected synthetic scenario or anomaly, if applicable. | **Evaluation only** |

---

## 3. Runtime vs. Evaluation Data

### Runtime data

The following column is excluded from runtime event data:

- `injected_label`

The runtime dataset is intended to contain event information available to the simulation, analytics tools, detectors, and investigation agent.

### Evaluation data

`injected_label` is retained separately as evaluation ground truth.

It may be used for:

- Detector evaluation
- Detection-rate calculations
- Scenario coverage analysis
- False-positive and false-negative analysis where labels support it
- Comparing detector performance against injected scenarios

It must **not** be exposed to:

- Runtime detectors
- The investigation agent
- Runtime analytics tools
- The live simulation decision-making pipeline

This separation is intended to prevent ground-truth leakage.

---

## 4. Data Quality Findings

Findings from the initial dataset inspection and loader validation:

| Check | Finding |
|---|---|
| Missing values | 437 missing values in `substance_flags` |
| Relationship to substance count | All 437 missing flags correspond to records where `n_substances == 0` in the original profile |
| Duplicate event IDs | 0 |
| Duplicate complete rows | 0 |
| Event timestamp parsing errors | 0 |
| Confirmation timestamp parsing errors | 0 during initial profiling |
| Negative values | None identified in the initial profile for the checked fields |
| Fractional count values | None identified in the count fields checked |

The missing `substance_flags` values are preserved. They are not automatically filled or modified by the loader.

---

## 5. Known Categories and Values

These values were observed during initial profiling. Exact meanings and encoding definitions should be confirmed against the generator documentation or source code.

### `source_region`

Observed values:

| Value | Count |
|---|---:|
| CT | 9,268 |
| TX | 3,842 |
| US | 2,251 |

**Note:** `US` appears to represent a broader geographic category rather than a specific state. This interpretation requires confirmation.

### `acuity`

Observed values:

| Value | Count |
|---|---:|
| low | 8,409 |
| moderate | 4,633 |
| critical | 2,319 |

### `n_substances`

Observed counts:

| Number of substances | Records |
|---:|---:|
| 0 | 437 |
| 1 | 4,291 |
| 2 | 6,433 |
| 3 | 3,324 |
| 4 | 733 |
| 5 | 135 |
| 6 | 8 |

### `injected_label`

Observed categories:

| Label | Records |
|---|---:|
| none | 14,711 |
| volume_surge | 350 |
| pair_ramp | 180 |
| novel_substance | 120 |

Total records with an injected scenario label other than `none`: **650**.

These labels describe synthetic scenarios and should be interpreted according to the generator's implementation.

---

## 6. Temporal Fields

The dataset contains several temporal fields:

- `event_time`
- `hour_of_day`
- `day_of_week`
- `hour_of_week`
- `confirmation_delay_hours`
- `confirmation_time`

`event_time` is parsed into a datetime representation by the dataset loader.

The project currently uses **event-time replay** for the live simulation prototype.

Confirmation-related fields are retained as dataset metadata/features, but reporting-delay behavior is not currently modeled as a separate replay mechanism in the MVP.

---

## 7. Loader Behavior

The current `dataset_loader.py` implementation:

- Loads CSV data without modifying the original file.
- Checks for required columns (`event_id` and `event_time`).
- Parses `event_time`.
- Reports timestamp parsing problems.
- Checks duplicate event IDs.
- Checks duplicate complete rows.
- Checks the relationship between missing `substance_flags` and `n_substances == 0`.
- Separates `injected_label` from runtime data.
- Preserves dataset metadata.
- Returns a validation report.

### Dataset bundle

```text
DatasetBundle
├── runtime_events
├── evaluation_labels
├── dataset_metadata
└── validation_report
```

---

## 8. Important Limitations

- This dataset is synthetic and does not represent real-world overdose records.
- Synthetic scenario labels should not be interpreted as real-world drug-threat classifications.
- Column semantics and category encodings should be verified against the generator source before being treated as authoritative.
- The dataset's statistical patterns may not represent real-world distributions.
- Detector performance on this dataset does not establish real-world performance.
- `injected_label` is evaluation ground truth and must remain separated from runtime access.
- Missing `substance_flags` values are currently preserved rather than imputed.

---

## 9. Items Requiring Generator Verification

The following definitions should be confirmed from the synthetic data generator:

- Exact encoding of `day_of_week`
- Exact encoding and range of `hour_of_week`
- Categories and encoding of `sex`
- Age-bin boundaries for `age_bin`
- Meaning and generation logic of `source_region`
- Definition and assignment logic of `acuity`
- Exact encoding of `is_fatal`
- Format and semantics of `substance_flags`
- Meaning of each injected scenario label
- Whether confirmation fields are generated independently or derived from event time

---

**Document status:** Initial data dictionary — provisional definitions  
**Last updated:** November 2026
