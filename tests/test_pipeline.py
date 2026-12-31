import csv
import json
import tempfile
import unittest
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.run_pipeline import run


class PipelineTests(unittest.TestCase):
    def test_generates_contracts_without_changing_existing_alerts(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "data").mkdir()
            (root / "docs").mkdir()
            (root / "config.json").write_text(
                json.dumps(
                    {
                        "project": "Test Coast",
                        "crs": "EPSG:4326",
                        "stations": [
                            {
                                "id": "zenata",
                                "name": "Zenata",
                                "latitude": 33.7,
                                "longitude": -7.3,
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            with (root / "data" / "sensor_packets.csv").open(
                "w", newline="", encoding="utf-8"
            ) as stream:
                writer = csv.DictWriter(
                    stream,
                    fieldnames=(
                        "timestamp",
                        "station",
                        "lat",
                        "lon",
                        "turbidity_ntu",
                        "salinity_psu",
                        "ph",
                        "source",
                    ),
                )
                writer.writeheader()
                writer.writerow(
                    {
                        "timestamp": "2026-12-31T12:00:00+00:00",
                        "station": "zenata",
                        "turbidity_ntu": "8.5",
                        "salinity_psu": "35",
                        "ph": "nan",
                    }
                )
            alert_path = root / "data" / "alerts.csv"
            alert_path.write_text(
                "timestamp,station,metric,anomalous_value,threshold,severity,qc_flag\n"
                "2026-12-30T12:00:00Z,zenata,turbidity_ntu,9,5,DANGER,FAIL\n",
                encoding="utf-8",
            )
            original_alerts = alert_path.read_text(encoding="utf-8")

            run(root)

            collection = json.loads(
                (root / "docs" / "data" / "nbiot_stations.geojson").read_text(
                    encoding="utf-8"
                )
            )
            summary = json.loads(
                (root / "docs" / "data" / "summary.json").read_text(encoding="utf-8")
            )
            self.assertEqual(collection["features"][0]["geometry"]["coordinates"], [-7.3, 33.7])
            self.assertEqual(
                summary["stations"][0]["latest_observation"]["turbidity_ntu"], 8.5
            )
            self.assertIsNone(summary["stations"][0]["latest_observation"]["ph"])
            self.assertEqual(summary["forecasts"]["ph"]["p50"], None)
            self.assertEqual(alert_path.read_text(encoding="utf-8"), original_alerts)

    def test_rejects_out_of_range_coordinates(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "config.json").write_text(
                json.dumps(
                    {
                        "stations": [
                            {
                                "id": "bad",
                                "name": "Bad",
                                "latitude": 100,
                                "longitude": 0,
                            }
                        ]
                    }
                ),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "Invalid WGS 84 coordinates"):
                run(root)


if __name__ == "__main__":
    unittest.main()
