import asyncio
import gc
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import api_server
from alert_manager import AlertManager
from alert_schema import Alert


class ApiReplayRestartTest(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()

    def tearDown(self):
        gc.collect()
        self.temp_dir.cleanup()

    def test_restart_preserves_alerts_but_reset_clears_them(self):
        project_dir = Path(__file__).resolve().parent
        temp_path = Path(self.temp_dir.name)
        database_path = temp_path / "api_replay.db"

        manager = AlertManager(db_path=str(database_path))
        stored_alert = Alert(
            detector_name="RestartTestDetector",
            alert_type="restart_test",
            summary="Persisted episode for restart verification.",
            source_mode="replay",
        )
        manager.add_signal(stored_alert)

        with (
            patch.object(api_server, "BASE_DIR", temp_path),
            patch.object(
                api_server,
                "DATASET_PATH",
                project_dir / "synthetic_overdose_events_v1.csv",
            ),
            patch.object(api_server, "replay_task", None),
            patch.object(api_server, "detector_system", None),
            patch.object(api_server, "replay", None),
        ):
            api_server.initialize_backend()

            first_status = asyncio.run(api_server.get_status())
            first_alerts = asyncio.run(api_server.get_alerts())
            self.assertEqual(first_status["events_processed"], 0)
            self.assertEqual(
                first_status["total_events"],
                first_status["progress"]["total"],
            )
            self.assertEqual(
                [item["alert_id"] for item in first_alerts["alerts"]],
                [stored_alert.alert_id],
            )

            # Reinitializing the API state models an ordinary server restart.
            api_server.initialize_backend()
            restarted_status = asyncio.run(api_server.get_status())
            restarted_alerts = asyncio.run(api_server.get_alerts())
            self.assertEqual(restarted_status["events_processed"], 0)
            self.assertEqual(
                [item["alert_id"] for item in restarted_alerts["alerts"]],
                [stored_alert.alert_id],
            )

            reset_result = asyncio.run(api_server.api_reset())
            reset_status = asyncio.run(api_server.get_status())
            reset_alerts = asyncio.run(api_server.get_alerts())
            self.assertTrue(reset_result["success"])
            self.assertEqual(reset_status["events_processed"], 0)
            self.assertEqual(reset_status["progress"]["processed"], 0)
            self.assertEqual(reset_alerts["alerts"], [])
            self.assertEqual(reset_alerts["summary"]["total_alerts"], 0)


if __name__ == "__main__":
    unittest.main()
