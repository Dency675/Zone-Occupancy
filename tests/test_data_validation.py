from preprocessing.data_validation import validate_sensor_data


# Test 1: Valid sensor message
valid_data = {
    "device": "pi1",
    "record_id": 101,
    "timestamp": "2026-12-11T03:32:34.755035+00:00",
    "pir": True,
    "ir": False,
    "status": "PIR_ONLY"
}


# Test 2: Invalid PIR value
invalid_data = {
    "device": "pi1",
    "record_id": 102,
    "timestamp": "2026-12-11T03:32:34+00:00",
    "pir": "YES",
    "ir": False,
    "status": "PIR_ONLY"
}


# Test 3: Missing field
missing_data = {
    "device": "pi1",
    "record_id": 103,
    "timestamp": "2026-12-11T03:32:34+00:00",
    "pir": False,
    "ir": False
}


tests = [
    ("Valid message", valid_data),
    ("Invalid PIR value", invalid_data),
    ("Missing field", missing_data)
]


for name, data in tests:

    is_valid, message = validate_sensor_data(data)

    print(f"{name}: {is_valid} - {message}")
