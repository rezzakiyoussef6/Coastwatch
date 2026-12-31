import csv
import json
import tempfile
import unittest
from pathlib import Path

from src.run_demo import seed_demo_data
from src.run_qaqc import statistical_flags, matrix_profile_flags


class DemoTests(unittest.TestCase):
    def test_optional_anomaly_checks_fail_neutral(self) -> None:
        self.assertEqual(statistical_flags([1.0] * 3), [0, 0, 0])
        self.assertEqual(matrix_profile_flags([1.0] * 3), [0, 0, 0])

    def test_seed_creates_125_rows_once(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            packet_path = root / "sensor_packets.csv"
            config = {
                "stations": [
                    {
                        "id": station,
                        "name": station,
                        "latitude": 33.7,
                        "longitude": -7.3,
                    }
                    for station in ("a", "b", "c", "d", "e")
                ]
            }
            count = seed_demo_data(packet_path, config)
            second_count = seed_demo_data(packet_path, config)
            with packet_path.open(newline="", encoding="utf-8") as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual(count, 125)
            self.assertEqual(second_count, 0)
            self.assertEqual(len(rows), 125)


if __name__ == "__main__":
    unittest.main()
