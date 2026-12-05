import pandas as pd

FILE_PATH = "synthetic_overdose_events_v1.csv"

df = pd.read_csv(FILE_PATH)
df["event_time"] = pd.to_datetime(df["event_time"], format="mixed")

print("=" * 60)
print("1. LABEL DISTRIBUTION")
print("=" * 60)

print(df["injected_label"].value_counts())

print("\n" + "=" * 60)
print("2. ANOMALY LABELS BY MONTH")
print("=" * 60)

monthly = (
    df.groupby([df["event_time"].dt.to_period("M"), "injected_label"])
    .size()
    .unstack(fill_value=0)
)

print(monthly.to_string())

print("\n" + "=" * 60)
print("3. TIME RANGE FOR EACH ANOMALY LABEL")
print("=" * 60)

for label in df["injected_label"].unique():
    subset = df[df["injected_label"] == label]

    print(f"\nLabel: {label}")
    print(f"Records: {len(subset)}")
    print(f"Start:   {subset['event_time'].min()}")
    print(f"End:     {subset['event_time'].max()}")

print("\n" + "=" * 60)
print("4. ANOMALY COUNTS BY HOUR")
print("=" * 60)

hourly = (
    df.groupby([df["event_time"].dt.floor("h"), "injected_label"])
    .size()
    .unstack(fill_value=0)
)

print(hourly.head(20).to_string())

print("\n" + "=" * 60)
print("5. NUMBER OF HOURS CONTAINING EACH ANOMALY LABEL")
print("=" * 60)

for label in df["injected_label"].unique():
    if label == "none":
        continue

    hours = hourly[hourly[label] > 0]

    print(f"{label}: {len(hours)} hours containing labeled events")

print("\nInspection complete.")