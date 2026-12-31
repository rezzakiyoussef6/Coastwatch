# Ingestion branch

This branch owns MQTT telemetry transport:

- `src/ingest_mqtt.py` subscribes with Paho `CallbackAPIVersion.VERSION2`.
- `src/sim_huawei_buoy.py` publishes simulated NB-IoT packets over TLS.
- Incoming data appends to `data/sensor_packets.csv`.
- Credentials are loaded from `.env`; no credentials are committed.
