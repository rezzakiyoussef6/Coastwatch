# CoastWatch Casablanca

Lightweight coastal monitoring baseline for five Casablanca–Mohammedia
stations. The core pipeline uses only the Python standard library and writes
the GeoJSON and JSON contracts consumed by later integrations.

## Getting started

Use Python 3.11 or 3.12. With Conda:

```sh
conda env create -f environment.yml
conda activate coastwatch
python -m unittest discover -s tests
python src/run_pipeline.py
```

Or run the pipeline directly with Python; there are no runtime pip
dependencies in the core baseline.

## Data contracts

- `data/sensor_packets.csv` contains observations with columns
  `timestamp,station,lat,lon,turbidity_ntu,salinity_psu,ph,source`.
- `data/alerts.csv` is an append-only anomaly audit log with columns
  `timestamp,station,metric,anomalous_value,threshold,severity,qc_flag`.
  The core pipeline creates the header if absent and never edits existing
  alert records.
- `docs/data/nbiot_stations.geojson` is an EPSG:4326 FeatureCollection.
- `docs/data/summary.json` contains the latest available station readings and
  explicit placeholders for QA/QC and forecast outputs not yet implemented.

Station coordinates in `config.json` are approximate bootstrap locations,
not surveyed buoy positions. Replace them with verified coordinates before
using the generated map for operational decisions.

## Branch boundaries

Keep the `main` pipeline small and free of QGIS/PyQt imports, deep-learning
frameworks, and model weights. Develop MQTT, QA/QC, GIS, offline UI, PyQGIS,
forecasting, Earth-observation, and model-training integrations on their
dedicated feature branches. In particular, GPL-licensed QGIS/PyQGIS code must
remain isolated on `feat/pyqgis-interface`; exchange data through the file
contracts above.

## Configuration

Edit the station IDs, names, and coordinates in `config.json`. Put local
credentials in `.env` (see `.env.example`); `.env` is ignored by Git.

Third-party repositories and their planned roles/licenses are recorded in
[`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md). The listed projects are
not vendored or imported by this baseline.
