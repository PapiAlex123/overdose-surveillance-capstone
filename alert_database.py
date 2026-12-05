import sqlite3
import json
from pathlib import Path
from datetime import datetime

from alert_schema import Alert


class AlertDatabase:
    """
    SQLite persistence layer for alert episodes.

    Stores:
    - Standardized Alert objects
    - Alert episode metadata
    - Signal counts
    - Signal history

    This module is independent of AlertManager.
    """

    def __init__(self, db_path="alerts.db"):

        self.db_path = Path(db_path)

        self._initialize_database()

    # ---------------------------------------------------------
    # DATABASE INITIALIZATION
    # ---------------------------------------------------------

    def _initialize_database(self):

        with sqlite3.connect(self.db_path) as connection:

            cursor = connection.cursor()

            # Main alert storage
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS alerts (
                    alert_id TEXT PRIMARY KEY,
                    alert_data TEXT NOT NULL,
                    saved_at TEXT NOT NULL
                )
            """)

            # Episode metadata storage
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS alert_metadata (
                    alert_id TEXT PRIMARY KEY,
                    metadata TEXT NOT NULL,
                    FOREIGN KEY (alert_id)
                        REFERENCES alerts(alert_id)
                        ON DELETE CASCADE
                )
            """)

            connection.commit()

    # ---------------------------------------------------------
    # SAVE ALERT
    # ---------------------------------------------------------

    def save_alert(self, alert: Alert, metadata=None):
        """
        Save a new alert or update an existing alert.

        If the alert_id already exists, its stored data is updated.
        """

        alert_data = alert.to_dict()

        alert_json = json.dumps(
            alert_data,
            default=str
        )

        saved_at = datetime.now().isoformat()

        with sqlite3.connect(self.db_path) as connection:

            cursor = connection.cursor()

            cursor.execute("""
                INSERT INTO alerts (
                    alert_id,
                    alert_data,
                    saved_at
                )
                VALUES (?, ?, ?)

                ON CONFLICT(alert_id)
                DO UPDATE SET
                    alert_data = excluded.alert_data,
                    saved_at = excluded.saved_at
            """, (
                alert.alert_id,
                alert_json,
                saved_at
            ))

            # Save metadata if provided
            if metadata is not None:

                metadata_json = json.dumps(
                    metadata,
                    default=str
                )

                cursor.execute("""
                    INSERT INTO alert_metadata (
                        alert_id,
                        metadata
                    )
                    VALUES (?, ?)

                    ON CONFLICT(alert_id)
                    DO UPDATE SET
                        metadata = excluded.metadata
                """, (
                    alert.alert_id,
                    metadata_json
                ))

            connection.commit()

    # ---------------------------------------------------------
    # LOAD ALERT
    # ---------------------------------------------------------

    @staticmethod
    def _deserialize_alert(alert_data):

        data = json.loads(alert_data)

        # Convert ISO timestamps back into datetime objects
        data["first_detected_at"] = datetime.fromisoformat(
            data["first_detected_at"]
        )

        data["last_updated_at"] = datetime.fromisoformat(
            data["last_updated_at"]
        )

        return Alert(**data)

    def get_alert(self, alert_id):
        """
        Retrieve one alert by its ID.

        Returns:
            Alert object or None
        """

        with sqlite3.connect(self.db_path) as connection:

            cursor = connection.cursor()

            cursor.execute("""
                SELECT alert_data
                FROM alerts
                WHERE alert_id = ?
            """, (alert_id,))

            row = cursor.fetchone()

        if row is None:
            return None

        return self._deserialize_alert(row[0])

    # ---------------------------------------------------------
    # LOAD ALL ALERTS
    # ---------------------------------------------------------

    def get_all_alerts(self):
        """
        Retrieve all stored alerts.

        Returns:
            List of Alert objects
        """

        with sqlite3.connect(self.db_path) as connection:

            cursor = connection.cursor()

            cursor.execute("""
                SELECT alert_data
                FROM alerts
                ORDER BY saved_at
            """)

            rows = cursor.fetchall()

        return [
            self._deserialize_alert(row[0])
            for row in rows
        ]

    # ---------------------------------------------------------
    # LOAD METADATA
    # ---------------------------------------------------------

    def get_alert_metadata(self, alert_id):
        """
        Retrieve episode metadata for an alert.

        Returns:
            Dictionary or None
        """

        with sqlite3.connect(self.db_path) as connection:

            cursor = connection.cursor()

            cursor.execute("""
                SELECT metadata
                FROM alert_metadata
                WHERE alert_id = ?
            """, (alert_id,))

            row = cursor.fetchone()

        if row is None:
            return None

        return json.loads(row[0])

    # ---------------------------------------------------------
    # LOAD ALL METADATA
    # ---------------------------------------------------------

    def get_all_metadata(self):
        """
        Retrieve metadata for all stored alerts.
        """

        with sqlite3.connect(self.db_path) as connection:

            cursor = connection.cursor()

            cursor.execute("""
                SELECT alert_id, metadata
                FROM alert_metadata
            """)

            rows = cursor.fetchall()

        return {
            alert_id: json.loads(metadata)
            for alert_id, metadata in rows
        }

    # ---------------------------------------------------------
    # DELETE ALERT
    # ---------------------------------------------------------

    def delete_alert(self, alert_id):
        """
        Delete an alert and its associated metadata.
        """

        with sqlite3.connect(self.db_path) as connection:

            cursor = connection.cursor()

            cursor.execute("""
                DELETE FROM alert_metadata
                WHERE alert_id = ?
            """, (alert_id,))

            cursor.execute("""
                DELETE FROM alerts
                WHERE alert_id = ?
            """, (alert_id,))

            connection.commit()

    # ---------------------------------------------------------
    # CLEAR ALL ALERTS
    # ---------------------------------------------------------

    def clear_all_alerts(self):
        """
        Clear all persisted alerts and associated metadata.
        Used when resetting the replay simulation.
        """
        with sqlite3.connect(self.db_path) as connection:
            cursor = connection.cursor()
            cursor.execute("DELETE FROM alert_metadata")
            cursor.execute("DELETE FROM alerts")
            connection.commit()

        return {
            "success": True,
            "message": "All alerts and metadata cleared."
        }

    # ---------------------------------------------------------
    # DATABASE STATISTICS
    # ---------------------------------------------------------

    def get_database_summary(self):

        with sqlite3.connect(self.db_path) as connection:

            cursor = connection.cursor()

            cursor.execute("""
                SELECT COUNT(*)
                FROM alerts
            """)

            total_alerts = cursor.fetchone()[0]

            cursor.execute("""
                SELECT COUNT(*)
                FROM alert_metadata
            """)

            total_metadata = cursor.fetchone()[0]

        return {
            "database_path": str(self.db_path),
            "total_alerts": total_alerts,
            "total_metadata_records": total_metadata
        }