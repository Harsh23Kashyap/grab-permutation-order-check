# scripts

- `run_baseline.py`: development seeds 0 and 1, 10 epochs, writes `results/baseline/`.
- `power_check.py`: precision check on the development seeds, writes `results/power-check.json`.
- `run_extension.py`: the sealed 7-seed cohort (21 runs), checks the seal first, writes `results/extension/`. About 7 minutes on one laptop.
- `analyze_extension.py`: primary endpoint and secondary measures, writes `results/extension-summary.json`.

Every script refuses to overwrite its output. Run from the package folder, for example `PYTHONPATH=../../toolkit python3 -B scripts/run_extension.py` in a copy without `results/extension/`.
