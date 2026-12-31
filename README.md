# GraB against random reshuffling: a 7-seed check on MNIST logistic regression

An independent study of the paper "GraB: Finding Provably Better Data Permutations than Random Reshuffling" (arXiv 2205.10733v3, NeurIPS 2022). We reimplemented the logistic regression on MNIST experiment from its Figure 2(a) in NumPy, sealed a test plan, ran it on 7 fresh seeds, validated the outputs with separate code and reran everything once from a clean start. A small website shows the result for each seed.

- [Live study and interactive explorer](https://harsh23kashyap.github.io/grab-permutation-order-check/)
- [GitHub repository](https://github.com/Harsh23Kashyap/grab-permutation-order-check)

## Question

Does GraB's ordering of training examples give lower full training loss than random reshuffling (RR) at epoch 10, on every seed, with a 95% interval whose half-width is under 0.010?

## Finding

- On 7 of 7 fresh seeds (1000 to 1006), GraB's training loss at epoch 10 was lower than RR's. The mean gap D (RR minus GraB) was 0.0287, 95% t interval 0.0220 to 0.0354 (df 6), exact two-sided sign test p = 0.0156. The pre-registered target was met.
- Control: RR used the same pairs, optimizer, learning rate and initialization as GraB, paired by seed. RR ended between 0.2554 and 0.2726 and GraB between 0.2357 and 0.2365.
- Mechanism: GraB's largest prefix-sum norm of centered pair gradients was below RR's on 7 of 7 seeds (GraB 180.7 to 192.3, RR 488.0 to 555.6).
- Secondary: test accuracy was higher for GraB by 0.62 percentage points on average (range 0.31 to 0.90, 7 seeds). Shuffle once (SO) had lower loss than RR on 5 of 7 seeds, which the paper's figure does not show; our runs stop at 10 of 100 epochs and shuffle SO pairs per seed, and we did not test which difference explains it.

Full numbers are in `FINDINGS.md`; every claim and its evidence pointer is in `CLAIMS.md` and `claims.json`.

## What was reproduced, extended and built

- Reproduced: the Figure 2(a) orderings on 2 development seeds (`BASELINE_FIDELITY.md`). GraB below RR and GraB below SO held on 2 of 2; RR below SO held on 1 of 2, so the extension compares GraB with RR only.
- Extended and measured: a sealed 7-seed cohort with an interval, a sign test and the prefix-sum mechanism (`PROTOCOL.md`, `results/freeze.json`).
- Built: a static website (`website/`) with a seed bench: pick a seed, compare GraB with RR or SO, step through epochs and export the comparison with its provenance. `website/tools/check_export.py` checks an export against the published data.

## Install

Requires Python 3.12 to 3.14 (the venv used here runs 3.13.14), uv and the four MNIST files (see `environment/README.md` and the sha256 values in `FEASIBILITY.md`).

```
cd environment && uv sync && cd ..
export MNIST_DIR=/path/to/mnist   # folder holding the four .gz files
```

## Run

```
environment/.venv/bin/python -B -m pytest -q tests                                   # 7 passed
python3 -B validate/validate_extension.py results/extension "$(mktemp -d)/v.json"    # passed: true, 9 of 9 checks, 7 of 7 corruptions rejected
python3 -B scripts/run_extension.py                                                  # the 21-run cohort, about 7 minutes on one laptop
python3 -B validate/rerun_clean.py                                                    # clean rerun into results/rerun-clean
```

The cohort and the rerun refuse to overwrite `results/extension/` and `results/rerun-clean/`. To repeat them, work in a copy of the package with those two folders removed. They expect `environment/.venv` and import the toolkit's `prt` module, so set `PYTHONPATH` to the toolkit folder when it is not at its default path.

## Website

```
cd website
npm ci
npm run build      # writes website/dist/
npm run check      # projection check: dist/data.json against claims.json and results/
npm run preview    # serves on 127.0.0.1
```

Set `SITE_BASE` to the path the host serves the site under before building (default `./`).

## Evidence labels

Claims C1 to C5 are `actual local execution`, C6 is `separately implemented local validation`, C7 is `clean rerun`, C8 is `locally frozen` and C9 is `unrun` (the released PyTorch script and 100-epoch runs). The site is `locally QA checked` and `awaiting deployment`.

## Limits

- One dataset, one convex model, 10 of 100 epochs, one machine and one BLAS. The non-convex results and the memory and timing claims were not tested.
- A NumPy reimplementation, not the released PyTorch code. Initialization uses NumPy's generator, and pairs are formed after a per-seed shuffle rather than from the file order.
- 7 seeds, so the sign test cannot go below p = 0.0156.
- The paper's values are read by eye from a figure; no table or released logs exist.
- The MNIST license was not verified (`DATA_AND_LICENSES.md`).

## Licenses and credits

Our code is MIT (`LICENSE`). The GraB released code (EugeneLYC/GraB, commit 5eafc137, MIT, Copyright (c) 2022 Yucheng Lu) was read for the reimplementation; no code was copied. Other credits are in `THIRD_PARTY_NOTICES.md`; data sources and their terms are in `DATA_AND_LICENSES.md`.

Built by Harsh Kashyap.

An independent study of GraB: Finding Provably Better Data Permutations than Random Reshuffling; not affiliated with or endorsed by its authors.
