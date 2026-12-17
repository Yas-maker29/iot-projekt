import time
import machine
import network
import ubinascii
import ujson
import dht
from machine import Pin, SoftI2C
import sh1106
from simple import MQTTClient   
from fan import Fan

ssid = 'Rechnernetze'
#password = '********'


mqtt_server = 'broker.f4.htw-berlin.de'
mqtt_user = None
mqtt_pass = None
client_id = ubinascii.hexlify(machine.unique_id())
topic_sub = b'notification'
topic_dwd = b'f4/bis/team7/dwd_temperature'


dwd_temperature = "..."
dwd_humidity = "..."


sensor = dht.DHT22(Pin(4))


fan = Fan(pin_number=18, on_threshold=28, off_threshold=27)
led = Pin(15, Pin.OUT)      
LED_THRESHOLD = 27
 


i2c = SoftI2C(scl=Pin(22), sda=Pin(21))
oled_width = 128
oled_height = 64
oled = sh1106.SH1106_I2C(oled_width, oled_height, i2c)
oled.fill(0)
oled.text('Smart Room Monitor', 0, 0)
oled.text('Verbinde WLAN...', 0, 20)
oled.show()


station = network.WLAN(network.STA_IF)
station.active(True)
station.connect(ssid, password)

while station.isconnected() == False:
    pass

print('WLAN verbunden')
print(station.ifconfig())

oled.fill(0)
oled.text('WLAN verbunden', 0, 0)
oled.show()



def sub_cb(topic, msg):
    global dwd_temperature, dwd_humidity
    print((topic, msg))
    if topic == b'notification' and msg == b'received':
        print('ESP received hello message')
    elif topic == topic_dwd:
        try:
            data = ujson.loads(msg.decode())
            dwd_temperature = data.get('temperature', dwd_temperature)
            dwd_humidity = data.get('humidity', dwd_humidity)
            print('DWD-Referenzwerte empfangen:', dwd_temperature, dwd_humidity)
        except Exception as e:
            print('Fehler beim Parsen der DWD-Daten:', e)



def connect_and_subscribe():
    global client_id, mqtt_server, topic_sub
    client = MQTTClient(client_id, mqtt_server, user=mqtt_user, password=mqtt_pass)
    client.set_callback(sub_cb)
    client.connect()
    client.subscribe(topic_sub)
    client.subscribe(topic_dwd)
    print('Connected to %s MQTT broker, subscribed to %s and %s' % (mqtt_server, topic_sub, topic_dwd))
    return client


def restart_and_reconnect():
    print('Failed to connect to MQTT broker. Reconnecting...')
    time.sleep(10)
    machine.reset()


try:
    client = connect_and_subscribe()
except OSError as e:
    print('Fehler beim Verbindungsaufbau:', e)
    restart_and_reconnect()


while True:
    
    try:
        client.check_msg()
    except OSError as e:
        print('MQTT-Fehler:', e)
        restart_and_reconnect()

    
    try:
        sensor.measure()
        temperature = sensor.temperature()
        humidity = sensor.humidity()
    except OSError as e:
        print('DHT22-Lesefehler (wird uebersprungen):', e)
        time.sleep(2)
        continue

    
    try:
        temp_msg = str(temperature).encode()
        humidity_msg = str(humidity).encode()

        client.publish(b"f4/bis/team7/temperature", temp_msg)
        client.publish(b"f4/bis/team7/humidity", humidity_msg)

        print("Temperatur gesendet:", temperature)
        print("Luftfeuchtigkeit gesendet:", humidity)

        
        fan.update(temperature)
        client.publish(b"f4/bis/team7/fan_status", fan.status_bytes())

        oled.fill(0)
        oled.text('Smart Room Monitor', 0, 0)
        oled.text('Temp: {} C'.format(temperature), 0, 16)
        oled.text('Hum:  {} %'.format(humidity), 0, 26)
        oled.text('DWD T:{} C'.format(dwd_temperature), 0, 42)
        oled.text('DWD H:{} %'.format(dwd_humidity), 0, 52)
        oled.text('Fan: {}'.format(fan.status_text()), 0, 34)
        oled.show()
        # ---------- LED ----------
        if temperature < LED_THRESHOLD:
            led.value(1)   # LED AN
            led_status = "ON"
        else:
            led.value(0)   # LED AUS
            led_status = "OFF"
        client.publish(b"f4/bis/team7/led_status", led_status.encode())
 
        oled.fill(0)
        oled.text('Smart Room Monitor', 0, 0)
        oled.text('Temp: {} C'.format(temperature), 0, 16)
        oled.text('Hum:  {} %'.format(humidity), 0, 26)
        oled.text('DWD T:{} C'.format(dwd_temperature), 0, 42)
        oled.text('DWD H:{} %'.format(dwd_humidity), 0, 52)
        oled.text('Fan:{} LED:{}'.format(fan.status_text(), led_status), 0, 34)
        oled.show()

        time.sleep(5)

    except OSError as e:
        print('MQTT-Fehler beim Senden:', e)
        restart_and_reconnect()
