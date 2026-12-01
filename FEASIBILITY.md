# Feasibility

Checked on 2026-12-01 on this laptop (Apple Silicon, 14 cores, macOS 26.6).

## Tools

- uv 0.11.31 (Homebrew). Environment in `environment/`: CPython 3.13.14 chosen by uv, numpy 2.3.5, pytest 8.4.2. Lockfile `environment/uv.lock`.
- Commands used: `cd environment && uv lock && uv sync`.
- PyTorch was not installed. The released script needs torch and torchvision; I reimplemented the loop in NumPy instead (`src/grab_lr.py`), so the reproduction is a `separately implemented local validation`, not a run of the released code.

## Pinned inputs

- Code read for the reimplementation: EugeneLYC/GraB commit 5eafc137c0f4274cec9c27c47e48a9c5043e8d35 (MIT), files `neurips22/src/dmsort/algo.py`, `neurips22/examples/vision/utils.py`, `neurips22/examples/vision/train_logreg_mnist.py`. No code is copied.
- MNIST, downloaded on 2026-12-01 from https://ossci-datasets.s3.amazonaws.com/mnist/ (the mirror torchvision uses) into the shared cache at `cache/datasets/mnist/`:
  - train-images-idx3-ubyte.gz 440fcabf73cc546fa21475e81ea370265605f56be210a4024d2ca8f203523609
  - train-labels-idx1-ubyte.gz 3552534a0a558bbed6aed32b30c495cca23d567ec52cac8be1a0730e8010255c
  - t10k-images-idx3-ubyte.gz 8d422c7b0a1c1c79245a5bcf07fe86e33eeafee792b84584aec276f5a2dbc4e6
  - t10k-labels-idx1-ubyte.gz f7ae60f92e00ec6debd23a6088c31dbd2371eca3ffa0defaefb259924204aec6
- MNIST license: still unverified (not checked in this stage).

## Preflight

- `environment/.venv/bin/python -m pytest -q tests`: 4 passed (finite-difference gradient check, GraB order is a permutation, sign rule on a 2-unit case, CLI refuses to overwrite).
- Timing: 2 GraB epochs on seed 99, 3.65 s wall, about 1.7 s per epoch.
- Baseline: 6 runs of 10 epochs in 10.4 to 21.6 s each (BASELINE_FIDELITY.md).
