from time import sleep, monotonic
from getpass import getpass

from sensors.pir_sensor import PIRSensor
from sensors.ir_sensor import IRSensor
from processing.sensor_processing import SensorProcessor

from hardware.rgb_led import RGBController
from hardware.buzzer import BuzzerController
from hardware.oled import OLEDController

from communication.mqtt_client import ZoneMQTTClient
from storage.database import ZoneDatabase

from config.logger_config import setup_logger


# 1. LOGGING SETUP

logger = setup_logger()


# 2. DATABASE SETUP

database = ZoneDatabase()

logger.info("Database initialised successfully")


# 3. MQTT CONFIGURATION

mqtt_password = getpass("Enter MQTT password: ")

mqtt_client = ZoneMQTTClient(
    broker_host="localhost",
    broker_port=1883,
    username="station01",
    password=mqtt_password
)


# 4. HARDWARE SETUP

pir = PIRSensor(pin=17, motion_timeout=5)
ir = IRSensor(pin=27)

processor = SensorProcessor(confirmation_time=3)

rgb = RGBController()
buzzer = BuzzerController(pin=6, duration=3)
oled = OLEDController()


# 5. SYSTEM VARIABLES

previous_status = None
last_record_time = 0

last_retry_time = 0
retry_interval = 10

print("ZONE OCCUPANCY SYSTEM STARTED")
logger.info("Zone occupancy system started")


try:

    # Start MQTT communication
    mqtt_client.connect()

    # Allow time for initial connection
    for _ in range(10):
        if mqtt_client.connected:
            break
        sleep(0.5)

    if mqtt_client.connected:
        print("MQTT communication ready")
        logger.info("MQTT communication ready")

    else:
        print("MQTT unavailable. Offline storage enabled.")
        logger.warning(
            "MQTT unavailable at startup. Offline storage enabled"
        )

    oled.update("EMPTY")
    rgb.set_status("EMPTY")


    # 6. MAIN LOOP

    while True:

        # Read sensors
        motion = pir.read()
        obstacle = ir.read()

        # Process sensor readings
        status = processor.process(motion, obstacle)

        # Update LED
        rgb.set_status(status)

        # Update buzzer
        both_detecting = status in (
            "BOTH_CONFIRMING",
            "SUSTAINED_DETECTION"
        )

        buzzer.update(both_detecting)

        # Log and display status changes
        if status != previous_status:

            print(
                f"Status: {status} | "
                f"PIR: {motion} | IR: {obstacle}"
            )

            logger.info(
                "Sensor status changed: %s | PIR: %s | IR: %s",
                status,
                motion,
                obstacle
            )

            oled.update(status)


        # 7. SAVE SENSOR RECORD LOCALLY

        current_time = monotonic()

        # Save on status change or every 5 seconds
        if (
            status != previous_status
            or current_time - last_record_time >= 5
        ):

            try:

                record_id = database.save_sensor_record(
                    pir=motion,
                    ir=obstacle,
                    status=status
                )

                print(f"Sensor record {record_id} saved locally")

                logger.info(
                    "Sensor record %s saved to local database: %s",
                    record_id,
                    status
                )

                # Retrieve the saved record
                record = database.get_record(record_id)

                # Publish saved record if MQTT is available
                if mqtt_client.connected and record:

                    delivered = mqtt_client.publish_sensor_record(
                        record
                    )

                    if delivered:

                        database.update_mqtt_status(
                            record_id,
                            "SENT"
                        )

                        logger.info(
                            "Database record %s marked as SENT",
                            record_id
                        )

                    else:

                        print(f"Record {record_id} remains PENDING")

                        logger.warning(
                            "Record %s remains PENDING for later delivery",
                            record_id
                        )

                else:

                    print(
                        f"Record {record_id} stored for later delivery"
                    )

                    logger.info(
                        "Record %s stored locally and awaiting MQTT delivery",
                        record_id
                    )

            except Exception:

                print("Local database error")

                logger.exception(
                    "Error while saving or retrieving sensor record"
                )

            last_record_time = current_time


        # 8. RETRY PENDING MQTT RECORDS

        if (
            mqtt_client.connected
            and current_time - last_retry_time >= retry_interval
        ):

            try:

                pending_records = database.get_pending_records(
                    limit=100
                )

                if pending_records:

                    print(
                        f"Retrying {len(pending_records)} pending records"
                    )

                    logger.info(
                        "Retrying %s pending MQTT records",
                        len(pending_records)
                    )

                for record in pending_records:

                    # Stop attempting if MQTT disconnects
                    if not mqtt_client.connected:
                        break

                    record_id = record[0]

                    delivered = mqtt_client.publish_sensor_record(
                        record
                    )

                    if delivered:

                        database.update_mqtt_status(
                            record_id,
                            "SENT"
                        )

                        logger.info(
                            "Pending record %s successfully delivered and marked SENT",
                            record_id
                        )

                    else:

                        print(
                            f"Record {record_id} remains PENDING"
                        )

                        logger.warning(
                            "Retry failed for record %s; it remains PENDING",
                            record_id
                        )

                        break

            except Exception:

                print("Pending record retry error")

                logger.exception(
                    "Error while retrying pending MQTT records"
                )

            last_retry_time = current_time


        previous_status = status

        sleep(0.1)


except KeyboardInterrupt:

    print("\nSystem stopped by user")

    logger.info("System stopped by user")


except Exception:

    print("Unexpected system error")

    logger.exception("Unexpected error in main system loop")


finally:

    print("Releasing hardware and MQTT connections...")

    logger.info("System shutdown started")

    try:
        mqtt_client.disconnect()
    except Exception:
        logger.exception("Error while disconnecting MQTT client")

    for component_name, component in (
        ("RGB controller", rgb),
        ("Buzzer controller", buzzer),
        ("OLED controller", oled),
        ("PIR sensor", pir),
        ("IR sensor", ir)
    ):

        try:
            component.close()
            logger.info("%s released successfully", component_name)

        except Exception:
            logger.exception("Error releasing %s", component_name)

    logger.info("Zone occupancy system stopped")

    print("All components released")
