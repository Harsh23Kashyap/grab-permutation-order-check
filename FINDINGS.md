# Findings

Paper: GraB, "Finding Provably Better Data Permutations than Random Reshuffling" (arXiv 2205.10733v3, NeurIPS 2022), Figure 2(a), logistic regression on MNIST. Everything below comes from a NumPy reimplementation of the released training loop (`src/grab_lr.py`), run for 10 of the paper's 100 epochs on one laptop. The released PyTorch script was not run.

## Primary result

The plan for this test was sealed before any cohort seed ran (`PROTOCOL.md`, `results/freeze.json`). On 7 of 7 fresh seeds (1000 to 1006), GraB's full training loss at epoch 10 was lower than random reshuffling's (RR). The mean gap D (RR loss minus GraB loss) was 0.0287, with a 95% t interval of 0.0220 to 0.0354 (df 6), a half-width of 0.0067 and an exact two-sided sign test p = 0.0156. Per-seed D ranged from 0.0195 to 0.0363. This meets the pre-registered target, so the verdict is "holds". The half-width of 0.0067 is inside the sealed precision floor of 0.010.

Control beside it: across the same 7 seeds, RR's epoch 10 training loss ranged from 0.2554 to 0.2726, and GraB's ranged from 0.2357 to 0.2365. RR used the same pairs, the same optimizer, the same learning rate and the same initialization as GraB, paired by seed.

Mechanism: in epoch 10, GraB's largest prefix-sum norm of centered pair gradients was below RR's on 7 of 7 seeds. GraB ranged from 180.7 to 192.3 and RR from 488.0 to 555.6. This is the quantity the paper credits for the gain. Figure 2(a) does not report it.

## Secondary measures

- Test accuracy at epoch 10, GraB minus RR: mean 0.0062 (0.62 percentage points), range 0.0031 to 0.0090 over 7 seeds.
- Shuffle once (SO) had lower epoch 10 training loss than RR on 5 of 7 seeds. Figure 2(a) shows SO above RR. Our setup differs in two ways: we stop at 10 of 100 epochs, and our SO shuffles the data once per seed, where the released code forms SO pairs from the MNIST file order. We did not test which of these explains the difference.
- SO's prefix-sum norm was below RR's on 7 of 7 seeds and below GraB's on 0 of 7 (SO range 339.6 to 366.5).
- Mean seconds per 10-epoch run: RR 15.0, GraB 26.4, SO 17.0. These are wall times on a shared laptop and do not test the paper's overhead claims.

## Checks

- Independent validation (`validate/validate_extension.py`) reads only the raw JSONL, the receipts and the seal and imports nothing from `src/` or `scripts/`. 9 of 9 checks pass. It recomputed mean D 0.028684 and the interval 0.021975 to 0.035392, and it rejected 7 of 7 deliberately corrupted inputs.
- Clean rerun in the same locked environment: 1,680 of 1,680 compared values were identical (wall time excluded), with a maximum float difference of 0.0.

## What failed

- On the 2 development seeds, the baseline ordering RR below SO reproduced on 1 of 2. The extension therefore compared GraB with RR only. In the cohort, SO was below RR on 5 of 7 seeds, so RR below SO did not reproduce at 10 epochs.
- No run failed and no amendment was needed: 21 of 21 cohort runs exited 0.

## Limits

- One dataset, one convex model, 10 of 100 epochs, one machine and one BLAS. The non-convex LeNet results, the memory claims and the timing claims were not tested.
- Our code is a reimplementation. Initialization uses NumPy's generator rather than PyTorch's stream, and pairs are formed after a per-seed shuffle rather than from the file order.
- 7 seeds. The sign test cannot go below p = 0.0156 at this n.
- The paper's values are read by eye from a figure. No table and no released logs exist.
- The MNIST license was not verified.

## Unrun

- The released PyTorch script `lg_mnist.sh` at commit 5eafc137, which needs torch and torchvision.
- 100-epoch runs, which would test whether RR falls below SO later in training.
- A rerun on a different machine or BLAS (protocol tolerance 1e-4).
- Candidate 2 from IDEAS.md (ordering-unit size).
- A search for later replications.
