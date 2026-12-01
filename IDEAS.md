# Ideas

## Candidates

1. Seed-replicated gap with a mechanism readout: rerun GraB and RR over a fixed set of fresh seeds, report the paired training-loss gap with an interval, and log the maximum prefix-sum norm of centered pair gradients each epoch for both methods. Cost: about 4 minutes.
2. Ordering-unit size: rerun with gradients over groups of 8 or 16 examples instead of 2, holding the step's effective batch at 64, to test the paper's statement that coarser units shrink the gain. Cost: under 10 minutes, but it changes the accumulation count and needs a new baseline.
3. Tie-break check: the code uses `<=` and the paper `<`. Measure whether the choice changes the order or the loss. Likely a null with little to learn.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is Lu, Meng and De Sa, ICLR 2022 (https://openreview.net/forum?id=7gWSJrP3opB), which defines the average gradient error that candidate 1 measures. Candidate 1 is a replication with error bars and a mechanism readout, not a new method.

## Chosen hypothesis

Candidate 1. Hypothesis: on MNIST logistic regression with the paper's settings, GraB lowers epoch 10 full training loss relative to RR in every seed, and it does so because its order keeps the prefix sums of centered pair gradients smaller. Outcomes that can be told apart:

- Mechanism and effect both hold: loss gap positive in every seed with an interval above 0, and GraB's epoch 10 maximum prefix norm below RR's in every seed.
- Effect without mechanism: loss gap holds, prefix-norm ordering fails in at least one seed.
- No effect: the loss gap's interval includes 0 or any seed has a negative gap.

The development slice also showed SO with a lower prefix norm than RR (355 and 367 against 490 and 496) but no clear loss advantage, so the prefix norm alone may not predict loss across methods. That is recorded as a secondary measure, not the hypothesis.
