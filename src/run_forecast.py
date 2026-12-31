#!/usr/bin/env python3
"""Generate CPU forecast quantiles and merge them into summary.json."""

import csv
import json
import math
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
METRICS = ("turbidity_ntu", "salinity_psu", "ph")


def finite_float(value):
    try:
        number = float(value)
        return number if math.isfinite(number) else None
    except (TypeError, ValueError):
        return None


def load_station_history(packet_path: Path) -> dict[str, list[float]]:
    histories = {metric: [] for metric in METRICS}
    if not packet_path.exists():
        return histories
    with packet_path.open(newline="", encoding="utf-8") as stream:
        packets = list(csv.DictReader(stream))
    by_timestamp = sorted(packets, key=lambda row: row.get("timestamp", ""))
    for metric in METRICS:
        histories[metric] = [
            value for row in by_timestamp
            if (value := finite_float(row.get(metric))) is not None
        ]
    return histories


def linear_fallback(values, horizon=24):
    if not values:
        return None
    if len(values) == 1:
        point = float(values[-1])
        spread = max(abs(point) * 0.05, 0.1)
    else:
        recent = values[-min(len(values), 12):]
        n = len(recent)
        x_mean = (n - 1) / 2
        y_mean = sum(recent) / n
        denominator = sum((x - x_mean) ** 2 for x in range(n))
        if denominator:
            slope = sum(
                (x - x_mean) * (value - y_mean)
                for x, value in enumerate(recent)
            ) / denominator
        else:
            slope = 0.0
        point = float(values[-1] + slope * horizon)
        residual = (
            sum((value - y_mean) ** 2 for value in recent) / n
        ) ** 0.5
        spread = max(residual * 1.28, abs(point) * 0.05, 0.1)
    return {
        "p10": point - 1.28 * spread,
        "p50": point,
        "p90": point + 1.28 * spread,
    }


def chronos_forecast(values, horizon=24, cache_dir=None):
    try:
        import numpy as np
        from chronos import BaseChronosPipeline
    except ImportError:
        return None

    try:
        pipeline = BaseChronosPipeline.from_pretrained(
            "amazon/chronos-bolt-base",
            cache_dir=str(cache_dir),
            local_files_only=True,
            device_map="cpu",
        )
        context = np.asarray(values, dtype=np.float32)
        prediction = pipeline.predict(context, prediction_length=horizon)
        samples = np.asarray(prediction)
        if samples.ndim == 3:
            samples = samples.reshape(-1, horizon)
        final = samples[:, -1] if samples.ndim == 2 else samples.reshape(-1)
        quantiles = np.quantile(final, [0.1, 0.5, 0.9])
        return {
            "p10": float(quantiles[0]),
            "p50": float(quantiles[1]),
            "p90": float(quantiles[2]),
        }
    except Exception:
        return None


def run(root: Path = ROOT) -> dict:
    cache_dir = root / "hf_cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    histories = load_station_history(root / "data" / "sensor_packets.csv")
    summary_path = root / "docs" / "data" / "summary.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8")) if summary_path.exists() else {}

    forecasts = {}
    used_model = False
    for metric, values in histories.items():
        result = chronos_forecast(values, cache_dir=cache_dir) if values else None
        if result is not None:
            used_model = True
        else:
            result = linear_fallback(values)
        forecasts[metric] = result or {"p10": None, "p50": None, "p90": None}

    summary["forecasts"] = forecasts
    summary["forecast"] = {
        "model": "amazon/chronos-bolt-base" if used_model else "numpy-linear-fallback",
        "device": "cpu",
        "horizon": 24,
    }
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return {"summary": str(summary_path), "model": summary["forecast"]["model"]}


if __name__ == "__main__":
    print(run())
