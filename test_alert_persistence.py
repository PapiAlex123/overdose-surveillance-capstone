from datetime import timedelta
from pathlib import Path

from alert_schema import Alert
from alert_manager import AlertManager


# ---------------------------------------------------------
# Test database
# ---------------------------------------------------------

TEST_DB = "test_alert_persistence.db"

# Remove any previous test database so this test starts clean
test_db_path = Path(TEST_DB)

if test_db_path.exists():
    test_db_path.unlink()


print("=" * 60)
print("ALERT PERSISTENCE TEST")
print("=" * 60)


# ---------------------------------------------------------
# Phase 1: Create AlertManager and generate an alert
# ---------------------------------------------------------

print("\nPHASE 1: Creating first AlertManager instance")

manager1 = AlertManager(
    episode_gap_hours=24,
    db_path=TEST_DB,
)

alert1 = Alert(
    detector_name="PersistenceTestDetector",
    alert_type="test_alert",
    summary="Persistence test alert - first signal",
    region="TestRegion",
    substance="TestSubstance",
    source_mode="replay",
)

saved_alert1 = manager1.add_signal(alert1)

alert_id = saved_alert1.alert_id

print(f"Alert created: {alert_id}")
print(f"Status: {saved_alert1.status}")
print(f"Signal count: {manager1.get_alert_metadata(alert_id)['signal_count']}")


# ---------------------------------------------------------
# Phase 2: Add a second signal to the same episode
# ---------------------------------------------------------

print("\nPHASE 2: Adding second signal")

alert2 = Alert(
    detector_name="PersistenceTestDetector",
    alert_type="test_alert",
    summary="Persistence test alert - second signal",
    region="TestRegion",
    substance="TestSubstance",
    source_mode="replay",
)

# Ensure the second signal occurs one hour after the first
alert2.first_detected_at = (
    alert1.first_detected_at + timedelta(hours=1)
)

updated_alert = manager1.add_signal(alert2)

metadata_before_restart = manager1.get_alert_metadata(alert_id)

print(f"Same alert ID: {updated_alert.alert_id == alert_id}")
print(f"Status: {updated_alert.status}")
print(f"Signal count: {metadata_before_restart['signal_count']}")
print(f"History entries: {len(metadata_before_restart['signal_history'])}")


# ---------------------------------------------------------
# Phase 3: Simulate restart
# ---------------------------------------------------------

print("\nPHASE 3: Simulating AlertManager restart")

# Create a completely new AlertManager instance
manager2 = AlertManager(
    episode_gap_hours=24,
    db_path=TEST_DB,
)

restored_alert = manager2.get_alert(alert_id)
restored_metadata = manager2.get_alert_metadata(alert_id)


# ---------------------------------------------------------
# Phase 4: Verify restored data
# ---------------------------------------------------------

print("\nPHASE 4: Verification")

assert restored_alert is not None, "Alert was not restored!"

assert restored_alert.alert_id == alert_id, "Alert ID changed!"

assert restored_alert.status == "ongoing", (
    "Alert status was not preserved!"
)

assert restored_alert.summary == (
    "Persistence test alert - second signal"
), "Latest summary was not preserved!"

assert restored_metadata is not None, "Metadata was not restored!"

assert restored_metadata["signal_count"] == 2, (
    "Signal count was not preserved!"
)

assert len(restored_metadata["signal_history"]) == 2, (
    "Signal history was not preserved!"
)

assert (
    restored_alert.last_updated_at
    == updated_alert.last_updated_at
), "Last updated timestamp was not preserved!"


# ---------------------------------------------------------
# Results
# ---------------------------------------------------------

print("\nRestored alert successfully!")

print(f"Alert ID preserved: {restored_alert.alert_id == alert_id}")
print(f"Status preserved: {restored_alert.status}")
print(f"Summary preserved: {restored_alert.summary}")
print(
    f"Signal count preserved: "
    f"{restored_metadata['signal_count']}"
)
print(
    f"Signal history preserved: "
    f"{len(restored_metadata['signal_history'])} entries"
)
print(
    f"Last updated timestamp preserved: "
    f"{restored_alert.last_updated_at == updated_alert.last_updated_at}"
)

print("\n" + "=" * 60)
print("ALL PERSISTENCE TESTS PASSED!")
print("=" * 60)