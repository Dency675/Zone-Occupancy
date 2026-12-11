import sqlite3
import json

from pathlib import Path
from datetime import datetime, timezone


PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"

DATABASE_PATH = DATA_DIR / "environment2.db"


class ReceiverDatabase:

    def __init__(self):

        DATA_DIR.mkdir(parents=True, exist_ok=True)

        self.create_table()

    def get_connection(self):

        return sqlite3.connect(DATABASE_PATH)

    def create_table(self):

        with self.get_connection() as connection:

            connection.execute("""
                CREATE TABLE IF NOT EXISTS processed_records (

                    id INTEGER PRIMARY KEY AUTOINCREMENT,

                    source_record_id INTEGER NOT NULL UNIQUE,

                    device TEXT NOT NULL,

                    source_timestamp TEXT NOT NULL,

                    received_timestamp TEXT NOT NULL,

                    pir INTEGER NOT NULL,

                    ir INTEGER NOT NULL,

                    detection_status TEXT NOT NULL,

                    active_sensor_count INTEGER NOT NULL,

                    sensor_condition TEXT NOT NULL,

                    original_message TEXT NOT NULL
                )
            """)

        print("Environment 2 database and table ready")

    def save_processed_record(self, data, original_data):

        received_timestamp = datetime.now(
            timezone.utc
        ).isoformat()

        original_message = json.dumps(original_data)

        with self.get_connection() as connection:

            cursor = connection.execute("""
                INSERT OR IGNORE INTO processed_records (

                    source_record_id,
                    device,
                    source_timestamp,
                    received_timestamp,
                    pir,
                    ir,
                    detection_status,
                    active_sensor_count,
                    sensor_condition,
                    original_message

                )

                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)

            """, (

                data["record_id"],
                data["device"],
                data["timestamp"],
                received_timestamp,
                int(data["pir"]),
                int(data["ir"]),
                data["status"],
                data["active_sensor_count"],
                data["sensor_condition"],
                original_message

            ))

            return cursor.rowcount == 1

    def get_all_records(self):

        with self.get_connection() as connection:

            cursor = connection.execute("""
                SELECT *
                FROM processed_records
                ORDER BY id
            """)

            return cursor.fetchall()

    def get_record_count(self):

        with self.get_connection() as connection:

            cursor = connection.execute("""
                SELECT COUNT(*)
                FROM processed_records
            """)

            return cursor.fetchone()[0]
