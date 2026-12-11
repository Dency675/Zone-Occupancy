from gpiozero import LED


class RGBController:

    def __init__(self):

        self.red = LED(26)
        self.green = LED(19)
        self.blue = LED(13)

    def set_status(self, status):

        # First switch off all colours
        self.off()

        if status == "EMPTY":
            self.green.on()

        elif status == "PIR_ONLY":
            self.blue.on()

        elif status == "IR_ONLY":
            self.red.on()
            self.green.on()

        elif status == "BOTH_CONFIRMING":
            # White
            self.red.on()
            self.green.on()
            self.blue.on()

        elif status == "SUSTAINED_DETECTION":
            # Red warning
            self.red.on()

    def off(self):

        self.red.off()
        self.green.off()
        self.blue.off()

    def close(self):

        self.off()

        self.red.close()
        self.green.close()
        self.blue.close()
