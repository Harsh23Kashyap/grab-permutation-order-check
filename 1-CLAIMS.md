# Claims

Every sentence and number intended for the site or the email. Machine-readable copy with evidence pointers: `claims.json`.

| Id | Claim | Label | Evidence |
|---|---|---|---|
| C1 | On 7 of 7 fresh seeds, GraB's training loss at epoch 10 was lower than random reshuffling's on MNIST logistic regression. | actual local execution | results/extension-summary.json#/primary/seeds_D_positive |
| C2 | The mean gap (random reshuffling minus GraB) was 0.0287, with a 95% interval of 0.0220 to 0.0354 and a sign test p = 0.0156. | actual local execution | results/extension-summary.json#/primary |
| C3 | GraB's largest prefix-sum norm of centered gradients was below random reshuffling's on 7 of 7 seeds (about 181 to 192 against 488 to 556). | actual local execution | results/extension-summary.json#/mechanism, #/per_seed |
| C4 | GraB's test accuracy was higher by 0.62 percentage points on average (range 0.31 to 0.90) over 7 seeds. | actual local execution | results/extension-summary.json#/secondary/test_acc_grab_minus_rr |
| C5 | Shuffle once beat random reshuffling on 5 of 7 seeds at 10 epochs, unlike the paper's 100-epoch figure; our runs are shorter and our shuffle once uses a real shuffle. | actual local execution | results/extension-summary.json#/secondary/seeds_so_loss_below_rr |
| C6 | An independent validator passed 9 of 9 checks and rejected 7 of 7 corrupted inputs. | separately implemented local validation | results/extension-validation.json |
| C7 | A clean rerun reproduced 1,680 of 1,680 values exactly. | clean rerun | `results/extension/` against `results/rerun-clean/`, field by field (see "Clean-rerun comparison") |
| C8 | The test plan was sealed before any of the 7 cohort seeds ran. | locally frozen | results/freeze.json, PROTOCOL.md |
| C9 | This is a NumPy reimplementation run for 10 of the paper's 100 epochs; the released PyTorch script was not run. | unrun | BASELINE_FIDELITY.md, PROTOCOL.md |

## Clean-rerun comparison

`validate/rerun_clean.py` writes its record to `results/rerun.json` inside the run's own package, and that file was not published with this repository. The published files are enough to rebuild the comparison it recorded: the first run's per-seed files in `results/extension/` and the clean rerun's in `results/rerun-clean/`.

Comparing them field by field over `method`, `seed`, `epoch`, `train_loss`, `train_acc`, `test_loss`, `test_acc` and `max_prefix_norm`, for the 21 runs of 10 epochs, gives 1,680 compared values, 1,680 identical, 0 differing, and a maximum absolute float difference of 0.0. Wall-clock `seconds` is excluded, as it was in the rerun record. Recomputed from the published files on 12 December 2026.
