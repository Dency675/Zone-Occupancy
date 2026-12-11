import unittest
from time import sleep

from processing.sensor_processing import SensorProcessor


class TestSensorProcessor(unittest.TestCase):

    def setUp(self):
        self.processor = SensorProcessor(
            confirmation_time=3
        )

    def test_no_detection(self):
        result = self.processor.process(False, False)
        self.assertEqual(result, "EMPTY")

    def test_pir_only(self):
        result = self.processor.process(True, False)
        self.assertEqual(result, "PIR_ONLY")

    def test_ir_only(self):
        result = self.processor.process(False, True)
        self.assertEqual(result, "IR_ONLY")

    def test_both_detected_initially(self):
        result = self.processor.process(True, True)
        self.assertEqual(result, "BOTH_CONFIRMING")

    def test_sustained_detection(self):
        self.processor.process(True, True)

        sleep(3.1)

        result = self.processor.process(True, True)
        self.assertEqual(result, "SUSTAINED_DETECTION")

    def test_confirmation_resets_when_detection_stops(self):
        self.processor.process(True, True)

        result = self.processor.process(False, False)
        self.assertEqual(result, "EMPTY")

        result = self.processor.process(True, True)
        self.assertEqual(result, "BOTH_CONFIRMING")


if __name__ == "__main__":
    unittest.main(verbosity=2)
