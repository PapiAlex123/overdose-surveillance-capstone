import pandas as pd
import warnings

from replay_engine import ChronologicalReplay
from detector_integration_backup import DetectorIntegration


# Suppress timestamp nanosecond conversion warnings
warnings.filterwarnings(
    "ignore",
    message="Discarding nonzero nanoseconds in conversion"
)


# ==========================================================
# INITIALIZATION
# ==========================================================

replay = ChronologicalReplay("synthetic_overdose_events_v1.csv")

integration = DetectorIntegration(
    evaluation_interval_hours=1,
    episode_gap_hours=24,
    warmup_days=7
)

# Store events as dictionaries first (more efficient)
event_buffer = []

evaluation_count = 0
event_count = 0
last_evaluation_hour = None


print("=" * 60)
print("LONG CHRONOLOGICAL REPLAY TEST")
print("=" * 60)


# ==========================================================
# CHRONOLOGICAL REPLAY
# ==========================================================

while replay.has_next():

    event = replay.next_event()

    event_buffer.append(event)
    event_count += 1

    current_time = event["event_time"]

    # Identify the current hour
    current_hour = pd.Timestamp(current_time).floor("h")

    # Evaluate only once per hour
    if current_hour != last_evaluation_hour:

        # Convert accumulated events to DataFrame only when needed
        accumulated_events = pd.DataFrame(event_buffer)

        result = integration.evaluate(
            accumulated_events=accumulated_events,
            current_time=current_time
        )

        if result is not None:
            evaluation_count += 1

        last_evaluation_hour = current_hour

    # Display progress every 1,000 events
    if event_count % 1000 == 0:
        print(
            f"Progress: {event_count:,} events processed | "
            f"Current time: {current_time}"
        )


# ==========================================================
# FINAL RESULTS
# ==========================================================

alerts = integration.get_all_alerts()
summary = integration.get_summary()


print("\n" + "=" * 60)
print("REPLAY RESULTS")
print("=" * 60)

print(f"Total events replayed: {event_count:,}")
print(f"Detector evaluations: {evaluation_count:,}")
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
# FINAL ALERT EPISODES
# ==========================================================

print("\nFinal Alert Episodes:")

for alert in alerts:

    print("-" * 50)

    print(f"ID: {alert.alert_id}")
    print(f"Detector: {alert.detector_name}")
    print(f"Type: {alert.alert_type}")
    print(f"Status: {alert.status}")
    print(f"Summary: {alert.summary}")
    print(f"First detected: {alert.first_detected_at}")
    print(f"Last updated: {alert.last_updated_at}")


# ==========================================================
# COMPLETE
# ==========================================================

print("\n" + "=" * 60)
print("TEST COMPLETE")
print("=" * 60)