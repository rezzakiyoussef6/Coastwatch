#!/usr/bin/env python3
"""Earth-observation context scaffold for feat/hf-eo."""

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(input_path: Path | None = None) -> dict:
    output = ROOT / "docs" / "data" / "eo_context.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    crs = "EPSG:4326"
    status = "model_not_configured"
    if input_path is not None and input_path.exists():
        try:
            import rasterio
            with rasterio.open(input_path) as source:
                crs = source.crs.to_string() if source.crs else crs
                status = "source_loaded"
        except ImportError:
            status = "rasterio_not_installed"
    result = {"status": status, "model": "ibm-nasa-geospatial/Prithvi-EO-2.0",
              "crs": crs, "output": str(output)}
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.input)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
