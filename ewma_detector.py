import numpy as np
import pandas as pd


class EWMADetector:

    def __init__(
        self,
        alpha=0.2,
        baseline_days=7,
        threshold_std=3
    ):
        self.alpha = alpha
        self.baseline_days = baseline_days
        self.threshold_std = threshold_std

    def evaluate(self, event_times, current_time):

        event_times = pd.to_datetime(event_times)
        current_time = pd.Timestamp(current_time)

        # Current 24-hour event count
        current_start = current_time - pd.Timedelta(hours=24)

        current_count = (
            (event_times > current_start) &
            (event_times <= current_time)
        ).sum()

        # Historical daily counts
        daily_counts = []

        for day in range(1, self.baseline_days + 1):

            window_end = current_start - pd.Timedelta(days=day - 1)
            window_start = window_end - pd.Timedelta(days=1)

            count = (
                (event_times > window_start) &
                (event_times <= window_end)
            ).sum()

            daily_counts.append(count)

        baseline_mean = np.mean(daily_counts)
        baseline_std = np.std(daily_counts, ddof=1)

        # EWMA initialization using baseline mean
        ewma = baseline_mean

        # Process the previous daily counts chronologically
        for count in reversed(daily_counts):

            ewma = (
                self.alpha * count +
                (1 - self.alpha) * ewma
            )

        # Incorporate the current 24-hour count
        ewma = (
            self.alpha * current_count +
            (1 - self.alpha) * ewma
        )

        # EWMA control limits
        ewma_std = baseline_std * np.sqrt(
            self.alpha / (2 - self.alpha)
        )

        upper_limit = (
            baseline_mean +
            self.threshold_std * ewma_std
        )

        is_signal = ewma > upper_limit

        return {
            "current_count": int(current_count),
            "daily_counts": daily_counts,
            "baseline_mean": float(baseline_mean),
            "baseline_std": float(baseline_std),
            "ewma": float(ewma),
            "ewma_std": float(ewma_std),
            "upper_limit": float(upper_limit),
            "is_signal": bool(is_signal)
        }

if __name__ == "__main__":

    import pandas as pd

    df = pd.read_csv("synthetic_overdose_events_v1.csv")

    df["event_time"] = pd.to_datetime(
        df["event_time"],
        format="mixed"
    )

    event_times = df["event_time"]

    detector = EWMADetector(
        alpha=0.2,
        baseline_days=7,
        threshold_std=3
    )

    test_time = pd.Timestamp("2023-02-15 12:00:00")

    result = detector.evaluate(
        event_times,
        test_time
    )

    print("\nEWMA Detector Test")
    print("-----------------")

    for key, value in result.items():
        print(f"{key}: {value}")