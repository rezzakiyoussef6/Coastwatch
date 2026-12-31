#!/usr/bin/env python3
"""Generate the baseline GeoJSON and summary data contracts."""

import csv
import json
import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


PACKET_FIELDS = (
    "timestamp",
    "station",
    "lat",
    "lon",
    "turbidity_ntu",
    "salinity_psu",
    "ph",
    "source",
)
ALERT_FIELDS = (
    "timestamp",
    "station",
    "metric",
    "anomalous_value",
    "threshold",
    "severity",
    "qc_flag",
)
METRICS = ("turbidity_ntu", "salinity_psu", "ph")
THRESHOLDS = {
    "turbidity_ntu": (0.0, 10.0),
    "salinity_psu": (30.0, 40.0),
    "ph": (7.0, 8.5),
}


def ensure_csv(path: Path, fields: tuple[str, ...]) -> None:
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", newline="", encoding="utf-8") as stream:
            csv.writer(stream, lineterminator="\n").writerow(fields)


def read_packets(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def numeric_value(value: str | None) -> float | None:
    if value is None or value.strip() == "":
        return None
    try:
        number = float(value)
    except ValueError:
        return None
    return number if math.isfinite(number) else None


def run(root: Path) -> None:
    config_path = root / "config.json"
    config = json.loads(config_path.read_text(encoding="utf-8"))
    stations = config["stations"]
    station_ids = [station["id"] for station in stations]
    if len(station_ids) != len(set(station_ids)):
        raise ValueError("Station IDs in config.json must be unique")

    for station in stations:
        latitude = float(station["latitude"])
        longitude = float(station["longitude"])
        if not -90 <= latitude <= 90 or not -180 <= longitude <= 180:
            raise ValueError(f"Invalid WGS 84 coordinates for {station['id']}")

    packet_path = root / "data" / "sensor_packets.csv"
    alert_path = root / "data" / "alerts.csv"
    ensure_csv(packet_path, PACKET_FIELDS)
    ensure_csv(alert_path, ALERT_FIELDS)
    packets = read_packets(packet_path)

    station_by_id = {station["id"]: station for station in stations}
    station_by_name = {station["name"]: station for station in stations}
    latest: dict[str, dict[str, Any]] = {}
    valid_packet_count = 0
    for packet in packets:
        station = station_by_id.get(packet.get("station", "")) or station_by_name.get(
            packet.get("station", "")
        )
        if station is None:
            continue
        timestamp = (packet.get("timestamp") or "").strip()
        if not timestamp:
            continue
        valid_packet_count += 1
        previous = latest.get(station["id"])
        if previous is None or timestamp > previous["timestamp"]:
            latest[station["id"]] = {
                "timestamp": timestamp,
                **{metric: numeric_value(packet.get(metric)) for metric in METRICS},
            }

    features = []
    station_summaries = []
    overall_status = "SAFE"
    for station in stations:
        observation = latest.get(station["id"])
        status = "UNKNOWN"
        if observation:
            violations = []
            for metric, (low, high) in THRESHOLDS.items():
                value = observation.get(metric)
                if value is not None and not low <= value <= high:
                    violations.append(metric)
            status = "DANGER" if violations else "SAFE"
            if status == "DANGER":
                overall_status = "DANGER"
            elif status == "SAFE" and overall_status == "UNKNOWN":
                overall_status = "SAFE"
        properties = {
            "id": station["id"],
            "name": station["name"],
            "status": status,
            "coordinate_status": station.get("coordinate_status", "unverified"),
        }
        if observation:
            properties["latest_observation"] = observation
        features.append(
            {
                "type": "Feature",
                "geometry": {
                    "type": "Point",
                    "coordinates": [float(station["longitude"]), float(station["latitude"])],
                },
                "properties": properties,
            }
        )
        station_summaries.append(
            {
                "id": station["id"],
                "name": station["name"],
                "status": status,
                "latest_observation": observation,
            }
        )

    summary = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "crs": config.get("crs", "EPSG:4326"),
        "station_count": len(stations),
        "reporting_count": len(latest),
        "status": overall_status,
        "quality": {
            "valid_packet_count": valid_packet_count,
            "qartod": "not_configured",
            "dropout_rate": None,
        },
        "stations": station_summaries,
        "forecasts": {
            metric: {"p10": None, "p50": None, "p90": None} for metric in METRICS
        },
    }

    output_dir = root / "docs" / "data"
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "nbiot_stations.geojson").write_text(
        json.dumps(
            {
                "type": "FeatureCollection",
                "name": config.get("project", "CoastWatch Casablanca"),
                "features": features,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    (output_dir / "summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1])
