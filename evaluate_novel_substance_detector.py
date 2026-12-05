import pandas as pd

from novel_substance_detector import NovelSubstanceDetector


# ============================================================
# Load dataset
# ============================================================

df = pd.read_csv("synthetic_overdose_events_v1.csv")

df["event_time"] = pd.to_datetime(
    df["event_time"],
    format="mixed"
)

# Evaluation labels are kept separate from detector inputs
evaluation_labels = df[
    ["event_time", "injected_label"]
].copy()


# ============================================================
# Initialize detector
# ============================================================

detector = NovelSubstanceDetector(
    current_window_days=7,
    baseline_days=30,
    minimum_current_count=1
)


# ============================================================
# Evaluation settings
# ============================================================

current_window_days = 7
baseline_days = 30

# Start only after enough historical data exists
evaluation_start = (
    df["event_time"].min()
    + pd.Timedelta(days=baseline_days + current_window_days)
)

evaluation_end = df["event_time"].max()

evaluation_times = pd.date_range(
    start=evaluation_start,
    end=evaluation_end,
    freq="h"
)


# ============================================================
# Evaluate detector over time
# ============================================================

results = []

for current_time in evaluation_times:

    result = detector.evaluate(
        df,
        current_time
    )

    detector_signal = len(result["signals"]) > 0

    # Ground-truth anomaly labels within current 7-day window
    current_start = (
        current_time
        - pd.Timedelta(days=current_window_days)
    )

    label_window = evaluation_labels[
        (evaluation_labels["event_time"] >= current_start) &
        (evaluation_labels["event_time"] <= current_time)
    ]

    anomaly_labels = label_window[
        label_window["injected_label"] != "none"
    ]["injected_label"].unique()

    actual_anomaly = len(anomaly_labels) > 0

    results.append({
        "current_time": current_time,
        "detector_signal": detector_signal,
        "actual_anomaly": actual_anomaly,
        "anomaly_types": list(anomaly_labels),
        "novel_substances": result["novel_substances"],
        "signals": result["signals"]
    })


results_df = pd.DataFrame(results)


# ============================================================
# Overall evaluation
# ============================================================

TP = (
    (results_df["detector_signal"] == True) &
    (results_df["actual_anomaly"] == True)
).sum()

FP = (
    (results_df["detector_signal"] == True) &
    (results_df["actual_anomaly"] == False)
).sum()

FN = (
    (results_df["detector_signal"] == False) &
    (results_df["actual_anomaly"] == True)
).sum()

TN = (
    (results_df["detector_signal"] == False) &
    (results_df["actual_anomaly"] == False)
).sum()


precision = TP / (TP + FP) if (TP + FP) > 0 else 0

recall = TP / (TP + FN) if (TP + FN) > 0 else 0

f1 = (
    2 * precision * recall / (precision + recall)
    if (precision + recall) > 0
    else 0
)

specificity = (
    TN / (TN + FP)
    if (TN + FP) > 0
    else 0
)

total_signals = TP + FP

false_alerts_per_day = (
    FP / (len(results_df) / 24)
    if len(results_df) > 0
    else 0
)


# ============================================================
# Print overall results
# ============================================================

print("\nNovel Substance Detector Evaluation")
print("================================")

print(f"Evaluation windows: {len(results_df)}")
print(f"TP: {TP}")
print(f"FP: {FP}")
print(f"FN: {FN}")
print(f"TN: {TN}")

print("\nMetrics")
print("-------")

print(f"Precision: {precision:.4f}")
print(f"Recall: {recall:.4f}")
print(f"F1-score: {f1:.4f}")
print(f"Specificity: {specificity:.4f}")

print(f"Total signals: {total_signals}")
print(f"False alerts per day: {false_alerts_per_day:.4f}")


# ============================================================
# Evaluation by anomaly type
# ============================================================

anomaly_types = [
    "volume_surge",
    "pair_ramp",
    "novel_substance"
]

print("\nPerformance by Anomaly Type")
print("==========================")

for anomaly_type in anomaly_types:

    # Windows containing this specific anomaly type
    type_windows = results_df[
        results_df["anomaly_types"].apply(
            lambda labels: anomaly_type in labels
        )
    ]

    detected = type_windows[
        type_windows["detector_signal"] == True
    ]

    missed = type_windows[
        type_windows["detector_signal"] == False
    ]

    type_recall = (
        len(detected) / len(type_windows)
        if len(type_windows) > 0
        else 0
    )

    print(f"\n{anomaly_type}")
    print("----------------")

    print(f"Total windows: {len(type_windows)}")
    print(f"Detected: {len(detected)}")
    print(f"Missed: {len(missed)}")
    print(f"Recall: {type_recall:.4f}")


# ============================================================
# Save evaluation results
# ============================================================

results_df.to_csv(
    "novel_substance_detector_evaluation_results.csv",
    index=False
)

print(
    "\nSaved results to "
    "novel_substance_detector_evaluation_results.csv"
)