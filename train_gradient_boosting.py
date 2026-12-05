
import pandas as pd
import numpy as np

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.pipeline import Pipeline
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    average_precision_score,
    confusion_matrix,
    classification_report
)
from sklearn.utils.class_weight import compute_sample_weight


# ================================================================
# CONFIGURATION
# ================================================================

DATA_PATH = "synthetic_overdose_events_v1.csv"

FEATURES = [
    "age",
    "sex",
    "source_region",
    "hour_of_day",
    "day_of_week"
]

NUMERIC_FEATURES = [
    "age",
    "hour_of_day",
    "day_of_week"
]

CATEGORICAL_FEATURES = [
    "sex",
    "source_region"
]


# ================================================================
# LOAD DATA
# ================================================================

df = pd.read_csv(DATA_PATH)

df["event_time"] = pd.to_datetime(df["event_time"], format="mixed")

# Binary target: 0 = Normal, 1 = Anomaly
df["target"] = (df["injected_label"] != "none").astype(int)

print("=" * 65)
print("GRADIENT BOOSTING BASELINE")
print("=" * 65)

print("\nTarget distribution:")
print(df["target"].map({0: "Normal", 1: "Anomaly"}).value_counts())


# ================================================================
# CHRONOLOGICAL SPLIT
# ================================================================

train_df = df[
    (df["event_time"].dt.month >= 1) &
    (df["event_time"].dt.month <= 8)
].copy()

test_df = df[
    (df["event_time"].dt.month >= 9) &
    (df["event_time"].dt.month <= 12)
].copy()

X_train = train_df[FEATURES]
y_train = train_df["target"]

X_test = test_df[FEATURES]
y_test = test_df["target"]

print("\n" + "=" * 65)
print("CHRONOLOGICAL SPLIT")
print("=" * 65)

print("Training period: January-August 2023")
print("Testing period: September-December 2023")

print(f"\nTraining records: {len(train_df):,}")
print(f"Testing records:  {len(test_df):,}")

print("\nTraining target distribution:")
print(y_train.map({0: "Normal", 1: "Anomaly"}).value_counts())

print("\nTesting target distribution:")
print(y_test.map({0: "Normal", 1: "Anomaly"}).value_counts())


# ================================================================
# PREPROCESSING
# ================================================================

preprocessor = ColumnTransformer(
    transformers=[
        ("numeric", "passthrough", NUMERIC_FEATURES),
        (
            "categorical",
            OneHotEncoder(handle_unknown="ignore"),
            CATEGORICAL_FEATURES
        )
    ]
)


# ================================================================
# TRAIN GRADIENT BOOSTING
# ================================================================

print("\n" + "=" * 65)
print("TRAINING")
print("=" * 65)

model = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        (
            "classifier",
            GradientBoostingClassifier(
                n_estimators=100,
                learning_rate=0.1,
                max_depth=3,
                random_state=42
            )
        )
    ]
)

# Compensate for the severe class imbalance in the training data
sample_weights = compute_sample_weight(
    class_weight="balanced",
    y=y_train
)

model.fit(
    X_train,
    y_train,
    classifier__sample_weight=sample_weights
)

print("Gradient Boosting training completed.")


# ================================================================
# MODEL EVALUATION
# ================================================================

y_pred = model.predict(X_test)
y_prob = model.predict_proba(X_test)[:, 1]

print("\n" + "=" * 65)
print("MODEL EVALUATION")
print("=" * 65)

print(f"Accuracy:          {accuracy_score(y_test, y_pred):.4f}")
print(f"Precision:         {precision_score(y_test, y_pred, zero_division=0):.4f}")
print(f"Recall:            {recall_score(y_test, y_pred, zero_division=0):.4f}")
print(f"F1-score:          {f1_score(y_test, y_pred, zero_division=0):.4f}")
print(f"Average Precision: {average_precision_score(y_test, y_prob):.4f}")

print("\nConfusion Matrix:")
print("Rows = Actual | Columns = Predicted")
print("Labels: 0 = Normal, 1 = Anomaly")
print(confusion_matrix(y_test, y_pred))

print("\nClassification Report:")
print(
    classification_report(
        y_test,
        y_pred,
        target_names=["Normal", "Anomaly"],
        zero_division=0
    )
)


# ================================================================
# ALWAYS-NORMAL BASELINE
# ================================================================

baseline_pred = np.zeros(len(y_test), dtype=int)

print("\n" + "=" * 65)
print("ALWAYS-NORMAL BASELINE")
print("=" * 65)

print(f"Accuracy:  {accuracy_score(y_test, baseline_pred):.4f}")
print(f"Precision: {precision_score(y_test, baseline_pred, zero_division=0):.4f}")
print(f"Recall:    {recall_score(y_test, baseline_pred, zero_division=0):.4f}")
print(f"F1-score:  {f1_score(y_test, baseline_pred, zero_division=0):.4f}")

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, baseline_pred))


# ================================================================
# ANOMALY TYPES IN TEST PERIOD
# ================================================================

print("\n" + "=" * 65)
print("ANOMALY TYPES IN TEST PERIOD")
print("=" * 65)

print(test_df["injected_label"].value_counts())


# ================================================================
# PROBABILITY DIAGNOSTICS
# ================================================================

print("\n" + "=" * 65)
print("PREDICTED PROBABILITY DIAGNOSTICS")
print("=" * 65)

normal_scores = y_prob[y_test == 0]
anomaly_scores = y_prob[y_test == 1]

for name, scores in [
    ("NORMAL", normal_scores),
    ("ANOMALY", anomaly_scores)
]:
    print(f"\n--- {name} ---")
    print(f"Count:  {len(scores)}")
    print(f"Mean:   {scores.mean():.4f}")
    print(f"Median: {np.median(scores):.4f}")
    print(f"Std:    {scores.std():.4f}")
    print(f"Min:    {scores.min():.4f}")
    print(f"Max:    {scores.max():.4f}")


# ================================================================
# THRESHOLD ANALYSIS
# ================================================================

print("\n" + "=" * 65)
print("THRESHOLD ANALYSIS")
print("=" * 65)

print(
    f"{'Threshold':<12}"
    f"{'Precision':<12}"
    f"{'Recall':<12}"
    f"{'F1':<12}"
    f"{'Alerts':<12}"
)

for threshold in np.arange(0.1, 1.0, 0.1):

    threshold_pred = (y_prob >= threshold).astype(int)

    precision = precision_score(
        y_test,
        threshold_pred,
        zero_division=0
    )

    recall = recall_score(
        y_test,
        threshold_pred,
        zero_division=0
    )

    f1 = f1_score(
        y_test,
        threshold_pred,
        zero_division=0
    )

    alerts = threshold_pred.sum()

    print(
        f"{threshold:<12.2f}"
        f"{precision:<12.4f}"
        f"{recall:<12.4f}"
        f"{f1:<12.4f}"
        f"{alerts:<12}"
    )


print("\nGradient Boosting experiment completed.")
