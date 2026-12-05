from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import pandas as pd


# --------------------------------------------------
# Dataset Bundle
# --------------------------------------------------

@dataclass
class DatasetBundle:
    runtime_events: pd.DataFrame
    evaluation_labels: Optional[pd.DataFrame]
    dataset_metadata: dict
    validation_report: dict


# --------------------------------------------------
# Dataset Loader
# --------------------------------------------------

def load_dataset(file_path, dataset_name=None):
    """
    Load a CSV dataset, validate it, and separate runtime
    data from evaluation ground-truth labels.

    The original CSV is never modified.
    """

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"Dataset file not found: {file_path}"
        )

    # Load the CSV
    df = pd.read_csv(file_path)

    # Dataset name
    if dataset_name is None:
        dataset_name = file_path.stem

    # --------------------------------------------------
    # Validation
    # --------------------------------------------------

    errors = []
    warnings = []
    checks = {}

    checks["file_exists"] = True
    checks["rows_loaded"] = len(df)
    checks["columns_loaded"] = len(df.columns)

    # Check required columns
    required_columns = ["event_id", "event_time"]

    missing_required = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing_required:
        errors.append(
            f"Missing required columns: {missing_required}"
        )

    checks["required_columns_present"] = (
        len(missing_required) == 0
    )

    # Check duplicate event IDs
    if "event_id" in df.columns:
        duplicate_ids = int(
            df["event_id"].duplicated().sum()
        )

        checks["duplicate_event_ids"] = duplicate_ids

        if duplicate_ids > 0:
            warnings.append(
                f"Found {duplicate_ids} duplicate event IDs."
            )

    # Check duplicate complete rows
    duplicate_rows = int(df.duplicated().sum())

    checks["duplicate_rows"] = duplicate_rows

    if duplicate_rows > 0:
        warnings.append(
            f"Found {duplicate_rows} duplicate complete rows."
        )

    # Parse event timestamps
    if "event_time" in df.columns:

        parsed_event_time = pd.to_datetime(
            df["event_time"],
            format="mixed",
            errors="coerce"
        )

        timestamp_errors = int(
            parsed_event_time.isna().sum()
        )

        checks["event_time_parse_errors"] = (
            timestamp_errors
        )

        if timestamp_errors > 0:
            warnings.append(
                f"{timestamp_errors} event timestamps "
                "could not be parsed."
            )

        # Replace event_time with parsed datetime values
        df["event_time"] = parsed_event_time

    # Check substance consistency
    if (
        "substance_flags" in df.columns
        and "n_substances" in df.columns
    ):

        missing_flags = int(
            df["substance_flags"].isna().sum()
        )

        zero_substances = int(
            (df["n_substances"] == 0).sum()
        )

        checks["missing_substance_flags"] = (
            missing_flags
        )

        checks["zero_substance_events"] = (
            zero_substances
        )

        if missing_flags != zero_substances:
            warnings.append(
                "Missing substance_flags count does not "
                "match n_substances == 0."
            )

    # --------------------------------------------------
    # Separate evaluation ground truth
    # --------------------------------------------------

    evaluation_labels = None

    if "injected_label" in df.columns:

        evaluation_labels = df[
            ["event_id", "injected_label"]
        ].copy()

    # --------------------------------------------------
    # Runtime events
    # --------------------------------------------------

    runtime_events = df.drop(
        columns=["injected_label"],
        errors="ignore"
    ).copy()

    # --------------------------------------------------
    # Dataset metadata
    # --------------------------------------------------

    metadata = {
        "dataset_name": dataset_name,
        "file_path": str(file_path),
        "row_count": len(df),
        "column_count": len(df.columns),
        "columns": list(df.columns),
        "is_synthetic": (
            bool(df["is_synthetic"].all())
            if "is_synthetic" in df.columns
            else None
        ),
        "generator_version": (
            df["generator_version"].unique().tolist()
            if "generator_version" in df.columns
            else None
        ),
        "seeds": (
            df["seed"].unique().tolist()
            if "seed" in df.columns
            else None
        ),
    }

    # --------------------------------------------------
    # Validation report
    # --------------------------------------------------

    validation_report = {
        "valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "checks": checks,
    }

    # --------------------------------------------------
    # Return bundle
    # --------------------------------------------------

    return DatasetBundle(
        runtime_events=runtime_events,
        evaluation_labels=evaluation_labels,
        dataset_metadata=metadata,
        validation_report=validation_report,
    )