# Arduino Temperature MQTT Bridge

This folder contains an Arduino sketch and a PC-side Python bridge for reading temperature values from the Arduino serial port and publishing them to an MQTT broker.

## Files

- `temperatureReading.ino` - Arduino sketch that reads DHT11 temperature and prints it on the serial monitor.
- `serial_to_mqtt.py` - Python program that reads serial data, displays it live, and publishes temperature values to MQTT.
- `requirements.txt` - Python dependencies.

## Setup

1. Upload `temperatureReading.ino` to your Arduino.
2. Install Python dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Find your serial port, for example `COM3` on Windows or `/dev/ttyUSB0` on Linux.

   ```bash
   python serial_to_mqtt.py --list-ports
   ```

4. Run the bridge:

   ```bash
   python serial_to_mqtt.py --port COM3
   ```

   Replace `COM3` with the correct port.

## MQTT Broker

- Host: `157.173.101.159`
- Port: `1883`
- Username: `user261`
- Password: `Z!M7Q@K2`
- Topic: `arduino/christian/temperature`

## HTML Dashboard

A simple HTML page is included at `mqtt_dashboard.html`.

1. Open `mqtt_dashboard.html` in a browser.
2. The broker settings are pre-filled. Simply click **Connect and subscribe**.
3. The page will display the latest temperature and a message history.

> Note: The MQTT broker must support MQTT over WebSocket for this page to work.

## Notes

The Python program expects the Arduino serial output to contain a numeric temperature value, for example:

- `Temperature: 24.6 °C`
- `Temperature: 24.6 C`

If the serial output does not contain a numeric value, it will be ignored.
