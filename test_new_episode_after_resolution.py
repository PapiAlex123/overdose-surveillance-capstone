import pandas as pd
import os

from alert_schema import Alert
from alert_manager import AlertManager


DB_PATH = "test_new_episode_after_resolution.db"

# Clean isolated test database
if os.path.exists(DB_PATH):
    os.remove(DB_PATH)

print("=" * 60)
print("NEW EPISODE AFTER RESOLUTION TEST")
print("=" * 60)

# ---------------------------------------------------------
# TEST 1: Initialize clean AlertManager
# ---------------------------------------------------------

print("\nTEST 1: Initialize AlertManager")

manager = AlertManager(db_path=DB_PATH)

print("AlertManager initialized")
print("TEST 1 PASSED")


# ---------------------------------------------------------
# TEST 2: Create the first alert episode
# ---------------------------------------------------------

print("\nTEST 2: Create first alert episode")

time_1 = pd.Timestamp("2023-01-10 10:00:00")

alert_1 = Alert(
    detector_name="LifecycleTestDetector",
    alert_type="lifecycle_test",
    summary="First episode.",
    first_detected_at=time_1,
    last_updated_at=time_1,
    substance="TestSubstance",
    source_mode="replay",
)

alert_1 = manager.add_signal(alert_1)

print("First alert ID:", alert_1.alert_id)
print("Status:", alert_1.status)

assert alert_1.status == "new"
print("TEST 2 PASSED")


# ---------------------------------------------------------
# TEST 3: Resolve the first episode
# ---------------------------------------------------------

print("\nTEST 3: Resolve first episode")

resolution_time = pd.Timestamp("2023-01-11 10:01:00")

resolved_alerts = manager.resolve_stale_alerts(resolution_time)

assert len(resolved_alerts) == 1
assert alert_1.status == "resolved"

print("Resolved alerts:", len(resolved_alerts))
print("First episode status:", alert_1.status)
print("TEST 3 PASSED")


# ---------------------------------------------------------
# TEST 4: Send a new matching signal after resolution
# ---------------------------------------------------------

print("\nTEST 4: Create a new episode after resolution")

time_2 = pd.Timestamp("2023-01-12 10:00:00")

alert_2 = Alert(
    detector_name="LifecycleTestDetector",
    alert_type="lifecycle_test",
    summary="Second episode.",
    first_detected_at=time_2,
    last_updated_at=time_2,
    substance="TestSubstance",
    source_mode="replay",
)

alert_2 = manager.add_signal(alert_2)

print("First alert ID:", alert_1.alert_id)
print("Second alert ID:", alert_2.alert_id)
print("First episode status:", alert_1.status)
print("Second episode status:", alert_2.status)

assert alert_2.alert_id != alert_1.alert_id
assert alert_1.status == "resolved"
assert alert_2.status == "new"

print("TEST 4 PASSED")


# ---------------------------------------------------------
# TEST 5: Confirm both episodes exist
# ---------------------------------------------------------

print("\nTEST 5: Confirm episode history")

all_alerts = manager.get_all_alerts()

print("Total episodes:", len(all_alerts))

for stored_alert in all_alerts:
    print(
        stored_alert.alert_id,
        stored_alert.status,
        stored_alert.first_detected_at,
    )

assert len(all_alerts) == 2

print("TEST 5 PASSED")


# ---------------------------------------------------------
# SUMMARY
# ---------------------------------------------------------

print("\n" + "=" * 60)
print("NEW EPISODE AFTER RESOLUTION SUMMARY")
print("=" * 60)

print(manager.get_summary())

print("\nALL NEW-EPISODE TESTS PASSED!")