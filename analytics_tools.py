import pandas as pd


def get_event_counts(
    dataset_bundle,
    group_by=None,
    start_time=None,
    end_time=None,
    time_interval=None,
):
    """
    Deterministic event-count analytics tool.

    Uses runtime_events only and never accesses evaluation labels.
    """

    events = dataset_bundle.runtime_events.copy()
    dataset_name = dataset_bundle.dataset_metadata.get(
        "dataset_name", "unknown_dataset"
    )

    # Validate grouping options
    if group_by is not None and group_by not in events.columns:
        return {
            "tool_name": "get_event_counts",
            "status": "error",
            "error": f"Column '{group_by}' does not exist.",
            "available_columns": list(events.columns),
        }

    valid_intervals = ["hour", "day", "week"]

    if time_interval is not None and time_interval not in valid_intervals:
        return {
            "tool_name": "get_event_counts",
            "status": "error",
            "error": (
                f"Invalid time_interval '{time_interval}'. "
                f"Choose from {valid_intervals}."
            ),
        }

    if group_by is not None and time_interval is not None:
        return {
            "tool_name": "get_event_counts",
            "status": "error",
            "error": "Use either group_by or time_interval, not both.",
        }

    # Ensure event_time is datetime
    events["event_time"] = pd.to_datetime(
        events["event_time"], errors="coerce"
    )

    # Apply date filters
    if start_time is not None:
        start_time = pd.to_datetime(start_time, errors="coerce")

        if pd.isna(start_time):
            return {
                "tool_name": "get_event_counts",
                "status": "error",
                "error": "Invalid start_time.",
            }

        events = events[events["event_time"] >= start_time]

    if end_time is not None:
        end_time = pd.to_datetime(end_time, errors="coerce")

        if pd.isna(end_time):
            return {
                "tool_name": "get_event_counts",
                "status": "error",
                "error": "Invalid end_time.",
            }

        events = events[events["event_time"] <= end_time]

    total_count = len(events)

    # Total count
    if group_by is None and time_interval is None:
        result_data = {"total_events": total_count}

    # Group by categorical column
    elif group_by is not None:
        counts = (
            events[group_by]
            .fillna("Unknown")
            .value_counts()
            .sort_index()
        )

        result_data = counts.to_dict()

    # Group by time interval
    else:
        if time_interval == "hour":
            frequency = "h"
        elif time_interval == "day":
            frequency = "D"
        else:
            frequency = "W"

        counts = (
            events.set_index("event_time")
            .resample(frequency)
            .size()
        )

        result_data = {
            str(timestamp): int(count)
            for timestamp, count in counts.items()
        }

    return {
        "tool_name": "get_event_counts",
        "status": "success",
        "dataset_name": dataset_name,
        "filters": {
            "start_time": str(start_time) if start_time is not None else None,
            "end_time": str(end_time) if end_time is not None else None,
        },
        "group_by": group_by,
        "time_interval": time_interval,
        "records_analyzed": total_count,
        "results": result_data,
    }