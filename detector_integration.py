import pandas as pd

from volume_detector import VolumeSurgeDetector
from ewma_detector import EWMADetector
from combination_detector import CombinationShiftDetector
from novel_substance_detector import NovelSubstanceDetector

from alert_schema import Alert
from alert_manager import AlertManager


class DetectorIntegration:
    """
    Connects the existing anomaly detectors to the standardized
    Alert schema and AlertManager.

    Existing detector files remain unchanged.

    Detector-specific warm-up periods are used so alerts are not
    generated before sufficient historical data has accumulated.
    """

    def __init__(
        self,
        evaluation_interval_hours=1,
        episode_gap_hours=24,
        warmup_days=7,
        novel_substance_warmup_days=37,
        db_path="replay_alerts.db"
    ):

        self.evaluation_interval = pd.Timedelta(
            hours=evaluation_interval_hours
        )

        # General warm-up for volume, EWMA, and combination detectors.
        self.warmup_days = warmup_days
        self.warmup_period = pd.Timedelta(days=warmup_days)

        # Novel substance detector requires:
        # 30-day baseline + 7-day current window = 37 days.
        self.novel_substance_warmup_days = (
            novel_substance_warmup_days
        )
        self.novel_substance_warmup_period = pd.Timedelta(
            days=novel_substance_warmup_days
        )

        self.volume_detector = VolumeSurgeDetector()
        self.ewma_detector = EWMADetector()
        self.combination_detector = CombinationShiftDetector()
        self.novel_detector = NovelSubstanceDetector()

        self.alert_manager = AlertManager(
            episode_gap_hours=episode_gap_hours,
            db_path=db_path
        )

        self.last_evaluation_time = None

        # Track the first event time in the replay.
        self.replay_start_time = None

    # ---------------------------------------------------------
    # MAIN EVALUATION METHOD
    # ---------------------------------------------------------

    def evaluate(self, accumulated_events, current_time):

        current_time = pd.Timestamp(current_time)

        # Avoid duplicate evaluations at the same timestamp.
        if (
            self.last_evaluation_time is not None
            and current_time <= self.last_evaluation_time
        ):
            return []

        # Respect the configured evaluation interval.
        if self.last_evaluation_time is not None:

            time_since_last_evaluation = (
                current_time - self.last_evaluation_time
            )

            if time_since_last_evaluation < self.evaluation_interval:
                return []

        self.last_evaluation_time = current_time

        # Resolve alert episodes that have been inactive
        # for longer than the configured episode gap.
        resolved_alerts = self.alert_manager.resolve_stale_alerts(
            current_time
        )
        if resolved_alerts:
            print(
                f"Resolved {len(resolved_alerts)} stale alert episode(s)."
            )

        detected_alerts = []

        if accumulated_events.empty:
            return detected_alerts

        # Make sure detectors receive only events available
        # up to the current replay time.
        events = accumulated_events[
            accumulated_events["event_time"] <= current_time
        ].copy()

        if events.empty:
            return detected_alerts

        # -----------------------------------------------------
        # INITIALIZE REPLAY START TIME
        # -----------------------------------------------------

        if self.replay_start_time is None:

            self.replay_start_time = events["event_time"].min()

        # -----------------------------------------------------
        # CALCULATE ELAPSED REPLAY TIME
        # -----------------------------------------------------

        elapsed_replay_time = (
            current_time - self.replay_start_time
        )

        # -----------------------------------------------------
        # GENERAL WARM-UP PERIOD
        # -----------------------------------------------------

        # Volume Surge, EWMA, and Combination Shift require
        # the general 7-day warm-up.
        if elapsed_replay_time < self.warmup_period:

            return detected_alerts

        event_times = events["event_time"]

        # =====================================================
        # 1. VOLUME SURGE DETECTOR
        # =====================================================

        volume_result = self.volume_detector.evaluate(
            event_times,
            current_time
        )

        if volume_result["is_signal"]:

            alert = Alert(
                detector_name="VolumeSurgeDetector",
                alert_type="volume_surge",
                summary=(
                    "Unusual overdose event volume detected "
                    "compared with the historical baseline."
                ),
                first_detected_at=current_time.to_pydatetime(),
                last_updated_at=current_time.to_pydatetime(),
                evidence=[
                    {
                        "description": (
                            "Current event volume exceeded "
                            "the calculated threshold."
                        ),
                        "current_count": volume_result["current_count"],
                        "threshold": volume_result["threshold"]
                    }
                ],
                metrics={
                    "current_count": volume_result["current_count"],
                    "baseline_mean": volume_result["baseline_mean"],
                    "baseline_std": volume_result["baseline_std"],
                    "threshold": volume_result["threshold"],
                    "baseline_counts": volume_result["baseline_counts"]
                },
                source_mode="replay",
                data_limitations=[
                    "Synthetic dataset replay.",
                    "Detector operates at dataset-wide level.",
                    "Signal is not independently validated as a real threat."
                ]
            )

            managed_alert = self.alert_manager.add_signal(alert)
            detected_alerts.append(managed_alert)

        # =====================================================
        # 2. EWMA DETECTOR
        # =====================================================

        ewma_result = self.ewma_detector.evaluate(
            event_times,
            current_time
        )

        if ewma_result["is_signal"]:

            alert = Alert(
                detector_name="EWMADetector",
                alert_type="ewma_volume_anomaly",
                summary=(
                    "EWMA monitoring detected event volume "
                    "above the upper control limit."
                ),
                first_detected_at=current_time.to_pydatetime(),
                last_updated_at=current_time.to_pydatetime(),
                evidence=[
                    {
                        "description": (
                            "EWMA exceeded the upper control limit."
                        ),
                        "current_count": ewma_result["current_count"],
                        "ewma": ewma_result["ewma"],
                        "upper_limit": ewma_result["upper_limit"]
                    }
                ],
                metrics={
                    "current_count": ewma_result["current_count"],
                    "baseline_mean": ewma_result["baseline_mean"],
                    "baseline_std": ewma_result["baseline_std"],
                    "ewma": ewma_result["ewma"],
                    "ewma_std": ewma_result["ewma_std"],
                    "upper_limit": ewma_result["upper_limit"],
                    "daily_counts": ewma_result["daily_counts"]
                },
                source_mode="replay",
                data_limitations=[
                    "Synthetic dataset replay.",
                    "Detector operates at dataset-wide level.",
                    "Signal is not independently validated as a real threat."
                ]
            )

            managed_alert = self.alert_manager.add_signal(alert)
            detected_alerts.append(managed_alert)

        # =====================================================
        # 3. COMBINATION SHIFT DETECTOR
        # =====================================================

        combination_result = self.combination_detector.evaluate(
            events,
            current_time
        )

        for signal in combination_result["signals"]:

            combination = signal["combination"]

            alert = Alert(
                detector_name="CombinationShiftDetector",
                alert_type="combination_shift",
                summary=(
                    f"An increase in the overdose combination "
                    f"{combination} was detected."
                ),
                first_detected_at=current_time.to_pydatetime(),
                last_updated_at=current_time.to_pydatetime(),
                substance=combination,
                evidence=[
                    {
                        "description": (
                            "Substance combination frequency "
                            "increased compared with baseline."
                        ),
                        "combination": combination,
                        "baseline_count": signal["baseline_count"],
                        "current_count": signal["current_count"],
                        "rate_change": signal["rate_change"]
                    }
                ],
                metrics={
                    "baseline_count": signal["baseline_count"],
                    "current_count": signal["current_count"],
                    "baseline_rate": signal["baseline_rate"],
                    "current_rate": signal["current_rate"],
                    "rate_change": signal["rate_change"]
                },
                source_mode="replay",
                data_limitations=[
                    "Synthetic dataset replay.",
                    "Detector operates at dataset-wide level.",
                    "Combination shift does not establish causality."
                ]
            )

            managed_alert = self.alert_manager.add_signal(alert)
            detected_alerts.append(managed_alert)

        # =====================================================
        # 4. NOVEL SUBSTANCE DETECTOR
        # =====================================================

        # Novel substance detection has its own longer warm-up.
        # It requires 37 days of replay history:
        # 30-day baseline + 7-day current window.
        if (
            elapsed_replay_time
            >= self.novel_substance_warmup_period
        ):

            novel_result = self.novel_detector.evaluate(
                events,
                current_time
            )

            for signal in novel_result["signals"]:

                substance = signal["substance"]

                alert = Alert(
                    detector_name="NovelSubstanceDetector",
                    alert_type="novel_substance",
                    summary=(
                        f"Substance {substance} was detected "
                        f"but was absent from the historical baseline."
                    ),
                    first_detected_at=current_time.to_pydatetime(),
                    last_updated_at=current_time.to_pydatetime(),
                    substance=substance,
                    evidence=[
                        {
                            "description": (
                                "Substance was observed in the current "
                                "window but not in the historical baseline."
                            ),
                            "substance": substance,
                            "current_count": signal["current_count"],
                            "baseline_count": signal["baseline_count"]
                        }
                    ],
                    metrics={
                        "current_count": signal["current_count"],
                        "baseline_count": signal["baseline_count"],
                        "is_novel": signal["is_novel"]
                    },
                    source_mode="replay",
                    data_limitations=[
                        "Synthetic dataset replay.",
                        "Novelty is relative to the available historical window.",
                        "A novel observation is not automatically a confirmed threat."
                    ]
                )

                managed_alert = self.alert_manager.add_signal(alert)
                detected_alerts.append(managed_alert)

        return detected_alerts

    # ---------------------------------------------------------
    # ALERT MANAGER ACCESS
    # ---------------------------------------------------------

    def get_all_alerts(self):

        return self.alert_manager.get_all_alerts()

    def get_alerts_by_status(self, status):

        return self.alert_manager.get_alerts_by_status(status)

    def get_summary(self):

        return self.alert_manager.get_summary()

    def get_alert_metadata(self, alert_id):

        return self.alert_manager.get_alert_metadata(alert_id)