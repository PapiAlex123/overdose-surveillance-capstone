import pandas as pd
import numpy as np


class VolumeSurgeDetector:
    def __init__(
        self,
        current_window_hours=24,
        baseline_days=7,
        threshold_std=3
    ):
        self.current_window_hours = current_window_hours
        self.baseline_days = baseline_days
        self.threshold_std = threshold_std

    def evaluate(self, event_times, current_time):
        event_times = pd.to_datetime(event_times)
        current_time = pd.Timestamp(current_time)

        # Current monitoring window
        current_start = current_time - pd.Timedelta(
            hours=self.current_window_hours
        )

        current_count = (
            (event_times > current_start) &
            (event_times <= current_time)
        ).sum()

        # Historical baseline: previous 7 daily windows
        baseline_counts = []

        for day in range(1, self.baseline_days + 1):
            window_end = current_start - pd.Timedelta(days=day - 1)
            window_start = window_end - pd.Timedelta(days=1)

            count = (
                (event_times > window_start) &
                (event_times <= window_end)
            ).sum()

            baseline_counts.append(count)

        baseline_mean = np.mean(baseline_counts)
        baseline_std = np.std(baseline_counts, ddof=1)

        threshold = baseline_mean + (
            self.threshold_std * baseline_std
        )

        is_signal = current_count > threshold

        return {
            "current_count": int(current_count),
            "baseline_counts": baseline_counts,
            "baseline_mean": float(baseline_mean),
            "baseline_std": float(baseline_std),
            "threshold": float(threshold),
            "is_signal": bool(is_signal)
        }
# Load event timestamps directly for this detector test
dataset = pd.read_csv("synthetic_overdose_events_v1.csv")

event_times = pd.to_datetime(dataset["event_time"], format="mixed")

detector = VolumeSurgeDetector()

 # Test at a timestamp in the dataset
test_time = pd.Timestamp("2023-02-15 12:00:00")

result = detector.evaluate(event_times, test_time)

print("\nVolume Detector Test")
print("-" * 40)

for key, value in result.items():
        print(f"{key}: {value}")