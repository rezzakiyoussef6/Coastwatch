#!/usr/bin/env python3
"""Subscribe to Mosquitto and append valid station payloads to the CSV contract."""

import argparse
import csv
import json
import os
import signal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKET_FIELDS = (
    "timestamp", "station", "lat", "lon", "turbidity_ntu",
    "salinity_psu", "ph", "source",
)


def load_dotenv(path: Path) -> None:
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip("'\""))


def ensure_csv(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        with path.open("w", newline="", encoding="utf-8") as stream:
            csv.DictWriter(
                stream, fieldnames=PACKET_FIELDS, lineterminator="\n"
            ).writeheader()


def station_payload(message_payload: bytes) -> dict[str, str] | None:
    try:
        payload = json.loads(message_payload.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None

    station = payload.get("station")
    if not station:
        return None
    timestamp = payload.get("timestamp")
    if not timestamp:
        return None

    row = {field: "" for field in PACKET_FIELDS}
    row.update({
        "timestamp": str(timestamp),
        "station": str(station),
        "lat": str(payload.get("lat", payload.get("latitude", ""))),
        "lon": str(payload.get("lon", payload.get("longitude", ""))),
        "turbidity_ntu": str(payload.get("turbidity_ntu", payload.get("turbidity", ""))),
        "salinity_psu": str(payload.get("salinity_psu", payload.get("salinity", ""))),
        "ph": str(payload.get("ph", "")),
        "source": str(payload.get("source", "mqtt")),
    })
    return row


def main() -> int:
    load_dotenv(ROOT / ".env")
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default=os.getenv("MQTT_HOST", "localhost"))
    parser.add_argument("--port", type=int, default=int(os.getenv("MQTT_PORT", "1883")))
    parser.add_argument("--topic", default=os.getenv("MQTT_TOPIC", "coastwatch/stations/+"))
    args = parser.parse_args()

    packet_path = ROOT / "data" / "sensor_packets.csv"
    ensure_csv(packet_path)

    try:
        from paho.mqtt import client as mqtt
    except ImportError as exc:
        raise SystemExit("paho-mqtt is required: conda install paho-mqtt") from exc

    def on_message(client, userdata, message):
        row = station_payload(message.payload)
        if row is None:
            return
        with packet_path.open("a", newline="", encoding="utf-8") as stream:
            csv.DictWriter(
                stream, fieldnames=PACKET_FIELDS, lineterminator="\n"
            ).writerow(row)

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.on_message = on_message
    client.connect(args.host, args.port, keepalive=60)
    client.subscribe(args.topic, qos=1)
    client.loop_start()

    def stop(signum, frame):
        client.loop_stop()
        client.disconnect()
        raise SystemExit(0)

    signal.signal(signal.SIGINT, stop)
    signal.signal(signal.SIGTERM, stop)
    signal.pause()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
