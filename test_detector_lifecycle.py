import pandas as pd
import os

from detector_integration import DetectorIntegration


DB_PATH = "test_detector_lifecycle.db"

# Clean isolated test database
if os.path.exists(DB_PATH):
    os.remove(DB_PATH)

print("=" * 60)
print("DETECTOR INTEGRATION LIFECYCLE TEST")
print("=" * 60)

# ---------------------------------------------------------
# TEST 1: Initialize with an isolated database
# ---------------------------------------------------------

print("\nTEST 1: Initializing DetectorIntegration")

integration = DetectorIntegration(db_path=DB_PATH)

print("Integration initialized")
print("TEST 1 PASSED")


# ---------------------------------------------------------
# TEST 2: Create an alert through the AlertManager
# ---------------------------------------------------------

print("\nTEST 2: Creating an alert")

from alert_schema import Alert

alert = Alert(
    detector_name="LifecycleTestDetector",
    alert_type="lifecycle_test",
    summary="Test alert for lifecycle resolution.",
    first_detected_at=pd.Timestamp("2023-01-10 10:00:00"),
    last_updated_at=pd.Timestamp("2023-01-10 10:00:00"),
    substance="TestSubstance",
    source_mode="replay",
)

alert = integration.alert_manager.add_signal(alert)

print("Alert ID:", alert.alert_id)
print("Initial status:", alert.status)

assert alert.status == "new"
print("TEST 2 PASSED")


# ---------------------------------------------------------
# TEST 3: Update the alert
# ---------------------------------------------------------

print("\nTEST 3: Updating alert with a matching signal")

updated_alert = Alert(
    detector_name="LifecycleTestDetector",
    alert_type="lifecycle_test",
    summary="Continued test alert.",
    first_detected_at=pd.Timestamp("2023-01-10 16:00:00"),
    last_updated_at=pd.Timestamp("2023-01-10 16:00:00"),
    substance="TestSubstance",
    source_mode="replay",
)

updated_alert = integration.alert_manager.add_signal(updated_alert)

assert updated_alert.alert_id == alert.alert_id
assert updated_alert.status == "ongoing"

print("Same alert ID:", updated_alert.alert_id == alert.alert_id)
print("Updated status:", updated_alert.status)
print("TEST 3 PASSED")


# ---------------------------------------------------------
# TEST 4: Advance time through DetectorIntegration
# ---------------------------------------------------------

print("\nTEST 4: Advancing time beyond inactivity threshold")

current_time = pd.Timestamp("2023-01-11 16:01:00")

# An empty event dataframe means no new detector signals.
empty_events = pd.DataFrame()

integration.evaluate(
    accumulated_events=empty_events,
    current_time=current_time,
)

resolved_alert = integration.alert_manager.get_alert(
    alert.alert_id
)

print("Evaluation time:", current_time)
print("Alert status:", resolved_alert.status)

assert resolved_alert.status == "resolved"

print("TEST 4 PASSED")


# ---------------------------------------------------------
# TEST 5: Confirm resolution persisted
# ---------------------------------------------------------

print("\nTEST 5: Testing resolution persistence")

restored_integration = DetectorIntegration(
    db_path=DB_PATH
)

restored_alert = restored_integration.alert_manager.get_alert(
    alert.alert_id
)

assert restored_alert is not None
assert restored_alert.status == "resolved"

print("Alert restored:", restored_alert is not None)
print("Restored status:", restoredored_alert.status if False else restored_alert.status)

print("TEST 5 PASSED")


# ---------------------------------------------------------
# SUMMARY
# ---------------------------------------------------------

print("\n" + "=" * 60)
print("DETECTOR LIFECYCLE TEST SUMMARY")
print("=" * 60)

print(restored_integration.alert_manager.get_summary())

print("\nALL DETECTOR LIFECYCLE TESTS PASSED!")