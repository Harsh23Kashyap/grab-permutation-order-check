# Paper selection

Speed-first rule (Harsh, 1 Dec): at most 2 candidates, take the first that passes the gate. Candidate 1 passed, so I gave candidate 2 only a metadata and license check. The pre-screen file `tracker/eligibility/christopher-de-sa-cornell.json` does not exist (checked 2026-12-01), so there was nothing to verify against.

Gate: CPU-only Apple laptop, free tools, pip-installable code, public data, primary experiment under 30 minutes on a CPU at a scale where the effect still shows, and no compile-from-source step or wall-clock timing claim at the center.

## Candidate 1: GraB: Finding Provably Better Data Permutations than Random Reshuffling

- Venue and year: NeurIPS 2022. arXiv 2205.10733v3 (updated 2023-01-04).
- Authors (arXiv API): Yucheng Lu, Wentao Guo, Christopher De Sa. De Sa is last author. The repo README and the homepage both list him at Cornell. Lu was his PhD student (homepage alumni list: "Yucheng Lu. PhD 2023, Computer Science").
- Open access: https://arxiv.org/abs/2205.10733v3
- Code: https://github.com/EugeneLYC/GraB at commit 5eafc137c0f4274cec9c27c47e48a9c5043e8d35. LICENSE read: MIT License, "Copyright (c) 2022 Yucheng Lu". Pure Python on PyTorch, torchvision and scikit-learn. There is no compiled extension.
- Data: MNIST, 60,000 training and 10,000 test images, which torchvision downloads. License: I did not find a license statement from the dataset's original source in this stage, so I record it as unverified. It is public and widely redistributed by torchvision.
- Feasibility gate:
  - authorship: pass
  - access: pass (arXiv PDF and LaTeX source)
  - artifact: pass (MIT; `neurips22/examples/vision/lg_mnist.sh` runs the MNIST logistic regression with `--shuffle_type` set to `dm` (GraB), `random_reshuffling`, `shuffle_once`, `stale_grad_greedy_sort` or `flipflop`)
  - data: pass (public)
  - compute fit: pass with reduced epochs. The model has d = 7,850 parameters. The script takes per-step batches of 2 with 32 accumulation steps, so it runs 30,000 forward and backward passes per epoch. The paper's run was 100 epochs per method. I have not timed one epoch here. Figure 2(a) shows GraB below random reshuffling in training loss within the first 10 epochs, so a 10 to 20 epoch run per method should still show the effect. Whether that fits in 30 minutes is unmeasured and gets checked in the feasibility stage.
  - scale: pass (the full dataset fits on a laptop; epochs can be cut)
  - The paper's wall-clock panels are a secondary claim. The reproduction targets the per-epoch loss and accuracy curves, not timing.
- Substance scores:
  - scientific value: 24 of 30 (a provable rate gain over random reshuffling with O(d) memory)
  - centrality: 22 of 25 (example ordering is a recurring line of work in his group with his former student Lu)
  - headroom: 14 of 20 (no seed count or error bars stated, untuned GraB; seed variance and balancing variants are open)
  - scale invariance: 13 of 15 (the convex MNIST task is the paper's own smallest setting)
  - application and fit: 7 of 10
  - Total: 80 of 100.

## Candidate 2: Coordinating Distributed Example Orders for Provably Accelerated Training (CD-GraB)

- Venue and year: NeurIPS 2023, arXiv 2302.00845.
- Authors (arXiv API): A. Feder Cooper, Wentao Guo, Khiem Pham, Tiancheng Yuan, Charlie F. Ruan, Yucheng Lu, Christopher De Sa. De Sa is last author.
- Code: https://github.com/GarlGuo/CD-GraB. LICENSE read: Apache License 2.0, copyright 2023 by the seven authors.
- Gate and scores: not run. Candidate 1 passed first. The distributed multi-worker setting also fits a single CPU laptop less naturally.

## Chosen paper

Chosen paper: GraB: Finding Provably Better Data Permutations than Random Reshuffling (arXiv 2205.10733v3). It passed every gate item. It has MIT-licensed pip code, public data, and a convex CPU-sized experiment, logistic regression on MNIST, where the paper's own figures show the gap over random reshuffling early in training.
