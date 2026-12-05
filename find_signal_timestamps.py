import pandas as pd

from volume_detector import VolumeSurgeDetector
from ewma_detector import EWMADetector
from combination_detector import CombinationShiftDetector
from novel_substance_detector import NovelSubstanceDetector


DATA_PATH = "synthetic_overdose_events_v1.csv"

df = pd.read_csv(DATA_PATH)
df["event_time"] = pd.to_datetime(
    df["event_time"],
    format="mixed"
)

event_times = df["event_time"]

volume = VolumeSurgeDetector()
ewma = EWMADetector()
combination = CombinationShiftDetector()
novel = NovelSubstanceDetector()

print("Searching for positive detector timestamps...")
print("=" * 60)

# Evaluate hourly timestamps
start_time = df["event_time"].min().ceil("h")
end_time = df["event_time"].max().floor("h")

timestamps = pd.date_range(
    start=start_time,
    end=end_time,
    freq="h"
)

found = {
    "volume": [],
    "ewma": [],
    "combination": [],
    "novel": []
}

for timestamp in timestamps:

    # Volume
    result = volume.evaluate(event_times, timestamp)

    if result["is_signal"]:
        found["volume"].append(timestamp)

    # EWMA
    result = ewma.evaluate(event_times, timestamp)

    if result["is_signal"]:
        found["ewma"].append(timestamp)

    # Combination Shift
    result = combination.evaluate(df, timestamp)

    if result["signals"]:
        found["combination"].append(
            (timestamp, result["signals"])
        )

    # Novel Substance
    result = novel.evaluate(df, timestamp)

    if result["signals"]:
        found["novel"].append(
            (timestamp, result["signals"])
        )


for detector_name, results in found.items():

    print(f"\n{detector_name.upper()}")
    print("-" * 40)

    print("Signal timestamps found:", len(results))

    for result in results[:5]:
        print(result)

print("\nDIAGNOSTIC SEARCH COMPLETED")