import csv
import json
import tempfile
import unittest
from pathlib import Path

from src.build_gis_plume import run


class GisTests(unittest.TestCase):
    def test_exports_epsg4326_feature_collection(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "data").mkdir()
            (root / "docs" / "data").mkdir(parents=True)
            (root / "config.json").write_text(
                json.dumps(
                    {
                        "stations": [
                            {"id": "a", "name": "A", "latitude": 33.7, "longitude": -7.3},
                            {"id": "b", "name": "B", "latitude": 33.6, "longitude": -7.4},
                            {"id": "c", "name": "C", "latitude": 33.5, "longitude": -7.5},
                        ]
                    }
                ),
                encoding="utf-8",
            )
            with (root / "data" / "sensor_packets.csv").open(
                "w", newline="", encoding="utf-8"
            ) as stream:
                writer = csv.DictWriter(
                    stream,
                    fieldnames=("timestamp", "station", "turbidity_ntu", "qc_flag"),
                )
                writer.writeheader()
                for station in ("a", "b", "c"):
                    writer.writerow(
                        {
                            "timestamp": "2026-12-31T12:00:00Z",
                            "station": station,
                            "turbidity_ntu": "5",
                            "qc_flag": "PASS",
                        }
                    )

            result = run(root)
            collection = json.loads(
                (root / "docs" / "data" / "nbiot_stations.geojson").read_text(
                    encoding="utf-8"
                )
            )
            self.assertEqual(result["stations"], 3)
            self.assertEqual(
                collection["crs"]["properties"]["name"], "EPSG:4326"
            )
            self.assertEqual(collection["features"][0]["geometry"]["coordinates"], [-7.3, 33.7])


if __name__ == "__main__":
    unittest.main()
