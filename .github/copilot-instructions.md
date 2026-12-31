# CoastWatch Casablanca repository rules

- Python 3.11 or 3.12, with conda-forge dependencies.
- Keep `main` permissively licensed and free of PyTorch, PyTorch Lightning,
  Time-Series-Library, geo-deep-learning, QGIS, and PyQt imports.
- Keep `qgis`/`PyQGIS`/`PyQt` exclusively on `feat/pyqgis-interface`.
- Communicate between branches only through `data/sensor_packets.csv`,
  `data/alerts.csv`, `docs/data/nbiot_stations.geojson`, and
  `docs/data/summary.json`.
- Never commit credentials, model weights, Hugging Face caches, or raw logs.
- GeoJSON and GeoTIFF outputs must preserve or use EPSG:4326 where applicable.
- Append only to `data/alerts.csv`; do not modify or delete prior alert rows.
