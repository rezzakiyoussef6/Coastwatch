# CoastWatch Casablanca — Project Continuity & Handoff

**Repository:** https://github.com/rezzakiyoussef6/Coastwatch

**Primary branch:** `main`
**Deployment:** GitHub Pages serves `docs/`

## Current prototype

- `python src/run_demo.py` creates deterministic demo telemetry and updates the
  file-based contracts.
- `python -m http.server 8000 --directory docs` serves the local dashboard.
- Tests run with `python -m unittest discover -s tests`.
- A Conda environment is provided for Python 3.11 and 3.12.

## Data contracts

All branches communicate through:

| Path | Contract |
|---|---|
| `data/sensor_packets.csv` | Timestamped station observations |
| `data/alerts.csv` | Immutable append-only QA/QC alert audit log |
| `docs/data/nbiot_stations.geojson` | EPSG:4326 station FeatureCollection |
| `docs/data/summary.json` | Status, gauges, and forecast quantiles |
| `docs/data/turbidity_plume.tif` | Optional continuous plume raster |

## Non-negotiable isolation

- `qgis`, `PyQGIS`, and `PyQt` are allowed only on `feat/pyqgis-interface`.
- Main and permissive branches use only permissively licensed dependencies.
- Heavy training frameworks belong on `feat/model-training`.
- Python is pinned to 3.11 or 3.12.
- Never commit credentials, Hugging Face caches, or model weights.
- Leaflet and Chart.js are stored locally for offline use.

## Branch roadmap

1. `feat/ingestion`: Mosquitto, Paho MQTT, and Huawei IoTDA.
2. `feat/qaqc-ioos`: ioos_qc, PyOD, and STUMPY.
3. `feat/gis-plume`: GeoPandas and PyKrige.
4. `feat/offline-ui`: dashboard enhancements.
5. `feat/pyqgis-interface`: isolated PyQGIS desktop interface.
6. `feat/hf-forecast`: Chronos-Bolt CPU forecasting.
7. `feat/hf-eo`: Prithvi-EO satellite context.
8. `feat/model-training`: custom GPU training.

Before operational use, replace approximate station coordinates with surveyed
buoy positions.
