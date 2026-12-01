# Gap

## Demonstrated

GraB (arXiv 2205.10733v3) orders examples each epoch by balancing gradients centered on the previous epoch's mean, using O(d) memory. Figure 2(a) shows, on MNIST logistic regression (d = 7,850, 60,000 training images, pairs of examples as the ordering unit, 100 epochs), lower full training loss and higher test accuracy for GraB than for random reshuffling (RR) and shuffle once (SO). The theory assumes smooth objectives and uses a probabilistic balancing rule (Algorithm 6); the experiments use the plain sign rule (Algorithm 5) and untuned hyperparameters copied from RR.

## Reproducible here

The MNIST logistic regression runs on this laptop in about 1.7 s per epoch with a NumPy reimplementation (`src/grab_lr.py`). On 2 development seeds at 10 epochs, GraB's training loss was below RR's at every epoch from 5 to 10 (12 of 12 epoch checks) and below SO's at epoch 10 (2 of 2). RR below SO held on 1 of 2 seeds. Details in BASELINE_FIDELITY.md.

## Weakness

- Figure 2(a) shows one curve per method with no seed count and no error bars. Near epoch 100 the RR loss curve jitters within a band about 0.03 wide (0.24 to 0.27, read by eye), so the size of the GraB gap relative to seed noise is not shown.
- The paper attributes the gain to a lower average gradient error (prefix sums of centered gradients), but the logistic regression figure reports loss and accuracy only, not the error itself.

## Prior work

- The paper's own Figure 3(b) shows a fixed order taken from a finished GraB run matches GraB, and 1-step GraB tracks SO. It does not report seed replicates.
- Lu, Meng and De Sa (ICLR 2022, "A General Analysis of Example-Selection for Stochastic Gradient Descent", https://openreview.net/forum?id=7gWSJrP3opB) introduced the average gradient error and the greedy ordering GraB replaces; I met it in the reading as the source of Eq. 2.
- CD-GraB (arXiv 2302.00845) extends GraB to distributed workers. I read only its metadata and license.
- No later-work search was run (quick depth).

## Outcomes

- Useful: across a pre-fixed set of fresh seeds, the RR minus GraB training-loss gap at epoch 10 is positive in every seed, its 95% interval excludes 0, and GraB's measured prefix-sum norm is below RR's in every seed.
- Tie: the interval for the gap overlaps an equivalence margin of plus or minus 0.005 in loss.
- Failure: the gap is negative in any seed or its interval includes 0; or the loss gap holds while the prefix-norm ordering does not, which would leave the paper's mechanism unsupported in this setting.
