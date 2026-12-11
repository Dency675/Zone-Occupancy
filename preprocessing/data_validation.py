from datetime import datetime


VALID_STATUSES = {
    "EMPTY",
    "PIR_ONLY",
    "IR_ONLY",
    "BOTH_CONFIRMING",
    "SUSTAINED_DETECTION"
}


def validate_sensor_data(data):

    # Check message format
    if not isinstance(data, dict):
        return False, "Message must be a JSON object"

    # Check required fields
    required_fields = {
        "device",
        "record_id",
        "timestamp",
        "pir",
        "ir",
        "status"
    }

    missing_fields = required_fields - data.keys()

    if missing_fields:
        return False, f"Missing fields: {missing_fields}"

    # Check device
    if data["device"] != "pi1":
        return False, "Invalid device identifier"

    # Check record ID
    if (
        isinstance(data["record_id"], bool)
        or not isinstance(data["record_id"], int)
        or data["record_id"] <= 0
    ):
        return False, "Record ID must be a positive integer"

    # Check timestamp
    if not isinstance(data["timestamp"], str):
        return False, "Timestamp must be a string"

    try:
        timestamp = datetime.fromisoformat(
            data["timestamp"].replace("Z", "+00:00")
        )

        if timestamp.tzinfo is None:
            return False, "Timestamp must include timezone information"

    except ValueError:
        return False, "Invalid timestamp format"

    # Check sensor values
    if not isinstance(data["pir"], bool):
        return False, "PIR value must be boolean"

    if not isinstance(data["ir"], bool):
        return False, "IR value must be boolean"

    # Check detection status
    if data["status"] not in VALID_STATUSES:
        return False, "Invalid detection status"

    return True, "Sensor data is valid"
