from datetime import datetime, timedelta
import os

from alert_schema import Alert
from alert_manager import AlertManager


# ---------------------------------------------------------
# TEST CONFIGURATION
# ---------------------------------------------------------

TEST_DB = "test_alert_resolution.db"

# Clean isolated test database
if os.path.exists(TEST_DB):
    os.remove(TEST_DB)


# ---------------------------------------------------------
# INITIALIZE ALERT MANAGER
# ---------------------------------------------------------

manager = AlertManager(
    episode_gap_hours=24,
    db_path=TEST_DB
)

print("=" * 60)
print("ALERT RESOLUTION TEST")
print("=" * 60)


# ---------------------------------------------------------
# TEST 1: CREATE NEW ALERT
# ---------------------------------------------------------

print("\nTEST 1: Creating a new alert")

start_time = datetime(2026, 1, 10, 10, 0, 0)

alert_1 = Alert(
    detector_name="TestDetector",
    alert_type="test_anomaly",
    summary="Test anomaly detected.",
    first_detected_at=start_time,
    last_updated_at=start_time,
    substance="Fentanyl",
    source_mode="replay",
    evidence=[
        {
            "description": "Initial test signal",
            "count": 10
        }
    ],
    metrics={
        "count": 10
    },
    data_limitations=[
        "Synthetic test data."
    ]
)

created_alert = manager.add_signal(alert_1)

print(f"Alert ID: {created_alert.alert_id}")
print(f"Status: {created_alert.status}")

assert created_alert.status == "new"

print("TEST 1 PASSED")


# ---------------------------------------------------------
# TEST 2: UPDATE ALERT WITH MATCHING SIGNAL
# ---------------------------------------------------------

print("\nTEST 2: Updating alert with matching signal")

second_signal_time = start_time + timedelta(hours=6)

alert_2 = Alert(
    detector_name="TestDetector",
    alert_type="test_anomaly",
    summary="Test anomaly continues.",
    first_detected_at=second_signal_time,
    last_updated_at=second_signal_time,
    substance="Fentanyl",
    source_mode="replay",
    evidence=[
        {
            "description": "Second test signal",
            "count": 15
        }
    ],
    metrics={
        "count": 15
    },
    data_limitations=[
        "Synthetic test data."
    ]
)

updated_alert = manager.add_signal(alert_2)

print(f"Same alert ID: {updated_alert.alert_id == created_alert.alert_id}")
print(f"Status: {updated_alert.status}")

assert updated_alert.alert_id == created_alert.alert_id
assert updated_alert.status == "ongoing"

print("TEST 2 PASSED")


# ---------------------------------------------------------
# TEST 3: ALERT SHOULD NOT RESOLVE BEFORE 24 HOURS
# ---------------------------------------------------------

print("\nTEST 3: Checking alert before inactivity threshold")

check_time = second_signal_time + timedelta(hours=23)

resolved = manager.resolve_stale_alerts(check_time)

print(f"Time checked: {check_time}")
print(f"Alerts resolved: {len(resolved)}")
print(f"Current status: {updated_alert.status}")

assert len(resolved) == 0
assert updated_alert.status == "ongoing"

print("TEST 3 PASSED")


# ---------------------------------------------------------
# TEST 4: ALERT SHOULD RESOLVE AFTER 24 HOURS
# ---------------------------------------------------------

print("\nTEST 4: Checking alert after inactivity threshold")

resolution_time = second_signal_time + timedelta(hours=24, minutes=1)

resolved = manager.resolve_stale_alerts(resolution_time)

print(f"Time checked: {resolution_time}")
print(f"Alerts resolved: {len(resolved)}")
print(f"Current status: {updated_alert.status}")

assert len(resolved) == 1
assert resolved[0].alert_id == created_alert.alert_id
assert updated_alert.status == "resolved"

print("TEST 4 PASSED")


# ---------------------------------------------------------
# TEST 5: RESOLVED ALERT SHOULD NOT RESOLVE AGAIN
# ---------------------------------------------------------

print("\nTEST 5: Checking already-resolved alert")

resolved_again = manager.resolve_stale_alerts(
    resolution_time + timedelta(hours=1)
)

print(f"Alerts resolved again: {len(resolved_again)}")

assert len(resolved_again) == 0
assert updated_alert.status == "resolved"

print("TEST 5 PASSED")


# ---------------------------------------------------------
# TEST 6: SQLITE PERSISTENCE OF RESOLVED STATUS
# ---------------------------------------------------------

print("\nTEST 6: Testing SQLite persistence")

manager_reloaded = AlertManager(
    episode_gap_hours=24,
    db_path=TEST_DB
)

restored_alert = manager_reloaded.get_alert(
    created_alert.alert_id
)

print(f"Alert restored: {restored_alert is not None}")
print(f"Restored status: {restored_alert.status}")

assert restored_alert is not None
assert restored_alert.status == "resolved"

print("TEST 6 PASSED")


# ---------------------------------------------------------
# FINAL SUMMARY
# ---------------------------------------------------------

print("\n" + "=" * 60)
print("ALERT RESOLUTION TEST SUMMARY")
print("=" * 60)

print(manager_reloaded.get_summary())

print("\nALL ALERT RESOLUTION TESTS PASSED!")