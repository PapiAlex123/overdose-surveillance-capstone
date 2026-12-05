import pandas as pd

FILE_PATH = "synthetic_overdose_events_v1.csv"

df = pd.read_csv(FILE_PATH)
df["event_time"] = pd.to_datetime(df["event_time"], format="mixed")

# Create hourly windows
df["hour_window"] = df["event_time"].dt.floor("h")

print("=" * 70)
print("1. HOURLY EVENT COUNTS BY LABEL")
print("=" * 70)

hourly = (
    df.groupby(["hour_window", "injected_label"])
    .size()
    .unstack(fill_value=0)
)

print(hourly.describe().round(2).to_string())

print("\n" + "=" * 70)
print("2. HOURLY COUNTS DURING ANOMALY HOURS")
print("=" * 70)

for label in ["volume_surge", "pair_ramp", "novel_substance"]:

    anomaly_hours = hourly[hourly[label] > 0]

    print(f"\n--- {label} ---")
    print(f"Hours: {len(anomaly_hours)}")
    print(f"Average total events/hour: {anomaly_hours.sum(axis=1).mean():.2f}")
    print(f"Median total events/hour: {anomaly_hours.sum(axis=1).median():.2f}")
    print(f"Maximum total events/hour: {anomaly_hours.sum(axis=1).max()}")
    print(f"Minimum total events/hour: {anomaly_hours.sum(axis=1).min()}")

print("\n" + "=" * 70)
print("3. NORMAL HOURS VS ANOMALY HOURS")
print("=" * 70)

normal_hours = hourly[hourly["none"] > 0]

print("\nNormal-labeled hours:")
print(f"Hours: {len(normal_hours)}")
print(f"Average total events/hour: {normal_hours.sum(axis=1).mean():.2f}")
print(f"Median total events/hour: {normal_hours.sum(axis=1).median():.2f}")
print(f"Maximum total events/hour: {normal_hours.sum(axis=1).max()}")

print("\n" + "=" * 70)
print("4. REGION DISTRIBUTION DURING ANOMALY PERIODS")
print("=" * 70)

for label in ["volume_surge", "pair_ramp", "novel_substance"]:

    subset = df[df["injected_label"] == label]

    print(f"\n--- {label} ---")
    print(subset["source_region"].value_counts().to_string())

print("\n" + "=" * 70)
print("5. ACUITY DISTRIBUTION DURING ANOMALY PERIODS")
print("=" * 70)

for label in ["volume_surge", "pair_ramp", "novel_substance"]:

    subset = df[df["injected_label"] == label]

    print(f"\n--- {label} ---")
    print(subset["acuity"].value_counts().to_string())

print("\n" + "=" * 70)
print("6. FATALITY RATE DURING ANOMALY PERIODS")
print("=" * 70)

for label in ["none", "volume_surge", "pair_ramp", "novel_substance"]:

    subset = df[df["injected_label"] == label]

    print(f"\n--- {label} ---")
    print(f"Records: {len(subset)}")
    print(f"Fatal events: {subset['is_fatal'].sum()}")
    print(f"Fatality rate: {subset['is_fatal'].mean():.3%}")

print("\n" + "=" * 70)
print("7. SUBSTANCE COUNT DURING ANOMALY PERIODS")
print("=" * 70)

for label in ["none", "volume_surge", "pair_ramp", "novel_substance"]:

    subset = df[df["injected_label"] == label]

    print(f"\n--- {label} ---")
    print(subset["n_substances"].value_counts().sort_index().to_string())

print("\nInspection complete.")