import time
import pyb
from pyb import UART

uart = UART(3, 115200, bits=8, parity=None, stop=1)

led_r = pyb.LED(1)
led_g = pyb.LED(2)
led_b = pyb.LED(3)

val = b'a'

# Cyan initially
led_r.off()
led_g.on()
led_b.on()

print("OpenMV ready")

while True:

    if uart.any():

        val = uart.read(1)

        print("RECEIVED:", val)

    if val == b'x':

        print("SUCCESS - RECEIVED X")

        led_r.off()
        led_g.off()
        led_b.on()

    time.sleep_ms(10)
