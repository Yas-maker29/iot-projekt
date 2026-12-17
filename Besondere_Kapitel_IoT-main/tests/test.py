

from machine import Pin, I2C
import sh1106

i2c = I2C(
    0,
    scl=Pin(22),
    sda=Pin(21)
)

print("I2C:", i2c.scan())

oled = sh1106.SH1106_I2C(
    128,
    64,
    i2c,
    0x3C
)

oled.fill(0)

oled.text("TEAM 7", 0, 0)
oled.text("OLED TEST", 0, 15)
oled.text("Temperatur:", 0, 35)
oled.text("26.9 C", 0, 48)

oled.show()
