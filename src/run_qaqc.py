#!/usr/bin/env python3
"""Apply QARTOD, statistical, and matrix-profile checks to station packets."""

import csv
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKET_FIELDS = (
    "timestamp", "station", "lat", "lon", "turbidity_ntu",
    "salinity_psu", "ph", "source", "qc_flag",
)
ALERT_FIELDS = (
    "timestamp", "station", "metric", "anomalous_value",
    "threshold", "severity", "qc_flag",
)
METRIC_RULES = {
    "turbidity_ntu": (0.0, 500.0),
    "salinity_psu": (0.0, 45.0),
    "ph": (6.0, 9.0),
}


def finite_float(value):
    try:
        number = float(value)
        return number if math.isfinite(number) else None
    except (TypeError, ValueError):
        return None


def ioos_qc_flags(values, metric):
    """Use official ioos_qc when available; otherwise return neutral masks."""
    try:
        from ioos_qc.qartod import (
            flat_line_test,
            gross_range_test,
            rate_of_change_test,
            spike_test,
        )
    except ImportError:
        return [1] * len(values)

    low, high = METRIC_RULES[metric]
    padded = [float("nan") if value is None else value for value in values]
    try:
        gross = gross_range_test(padded, fail_span=(low, high))
        return [int(flag) for flag in gross]
    except (TypeError, ValueError, AttributeError):
        return [1] * len(values)


def statistical_flags(values):
    cleaned = [value for value in values if value is not None]
    if len(cleaned) < 8:
        return [1] * len(values)
    try:
        from pyod.models.iforest import IForest
        import numpy as np

        model = IForest(contamination=0.1, random_state=42)
        model.fit(np.asarray(cleaned).reshape(-1, 1))
        clean_flags = model.predict(np.asarray(cleaned).reshape(-1, 1))
        iter_flags = iter(clean_flags)
        return [int(next(iter_flags)) if value is not None else 1 for value in values]
    except Exception:
        return [1] * len(values)


def matrix_profile_flags(values, m=3):
    finite = [value for value in values if value is not None]
    if len(finite) < m * 2:
        return [1] * len(values)
    try:
        import numpy as np
        import stumpy

        array = np.asarray(finite, dtype=float)
        profile = stumpy.stump(array, m=min(m, max(3, len(array) // 2)))
        threshold = float(np.mean(profile[:, 0]) + 2 * np.std(profile[:, 0]))
        finite_flags = [1 if profile[index, 0] < threshold else 3 for index in range(len(profile))]
        finite_flags.extend([1] * (len(finite) - len(profile)))
        iter_flags = iter(finite_flags)
        return [int(next(iter_flags)) if value is not None else 1 for value in values]
    except Exception:
        return [1] * len(values)


def run(root: Path = ROOT) -> dict:
    packet_path = root / "data" / "sensor_packets.csv"
    alert_path = root / "data" / "alerts.csv"
    if not packet_path.exists():
        packet_path.parent.mkdir(parents=True, exist_ok=True)
        packet_path.write_text(",".join(PACKET_FIELDS) + "\n", encoding="utf-8")
    if not alert_path.exists():
        alert_path.parent.mkdir(parents=True, exist_ok=True)
        alert_path.write_text(",".join(ALERT_FIELDS) + "\n", encoding="utf-8")

    with packet_path.open(newline="", encoding="utf-8") as stream:
        reader = csv.DictReader(stream)
        rows = list(reader)
        source_fields = reader.fieldnames or list(PACKET_FIELDS)
    with alert_path.open(newline="", encoding="utf-8") as stream:
        existing_alerts = list(csv.DictReader(stream))
    existing_keys = {
        (
            row.get("timestamp"), row.get("station"), row.get("metric"),
            row.get("anomalous_value"), row.get("severity"), row.get("qc_flag"),
        )
        for row in existing_alerts
    }

    new_alerts = []
    for row in rows:
        row.setdefault("qc_flag", "PASS")
        row_flags = []
        for metric in METRIC_RULES:
            value = finite_float(row.get(metric))
            if value is None:
                continue

            series = [
                finite_float(other.get(metric))
                for other in rows
                if other.get("station") == row.get("station")
            ]
            if len(series) >= 8:
                gross = ioos_qc_flags(series, metric)
                pyod = statistical_flags(series)
                profile = matrix_profile_flags(series)
                try:
                    index = series.index(value)
                except ValueError:
                    index = 0
            else:
                gross = [1]
                pyod = [1]
                profile = [1]
                index = 0

            gross_flag = gross[index] if index < len(gross) else 1
            pyod_flag = pyod[index] if index < len(pyod) else 1
            profile_flag = profile[index] if index < len(profile) else 1

            low, high = METRIC_RULES[metric]
            if gross_flag in (3, 4):
                qc_flag = "FAIL"
            elif pyod_flag == 1 or profile_flag == 3:
                qc_flag = "REGIME_CHANGE"
            else:
                qc_flag = "PASS"

            severity = "DANGER" if gross_flag in (3, 4) else (
                "WARNING" if pyod_flag == 1 or profile_flag == 3 else "PASS"
            )

            if gross_flag in (3, 4):
                threshold = high if value > high else low
            else:
                threshold = ""

            if gross_flag in (3, 4) or pyod_flag == 1 or profile_flag == 3:
                row_flags.append(qc_flag)
                alert = {
                    "timestamp": row.get("timestamp", ""),
                    "station": row.get("station", ""),
                    "metric": metric,
                    "anomalous_value": str(value),
                    "threshold": str(threshold),
                    "severity": severity,
                    "qc_flag": qc_flag,
                }
                key = tuple(alert[field] for field in ALERT_FIELDS)
                if key not in existing_keys:
                    new_alerts.append(alert)
                    existing_keys.add(key)

        row["qc_flag"] = "FAIL" if "FAIL" in row_flags else (
            "REGIME_CHANGE" if "REGIME_CHANGE" in row_flags else "PASS"
        )

    with packet_path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(dict.fromkeys(
            source_fields + ["qc_flag"]
        )), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    if new_alerts:
        with alert_path.open("a", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(
                stream, fieldnames=ALERT_FIELDS, lineterminator="\n"
            )
            writer.writerows(new_alerts)

    return {"flagged_packets": sum(row["qc_flag"] != "PASS" for row in rows),
            "appended_alerts": len(new_alerts)}


if __name__ == "__main__":
    print(run())
