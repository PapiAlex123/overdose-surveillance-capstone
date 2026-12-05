import pandas as pd

from volume_detector import VolumeSurgeDetector
from ewma_detector import EWMADetector
from combination_detector import CombinationShiftDetector
from novel_substance_detector import NovelSubstanceDetector

from alert_schema import Alert
from alert_manager_backup import AlertManager


class DetectorIntegration:
    """
    Connects the existing anomaly detectors to the standardized
    Alert schema and AlertManager.

    Existing detector files remain unchanged.

    A configurable warm-up period is used to prevent alerts
    from being generated before enough historical data has accumulated.
    """

    def __init__(
        self,
        evaluation_interval_hours=1,
        episode_gap_hours=24,
        warmup_days=7
    ):

        self.evaluation_interval = pd.Timedelta(
            hours=evaluation_interval_hours
        )

        self.warmup_days = warmup_days
        self.warmup_period = pd.Timedelta(days=warmup_days)

        self.volume_detector = VolumeSurgeDetector()
        self.ewma_detector = EWMADetector()
        self.combination_detector = CombinationShiftDetector()
        self.novel_detector = NovelSubstanceDetector()

        self.alert_manager = AlertManager(
            episode_gap_hours=episode_gap_hours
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
        # WARM-UP PERIOD
        # -----------------------------------------------------

        elapsed_replay_time = (
            current_time - self.replay_start_time
        )

        if elapsed_replay_time < self.warmup_period:

            # Suppress detector alerts during warm-up.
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