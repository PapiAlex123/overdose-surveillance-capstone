import os
import pandas as pd
import warnings

from replay_engine import ChronologicalReplay
from detector_integration import DetectorIntegration


# ==========================================================
# TEST CONFIGURATION
# ==========================================================

DATA_PATH = "synthetic_overdose_events_v1.csv"

DB_PATH = "test_current_replay_integration.db"

EVALUATION_INTERVAL_HOURS = 1
EPISODE_GAP_HOURS = 24
WARMUP_DAYS = 7


# Suppress timestamp nanosecond conversion warnings
warnings.filterwarnings(
    "ignore",
    message="Discarding nonzero nanoseconds in conversion"
)


# ==========================================================
# CLEAN TEST DATABASE
# ==========================================================

# Only remove this test's own database.
if os.path.exists(DB_PATH):
    os.remove(DB_PATH)


# ==========================================================
# INITIALIZATION
# ==========================================================

replay = ChronologicalReplay(DATA_PATH)

integration = DetectorIntegration(
    evaluation_interval_hours=EVALUATION_INTERVAL_HOURS,
    episode_gap_hours=EPISODE_GAP_HOURS,
    warmup_days=WARMUP_DAYS,
    db_path=DB_PATH
)

event_count = 0
evaluation_count = 0

last_evaluation_hour = None


print("=" * 70)
print("CURRENT PIPELINE CHRONOLOGICAL REPLAY TEST")
print("=" * 70)

print("\nUsing CURRENT DetectorIntegration")
print("Using dedicated SQLite database:")
print(DB_PATH)


# ==========================================================
# CHRONOLOGICAL REPLAY
# ==========================================================

while replay.has_next():

    event = replay.next_event()

    event_count += 1

    current_time = event["event_time"]

    current_hour = pd.Timestamp(current_time).floor("h")

    # Evaluate once when a new hour is encountered.
    if current_hour != last_evaluation_hour:

        # Use the already-sorted replay dataset.
        # Only events processed so far are included.
        accumulated_events = replay.events.iloc[:replay.current_index]

        integration.evaluate(
            accumulated_events=accumulated_events,
            current_time=current_time
        )

        evaluation_count += 1

        last_evaluation_hour = current_hour

    # Progress output
    if event_count % 1000 == 0:

        print(
            f"Progress: {event_count:,} events processed | "
            f"Evaluations: {evaluation_count:,} | "
            f"Current time: {current_time}"
        )


# ==========================================================
# FINAL RESULTS
# ==========================================================

alerts = integration.get_all_alerts()
summary = integration.get_summary()


print("\n" + "=" * 70)
print("CURRENT PIPELINE REPLAY RESULTS")
print("=" * 70)

print(f"Total events replayed: {event_count:,}")
print(f"Hourly evaluation calls: {evaluation_count:,}")
print(f"Total alert episodes: {len(alerts):,}")


# ==========================================================
# ALERT STATUS SUMMARY
# ==========================================================

print("\nAlert Status Summary:")
print(summary)


# ==========================================================
# ALERTS BY DETECTOR
# ==========================================================

print("\nAlerts by Detector:")

detector_counts = {}

for alert in alerts:

    detector_counts[alert.detector_name] = (
        detector_counts.get(alert.detector_name, 0) + 1
    )

for detector, count in detector_counts.items():

    print(f"{detector}: {count}")


# ==========================================================
# SQLITE PERSISTENCE VERIFICATION
# ==========================================================

print("\n" + "=" * 70)
print("SQLITE PERSISTENCE VERIFICATION")
print("=" * 70)

original_alert_ids = {
    alert.alert_id
    for alert in alerts
}

print(f"Alerts before restart: {len(original_alert_ids)}")

# Create a new integration instance using the same database.
# This simulates restarting the application.
restored_integration = DetectorIntegration(
    evaluation_interval_hours=EVALUATION_INTERVAL_HOURS,
    episode_gap_hours=EPISODE_GAP_HOURS,
    warmup_days=WARMUP_DAYS,
    db_path=DB_PATH
)

restored_alerts = restored_integration.get_all_alerts()

restored_alert_ids = {
    alert.alert_id
    for alert in restored_alerts
}

print(f"Alerts restored after restart: {len(restored_alerts)}")

print(
    "Alert IDs preserved:",
    original_alert_ids == restored_alert_ids
)

print(
    "All original alerts restored:",
    original_alert_ids.issubset(restored_alert_ids)
)


# ==========================================================
# BASIC ASSERTIONS
# ==========================================================

assert event_count == replay.total_events, (
    "Replay did not process the expected number of events."
)

assert original_alert_ids == restored_alert_ids, (
    "Alert IDs were not preserved after SQLite restoration."
)

assert len(restored_alerts) == len(alerts), (
    "Alert count changed after restoration."
)


# ==========================================================
# COMPLETE
# ==========================================================

print("\n" + "=" * 70)
print("CURRENT PIPELINE REPLAY TEST PASSED")
print("=" * 70)

print("\nVerified:")
print("- Chronological replay completed")
print("- Current DetectorIntegration used")
print("- Hourly evaluations performed")
print("- Alert episodes generated")
print("- SQLite persistence exercised")
print("- Alert IDs preserved after restart")