from preprocessing.data_preprocessing import preprocess_sensor_data


test_cases = [
    {
        "name": "EMPTY",
        "data": {
            "device": "pi1",
            "record_id": 101,
            "timestamp": "2026-12-11T03:32:34+00:00",
            "pir": False,
            "ir": False,
            "status": "EMPTY"
        },
        "expected_count": 0,
        "expected_condition": "NO_SENSOR_ACTIVE"
    },
    {
        "name": "PIR_ONLY",
        "data": {
            "device": "pi1",
            "record_id": 102,
            "timestamp": "2026-12-11T03:32:34+00:00",
            "pir": True,
            "ir": False,
            "status": "PIR_ONLY"
        },
        "expected_count": 1,
        "expected_condition": "ONE_SENSOR_ACTIVE"
    },
    {
        "name": "IR_ONLY",
        "data": {
            "device": "pi1",
            "record_id": 103,
            "timestamp": "2026-12-11T03:32:34+00:00",
            "pir": False,
            "ir": True,
            "status": "IR_ONLY"
        },
        "expected_count": 1,
        "expected_condition": "ONE_SENSOR_ACTIVE"
    },
    {
        "name": "BOTH",
        "data": {
            "device": "pi1",
            "record_id": 104,
            "timestamp": "2026-12-11T03:32:34+00:00",
            "pir": True,
            "ir": True,
            "status": "BOTH_CONFIRMING"
        },
        "expected_count": 2,
        "expected_condition": "BOTH_SENSORS_ACTIVE"
    }
]


for test in test_cases:

    result = preprocess_sensor_data(test["data"])

    assert result["active_sensor_count"] == test["expected_count"]

    assert result["sensor_condition"] == test["expected_condition"]

    assert isinstance(result["pir"], bool)
    assert isinstance(result["ir"], bool)

    print(f'{test["name"]}: PASSED')
    print(result)
    print("-" * 50)


print("All preprocessing tests passed!")
