from gpiozero import TonalBuzzer
from time import monotonic


class BuzzerController:

    def __init__(self, pin=6, duration=3):

        self.buzzer = TonalBuzzer(pin)
        self.duration = duration

        self.start_time = None
        self.has_played = False

    def update(self, active):

        current_time = monotonic()

        if not active:

            self.buzzer.stop()
            self.start_time = None
            self.has_played = False

            return

        if self.start_time is None and not self.has_played:

            self.start_time = current_time
            self.buzzer.play(440)

        if self.start_time is not None:

            elapsed = current_time - self.start_time

            if elapsed >= self.duration:

                self.buzzer.stop()

                self.start_time = None
                self.has_played = True

    def close(self):

        self.buzzer.stop()
        self.buzzer.close()
