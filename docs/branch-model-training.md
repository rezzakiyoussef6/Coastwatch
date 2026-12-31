# Model training branch

This branch is for GPU-only custom training on the Dell G3 node:

- Time-Series-Library and geo-deep-learning belong here.
- `configs/model-training.yaml` defines the baseline training contract.
- Training exports only compact checkpoints or data contracts to `main`.
- Weights, caches, and raw logs remain excluded from Git.
