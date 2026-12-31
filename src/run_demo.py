#!/usr/bin/env python3
"""Create deterministic prototype telemetry and generate every core contract."""

import csv
import math
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

try:
    from src.run_pipeline import run as run_pipeline
    from src.run_qaqc import run as run_qaqc
    from src.build_gis_plume import run as run_gis
    from src.run_forecast import run as run_forecast
except ModuleNotFoundError:
    from run_pipeline import run as run_pipeline
    from run_qaqc import run as run_qaqc
    from build_gis_plume import run as run_gis
    from run_forecast import run as run_forecast


ROOT = Path(__file__).resolve().parents[1]
PACKET_FIELDS = (
    "timestamp", "station", "lat", "lon", "turbidity_ntu",
    "salinity_psu", "ph", "source",
)


def seed_demo_data(path: Path, station_config: dict) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        with path.open(newline="", encoding="utf-8") as stream:
            if sum(1 for _ in csv.DictReader(stream)) > 0:
                return 0

    stations = station_config["stations"]
    random.seed(2026)
    now = datetime.now(timezone.utc).replace(second=0, microsecond=0)
    station_bias = {
        "zenata": (5.8, 35.8, 7.9),
        "dar-bouazza": (3.9, 36.1, 8.0),
        "el-maleh-mouth": (8.7, 35.2, 7.6),
        "hassar-mouth": (12.4, 35.0, 7.4),
        "nfifikh-mouth": (6.9, 35.6, 7.8),
    }
    count = 0
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=PACKET_FIELDS, lineterminator="\n")
        writer.writeheader()
        for station in stations:
            turbidity, salinity, ph = station_bias.get(
                station["id"], (5.0, 35.5, 7.8)
            )
            for hour in range(24, -1, -1):
                timestamp = now - timedelta(hours=hour)
                sample_turbidity = turbidity + random.uniform(-1.2, 1.2)
                sample_salinity = salinity + random.uniform(-0.35, 0.35)
                sample_ph = ph + random.uniform(-0.08, 0.08)
                if station["id"] == "hassar-mouth" and hour == 2:
                    sample_turbidity = 18.5
                writer.writerow({
                    "timestamp": timestamp.isoformat(),
                    "station": station["id"],
                    "lat": station["latitude"],
                    "lon": station["longitude"],
                    "turbidity_ntu": f"{sample_turbidity:.3f}",
                    "salinity_psu": f"{sample_salinity:.3f}",
                    "ph": f"{sample_ph:.3f}",
                    "source": "prototype-demo",
                })
                count += 1
    return count


def main() -> int:
    import json

    station_config = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
    seeded = seed_demo_data(ROOT / "data" / "sensor_packets.csv", station_config)
    run_pipeline(ROOT)
    run_qaqc(ROOT)
    run_gis(ROOT)
    run_forecast(ROOT)
    print(
        f"Prototype ready: seeded {seeded} rows"
        if seeded
        else "Prototype ready: used existing sensor_packets.csv"
    )
    print("Preview: python -m http.server 8000 --directory docs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
