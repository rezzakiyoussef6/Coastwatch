#!/usr/bin/env python3
"""Simulate the five coastal buoys and publish TLS MQTT messages to Huawei IoTDA."""

import argparse
import json
import os
import random
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_dotenv(path: Path) -> None:
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip("'\""))


def station_config() -> list[dict]:
    return json.loads((ROOT / "config.json").read_text(encoding="utf-8"))["stations"]


def main() -> int:
    load_dotenv(ROOT / ".env")
    parser = argparse.ArgumentParser()
    parser.add_argument("--interval", type=float, default=30.0)
    parser.add_argument("--once", action="store_true")
    args = parser.parse_args()

    endpoint = os.getenv("HUAWEI_IOTDA_ENDPOINT")
    device_id = os.getenv("HUAWEI_IOTDA_DEVICE_ID")
    secret = os.getenv("HUAWEI_IOTDA_DEVICE_SECRET")
    if not all((endpoint, device_id, secret)):
        raise SystemExit(
            "Set HUAWEI_IOTDA_ENDPOINT, HUAWEI_IOTDA_DEVICE_ID, "
            "and HUAWEI_IOTDA_DEVICE_SECRET in .env"
        )

    try:
        from huaweicloud_iot_device_sdk_python.device.iot_device import IOTDevice
    except ImportError as exc:
        raise SystemExit(
            "huaweicloud-iot-device-sdk-python is required for this bridge"
        ) from exc

    device = IOTDevice(endpoint=endpoint, device_id=device_id, secret=secret)
    device.connect()

    def publish() -> None:
        for station in station_config():
            payload = {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "station": station["id"],
                "lat": station["latitude"],
                "lon": station["longitude"],
                "turbidity_ntu": round(random.uniform(1.0, 18.0), 3),
                "salinity_psu": round(random.uniform(34.0, 38.0), 3),
                "ph": round(random.uniform(7.2, 8.4), 3),
                "source": "huawei-simulator",
            }
            device.publish_message(
                topic=f"$oc/devices/{device_id}/sys/messages/up",
                payload=json.dumps(payload),
                qos=1,
            )

    if args.once:
        publish()
    else:
        while True:
            publish()
            time.sleep(args.interval)
    device.disconnect()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
