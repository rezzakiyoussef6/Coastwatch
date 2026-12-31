# CoastWatch Casablanca — Copilot Wiring Prompt

Work inside this repository and follow `.github/copilot-instructions.md`.

Wire the modular stack into the existing file-based contracts:

- `data/sensor_packets.csv`
- `data/alerts.csv`
- `docs/data/nbiot_stations.geojson`
- `docs/data/summary.json`

## Branch work

1. On `feat/ingestion`, add MQTT and Huawei IoTDA bridges. Use Paho
   `CallbackAPIVersion.VERSION2`, TLS port 8883, and environment variables.
2. On `feat/qaqc-ioos`, add ioos_qc gross range/spike/flatline/rate-of-change,
   PyOD outlier detection, and STUMPY matrix profiles. Append only to
   `data/alerts.csv`.
3. On `feat/gis-plume`, use GeoPandas and ordinary PyKrige interpolation.
   Export EPSG:4326 GeoJSON and `docs/data/turbidity_plume.tif`.
4. On `feat/offline-ui`, enhance the local Leaflet/Chart.js dashboard.
5. On `feat/pyqgis-interface`, isolate all `qgis`, `PyQGIS`, and `PyQt`
   code exclusively on that branch.
6. On `feat/hf-forecast`, add local Chronos-Bolt CPU inference and quantiles.
7. On `feat/hf-eo`, add Prithvi-EO satellite processing without losing CRS metadata.
8. On `feat/model-training`, add GPU-only custom training.

## Acceptance gates

- No GPL/PyQt imports leak outside `feat/pyqgis-interface`.
- Tests pass on Python 3.11 and 3.12.
- The prototype remains runnable without external network resources.
- Never commit `.env`, caches, raw logs, or model weights.
- Preserve each upstream repository's license notice.
