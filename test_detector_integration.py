import pandas as pd
import os

from detector_integration import DetectorIntegration


DATA_PATH = "synthetic_overdose_events_v1.csv"

DB_PATH = "test_detector_smoke.db"

# Clean isolated test database
if os.path.exists(DB_PATH):
    os.remove(DB_PATH)

print("Loading dataset...")
df = pd.read_csv(DATA_PATH)

df["event_time"] = pd.to_datetime(
    df["event_time"],
    format="mixed"
)

test_time = pd.Timestamp("2023-01-10 17:00:00")

# Only events available by the test time
accumulated_events = df[
    df["event_time"] <= test_time
].copy()

print(f"Events available: {len(accumulated_events):,}")
print(f"Evaluation time: {test_time}")

print("\nInitializing integration...")
integration = DetectorIntegration(db_path=DB_PATH)

print("\nRunning detector evaluation...")
detected_alerts = integration.evaluate(
    accumulated_events,
    test_time
)

print("\nDetected alerts returned:")
print(len(detected_alerts))

for alert in detected_alerts:
    print(
        alert.alert_id,
        alert.detector_name,
        alert.alert_type,
        alert.status,
        alert.substance
    )

print("\nAlert Manager summary:")
print(integration.get_summary())

print("\nAll stored alerts:")
for alert in integration.get_all_alerts():
    print(alert.to_dict())

print("\nSMOKE TEST COMPLETED")

# ---------------------------------------------------------
# SQLITE RESTART PERSISTENCE TEST
# ---------------------------------------------------------

print("\n" + "=" * 50)
print("TESTING DETECTOR INTEGRATION PERSISTENCE")
print("=" * 50)

# Create a new DetectorIntegration instance using the same DB
integration_reloaded = DetectorIntegration(
    db_path=DB_PATH
)

restored_alerts = integration_reloaded.get_all_alerts()

print(f"Original alerts: {len(integration.get_all_alerts())}")
print(f"Restored alerts: {len(restored_alerts)}")

assert len(restored_alerts) == len(integration.get_all_alerts()), (
    "Persistence failed: alert count mismatch!"
)

print("\nRestored alert details:")

for alert in restored_alerts:
    print(
        alert.alert_id,
        alert.detector_name,
        alert.alert_type,
        alert.status,
        alert.substance
    )

print("\nDETECTOR INTEGRATION PERSISTENCE TEST PASSED!")