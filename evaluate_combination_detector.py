import pandas as pd

from combination_detector import CombinationShiftDetector


# Load dataset
df = pd.read_csv("synthetic_overdose_events_v1.csv")

df["event_time"] = pd.to_datetime(
    df["event_time"],
    format="mixed"
)

# Keep evaluation labels separate from detector
detector = CombinationShiftDetector(
    current_window_days=7,
    baseline_days=30,
    threshold=3
)

# Evaluation timestamps: hourly, after the initial 37-day period
evaluation_times = pd.date_range(
    start=df["event_time"].min()
    + pd.Timedelta(days=37),
    end=df["event_time"].max(),
    freq="h"
)

results = []

print("Running Combination Shift Detector evaluation...")
print(f"Evaluation timestamps: {len(evaluation_times)}")

for current_time in evaluation_times:

    result = detector.evaluate(
        df,
        current_time
    )

    # Determine whether injected anomalies exist
    # in the current 7-day window
    window_start = (
        current_time
        - pd.Timedelta(days=7)
    )

    window_labels = df.loc[
        (df["event_time"] >= window_start) &
        (df["event_time"] <= current_time),
        "injected_label"
    ]

    actual_anomaly = (
        window_labels != "none"
    ).any()

    anomaly_types = sorted(
        window_labels[
            window_labels != "none"
        ].unique()
    )

    # Detector signal if at least one combination
    # exceeds the rate-change threshold
    detected_signal = len(
        result["signals"]
    ) > 0

    results.append({
        "timestamp": current_time,
        "detected_signal": detected_signal,
        "number_of_signals": len(result["signals"]),
        "actual_anomaly": actual_anomaly,
        "anomaly_types": anomaly_types
    })


# Convert results
results_df = pd.DataFrame(results)


# Confusion matrix
tp = (
    (results_df["detected_signal"] == True) &
    (results_df["actual_anomaly"] == True)
).sum()

fp = (
    (results_df["detected_signal"] == True) &
    (results_df["actual_anomaly"] == False)
).sum()

fn = (
    (results_df["detected_signal"] == False) &
    (results_df["actual_anomaly"] == True)
).sum()

tn = (
    (results_df["detected_signal"] == False) &
    (results_df["actual_anomaly"] == False)
).sum()


# Metrics
precision = (
    tp / (tp + fp)
    if (tp + fp) > 0
    else 0
)

recall = (
    tp / (tp + fn)
    if (tp + fn) > 0
    else 0
)

f1 = (
    2 * precision * recall / (precision + recall)
    if (precision + recall) > 0
    else 0
)

specificity = (
    tn / (tn + fp)
    if (tn + fp) > 0
    else 0
)

false_alerts_per_day = (
    fp / (len(evaluation_times) / 24)
)


# Print overall results
print("\nCombination Shift Detector Evaluation")
print("=================================")

print(f"TP: {tp}")
print(f"FP: {fp}")
print(f"FN: {fn}")
print(f"TN: {tn}")

print(f"\nPrecision: {precision:.4f}")
print(f"Recall: {recall:.4f}")
print(f"F1 Score: {f1:.4f}")
print(f"Specificity: {specificity:.4f}")
print(f"False Alerts/Day: {false_alerts_per_day:.4f}")


# Performance by anomaly type
print("\nPerformance by Anomaly Type")
print("===========================")

for anomaly_type in [
    "volume_surge",
    "pair_ramp",
    "novel_substance"
]:

    type_windows = results_df[
        results_df["anomaly_types"].apply(
            lambda x: anomaly_type in x
        )
    ]

    detected = type_windows[
        type_windows["detected_signal"]
    ]

    missed = type_windows[
        ~type_windows["detected_signal"]
    ]

    type_recall = (
        len(detected) / len(type_windows)
        if len(type_windows) > 0
        else 0
    )

    print(f"\n{anomaly_type}")
    print(f"Anomaly windows: {len(type_windows)}")
    print(f"Detected: {len(detected)}")
    print(f"Missed: {len(missed)}")
    print(f"Recall: {type_recall:.4f}")


# Save evaluation results
results_df.to_csv(
    "combination_detector_evaluation_results.csv",
    index=False
)

print(
    "\nResults saved to "
    "combination_detector_evaluation_results.csv"
)