import json
import time
import paho.mqtt.client as mqtt

from config.logger_config import setup_logger


logger = setup_logger()


class ZoneMQTTClient:

    def __init__(
        self,
        broker_host="localhost",
        broker_port=1883,
        username="station01",
        password=None
    ):

        self.broker_host = broker_host
        self.broker_port = broker_port

        self.connected = False

        self.client = mqtt.Client(
            mqtt.CallbackAPIVersion.VERSION2,
            client_id="zone_pi1"
        )

        self.client.username_pw_set(username, password)

        self.client.reconnect_delay_set(
            min_delay=1,
            max_delay=30
        )

        self.client.max_queued_messages_set(100)

        self.client.on_connect = self.on_connect
        self.client.on_disconnect = self.on_disconnect

    def on_connect(self, client, userdata, flags, reason_code, properties):

        if reason_code == 0:

            self.connected = True

            print("Connected to MQTT broker")
            logger.info("Connected to MQTT broker at %s:%s",
                        self.broker_host, self.broker_port)

        else:

            self.connected = False

            print(f"MQTT connection failed: {reason_code}")
            logger.error("MQTT connection failed: %s", reason_code)

    def on_disconnect(
        self, client, userdata, disconnect_flags, reason_code, properties
    ):

        self.connected = False

        print("Disconnected from MQTT broker")

        if reason_code == 0:
            logger.info("Disconnected from MQTT broker normally")
        else:
            logger.warning(
                "Unexpected MQTT disconnection: %s", reason_code
            )

    def connect(self):

        try:

            logger.info("Starting MQTT connection")

            self.client.connect_async(
                self.broker_host,
                self.broker_port,
                keepalive=60
            )

            self.client.loop_start()

        except Exception as error:

            print(f"MQTT connection error: {error}")
            logger.exception("MQTT connection error")

    def publish_sensor_record(self, record):

        if not self.connected:

            print("MQTT unavailable: record remains pending")
            logger.warning("MQTT unavailable: record remains pending")

            return False

        try:

            record_id, timestamp, pir, ir, status = record

            message = {
                "device": "pi1",
                "record_id": record_id,
                "timestamp": timestamp,
                "pir": bool(pir),
                "ir": bool(ir),
                "status": status
            }

            result = self.client.publish(
                "zone/pi1/sensors",
                json.dumps(message),
                qos=1
            )

            if result.rc != mqtt.MQTT_ERR_SUCCESS:

                print("MQTT publish request failed")
                logger.error(
                    "MQTT publish request failed for record %s",
                    record_id
                )

                return False

            result.wait_for_publish(timeout=5)

            if result.is_published():

                print(f"Record {record_id} delivered to broker")
                logger.info(
                    "Record %s successfully delivered to MQTT broker",
                    record_id
                )

                return True

            print(f"Record {record_id}: delivery confirmation timed out")
            logger.warning(
                "MQTT delivery confirmation timed out for record %s",
                record_id
            )

            return False

        except Exception:

            print("MQTT publish error")
            logger.exception("MQTT publish error")

            return False

    # Retain the original publishing method for compatibility.

    def publish_sensor_data(self, pir, ir, status):

        timestamp = time.time()

        message = {
            "device": "pi1",
            "timestamp": timestamp,
            "pir": pir,
            "ir": ir,
            "status": status
        }

        if not self.connected:

            print("MQTT unavailable: message not published")
            logger.warning("MQTT message not published: broker unavailable")

            return False

        try:

            result = self.client.publish(
                "zone/pi1/sensors",
                json.dumps(message),
                qos=1
            )

            if result.rc != mqtt.MQTT_ERR_SUCCESS:

                logger.error("MQTT publish request failed")

                return False

            result.wait_for_publish(timeout=5)

            if result.is_published():

                logger.info("Sensor data successfully delivered to MQTT broker")
                return True

            logger.warning("Sensor data delivery confirmation timed out")

            return False

        except Exception:

            print("MQTT publish error")
            logger.exception("MQTT publish error")

            return False

    def disconnect(self):

        logger.info("Stopping MQTT client")

        try:
            self.client.disconnect()
            self.client.loop_stop()

        except Exception:
            logger.exception("Error while disconnecting MQTT client")

        finally:
            self.connected = False
