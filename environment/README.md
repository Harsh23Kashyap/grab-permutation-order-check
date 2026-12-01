# Environment

Fresh machine setup (macOS or Linux, CPU only):

1. Install uv (https://docs.astral.sh/uv/).
2. `cd environment && uv sync` installs the pinned versions from `uv.lock` into `environment/.venv`.
3. Download the four MNIST files from https://ossci-datasets.s3.amazonaws.com/mnist/ and check their sha256 against FEASIBILITY.md. Point `MNIST_DIR` at the folder holding them if it is not the default path in `src/grab_lr.py`.
4. `environment/.venv/bin/python -m pytest -q tests` should report 7 passed.
