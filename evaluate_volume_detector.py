import pandas as pd
from volume_detector import VolumeSurgeDetector

# Load dataset
dataset = pd.read_csv("synthetic_overdose_events_v1.csv")

dataset["event_time"] = pd.to_datetime(
    dataset["event_time"],
    format="mixed"
)

# Keep evaluation labels separate from detector inputs
evaluation_labels = dataset[
    ["event_time", "injected_label"]
].copy()

event_times = dataset["event_time"]

# Initialize detector
detector = VolumeSurgeDetector()

print("Evaluation setup completed.")
print(f"Total events: {len(dataset):,}")
print(f"Start time: {dataset['event_time'].min()}")
print(f"End time: {dataset['event_time'].max()}")

print("\nInjected label distribution:")
print(dataset["injected_label"].value_counts())

# Evaluation timestamps: every hour
evaluation_times = pd.date_range(
    start=dataset["event_time"].min() + pd.Timedelta(days=7),
    end=dataset["event_time"].max(),
    freq="h"
)

results = []

print("\nRunning volume detector across the dataset...")

for current_time in evaluation_times:

    result = detector.evaluate(
        event_times=event_times,
        current_time=current_time
    )

    # Determine whether injected anomalies occurred
    # during the detector's current 24-hour window
    window_start = current_time - pd.Timedelta(hours=24)

    anomaly_events = evaluation_labels[
        (evaluation_labels["event_time"] > window_start) &
        (evaluation_labels["event_time"] <= current_time) &
        (evaluation_labels["injected_label"] != "none")
    ]

    actual_anomaly = len(anomaly_events) > 0

    results.append({
        "timestamp": current_time,
        "detected_signal": result["is_signal"],
        "current_count": result["current_count"],
        "baseline_mean": result["baseline_mean"],
        "baseline_std": result["baseline_std"],
        "threshold": result["threshold"],
        "actual_anomaly": actual_anomaly,
        "anomaly_types": ",".join(
            anomaly_events["injected_label"].unique()
        )
    })

results_df = pd.DataFrame(results)

print("\nEvaluation loop completed.")
print(f"Total evaluation timestamps: {len(results_df):,}")
print(f"Signals generated: {results_df['detected_signal'].sum():,}")
print(f"Anomaly timestamps: {results_df['actual_anomaly'].sum():,}")


# Confusion matrix counts
TP = (
    (results_df["detected_signal"] == True) &
    (results_df["actual_anomaly"] == True)
).sum()

FP = (
    (results_df["detected_signal"] == True) &
    (results_df["actual_anomaly"] == False)
).sum()

FN = (
    (results_df["detected_signal"] == False) &
    (results_df["actual_anomaly"] == True)
).sum()

TN = (
    (results_df["detected_signal"] == False) &
    (results_df["actual_anomaly"] == False)
).sum()

# Metrics
precision = TP / (TP + FP) if (TP + FP) > 0 else 0
recall = TP / (TP + FN) if (TP + FN) > 0 else 0
f1 = (
    2 * precision * recall / (precision + recall)
    if (precision + recall) > 0
    else 0
)

specificity = TN / (TN + FP) if (TN + FP) > 0 else 0

# False alerts per day
evaluation_days = len(results_df) / 24
false_alerts_per_day = FP / evaluation_days

print("\n" + "=" * 50)
print("VOLUME DETECTOR PERFORMANCE")
print("=" * 50)

print(f"True Positives (TP):  {TP}")
print(f"False Positives (FP): {FP}")
print(f"False Negatives (FN): {FN}")
print(f"True Negatives (TN):  {TN}")

print("\nMetrics")
print("-" * 30)
print(f"Precision:            {precision:.4f}")
print(f"Recall:               {recall:.4f}")
print(f"F1-score:             {f1:.4f}")
print(f"Specificity:           {specificity:.4f}")
print(f"False alerts/day:      {false_alerts_per_day:.3f}")


# Performance breakdown by anomaly type

anomaly_types = [
    "volume_surge",
    "pair_ramp",
    "novel_substance"
]

print("\n" + "=" * 60)
print("PERFORMANCE BY ANOMALY TYPE")
print("=" * 60)

for anomaly_type in anomaly_types:

    # Identify evaluation windows containing this anomaly type
    type_windows = results_df[
        results_df["anomaly_types"].str.contains(
            anomaly_type,
            na=False
        )
    ]

    # Signals during this anomaly type
    detected = type_windows["detected_signal"].sum()

    total = len(type_windows)

    type_recall = detected / total if total > 0 else 0

    print(f"\nAnomaly type: {anomaly_type}")
    print(f"Anomaly windows: {total}")
    print(f"Detected windows: {detected}")
    print(f"Missed windows: {total - detected}")
    print(f"Recall: {type_recall:.4f}")



    # ============================================================
# THRESHOLD SENSITIVITY EXPERIMENT
# ============================================================

threshold_multipliers = [1.5, 2.0, 3.0]

print("\n" + "=" * 70)
print("THRESHOLD SENSITIVITY ANALYSIS")
print("=" * 70)

evaluation_days = len(results_df) / 24

for multiplier in threshold_multipliers:

    # Calculate threshold for this multiplier
    threshold_values = (
        results_df["baseline_mean"] +
        multiplier * results_df["baseline_std"]
    )

    # Generate signals using this threshold
    signals = results_df["current_count"] > threshold_values

    # Confusion matrix
    TP = ((signals) & (results_df["actual_anomaly"])).sum()
    FP = ((signals) & (~results_df["actual_anomaly"])).sum()
    FN = ((~signals) & (results_df["actual_anomaly"])).sum()
    TN = ((~signals) & (~results_df["actual_anomaly"])).sum()

    # Metrics
    precision = TP / (TP + FP) if (TP + FP) > 0 else 0
    recall = TP / (TP + FN) if (TP + FN) > 0 else 0

    f1 = (
        2 * precision * recall / (precision + recall)
        if (precision + recall) > 0
        else 0
    )

    false_alerts_per_day = FP / evaluation_days

    print(f"\nThreshold: {multiplier} SD")
    print("-" * 40)
    print(f"Signals:               {signals.sum()}")
    print(f"TP:                    {TP}")
    print(f"FP:                    {FP}")
    print(f"FN:                    {FN}")
    print(f"TN:                    {TN}")
    print(f"Precision:              {precision:.4f}")
    print(f"Recall:                 {recall:.4f}")
    print(f"F1-score:               {f1:.4f}")
    print(f"False alerts/day:       {false_alerts_per_day:.3f}")