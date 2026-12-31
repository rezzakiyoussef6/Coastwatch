import unittest

from src.ingest_mqtt import station_payload


class IngestTests(unittest.TestCase):
    def test_accepts_json_station_payload(self) -> None:
        row = station_payload(
            b'{"timestamp":"2026-12-31T12:00:00Z","station":"zenata",'
            b'"latitude":33.7,"longitude":-7.3,"turbidity":4.2}'
        )
        self.assertIsNotNone(row)
        self.assertEqual(row["station"], "zenata")
        self.assertEqual(row["lat"], "33.7")
        self.assertEqual(row["turbidity_ntu"], "4.2")

    def test_rejects_malformed_payload(self) -> None:
        self.assertIsNone(station_payload(b"not-json"))


if __name__ == "__main__":
    unittest.main()
