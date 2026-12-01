# src

`grab_lr.py`: NumPy reimplementation of the released GraB logistic regression loop on MNIST (RR, SO and GraB orderings, per-epoch loss, accuracy and prefix-sum norm). It reads MNIST from `MNIST_DIR`. This file is sealed in `results/freeze.json`; do not edit it.

Run one configuration through the scripts in `scripts/`, not directly. Tests: `environment/.venv/bin/python -B -m pytest -q tests`.
