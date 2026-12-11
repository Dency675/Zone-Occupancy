from time import sleep

from sensors.pir_sensor import PIRSensor
from sensors.ir_sensor import IRSensor

from processing.sensor_processing import SensorProcessor

from hardware.rgb_led import RGBController
from hardware.buzzer import BuzzerController
from hardware.oled import OLEDController

# 1. INITIALISE COMPONENTS

pir = PIRSensor(pin=17, motion_timeout=5)
ir = IRSensor(pin=27)

processor = SensorProcessor(confirmation_time=3)

rgb = RGBController()
buzzer = BuzzerController(pin=6, duration=3)
oled = OLEDController()


previous_status = None

print("ZONE OCCUPANCY SYSTEM STARTED")

# 2. MAIN PROGRAM

try:

    oled.update("EMPTY")
    rgb.set_status("EMPTY")

    while True:

        # Read sensors
        motion = pir.read()
        obstacle = ir.read()

        # Process sensor readings
        status = processor.process(
            motion,
            obstacle
        )

        # Update LED
        rgb.set_status(status)

        # Update buzzer
        both_detecting = status in (
            "BOTH_CONFIRMING",
            "SUSTAINED_DETECTION"
        )

        buzzer.update(both_detecting)

        # Update OLED and terminal
        if status != previous_status:

            print(
                f"Status: {status} | "
                f"PIR: {motion} | IR: {obstacle}"
            )

            oled.update(status)

            previous_status = status

        sleep(0.1)


except KeyboardInterrupt:

    print("\nSystem stopped by user")


finally:

    print("Cleaning up hardware...")

    rgb.close()
    buzzer.close()
    oled.close()

    pir.close()
    ir.close()

    print("All components released")
