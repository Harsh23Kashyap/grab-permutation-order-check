# Substance

## What an expert learns

Over 7 sealed seeds at 10 epochs, GraB's loss advantage over random reshuffling on MNIST logistic regression (mean 0.0287, 95% interval 0.0220 to 0.0354) is about 4 times its seed-to-seed sd of 0.0073, and GraB's prefix-sum norm sits below random reshuffling's on all 7 seeds, which supports the paper's stated mechanism in this setting.

## Strongest objection

This is a NumPy reimplementation at 10 of 100 epochs on one convex task, not the released PyTorch code, and shuffle once beat random reshuffling on 5 of 7 seeds, which the paper's figure does not show; the gap at epoch 100 and on the non-convex models remains untested.

## Auditor verdict

Accept. All 9 claims in claims.json trace to their evidence files and match the stored values (see AUDIT.md). The primary result rests on 7 of 7 sealed seeds with a 95% interval half-width of 0.0067, inside the protocol's 0.010 floor; an independent validator passed 9 of 9 checks and a clean rerun reproduced 1,680 of 1,680 values. The limits in the strongest objection appear on the site and in the email. Open item: the MNIST license is still unverified.
