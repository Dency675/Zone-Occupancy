from getpass import getpass

from receiver.mqtt_receiver import ZoneMQTTReceiver


password = getpass("Enter MQTT password: ")

receiver = ZoneMQTTReceiver(
    broker_host="localhost",
    broker_port=1883,
    username="station01",
    password=password
)

try:
    receiver.start()

except KeyboardInterrupt:
    print("\nEnvironment 2 receiver stopped")

finally:
    receiver.client.disconnect()
    receiver.client.loop_stop()
    print("MQTT receiver disconnected")
