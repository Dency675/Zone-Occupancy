from datetime import datetime, timezone


def preprocess_sensor_data(data):

    # Preserve Boolean sensor readings
    pir = data["pir"]
    ir = data["ir"]

    # Convert timestamp to UTC
    timestamp = datetime.fromisoformat(
        data["timestamp"].replace("Z", "+00:00")
    )

    timestamp = timestamp.astimezone(timezone.utc).isoformat()

    # Derive useful sensor features
    active_sensor_count = int(pir) + int(ir)

    if active_sensor_count == 0:
        sensor_condition = "NO_SENSOR_ACTIVE"

    elif active_sensor_count == 1:
        sensor_condition = "ONE_SENSOR_ACTIVE"

    else:
        sensor_condition = "BOTH_SENSORS_ACTIVE"

    # Prepare clean output
    processed_data = {
        "device": data["device"],
        "record_id": data["record_id"],
        "timestamp": timestamp,
        "pir": pir,
        "ir": ir,
        "status": data["status"],
        "active_sensor_count": active_sensor_count,
        "sensor_condition": sensor_condition
    }

    return processed_data
