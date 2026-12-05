import pandas as pd

from dataset_loader import load_dataset
from detector_integration_backup import DetectorIntegration


# ---------------------------------------------------------
# LOAD DATASET
# ---------------------------------------------------------

print("Loading dataset...")

dataset_path = "synthetic_overdose_events_v1.csv"

bundle = load_dataset(dataset_path)

df = bundle.runtime_events.copy()

df["event_time"] = pd.to_datetime(
    df["event_time"],
    errors="coerce"
)

df = df.dropna(subset=["event_time"])

print("Dataset loaded successfully.")
print("Total events:", len(df))


# ---------------------------------------------------------
# TEST CONFIGURATION
# ---------------------------------------------------------

first_time = pd.Timestamp("2023-01-10 17:00:00")
second_time = pd.Timestamp("2023-01-10 18:00:00")


# ---------------------------------------------------------
# INITIALIZE INTEGRATION
# ---------------------------------------------------------

integration = DetectorIntegration()

print("\nIntegration initialized.")


# ---------------------------------------------------------
# FIRST EVALUATION
# ---------------------------------------------------------

events_first = df[
    df["event_time"] <= first_time
].copy()

print("\n" + "=" * 60)
print("FIRST EVALUATION")
print("=" * 60)

print("Time:", first_time)
print("Events available:", len(events_first))

first_alerts = integration.evaluate(
    events_first,
    first_time
)

print("Alerts returned:", len(first_alerts))

print("\nFirst evaluation alerts:")

for alert in first_alerts:

    print({
        "alert_id": alert.alert_id,
        "detector": alert.detector_name,
        "type": alert.alert_type,
        "substance": alert.substance,
        "status": alert.status
    })


# ---------------------------------------------------------
# SECOND EVALUATION
# ---------------------------------------------------------

events_second = df[
    df["event_time"] <= second_time
].copy()

print("\n" + "=" * 60)
print("SECOND EVALUATION")
print("=" * 60)

print("Time:", second_time)
print("Events available:", len(events_second))

second_alerts = integration.evaluate(
    events_second,
    second_time
)

print("Alerts returned:", len(second_alerts))

print("\nSecond evaluation alerts:")

for alert in second_alerts:

    print({
        "alert_id": alert.alert_id,
        "detector": alert.detector_name,
        "type": alert.alert_type,
        "substance": alert.substance,
        "status": alert.status
    })


# ---------------------------------------------------------
# FINAL RESULTS
# ---------------------------------------------------------

print("\n" + "=" * 60)
print("ALERT EPISODE UPDATE TEST RESULTS")
print("=" * 60)

print("\nAlert Manager Summary:")

print(integration.get_summary())


print("\nAll stored alerts:")

for alert in integration.get_all_alerts():

    print({
        "alert_id": alert.alert_id,
        "detector": alert.detector_name,
        "type": alert.alert_type,
        "substance": alert.substance,
        "status": alert.status,
        "first_detected": alert.first_detected_at,
        "last_updated": alert.last_updated_at
    })


# ---------------------------------------------------------
# TEST VALIDATION
# ---------------------------------------------------------

print("\n" + "=" * 60)
print("VALIDATION")
print("=" * 60)

total_alerts = len(integration.get_all_alerts())

print("Total stored alerts:", total_alerts)

if total_alerts > 0:

    print("Alert episode test executed successfully.")

else:

    print(
        "No alerts were generated during the test window. "
        "This may be valid depending on detector signals."
    )


print("\nTEST COMPLETED")