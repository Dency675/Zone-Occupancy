from storage.database import ZoneDatabase


db = ZoneDatabase()

# Insert sample sensor records
db.save_sensor_record(
    pir=False,
    ir=False,
    status="EMPTY"
)

db.save_sensor_record(
    pir=True,
    ir=False,
    status="PIR_ONLY"
)

db.save_sensor_record(
    pir=True,
    ir=True,
    status="BOTH_CONFIRMING"
)

# Retrieve records
records = db.get_all_records()

print("\nStored sensor records:")

for record in records:
    print(record)

print(f"\nTotal records: {len(records)}")
