from datetime import datetime, timedelta, timezone
from pathlib import Path

from alert_schema import Alert
from alert_manager import AlertManager


# ---------------------------------------------------------
# Isolated test database
# ---------------------------------------------------------

TEST_DB = "test_alert_manager_regression.db"

# Remove old test DB to make this run clean
test_db_path = Path(TEST_DB)

if test_db_path.exists():
    test_db_path.unlink()


def create_test_alert(
    timestamp,
    region="TX",
    substance="Fentanyl + Cocaine",
    detector_name="CombinationShiftDetector",
    alert_type="combination_shift",
    source_mode="synthetic",
    summary="Test anomaly signal",
    metrics=None,
    evidence=None,
):
    return Alert(
        detector_name=detector_name,
        alert_type=alert_type,
        summary=summary,
        first_detected_at=timestamp,
        last_updated_at=timestamp,
        region=region,
        substance=substance,
        source_mode=source_mode,
        metrics=metrics or {},
        evidence=evidence or [],
    )


manager = AlertManager(
    episode_gap_hours=24,
    db_path=TEST_DB,
)

start_time = datetime(
    2026, 11, 29, 10, 0, tzinfo=timezone.utc
)


# =========================================================
# TEST 1: First signal creates a new alert
# =========================================================

signal_1 = create_test_alert(
    timestamp=start_time,
    metrics={"current_count": 25},
    evidence=[{"description": "First signal"}],
)

alert_1 = manager.add_signal(signal_1)

print("\nTEST 1: First signal")
print("Alert ID:", alert_1.alert_id)
print("Status:", alert_1.status)
print(
    "Signal count:",
    manager.get_alert_metadata(alert_1.alert_id)["signal_count"]
)

assert alert_1.status == "new"
assert manager.get_alert_metadata(alert_1.alert_id)["signal_count"] == 1


# =========================================================
# TEST 2: Matching signal updates the existing alert
# =========================================================

signal_2 = create_test_alert(
    timestamp=start_time + timedelta(hours=1),
    metrics={"current_count": 30},
    evidence=[{"description": "Second signal"}],
)

alert_2 = manager.add_signal(signal_2)

print("\nTEST 2: Matching signal")
print("Same alert:", alert_1.alert_id == alert_2.alert_id)
print("Status:", alert_2.status)
print(
    "Signal count:",
    manager.get_alert_metadata(alert_1.alert_id)["signal_count"]
)
print("Updated metrics:", alert_2.metrics)
print("Evidence count:", len(alert_2.evidence))

assert alert_1.alert_id == alert_2.alert_id
assert alert_2.status == "ongoing"
assert manager.get_alert_metadata(alert_1.alert_id)["signal_count"] == 2
assert alert_2.metrics["current_count"] == 30
assert len(alert_2.evidence) == 2


# =========================================================
# TEST 3: Substance order normalization
# =========================================================

signal_3 = create_test_alert(
    timestamp=start_time + timedelta(hours=2),
    substance="Cocaine + Fentanyl",
)

alert_3 = manager.add_signal(signal_3)

print("\nTEST 3: Substance normalization")
print("Same alert:", alert_1.alert_id == alert_3.alert_id)
print(
    "Signal count:",
    manager.get_alert_metadata(alert_1.alert_id)["signal_count"]
)

assert alert_1.alert_id == alert_3.alert_id
assert manager.get_alert_metadata(alert_1.alert_id)["signal_count"] == 3


# =========================================================
# TEST 4: Different region creates separate alert
# =========================================================

signal_4 = create_test_alert(
    timestamp=start_time + timedelta(hours=3),
    region="CT",
)

alert_4 = manager.add_signal(signal_4)

print("\nTEST 4: Different region")
print("Different alert:", alert_1.alert_id != alert_4.alert_id)
print("Total alerts:", len(manager.get_all_alerts()))

assert alert_1.alert_id != alert_4.alert_id
assert len(manager.get_all_alerts()) == 2


# =========================================================
# TEST 5: Different detector creates separate alert
# =========================================================

signal_5 = create_test_alert(
    timestamp=start_time + timedelta(hours=4),
    detector_name="VolumeSurgeDetector",
    alert_type="volume_surge",
)

alert_5 = manager.add_signal(signal_5)

print("\nTEST 5: Different detector")
print("Different alert:", alert_1.alert_id != alert_5.alert_id)
print("Total alerts:", len(manager.get_all_alerts()))

assert alert_1.alert_id != alert_5.alert_id
assert len(manager.get_all_alerts()) == 3


# =========================================================
# TEST 6: Different source mode creates separate alert
# =========================================================

signal_6 = create_test_alert(
    timestamp=start_time + timedelta(hours=5),
    source_mode="historical",
)

alert_6 = manager.add_signal(signal_6)

print("\nTEST 6: Different source mode")
print("Different alert:", alert_1.alert_id != alert_6.alert_id)
print("Total alerts:", len(manager.get_all_alerts()))

assert alert_1.alert_id != alert_6.alert_id
assert len(manager.get_all_alerts()) == 4


# =========================================================
# TEST 7: Signal after episode gap creates new alert
# =========================================================

signal_7 = create_test_alert(
    timestamp=start_time + timedelta(hours=27),
)

alert_7 = manager.add_signal(signal_7)

print("\nTEST 7: Episode gap")
print("New episode:", alert_1.alert_id != alert_7.alert_id)
print("Total alerts:", len(manager.get_all_alerts()))

assert alert_1.alert_id != alert_7.alert_id
assert len(manager.get_all_alerts()) == 5


# =========================================================
# TEST 8: Summary statistics
# =========================================================

print("\nTEST 8: Manager summary")
summary = manager.get_summary()
print(summary)

assert summary["total_alerts"] == 5
assert summary["new_alerts"] == 4
assert summary["ongoing_alerts"] == 1
assert summary["resolved_alerts"] == 0


# =========================================================
# TEST 9: Retrieve alert metadata
# =========================================================

print("\nTEST 9: Alert metadata")
metadata = manager.get_alert_metadata(alert_1.alert_id)
print(metadata)

assert metadata["signal_count"] == 3
assert len(metadata["signal_history"]) == 3


# =========================================================
# FINAL RESULT
# =========================================================

print("\n" + "=" * 60)
print("ALL ALERT MANAGER REGRESSION TESTS PASSED!")
print("=" * 60)