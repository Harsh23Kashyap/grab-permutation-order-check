# Protocol: seed-replicated GraB against random reshuffling on MNIST logistic regression

## Status at registration

UNRUN; locally frozen on 2026-12-01 by `prt seal`. Before the seal only the development slice (seeds 0 and 1) and one timing run (seed 99) were run; see `results/exposure-ledger.md`.

## Question

Is GraB's lower training loss against random reshuffling (RR) in arXiv 2205.10733v3 Figure 2(a) larger than seed-to-seed variation, and does GraB's order keep the prefix sums of centered gradients smaller than RR's in the same runs?

## Hypothesis

At epoch 10, RR minus GraB full training loss (D) is positive in every cohort seed, and GraB's maximum prefix-sum norm of centered pair gradients in epoch 10 is below RR's in every cohort seed. Mechanism: a balanced order lowers the average gradient error, which lowers the loss (paper Sec. 3 and 4).

## Data

MNIST, 60,000 training and 10,000 test images, the four files whose sha256 values are listed in FEASIBILITY.md. Training loss is over all 60,000 training images; test accuracy over all 10,000 test images.

## Evaluation cohort

Seeds 1000 to 1006 (7 seeds), fixed now. A seed sets the one-time shuffle that forms the 30,000 fixed pairs, the initialization, and RR's per-epoch shuffles. Seeds 0, 1 and 99 were used before the seal and are excluded.

## Methods

`src/grab_lr.py`: linear 784 to 10 model, SGD lr 0.01, momentum 0.9, weight decay 1e-4, gradients over pairs, 32 pair gradients averaged per step, 10 epochs. GraB uses Algorithm 5 balancing on gradients centered by the previous epoch's mean. `scripts/run_extension.py` runs RR, GraB and SO for every cohort seed, one receipt per run.

Mechanism check: the per-epoch `max_prefix_norm` field, the largest norm of the running sum of (pair gradient minus previous epoch's mean pair gradient) in processing order, logged for every method.

## Control

RR with the same seed, same pairs-of-two gradient granularity, same optimizer and the same lr as GraB (the paper's tuned RR lr; GraB reuses it). Paired by seed. SO is a second control.

## Primary endpoint

D = RR training loss minus GraB training loss at epoch 10, per seed. Target: mean D above 0 with the 95% t interval above 0, and D > 0 in 7 of 7 seeds. Development value: 0.0293 and 0.0298.

## Analysis plan

- Independent unit: the seed. No clustering beyond the RR and GraB pairing within a seed.
- Method: mean D with a two-sided 95% t interval (df 6), and an exact two-sided sign test on the 7 signs.
- Sample size: `results/power-check.json` used a conservative noise proxy, sd(D) = 0.0100 (sum of the RR and GraB within-run sds over epochs 5 to 10 on the dev seeds). The first precision floor, a half-width of 0.005, was not reachable at 9 or fewer seeds (0.0077 at 9). Before the seal I changed the floor to a half-width of 0.010, one third of the development D, and took the smallest n that clears it and also gives a sign-test p below 0.05 if all signs agree: n = 7 (half-width 0.0093, p = 0.0156).
- Minimum detectable effect: about 0.0093 in mean D at that sd.
- Discordant-pair floor: 0 negative seeds for a "holds" verdict; 1 or more negative seeds is a "fails" verdict for the every-seed claim regardless of the mean.
- Equivalence margin for a tie: plus or minus 0.005 in mean D. A tie is a 95% interval inside that margin.
- Mechanism: GraB max prefix norm below RR's at epoch 10 in 7 of 7 seeds.
- Inconclusive: the interval includes 0 but extends beyond the tie margin, or the interval is above 0 while 1 seed is negative.

## Secondary measures

- Test accuracy at epoch 10, GraB minus RR, mean and range over 7 seeds.
- SO against RR: number of seeds out of 7 with SO training loss below RR at epoch 10 (dev: 1 of 2).
- Max prefix norm at epoch 10 for SO, compared with RR and GraB.
- Seconds per run from the receipts.

## Costs

21 runs of about 10 to 22 s each from the baseline timings, about 5 to 8 minutes CPU in total, run once through `prt heavy`. No downloads beyond the cached MNIST files.

## Rerun tolerance

A clean rerun of any one cohort run with the same seed must reproduce epoch 10 training loss within 1e-9 (the code is deterministic NumPy on one machine); on a different machine or BLAS, within 1e-4.

## Failure handling

A failed run stops the runner and keeps its receipt and partial JSONL. Fixes go in `AMENDMENT-<n>.md` with a new results directory; the sealed results directory is never edited or deleted.

## Validation scope

This validates a NumPy reimplementation of the released loop at 10 of the paper's 100 epochs, on one dataset and one model. It does not run the released PyTorch code, does not test timing or memory claims, and does not test the non-convex LeNet results.

## Unrun

- The extension itself: `cd <workspace>/toolkit && python3 -m prt heavy -- python3 ./scripts/run_extension.py`
- The released PyTorch script (`lg_mnist.sh`), which would need torch and torchvision installed.
- Candidate 2 (ordering-unit size) from IDEAS.md.
- A literature search for later replications.
