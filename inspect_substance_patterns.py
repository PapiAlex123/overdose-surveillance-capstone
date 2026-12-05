import pandas as pd

FILE_PATH = "synthetic_overdose_events_v1.csv"

df = pd.read_csv(FILE_PATH)
df["event_time"] = pd.to_datetime(df["event_time"], format="mixed")

LABELS = ["none", "volume_surge", "pair_ramp", "novel_substance"]

print("=" * 70)
print("1. SUBSTANCE FLAGS FORMAT")
print("=" * 70)

print("Data type:", df["substance_flags"].dtype)
print("Missing values:", df["substance_flags"].isna().sum())

print("\nExample values:")
print(df["substance_flags"].dropna().head(10).to_string(index=False))

print("\n" + "=" * 70)
print("2. MOST COMMON SUBSTANCE PATTERNS BY LABEL")
print("=" * 70)

for label in LABELS:
    subset = df[df["injected_label"] == label]

    print(f"\n--- {label} ---")
    print(f"Records: {len(subset)}")

    print("\nTop substance patterns:")
    print(
        subset["substance_flags"]
        .fillna("MISSING")
        .value_counts()
        .head(15)
        .to_string()
    )

print("\n" + "=" * 70)
print("3. UNIQUE SUBSTANCE PATTERNS BY LABEL")
print("=" * 70)

for label in LABELS:
    subset = df[df["injected_label"] == label]

    unique_patterns = subset["substance_flags"].nunique(dropna=True)

    print(f"{label}: {unique_patterns} unique non-missing patterns")

print("\n" + "=" * 70)
print("4. SUBSTANCE PATTERNS SHARED BETWEEN NORMAL AND ANOMALIES")
print("=" * 70)

normal_patterns = set(
    df.loc[df["injected_label"] == "none", "substance_flags"]
    .dropna()
    .unique()
)

for label in ["volume_surge", "pair_ramp", "novel_substance"]:

    anomaly_patterns = set(
        df.loc[df["injected_label"] == label, "substance_flags"]
        .dropna()
        .unique()
    )

    shared = normal_patterns.intersection(anomaly_patterns)
    anomaly_only = anomaly_patterns.difference(normal_patterns)

    print(f"\n--- {label} ---")
    print(f"Patterns found: {len(anomaly_patterns)}")
    print(f"Patterns also seen in normal records: {len(shared)}")
    print(f"Patterns unique to this anomaly label: {len(anomaly_only)}")

    print("\nExamples of anomaly-only patterns:")
    for pattern in list(anomaly_only)[:10]:
        print(" ", pattern)

print("\n" + "=" * 70)
print("5. SUBSTANCE FLAGS AND N_SUBSTANCES CONSISTENCY")
print("=" * 70)

print(
    df.groupby("injected_label")["n_substances"]
    .describe()
    .round(2)
    .to_string()
)

print("\n" + "=" * 70)
print("6. MOST COMMON PATTERNS FOR PAIR_RAMP")
print("=" * 70)

pair_subset = df[df["injected_label"] == "pair_ramp"]

print(
    pair_subset["substance_flags"]
    .fillna("MISSING")
    .value_counts()
    .head(20)
    .to_string()
)

print("\n" + "=" * 70)
print("7. MOST COMMON PATTERNS FOR NOVEL_SUBSTANCE")
print("=" * 70)

novel_subset = df[df["injected_label"] == "novel_substance"]

print(
    novel_subset["substance_flags"]
    .fillna("MISSING")
    .value_counts()
    .head(20)
    .to_string()
)

print("\nInspection complete.")