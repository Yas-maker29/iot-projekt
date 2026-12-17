import dht
from machine import Pin

sensor = dht.DHT22(Pin(4))

sensor.measure()
temperature = sensor.temperature()
humidity = sensor.humidity()

print("Temperatur:" , temperature)
print("Luftfeuchtigkeit:" , humidity)



