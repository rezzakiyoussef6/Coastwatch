# Hugging Face forecast branch

`src/run_forecast.py` uses NumPy fallback data by default and may load
Chronos-Bolt from `hf_cache/` in local-only CPU mode. Outputs are written to
`docs/data/summary.json`.
