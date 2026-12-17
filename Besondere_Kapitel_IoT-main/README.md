# Besondere_Kapitel_IoT




Unsere Idee ist es unsreren Temperatur und Luftfeuchtigkeitssensor mit einer API vom Wetterdienst zu verbinden
und diese beiden Daten ( also API wetterdaten und die selbst gemessenenn Werte ) auf einem Display 
anzeigen zu lassen ( 1.3” OLED Display ) . WEnn die Selbstgemessene Temperatur und die Luftfeuchtigkeit bestimmte Werte 
über oder unterschreiten dann geht entweder eine Lampe an oder ein Ventilator ( wenn wir ihn vom Dozenten bekommen)





# Smart Room Monitor

**IoT Hackathon – HTW Berlin**
Kurs: *Besondere Kapitel der Informationstechnik – Building IoT Solutions with OSS* (Prof. Dr. Johannes Kristan)
Team 7: Renad Alaswad · Yasmin Bargaoui · Alice Boeddinghaus

Ein IoT-System, das Raumtemperatur und Luftfeuchtigkeit in Echtzeit erfasst, mit offiziellen DWD-Wetterdaten korreliert und bei Überhitzung automatisch reagiert (Lüfter + Komfort-LED) – live sichtbar auf einem OLED-Display und einem Grafana-Dashboard.

---

## Motivation

Hohe Raumtemperaturen sind besonders für ältere Menschen und in nicht durchgängig klimatisierten Pflegeeinrichtungen ein Risiko – Überhitzung wird oft zu spät bemerkt. Unser System misst kontinuierlich, zeigt die Werte live an und greift bei Bedarf automatisch ein, ohne dass jemand manuell reagieren muss.

## Architektur

```mermaid
flowchart LR
    subgraph Room["Room (Save Zone)"]
        DHT[DHT22 Sensor] --> ESP[ESP32 · MicroPython]
        ESP --> OLED[OLED Display]
        ESP --> FAN[Relais / Lüfter]
        ESP --> LED[Komfort-LED]
    end

    subgraph Cloud["Cloud"]
        BROKER[MQTT Broker] --> NODERED[Node-RED · Raspberry Pi]
        NODERED --> INFLUX[(InfluxDB)]
        INFLUX --> GRAFANA[Grafana Dashboard]
        DWD[DWD Wetter-API] --> NODERED
    end

    ESP -- MQTT --> BROKER
    NODERED -- MQTT --> ESP
```

Der Raum gilt als abgesicherte Zone; die Kommunikation nach außen läuft über den Gateway (Raspberry Pi/Node-RED) zum MQTT Broker.

## Features

### Teil 1 – Grundfunktion
- Live-Temperatur- und Luftfeuchtigkeitsmessung (DHT22)
- Anzeige auf lokalem OLED-Display (SH1106)
- Datenübertragung per MQTT an den Broker
- Speicherung der Messwerte in InfluxDB, Visualisierung in Grafana (Live + 7-Tage-Historie)
- Automatischer Reconnect bei WLAN-/MQTT-Verbindungsabbruch (kein Geräte-Absturz bei Sensor-Lesefehlern)
- Korrelation mit offiziellen DWD-Referenzwerten (Node-RED ruft die DWD-API ab und sendet sie zurück an den ESP32)

### Teil 2 – Erweiterung: Automation / Feedback Control Loop
- **Lüfter** schaltet automatisch bei Überhitzung (> 28 °C) und wieder aus bei < 27 °C (Hysterese, verhindert Flackern)
- **Komfort-LED** zeigt an, wenn die Raumtemperatur im angenehmen Bereich liegt (< 27 °C)
- Aktuator-Status wird ebenfalls per MQTT veröffentlicht und ist damit in Grafana nachvollziehbar

## Hardware

| Komponente | Beschreibung |
|---|---|
| ESP32 (WROOM-32) | Mikrocontroller, MicroPython |
| DHT22 | Temperatur- & Feuchtesensor |
| SH1106 OLED (128×64) | Lokale Anzeige, I²C |
| Relais-Modul | Schaltet den Lüfter (GPIO18) |
| LED | Komfortanzeige (GPIO15) |
| Raspberry Pi | Gateway, betreibt Node-RED |

## Software-Stack

| Komponente | Zweck |
|---|---|
| MicroPython | Firmware auf dem ESP32 |
| [umqtt.simple](https://github.com/micropython/micropython-lib) | MQTT-Client auf dem ESP32 |
| MQTT (Mosquitto) | Leichtgewichtiger Nachrichtentransport |
| Node-RED | Automatisierung, DWD-API-Anbindung, InfluxDB-Anbindung |
| InfluxDB | Zeitreihendatenbank |
| Grafana | Echtzeit-Visualisierung |

## MQTT-Topics

| Topic | Inhalt |
|---|---|
| `f4/bis/team7/temperature` | Lokale Temperatur (°C) |
| `f4/bis/team7/humidity` | Lokale Luftfeuchtigkeit (%) |
| `f4/bis/team7/dwd_temperature` | DWD-Referenzwerte (JSON: `temperature`, `humidity`) |
| `f4/bis/team7/fan_status` | Lüfterstatus (`ON` / `OFF`) |
| `f4/bis/team7/led_status` | LED-Status (`ON` / `OFF`) |

Broker: `broker.f4.htw-berlin.de:1883`

```

## Setup

1. **Firmware vorbereiten**: MicroPython auf den ESP32 flashen (siehe [micropython.org](https://micropython.org/download/))
2. **Dateien hochladen**: `main.py`, `fan.py`, `sh1106.py`, `simple.py` per Thonny auf den ESP32 kopieren
3. **WLAN-Zugangsdaten** in `main.py` eintragen (`ssid`, `password`)
4. **Verkabelung**:
   - DHT22: Data → GPIO4, VCC → 5V/VIN, GND → GND
   - OLED: SCL → GPIO22, SDA → GPIO21
   - Relais: Signal → GPIO18
   - LED: → GPIO15
5. **main.py ausführen** – das Gerät verbindet sich automatisch mit WLAN und MQTT Broker

## Bekannte Probleme & Lessons Learned

- **DHT22 `ETIMEDOUT`**: Behoben durch Versorgung über 5V/VIN statt 3.3V; Sensor-Lesefehler werden separat behandelt und lösen keinen Geräte-Reset mehr aus
- **Display bleibt schwarz / `AttributeError`**: `framebuf.FrameBuffer` ist ein nativer MicroPython-Typ – Vererbung erfordert `super().__init__(...)`, nicht `framebuf.FrameBuffer.__init__(self, ...)`
- **MQTT-Reconnect-Loop**: Ursache war ein falscher Broker-Hostname (`broker.f4.htw-berlin.de`, mit Bindestrich)

## Offene Punkte / Ausblick

- Verschlüsselte Kommunikation (MQTTS/TLS) zwischen Gateway und Cloud-Broker
- Manueller Override-Schalter für den Lüfter
- CO₂-Sensor-Integration
- Mobile App zur Fernsteuerung
