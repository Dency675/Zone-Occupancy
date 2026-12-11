from storage_pi2.receiver_database import ReceiverDatabase


db = ReceiverDatabase()

# Sample processed sensor record
processed_data = {
    "device": "pi1",
    "record_id": 900001,
    "timestamp": "2026-12-11T03:30:00+00:00",
    "pir": False,
    "ir": True,
    "status": "IR_ONLY",
    "active_sensor_count": 1,
    "sensor_condition": "ONE_SENSOR_ACTIVE"
}

# Original incoming sensor message
original_data = {
    "device": "pi1",
    "record_id": 900001,
    "timestamp": "2026-12-11T03:30:00+00:00",
    "pir": False,
    "ir": True,
    "status": "IR_ONLY"
}

# Save the record
saved = db.save_processed_record(
    processed_data,
    original_data
)

print("\nRecord saved:", saved)

# Check database record count
print("Total records:", db.get_record_count())

# Display saved records
print("\n===== DATABASE RECORDS =====")

for record in db.get_all_records():
    print(record)

# Try saving the same record again
duplicate_saved = db.save_processed_record(
    processed_data,
    original_data
)

print("\nDuplicate record saved:", duplicate_saved)
print("Final record count:", db.get_record_count())
