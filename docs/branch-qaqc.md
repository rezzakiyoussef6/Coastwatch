# QA/QC branch

`src/run_qaqc.py` combines ioos_qc gross range checks, PyOD outlier scoring,
and STUMPY matrix-profile regime checks. Flagged rows append to the immutable
`data/alerts.csv` contract.
