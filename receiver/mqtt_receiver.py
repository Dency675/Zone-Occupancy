import json
import paho.mqtt.client as mqtt

from config.logger_config import setup_logger
from preprocessing.data_validation import validate_sensor_data
from preprocessing.data_preprocessing import preprocess_sensor_data


logger = setup_logger()


class ZoneMQTTReceiver:

    def __init__(
        self,
        broker_host="localhost",
        broker_port=1883,
        username="station01",
        password=None
    ):

        self.broker_host = broker_host
        self.broker_port = broker_port
        self.topic = "zone/pi1/sensors"
        self.connected = False

        self.client = mqtt.Client(
            mqtt.CallbackAPIVersion.VERSION2,
            client_id="zone_pi2_receiver"
        )

        self.client.username_pw_set(username, password)

        self.client.reconnect_delay_set(
            min_delay=1,
            max_delay=30
        )

        self.client.on_connect = self.on_connect
        self.client.on_disconnect = self.on_disconnect
        self.client.on_message = self.on_message

    def on_connect(
        self, client, userdata, flags, reason_code, properties
    ):

        if reason_code == 0:

            self.connected = True

            print("Environment 2 connected to MQTT broker")
            logger.info("Environment 2 connected to MQTT broker")

            client.subscribe(self.topic, qos=1)

            print(f"Subscribed to topic: {self.topic}")
            logger.info("Subscribed to MQTT topic: %s", self.topic)

        else:

            self.connected = False

            print(f"MQTT connection failed: {reason_code}")
            logger.error(
                "MQTT receiver connection failed: %s",
                reason_code
            )

    def on_disconnect(
        self, client, userdata, disconnect_flags, reason_code, properties
    ):

        self.connected = False

        print("Environment 2 disconnected from MQTT broker")

        if reason_code == 0:
            logger.info("Environment 2 disconnected normally")
        else:
            logger.warning(
                "Environment 2 unexpectedly disconnected: %s",
                reason_code
            )

    def on_message(self, client, userdata, message):

        try:

            # 1. Decode incoming MQTT message
            payload = message.payload.decode("utf-8")
            sensor_data = json.loads(payload)

            # 2. Validate incoming data
            is_valid, validation_message = validate_sensor_data(
                sensor_data
            )

            if not is_valid:

                print(
                    f"Rejected sensor message: {validation_message}"
                )

                logger.warning(
                    "Invalid sensor message rejected: %s",
                    validation_message
                )

                return

            # 3. Preprocess valid data
            processed_data = preprocess_sensor_data(sensor_data)

            # 4. Display processed data
            print("\n===== PROCESSED SENSOR DATA =====")
            print(json.dumps(processed_data, indent=4))
            print("Validation: PASSED")
            print("Preprocessing: PASSED")
            print("=================================")

            logger.info(
                "Record %s validated and preprocessed successfully",
                processed_data["record_id"]
            )

        except (UnicodeDecodeError, json.JSONDecodeError):

            print("Invalid MQTT message received")

            logger.exception(
                "Could not decode received MQTT message"
            )

        except Exception:

            print("Sensor data processing error")

            logger.exception(
                "Unexpected error while processing sensor message"
            )

    def start(self):

        print("Starting Environment 2 MQTT receiver...")

        logger.info("Starting Environment 2 MQTT receiver")

        self.client.connect(
            self.broker_host,
            self.broker_port,
            keepalive=60
        )

        self.client.loop_forever()
