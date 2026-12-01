# validate

- `validate_extension.py`: independent validator. Reads only the raw JSONL, the gzip receipts, `results/freeze.json` and `results/extension-summary.json`, imports nothing from `src/` or `scripts/`, recomputes every reported number and checks that 7 planted corruptions are rejected. `python3 -B validate/validate_extension.py results/extension "$(mktemp -d)/v.json"` prints `"passed": true, "checks_ok": 9, "of": 9, "rejected": 7, "of_corruptions": 7`.
- `rerun_clean.py`: clean rerun of all 21 cohort runs into `results/rerun-clean/` with the locked venv and a minimal environment, then compares every value with the first run. It refuses to overwrite `results/rerun-clean/`.
