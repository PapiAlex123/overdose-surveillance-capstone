import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    average_precision_score,
    confusion_matrix,
    classification_report,
)


# ============================================================
# 1. LOAD DATA
# ============================================================

FILE_PATH = "synthetic_overdose_events_v1.csv"

df = pd.read_csv(FILE_PATH)
df["event_time"] = pd.to_datetime(df["event_time"], format="mixed")

print("=" * 65)
print("LOGISTIC REGRESSION BASELINE")
print("=" * 65)


# ============================================================
# 2. CREATE BINARY TARGET
# ============================================================

df["target"] = (df["injected_label"] != "none").astype(int)

print("\nTarget distribution:")
print(df["target"].value_counts().rename({0: "Normal", 1: "Anomaly"}))

print("\nAnomaly breakdown:")
print(df["injected_label"].value_counts())


# ============================================================
# 3. FEATURES
# ============================================================

feature_columns = [
    "age",
    "sex",
    "source_region",
    "hour_of_day",
    "day_of_week",
]

X = df[feature_columns]
y = df["target"]


# ============================================================
# 4. CHRONOLOGICAL TRAIN / TEST SPLIT
# ============================================================

train_mask = df["event_time"].dt.month <= 8
test_mask = df["event_time"].dt.month >= 9

X_train = X.loc[train_mask]
X_test = X.loc[test_mask]

y_train = y.loc[train_mask]
y_test = y.loc[test_mask]

print("\n" + "=" * 65)
print("CHRONOLOGICAL SPLIT")
print("=" * 65)

print("Training period: January-August 2023")
print("Testing period: September-December 2023")

print(f"\nTraining records: {len(X_train):,}")
print(f"Testing records:  {len(X_test):,}")

print("\nTraining target distribution:")
print(y_train.value_counts().rename({0: "Normal", 1: "Anomaly"}))

print("\nTesting target distribution:")
print(y_test.value_counts().rename({0: "Normal", 1: "Anomaly"}))


# ============================================================
# 5. PREPROCESSING
# ============================================================

numeric_features = [
    "age",
    "hour_of_day",
    "day_of_week",
]

categorical_features = [
    "sex",
    "source_region",
]

numeric_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler()),
])

categorical_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("encoder", OneHotEncoder(handle_unknown="ignore")),
])

preprocessor = ColumnTransformer([
    ("numeric", numeric_pipeline, numeric_features),
    ("categorical", categorical_pipeline, categorical_features),
])


# ============================================================
# 6. LOGISTIC REGRESSION MODEL
# ============================================================

model = Pipeline([
    ("preprocessor", preprocessor),
    ("classifier", LogisticRegression(
        class_weight="balanced",
        max_iter=1000,
        random_state=42,
    )),
])


# ============================================================
# 7. TRAIN
# ============================================================

print("\n" + "=" * 65)
print("TRAINING")
print("=" * 65)

model.fit(X_train, y_train)

print("Logistic Regression training completed.")


# ============================================================
# 8. PREDICTIONS
# ============================================================

y_pred = model.predict(X_test)
y_probability = model.predict_proba(X_test)[:, 1]


# ============================================================
# 9. EVALUATION
# ============================================================

print("\n" + "=" * 65)
print("MODEL EVALUATION")
print("=" * 65)

print(f"Accuracy:          {accuracy_score(y_test, y_pred):.4f}")
print(f"Precision:         {precision_score(y_test, y_pred, zero_division=0):.4f}")
print(f"Recall:            {recall_score(y_test, y_pred, zero_division=0):.4f}")
print(f"F1-score:          {f1_score(y_test, y_pred, zero_division=0):.4f}")
print(f"Average Precision: {average_precision_score(y_test, y_probability):.4f}")

print("\nConfusion Matrix:")
print("Rows = Actual | Columns = Predicted")
print("Labels: 0 = Normal, 1 = Anomaly")

print(confusion_matrix(y_test, y_pred, labels=[0, 1]))

print("\nClassification Report:")
print(classification_report(
    y_test,
    y_pred,
    labels=[0, 1],
    target_names=["Normal", "Anomaly"],
    zero_division=0,
))


# ============================================================
# 10. ALWAYS-NORMAL BASELINE
# ============================================================

print("\n" + "=" * 65)
print("ALWAYS-NORMAL BASELINE")
print("=" * 65)

baseline_pred = [0] * len(y_test)

print(f"Accuracy:  {accuracy_score(y_test, baseline_pred):.4f}")
print(f"Precision: {precision_score(y_test, baseline_pred, zero_division=0):.4f}")
print(f"Recall:    {recall_score(y_test, baseline_pred, zero_division=0):.4f}")
print(f"F1-score:  {f1_score(y_test, baseline_pred, zero_division=0):.4f}")

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, baseline_pred, labels=[0, 1]))


# ============================================================
# 11. TEST ANOMALY TYPES
# ============================================================

print("\n" + "=" * 65)
print("ANOMALY TYPES IN TEST PERIOD")
print("=" * 65)

print(
    df.loc[test_mask, "injected_label"]
    .value_counts()
    .to_string()
)

print("\nExperiment completed.")

# ============================================================
# 12. THRESHOLD ANALYSIS
# ============================================================

print("\n" + "=" * 65)
print("THRESHOLD ANALYSIS")
print("=" * 65)

thresholds = [0.10, 0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.80, 0.90]

print(
    f"{'Threshold':<12}"
    f"{'Precision':<12}"
    f"{'Recall':<12}"
    f"{'F1':<12}"
    f"{'Alerts':<12}"
)

for threshold in thresholds:

    threshold_pred = (y_probability >= threshold).astype(int)

    precision = precision_score(
        y_test, threshold_pred, zero_division=0
    )

    recall = recall_score(
        y_test, threshold_pred, zero_division=0
    )

    f1 = f1_score(
        y_test, threshold_pred, zero_division=0
    )

    alert_count = threshold_pred.sum()

    print(
        f"{threshold:<12.2f}"
        f"{precision:<12.4f}"
        f"{recall:<12.4f}"
        f"{f1:<12.4f}"
        f"{alert_count:<12}"
    )


# ============================================================
# 13. PREDICTED PROBABILITY DIAGNOSTICS
# ============================================================

print("\n" + "=" * 65)
print("PREDICTED PROBABILITY DIAGNOSTICS")
print("=" * 65)

score_df = pd.DataFrame({
    "actual": y_test.values,
    "probability": y_probability,
})

for class_value, class_name in [(0, "NORMAL"), (1, "ANOMALY")]:

    scores = score_df.loc[
        score_df["actual"] == class_value,
        "probability"
    ]

    print(f"\n--- {class_name} ---")
    print(f"Count:  {len(scores)}")
    print(f"Mean:   {scores.mean():.4f}")
    print(f"Median: {scores.median():.4f}")
    print(f"Std:    {scores.std():.4f}")
    print(f"Min:    {scores.min():.4f}")
    print(f"Max:    {scores.max():.4f}")

    print("\nQuantiles:")
    print(scores.quantile([0.00, 0.25, 0.50, 0.75, 0.90, 0.95, 0.99, 1.00]).to_string())


print("\n" + "=" * 65)
print("PROBABILITY RANGE COUNTS")
print("=" * 65)

bins = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]

score_df["probability_range"] = pd.cut(
    score_df["probability"],
    bins=bins,
    include_lowest=True
)

print(
    pd.crosstab(
        score_df["probability_range"],
        score_df["actual"],
        rownames=["Probability range"],
        colnames=["Actual class"]
    ).rename(columns={0: "Normal", 1: "Anomaly"})
)

print("\nProbability diagnostics completed.")