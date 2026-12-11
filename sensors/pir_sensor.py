# Reads the PIR sensor
# Remembers the last detected movement
# Keeps motion active for five seconds after the last detection

from gpiozero import MotionSensor
from time import monotonic


class PIRSensor:

    def __init__(self, pin=17, motion_timeout=5):

        self.sensor = MotionSensor(pin)
        self.motion_timeout = motion_timeout
        self.last_motion_time = 0

    def read(self):

        current_time = monotonic()

        if self.sensor.motion_detected:
            self.last_motion_time = current_time

        motion_active = (
            current_time - self.last_motion_time
            < self.motion_timeout
        )

        return motion_active

    def close(self):
        self.sensor.close()
