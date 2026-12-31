# CoastWatch Casablanca

Prototype dashboard for five Casablanca–Mohammedia coastal stations.

## Run the prototype

Use Python 3.11 or 3.12:

```sh
python src/run_demo.py
python -m http.server 8000 --directory docs
```

Open `http://localhost:8000`. The demo creates 125 deterministic prototype
readings only when `data/sensor_packets.csv` is empty, then runs core QA/QC,
GeoJSON, and forecast generation.

## Public feedback

The GitHub Pages deployment publishes `docs/` at the repository Pages URL.
Use GitHub Issues to report UI, data-quality, or accessibility problems.

Prototype dashboard: https://rezzakiyoussef6.github.io/Coastwatch/

This is a research/demo prototype, not a certified environmental monitoring
service. Demo telemetry and approximate coordinates must not be treated as
operational observations.

For the full dependency environment:

```sh
conda env create -f environment.yml
conda activate coastwatch
python -m unittest discover -s tests
```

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

Project handoff and contributor prompts are documented in
[`docs/project-continuity.md`](docs/project-continuity.md) and
[`docs/copilot-wiring-prompt.md`](docs/copilot-wiring-prompt.md).
