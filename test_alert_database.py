from datetime import datetime, timezone
from pathlib import Path

from alert_schema import Alert
from alert_database import AlertDatabase


# ---------------------------------------------------------
# TEST DATABASE
# ---------------------------------------------------------

test_db_path = "test_alerts.db"

# Remove old test database to ensure a clean test
if Path(test_db_path).exists():
    Path(test_db_path).unlink()

db = AlertDatabase(test_db_path)


# ---------------------------------------------------------
# CREATE TEST ALERT
# ---------------------------------------------------------

test_alert = Alert(
    detector_name="TestDetector",
    alert_type="test_alert",
    summary="Test alert for SQLite persistence.",
    severity="medium",
    status="new",
    first_detected_at=datetime(
        2026, 11, 28, 10, 0, 0, tzinfo=timezone.utc
    ),
    last_updated_at=datetime(
        2026, 11, 28, 10, 0, 0, tzinfo=timezone.utc
    ),
    region="Test Region",
    substance="Fentanyl + Cocaine",
    evidence=[
        {
            "description": "Test evidence",
            "count": 15
        }
    ],
    metrics={
        "current_count": 15,
        "baseline_count": 5,
        "rate_change": 3.0
    },
    source_mode="replay",
    data_limitations=[
        "Test data only."
    ]
)


# ---------------------------------------------------------
# TEST METADATA
# ---------------------------------------------------------

test_metadata = {
    "signal_count": 2,
    "signal_history": [
        {
            "timestamp": "2026-11-28T10:00:00+00:00",
            "detector_name": "TestDetector",
            "alert_type": "test_alert",
            "summary": "First test signal"
        },
        {
            "timestamp": "2026-11-28T11:00:00+00:00",
            "detector_name": "TestDetector",
            "alert_type": "test_alert",
            "summary": "Second test signal"
        }
    ]
}


# ---------------------------------------------------------
# SAVE
# ---------------------------------------------------------

db.save_alert(
    test_alert,
    metadata=test_metadata
)

print("Alert saved successfully.")


# ---------------------------------------------------------
# LOAD ALERT
# ---------------------------------------------------------

loaded_alert = db.get_alert(test_alert.alert_id)

assert loaded_alert is not None
assert loaded_alert.alert_id == test_alert.alert_id
assert loaded_alert.detector_name == test_alert.detector_name
assert loaded_alert.alert_type == test_alert.alert_type
assert loaded_alert.summary == test_alert.summary
assert loaded_alert.status == test_alert.status
assert loaded_alert.substance == test_alert.substance
assert loaded_alert.evidence == test_alert.evidence
assert loaded_alert.metrics == test_alert.metrics
assert loaded_alert.data_limitations == test_alert.data_limitations

print("Alert loaded successfully.")
print("Alert ID preserved:", loaded_alert.alert_id == test_alert.alert_id)
print("Timestamps preserved:", loaded_alert.first_detected_at == test_alert.first_detected_at)


# ---------------------------------------------------------
# LOAD METADATA
# ---------------------------------------------------------

loaded_metadata = db.get_alert_metadata(test_alert.alert_id)

assert loaded_metadata is not None
assert loaded_metadata["signal_count"] == 2
assert len(loaded_metadata["signal_history"]) == 2

print("Metadata loaded successfully.")
print("Signal count preserved:", loaded_metadata["signal_count"])


# ---------------------------------------------------------
# DATABASE SUMMARY
# ---------------------------------------------------------

print("\nDatabase summary:")
print(db.get_database_summary())


# ---------------------------------------------------------
# FINAL RESULT
# ---------------------------------------------------------

print("\nALL DATABASE TESTS PASSED!")