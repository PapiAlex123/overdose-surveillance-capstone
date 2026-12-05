import pandas as pd
from collections import Counter


class NovelSubstanceDetector:

    def __init__(
        self,
        current_window_days=7,
        baseline_days=30,
        minimum_current_count=1
    ):
        self.current_window_days = current_window_days
        self.baseline_days = baseline_days
        self.minimum_current_count = minimum_current_count

    def extract_substances(self, substance_flags):

        substances = set()

        for value in substance_flags.dropna():

            for substance in value.split(";"):

                substance = substance.strip()

                if substance:
                    substances.add(substance)

        return substances

    def evaluate(self, df, current_time):

        current_time = pd.Timestamp(current_time)

        event_times = pd.to_datetime(
            df["event_time"],
            format="mixed"
        )

        # Define historical baseline
        current_start = current_time - pd.Timedelta(
            days=self.current_window_days
        )

        baseline_end = current_start

        baseline_start = baseline_end - pd.Timedelta(
            days=self.baseline_days
        )

        # Filter baseline
        baseline_df = df[
            (event_times >= baseline_start) &
            (event_times < baseline_end)
        ]

        # Filter current window
        current_df = df[
            (event_times >= current_start) &
            (event_times <= current_time)
        ]

        # Extract substances from each period
        baseline_substances = self.extract_substances(
            baseline_df["substance_flags"]
        )

        current_substances = self.extract_substances(
            current_df["substance_flags"]
        )

        # Identify substances not observed historically
        novel_substances = (
            current_substances - baseline_substances
        )

        # Count appearances in current window
        current_counts = Counter()

        for value in current_df["substance_flags"].dropna():

            for substance in value.split(";"):

                substance = substance.strip()

                if substance:
                    current_counts[substance] += 1

        # Apply minimum occurrence requirement
        signals = []

        for substance in novel_substances:

            count = current_counts.get(substance, 0)

            if count >= self.minimum_current_count:

                signals.append({
                    "substance": substance,
                    "current_count": count,
                    "baseline_count": 0,
                    "is_novel": True
                })

        # Sort by current occurrence count
        signals.sort(
            key=lambda x: x["current_count"],
            reverse=True
        )

        return {
            "baseline_start": baseline_start,
            "baseline_end": baseline_end,
            "current_start": current_start,
            "current_end": current_time,
            "baseline_substances": sorted(
                baseline_substances
            ),
            "current_substances": sorted(
                current_substances
            ),
            "novel_substances": sorted(
                novel_substances
            ),
            "signals": signals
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
    detector = NovelSubstanceDetector(
        current_window_days=7,
        baseline_days=30,
        minimum_current_count=1
    )

    # Test timestamp
    test_time = pd.Timestamp(
        "2023-09-22 12:00:00"
    )
    # Diagnostic: check SYNTH_X in baseline and current windows

    current_start = test_time - pd.Timedelta(days=7)
    baseline_end = current_start
    baseline_start = baseline_end - pd.Timedelta(days=30)

    baseline_df = df[
        (df["event_time"] >= baseline_start) &
        (df["event_time"] < baseline_end)
    ]

    current_df = df[
        (df["event_time"] >= current_start) &
        (df["event_time"] <= test_time)
    ]

    print("\nDiagnostic Check")
    print("================")
    print("Baseline SYNTH_X:",
        baseline_df["substance_flags"].astype(str).str.contains("SYNTH_X").sum())

    print("Current SYNTH_X:",
        current_df["substance_flags"].astype(str).str.contains("SYNTH_X").sum())

    print("Baseline rows:", len(baseline_df))
    print("Current rows:", len(current_df))
    result = detector.evaluate(
        df,
        test_time
    )

    print("\nNovel Substance Detector Test")
    print("===========================")

    print(
        f"Baseline: {result['baseline_start']} "
        f"to {result['baseline_end']}"
    )

    print(
        f"Current: {result['current_start']} "
        f"to {result['current_end']}"
    )

    print("\nNovel substances:")
    print("----------------")

    print(result["novel_substances"])

    print("\nSignals:")
    print("----------------")

    if result["signals"]:

        for signal in result["signals"]:
            print(signal)

    else:
        print("No novel substances detected.")