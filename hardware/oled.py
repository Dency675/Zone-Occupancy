from luma.core.interface.serial import i2c
from luma.core.render import canvas
from luma.oled.device import ssd1306


class OLEDController:

    def __init__(self):

        serial = i2c(port=1, address=0x3C)

        self.device = ssd1306(
            serial,
            width=128,
            height=64
        )

    def update(self, status):

        messages = {
            "EMPTY": ("STATUS: SAFE", "No detection"),

            "PIR_ONLY": ("PIR DETECTED", "Human motion"),

            "IR_ONLY": ("IR DETECTED", "Object detected"),

            "BOTH_CONFIRMING": ("BOTH DETECTED", "Confirming..."),

            "SUSTAINED_DETECTION": ("WARNING!", "Sustained alert")
        }

        line1, line2 = messages.get(
            status,
            ("UNKNOWN", "Check sensors")
        )

        with canvas(self.device) as draw:

            draw.text(
                (5, 3),
                "ZONE OCCUPANCY",
                fill="white"
            )

            draw.line(
                (0, 17, 127, 17),
                fill="white"
            )

            draw.text(
                (5, 25),
                line1,
                fill="white"
            )

            draw.text(
                (5, 43),
                line2,
                fill="white"
            )

    def clear(self):

        self.device.clear()

    def close(self):

        self.device.clear()
