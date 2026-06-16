#!/usr/bin/env python3
"""Read Arduino temperature values from serial and publish to MQTT."""

import argparse
import re
import sys
import time

import paho.mqtt.client as mqtt
import serial
import serial.tools.list_ports

TEMPERATURE_RE = re.compile(r"([-+]?[0-9]*\.?[0-9]+)")


def parse_args():
    parser = argparse.ArgumentParser(
        description="Read temperature values from Arduino serial and publish them to MQTT."
    )
    parser.add_argument(
        "--port",
        required=False,
        help="Serial port for the Arduino (e.g. COM3 on Windows or /dev/ttyUSB0 on Linux).",
    )
    parser.add_argument(
        "--baud",
        type=int,
        default=9600,
        help="Serial baud rate (default: 9600).",
    )
    parser.add_argument(
        "--broker",
        default="157.173.101.159",
        help="MQTT broker hostname or IP (default: 157.173.101.159).",
    )
    parser.add_argument(
        "--mqtt-port",
        type=int,
        default=1883,
        help="MQTT broker port (default: 1883).",
    )
    parser.add_argument(
        "--topic",
        default="arduino/christian/temperature",
        help="MQTT topic to publish temperature values to (default: arduino/christian/temperature).",
    )
    parser.add_argument(
        "--mqtt-user",
        help="MQTT username, if required by the broker.",
    )
    parser.add_argument(
        "--mqtt-pass",
        help="MQTT password, if required by the broker.",
    )
    parser.add_argument(
        "--list-ports",
        action="store_true",
        help="List available serial ports and exit.",
    )
    return parser.parse_args()


def list_serial_ports():
    ports = serial.tools.list_ports.comports()
    if not ports:
        print("No serial ports found.")
        return
    print("Available serial ports:")
    for port in ports:
        print(f"  {port.device} - {port.description}")


def extract_temperature(line: str):
    match = TEMPERATURE_RE.search(line)
    if not match:
        return None
    try:
        return float(match.group(1))
    except ValueError:
        return None


def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print(f"Connected to MQTT broker {userdata['broker']}:{userdata['port']}")
    else:
        print(f"MQTT connect failed: rc={rc}")


def main():
    args = parse_args()

    if args.list_ports:
        list_serial_ports()
        return

    if args.port is None:
        print("Error: --port is required unless --list-ports is used.")
        list_serial_ports()
        sys.exit(1)

    mqtt_user_data = {"broker": args.broker, "port": args.mqtt_port}
    client = mqtt.Client(userdata=mqtt_user_data)
    client.on_connect = on_connect
    if args.mqtt_user:
        client.username_pw_set(args.mqtt_user, args.mqtt_pass)

    try:
        client.connect(args.broker, args.mqtt_port, keepalive=60)
    except Exception as exc:
        print(f"Unable to connect to MQTT broker: {exc}")
        sys.exit(1)

    client.loop_start()

    try:
        ser = serial.Serial(args.port, args.baud, timeout=1)
    except Exception as exc:
        print(f"Unable to open serial port {args.port}: {exc}")
        client.loop_stop()
        sys.exit(1)

    print(f"Reading from serial port {args.port} at {args.baud} baud...")
    print(f"Publishing temperatures to mqtt://{args.broker}:{args.mqtt_port}/{args.topic}")
    print("Press Ctrl+C to exit.")

    try:
        while True:
            line = ser.readline().decode(errors="ignore").strip()
            if not line:
                continue

            temperature = extract_temperature(line)
            if temperature is None:
                print(f"{time.strftime('%Y-%m-%d %H:%M:%S')}  (ignored) {line}")
                continue

            payload = f"{temperature:.1f}"
            client.publish(args.topic, payload)
            print(f"{time.strftime('%Y-%m-%d %H:%M:%S')}  temp={payload}°C  line={line}")

    except KeyboardInterrupt:
        print("Stopping...")
    finally:
        ser.close()
        client.loop_stop()
        client.disconnect()


if __name__ == "__main__":
    main()
