
import pandas as pd


class ChronologicalReplay:
    """
    Replays synthetic overdose events in chronological event-time order.

    This is a simulated replay—not a real-time data feed.
    Evaluation labels are kept separate from emitted events.
    """

    def __init__(self, file_path):
        self.file_path = file_path

        self.events = None
        self.evaluation_labels = None

        self.current_index = 0
        self.total_events = 0

        self._load_data()

    def _load_data(self):
        print("Loading synthetic event dataset...")

        df = pd.read_csv(self.file_path)

        df["event_time"] = pd.to_datetime(
            df["event_time"],
            format="mixed"
        )

        # Keep evaluation labels separate from the replayed event stream.
        if "injected_label" in df.columns:
            self.evaluation_labels = (
                df[["event_id", "injected_label"]]
                .copy()
                .set_index("event_id")["injected_label"]
            )
            df = df.drop(columns=["injected_label"])
        else:
            self.evaluation_labels = None

        # Sort strictly by event time.
        df = df.sort_values(
            by=["event_time", "event_id"]
        ).reset_index(drop=True)

        self.events = df
        self.total_events = len(self.events)

        print("Dataset loaded successfully.")
        print(f"Total events: {self.total_events:,}")
        print(f"Start time: {self.events['event_time'].min()}")
        print(f"End time:   {self.events['event_time'].max()}")

    def reset(self):
        """Reset replay to the first event."""
        self.current_index = 0
        print("Replay reset.")

    def has_next(self):
        """Check whether more events remain."""
        return self.current_index < self.total_events

    def next_event(self):
        """Emit the next chronological event."""
        if not self.has_next():
            return None

        event = self.events.iloc[self.current_index].to_dict()

        self.current_index += 1

        return event

    def get_progress(self):
        """Return replay progress."""
        return {
            "processed": self.current_index,
            "total": self.total_events,
            "percentage": (
                self.current_index / self.total_events * 100
                if self.total_events > 0
                else 0
            )
        }

    def replay_all(self):
        """Generator that emits events one at a time."""
        while self.has_next():
            yield self.next_event()


# ================================================================
# TEST
# ================================================================

if __name__ == "__main__":

    DATA_PATH = "synthetic_overdose_events_v1.csv"

    replay = ChronologicalReplay(DATA_PATH)

    print("\n" + "=" * 60)
    print("REPLAY TEST")
    print("=" * 60)

    print("\nFirst 5 events:")

    for _ in range(5):
        event = replay.next_event()
        print(event)

    print("\nProgress:")
    print(replay.get_progress())

    print("\nChecking chronological order...")

    replay.reset()

    previous_time = None
    chronological = True

    for event in replay.replay_all():

        current_time = event["event_time"]

        if previous_time is not None and current_time < previous_time:
            chronological = False
            break

        previous_time = current_time

    print(f"Chronological order verified: {chronological}")

    print("\nFinal progress:")
    print(replay.get_progress())

    print("\nReplay test completed.")
