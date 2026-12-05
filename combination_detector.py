import pandas as pd
from collections import Counter


class CombinationShiftDetector:

    def __init__(
        self,
        current_window_days=7,
        baseline_days=30,
        threshold=3
    ):
        self.current_window_days = current_window_days
        self.baseline_days = baseline_days
        self.threshold = threshold

    def normalize_combination(self, value):
        """
        Normalize substance combinations so their order does not matter.

        Example:
        Cocaine;Fentanyl
        Fentanyl;Cocaine

        Both become:
        Cocaine;Fentanyl
        """

        substances = [
            substance.strip()
            for substance in value.split(";")
            if substance.strip()
        ]

        return ";".join(sorted(substances))

    def evaluate(self, df, current_time):

        current_time = pd.Timestamp(current_time)

        # Ensure timestamps are parsed
        event_times = pd.to_datetime(
            df["event_time"],
            format="mixed"
        )

        # Define current and baseline windows
        current_start = current_time - pd.Timedelta(
            days=self.current_window_days
        )

        baseline_end = current_start

        baseline_start = baseline_end - pd.Timedelta(
            days=self.baseline_days
        )

        # Filter baseline data
        baseline_df = df[
            (event_times >= baseline_start) &
            (event_times < baseline_end)
        ]

        # Filter current window
        current_df = df[
            (event_times >= current_start) &
            (event_times <= current_time)
        ]

        # Normalize combinations so substance order doesn't matter
        baseline_combinations = Counter(
            baseline_df["substance_flags"]
            .dropna()
            .apply(self.normalize_combination)
        )

        current_combinations = Counter(
            current_df["substance_flags"]
            .dropna()
            .apply(self.normalize_combination)
        )

        # Calculate frequency changes
        results = []

        all_combinations = (
            set(baseline_combinations) |
            set(current_combinations)
        )

        for combination in all_combinations:

            baseline_count = baseline_combinations.get(
                combination, 0
            )

            current_count = current_combinations.get(
                combination, 0
            )

            baseline_rate = (
                baseline_count / self.baseline_days
            )

            current_rate = (
                current_count / self.current_window_days
            )

            rate_change = current_rate - baseline_rate

            if rate_change > self.threshold:

                results.append({
                    "combination": combination,
                    "baseline_count": baseline_count,
                    "current_count": current_count,
                    "baseline_rate": baseline_rate,
                    "current_rate": current_rate,
                    "rate_change": rate_change
                })

        # Sort signals by largest rate increase
        results.sort(
            key=lambda x: x["rate_change"],
            reverse=True
        )

        return {
            "baseline_start": baseline_start,
            "baseline_end": baseline_end,
            "current_start": current_start,
            "current_end": current_time,
            "baseline_combinations": dict(
                baseline_combinations
            ),
            "current_combinations": dict(
                current_combinations
            ),
            "signals": results
        }


if __name__ == "__main__":

    # Load dataset
    df = pd.read_csv(
        "synthetic_overdose_events_v1.csv"
    )

    df["event_time"] = pd.to_datetime(
        df["event_time"],
        format="mixed"
    )

    # Initialize detector
    detector = CombinationShiftDetector(
        current_window_days=7,
        baseline_days=30,
        threshold=3
    )

    # Test timestamp
    test_time = pd.Timestamp(
        "2023-07-15 12:00:00"
    )

    result = detector.evaluate(
        df,
        test_time
    )

    print("\nCombination Shift Detector Test")
    print("=============================")

    print(
        f"Baseline: {result['baseline_start']} "
        f"to {result['baseline_end']}"
    )

    print(
        f"Current: {result['current_start']} "
        f"to {result['current_end']}"
    )

    print("\nSignals:")
    print("-----------------------------")

    if result["signals"]:

        for signal in result["signals"]:
            print(signal)

    else:
        print("No combination shift signals detected.")