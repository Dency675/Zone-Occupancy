#IR module detects an obstacle when its output is LOW

from gpiozero import DigitalInputDevice


class IRSensor:

    def __init__(self, pin=27):

        self.sensor = DigitalInputDevice(
            pin,
            pull_up=False
        )

    def read(self):

        # Your existing IR module is active LOW
        obstacle_detected = (self.sensor.value == 0)

        return obstacle_detected

    def close(self):
        self.sensor.close()
