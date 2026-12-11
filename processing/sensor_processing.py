# 5 state - empty, pir_only, ir_only, both_confirmeing, sustained_detection
from time import monotonic


class SensorProcessor:

    def __init__(self, confirmation_time=3):

        self.confirmation_time = confirmation_time
        self.both_detected_start = None

    def process(self, motion, obstacle):

        current_time = monotonic()

        if not motion and not obstacle:

            self.both_detected_start = None

            return "EMPTY"

        elif motion and not obstacle:

            self.both_detected_start = None

            return "PIR_ONLY"

        elif not motion and obstacle:

            self.both_detected_start = None

            return "IR_ONLY"

        else:

            if self.both_detected_start is None:
                self.both_detected_start = current_time

            elapsed = (
                current_time - self.both_detected_start
            )

            if elapsed < self.confirmation_time:
                return "BOTH_CONFIRMING"

            else:
                return "SUSTAINED_DETECTION"
