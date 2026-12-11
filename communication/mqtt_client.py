import json
import time
import paho.mqtt.client as mqtt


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
        else:
            self.connected = False
            print(f"MQTT connection failed: {reason_code}")

    def on_disconnect(
        self, client, userdata, disconnect_flags, reason_code, properties
    ):
        self.connected = False
        print("Disconnected from MQTT broker")

    def connect(self):
        try:
            self.client.connect_async(
                self.broker_host,
                self.broker_port,
                keepalive=60
            )

            self.client.loop_start()

        except Exception as error:
            print(f"MQTT connection error: {error}")

    def publish_sensor_data(self, pir, ir, status):

        message = {
            "device": "pi1",
            "timestamp": time.time(),
            "pir": pir,
            "ir": ir,
            "status": status
        }

        if not self.connected:
            print("MQTT unavailable: message not published")
            return False

        try:
            result = self.client.publish(
                "zone/pi1/sensors",
                json.dumps(message),
                qos=1
            )

            if result.rc != mqtt.MQTT_ERR_SUCCESS:
                print("MQTT publish request failed")
                return False

            result.wait_for_publish(timeout=5)

            if result.is_published():
                print("Sensor data delivered to broker")
                return True

            print("MQTT delivery confirmation timed out")
            return False

        except Exception as error:
            print(f"MQTT publish error: {error}")
            return False

    def disconnect(self):
        self.client.disconnect()
        self.client.loop_stop()
        self.connected = False
