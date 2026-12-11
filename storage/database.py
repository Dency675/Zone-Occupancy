import sqlite3
from pathlib import Path
from datetime import datetime, timezone


# Project paths
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"
DATABASE_PATH = DATA_DIR / "zone_occupancy.db"


class ZoneDatabase:

    def __init__(self):
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        self.create_table()

    def get_connection(self):
        return sqlite3.connect(DATABASE_PATH)

    def create_table(self):

        with self.get_connection() as connection:

            connection.execute("""
                CREATE TABLE IF NOT EXISTS sensor_records (

                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    pir INTEGER NOT NULL,
                    ir INTEGER NOT NULL,
                    detection_status TEXT NOT NULL,
                    mqtt_status TEXT DEFAULT 'PENDING'
                )
            """)

        print("Database and sensor_records table ready")

    def save_sensor_record(self, pir, ir, status):

        timestamp = datetime.now(timezone.utc).isoformat()

        with self.get_connection() as connection:

            cursor = connection.execute("""
                INSERT INTO sensor_records
                (timestamp, pir, ir, detection_status, mqtt_status)
                VALUES (?, ?, ?, ?, 'PENDING')
            """, (
                timestamp,
                int(bool(pir)),
                int(bool(ir)),
                status
            ))

            record_id = cursor.lastrowid

        return record_id

    def get_record(self, record_id):

        with self.get_connection() as connection:

            cursor = connection.execute("""
                SELECT id, timestamp, pir, ir, detection_status
                FROM sensor_records
                WHERE id = ?
            """, (record_id,))

            return cursor.fetchone()

    def get_pending_records(self, limit=100):

        with self.get_connection() as connection:

            cursor = connection.execute("""
                SELECT id, timestamp, pir, ir, detection_status
                FROM sensor_records
                WHERE mqtt_status = 'PENDING'
                ORDER BY id
                LIMIT ?
            """, (limit,))

            return cursor.fetchall()

    def update_mqtt_status(self, record_id, mqtt_status):

        with self.get_connection() as connection:

            connection.execute("""
                UPDATE sensor_records
                SET mqtt_status = ?
                WHERE id = ?
            """, (mqtt_status, record_id))

    def get_all_records(self):

        with self.get_connection() as connection:

            cursor = connection.execute("""
                SELECT * FROM sensor_records
                ORDER BY id
            """)

            return cursor.fetchall()
