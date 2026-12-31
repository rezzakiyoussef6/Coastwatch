#!/usr/bin/env python3
"""Export the WGS84 station layer and an optional Kriging turbidity raster."""

import csv
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def finite_float(value):
    try:
        number = float(value)
        return number if math.isfinite(number) else None
    except (TypeError, ValueError):
        return None


def run(root: Path = ROOT) -> dict:
    import json

    config = json.loads((root / "config.json").read_text(encoding="utf-8"))
    packet_path = root / "data" / "sensor_packets.csv"
    packets = []
    if packet_path.exists():
        with packet_path.open(newline="", encoding="utf-8") as stream:
            packets = list(csv.DictReader(stream))

    latest = {}
    for packet in packets:
        station = packet.get("station", "")
        timestamp = packet.get("timestamp", "")
        if timestamp > latest.get(station, {}).get("timestamp", ""):
            latest[station] = packet

    features = []
    points = []
    values = []
    for station in config["stations"]:
        observation = latest.get(station["id"])
        longitude = float(station["longitude"])
        latitude = float(station["latitude"])
        turbidity = finite_float(
            observation.get("turbidity_ntu") if observation else None
        )
        if turbidity is not None:
            points.append((longitude, latitude))
            values.append(turbidity)
        features.append({
            "type": "Feature",
            "geometry": {
                "type": "Point",
                "coordinates": [longitude, latitude],
            },
            "properties": {
                "id": station["id"],
                "name": station["name"],
                "turbidity_ntu": turbidity,
                "qc_flag": observation.get("qc_flag", "PASS") if observation else "NO_DATA",
            },
        })

    output_dir = root / "docs" / "data"
    output_dir.mkdir(parents=True, exist_ok=True)
    geojson_path = output_dir / "nbiot_stations.geojson"
    collection = {
        "type": "FeatureCollection",
        "crs": {"type": "name", "properties": {"name": "EPSG:4326"}},
        "features": features,
    }
    try:
        import geopandas as gpd
        from shapely.geometry import Point

        frame = gpd.GeoDataFrame(
            [feature["properties"] for feature in features],
            geometry=[
                Point(*feature["geometry"]["coordinates"])
                for feature in features
            ],
            crs="EPSG:4326",
        )
        frame.to_file(geojson_path, driver="GeoJSON")
        serialized = json.loads(frame.to_json())
        serialized["crs"] = {
            "type": "name",
            "properties": {"name": "EPSG:4326"},
        }
        geojson_path.write_text(
            json.dumps(serialized, indent=2) + "\n", encoding="utf-8"
        )
    except Exception:
        geojson_path.write_text(
            json.dumps(collection, indent=2) + "\n", encoding="utf-8"
        )

    tif_path = output_dir / "turbidity_plume.tif"
    raster_created = False
    if len(points) >= 3:
        try:
            import numpy as np
            from pykrige.ok import OrdinaryKriging
            from rasterio.transform import from_bounds
            import rasterio

            longitudes = np.asarray([point[0] for point in points])
            latitudes = np.asarray([point[1] for point in points])
            grid_x = np.linspace(longitudes.min(), longitudes.max(), 100)
            grid_y = np.linspace(latitudes.min(), latitudes.max(), 100)
            grid_xx, grid_yy = np.meshgrid(grid_x, grid_y)
            kriging = OrdinaryKriging(
                longitudes, latitudes, np.asarray(values),
                variogram_model="spherical",
                verbose=False,
                enable_plotting=False,
            )
            grid_z, _ = kriging.execute("grid", grid_x, grid_y)
            transform = from_bounds(
                float(grid_x.min()), float(grid_y.min()),
                float(grid_x.max()), float(grid_y.max()),
                grid_z.shape[1], grid_z.shape[0],
            )
            with rasterio.open(
                tif_path, "w", driver="GTiff",
                width=grid_z.shape[1], height=grid_z.shape[0],
                count=1, dtype="float32",
                crs="EPSG:4326", transform=transform,
            ) as raster:
                raster.write(grid_z.astype("float32"), 1)
            raster_created = True
        except Exception:
            raster_created = False

    return {"geojson": str(geojson_path), "raster_created": raster_created,
            "stations": len(features)}


if __name__ == "__main__":
    print(run())
