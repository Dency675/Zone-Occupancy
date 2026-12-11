from getpass import getpass
from time import sleep

from communication.mqtt_client import ZoneMQTTClient


password = getpass("Enter MQTT password: ")

mqtt_client = ZoneMQTTClient(password=password)

try:
    mqtt_client.connect()

    # Allow time for MQTT connection
    for _ in range(30):
        if mqtt_client.connected:
            break
        sleep(0.5)

    if mqtt_client.connected:
        success = mqtt_client.publish_sensor_data(
            pir=True,
            ir=False,
            status="PIR_ONLY"
        )

        print("Publish successful" if success else "Publish failed")
    else:
        print("Could not connect to MQTT broker")

finally:
    mqtt_client.disconnect()
