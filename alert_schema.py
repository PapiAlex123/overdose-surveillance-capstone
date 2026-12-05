from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Optional
from uuid import uuid4


@dataclass
class Alert:
    """
    Standardized alert structure for the Overdose Early-Threat
    Detection / Live Anomaly Monitoring prototype.
    """

    detector_name: str
    alert_type: str
    summary: str

    # Alert identification
    alert_id: str = field(default_factory=lambda: str(uuid4()))

    # Alert lifecycle
    severity: Optional[str] = None
    status: str = "new"

    # Timing
    first_detected_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    last_updated_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    # Context
    region: Optional[str] = None
    substance: Optional[str] = None

    # Supporting information
    evidence: list[dict[str, Any]] = field(default_factory=list)
    metrics: dict[str, Any] = field(default_factory=dict)

    # Data provenance
    source_mode: str = "synthetic"
    data_limitations: list[str] = field(default_factory=list)

    def __post_init__(self):
        """Validate the alert's basic structure."""

        allowed_statuses = {"new", "ongoing", "resolved"}
        allowed_source_modes = {"synthetic", "historical", "replay"}

        if self.status not in allowed_statuses:
            raise ValueError(
                f"Invalid status: {self.status}. "
                f"Allowed values: {allowed_statuses}"
            )

        if self.source_mode not in allowed_source_modes:
            raise ValueError(
                f"Invalid source_mode: {self.source_mode}. "
                f"Allowed values: {allowed_source_modes}"
            )

        if not self.detector_name:
            raise ValueError("detector_name cannot be empty")

        if not self.alert_type:
            raise ValueError("alert_type cannot be empty")

        if not self.summary:
            raise ValueError("summary cannot be empty")

    def update_timestamp(self):
        """Update the last_updated_at timestamp."""

        self.last_updated_at = datetime.now(timezone.utc)

    def to_dict(self) -> dict[str, Any]:
        """Convert the alert to a dictionary suitable for JSON/Streamlit."""

        return {
            "alert_id": self.alert_id,
            "detector_name": self.detector_name,
            "alert_type": self.alert_type,
            "severity": self.severity,
            "status": self.status,
            "first_detected_at": self.first_detected_at.isoformat(),
            "last_updated_at": self.last_updated_at.isoformat(),
            "region": self.region,
            "substance": self.substance,
            "summary": self.summary,
            "evidence": self.evidence,
            "metrics": self.metrics,
            "source_mode": self.source_mode,
            "data_limitations": self.data_limitations,
        }