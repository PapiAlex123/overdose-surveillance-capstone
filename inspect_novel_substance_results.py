import pandas as pd

results = pd.read_csv(
    "novel_substance_detector_evaluation_results.csv"
)

signals = results[
    results["detector_signal"] == True
].copy()

print("\nNovel Substance Signal Inspection")
print("===============================")

print("Total signals:", len(signals))

print("\nSignal timestamps:")
print(
    signals["current_time"].head(20).to_string(index=False)
)

print("\nNovel substances associated with signals:")
print(
    signals["novel_substances"]
    .value_counts()
    .head(20)
)

print("\nAnomaly types associated with signals:")
print(
    signals["anomaly_types"]
    .value_counts()
    .head(20)
)

print("\nSample signal records:")
print(
    signals[
        [
            "current_time",
            "anomaly_types",
            "novel_substances",
            "signals"
        ]
    ].head(10).to_string(index=False)
)