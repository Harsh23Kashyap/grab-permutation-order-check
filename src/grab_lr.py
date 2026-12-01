"""NumPy reimplementation of the GraB MNIST logistic regression experiment (arXiv 2205.10733v3, Sec. 6, Fig. 2(a)).

Follows the released training loop (EugeneLYC/GraB, MIT): batch of 2 examples per gradient, 32 accumulated
gradients per SGD step, momentum 0.9, weight decay 1e-4, lr 0.01, and Algorithm 5 balancing with the code's
`<=` tie-break. Ordering units are fixed pairs of examples.
"""
import argparse
import gzip
import json
import os
import time

import numpy as np

MNIST_DIR = os.environ.get("MNIST_DIR", "../../cache/datasets/mnist")
METHODS = ("rr", "so", "grab")


def load_mnist(split):
    prefix = "train" if split == "train" else "t10k"
    with gzip.open(os.path.join(MNIST_DIR, f"{prefix}-images-idx3-ubyte.gz")) as f:
        x = np.frombuffer(f.read(), np.uint8, offset=16).reshape(-1, 784)
    with gzip.open(os.path.join(MNIST_DIR, f"{prefix}-labels-idx1-ubyte.gz")) as f:
        y = np.frombuffer(f.read(), np.uint8, offset=8).astype(np.int64)
    x = ((x.astype(np.float32) / 255.0) - 0.1307) / 0.3081
    return x, y


def logits(params, x):
    w, b = params
    return x @ w.T + b


def mean_loss_acc(params, x, y, chunk=10000):
    total, correct = 0.0, 0
    for s in range(0, len(y), chunk):
        z = logits(params, x[s:s + chunk]).astype(np.float64)
        z -= z.max(1, keepdims=True)
        logp = z - np.log(np.exp(z).sum(1, keepdims=True))
        total += -logp[np.arange(len(z)), y[s:s + chunk]].sum()
        correct += int((z.argmax(1) == y[s:s + chunk]).sum())
    return total / len(y), correct / len(y)


def unit_grads(params, x, y, unit):
    """Gradient of the mean cross-entropy over each consecutive group of `unit` examples, flattened (W then b)."""
    z = logits(params, x)
    z -= z.max(1, keepdims=True)
    p = np.exp(z)
    p /= p.sum(1, keepdims=True)
    p[np.arange(len(y)), y] -= 1.0
    k = len(y) // unit
    d = p.reshape(k, unit, 10) / unit
    gw = np.einsum("kuc,kuf->kcf", d, x.reshape(k, unit, 784))
    return np.concatenate([gw.reshape(k, -1), d.sum(1)], axis=1)


class GraBSorter:
    """Algorithm 4 with Algorithm 5 balancing; mirrors StaleGradDiscrepencyMinimizationSort."""

    def __init__(self, n_units, dim):
        self.n = n_units
        self.stale_mean = np.zeros(dim)
        self.next_mean = np.zeros(dim)
        self.cur_sum = np.zeros(dim)
        self.pos = np.zeros(n_units, dtype=np.int64)
        self.first, self.last = 0, n_units

    def step(self, g, unit_id):
        self.next_mean += g / self.n
        c = g - self.stale_mean
        if np.linalg.norm(self.cur_sum + c) <= np.linalg.norm(self.cur_sum - c):
            self.pos[unit_id] = self.first
            self.first += 1
            self.cur_sum += c
        else:
            self.pos[unit_id] = self.last
            self.last -= 1
            self.cur_sum -= c

    def next_order(self):
        # The code's `last` slot starts at n (one past the end) and ties are broken by unit id, as in a stable dict sort.
        order = np.argsort(self.pos, kind="stable")
        self.stale_mean, self.next_mean = self.next_mean, np.zeros_like(self.next_mean)
        self.cur_sum[:] = 0.0
        self.first, self.last = 0, self.n
        return order


def train(method, seed, epochs, n_train=60000, unit=2, accum=32, lr=0.01, momentum=0.9, wd=1e-4, progress=None):
    assert method in METHODS
    rng = np.random.default_rng(seed)
    xtr, ytr = load_mnist("train")
    xte, yte = load_mnist("test")
    sub = rng.permutation(len(ytr))[:n_train]
    xtr, ytr = xtr[sub], ytr[sub]
    n_units = n_train // unit
    bound = 1.0 / np.sqrt(784)
    params = [rng.uniform(-bound, bound, (10, 784)).astype(np.float64),
              rng.uniform(-bound, bound, 10).astype(np.float64)]
    dim = 7850
    buf = np.zeros(dim)
    sorter = GraBSorter(n_units, dim) if method == "grab" else None
    stale_mean = np.zeros(dim)
    order = np.arange(n_units)
    history = []
    for epoch in range(1, epochs + 1):
        t0 = time.time()
        if method == "rr":
            perm = rng.permutation(n_train)
            ex = perm.reshape(n_units, unit)
            order = np.arange(n_units)
        else:
            ex = np.arange(n_train).reshape(n_units, unit)
            if sorter is not None and epoch > 1:
                order = sorter.next_order()
        epoch_mean = np.zeros(dim)
        prefix = np.zeros(dim)
        max_prefix = 0.0
        for s in range(0, n_units, accum):
            ids = order[s:s + accum]
            idx = ex[ids].reshape(-1)
            g = unit_grads(params, xtr[idx], ytr[idx], unit)
            for j, uid in enumerate(ids):
                if sorter is not None:
                    sorter.step(g[j], uid)
                epoch_mean += g[j] / n_units
                prefix += g[j] - stale_mean
                max_prefix = max(max_prefix, float(np.linalg.norm(prefix)))
            flat = np.concatenate([params[0].ravel(), params[1]])
            step = g.mean(0) + wd * flat
            buf = momentum * buf + step if (epoch > 1 or s > 0) else step
            flat = flat - lr * buf
            params = [flat[:7840].reshape(10, 784), flat[7840:]]
        stale_mean = epoch_mean
        tr_loss, tr_acc = mean_loss_acc(params, xtr, ytr)
        te_loss, te_acc = mean_loss_acc(params, xte, yte)
        rec = {"method": method, "seed": seed, "epoch": epoch, "train_loss": tr_loss, "train_acc": tr_acc,
               "test_loss": te_loss, "test_acc": te_acc, "max_prefix_norm": max_prefix if epoch > 1 else None,
               "seconds": round(time.time() - t0, 3)}
        history.append(rec)
        if progress:
            progress(rec)
    return history


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--method", choices=METHODS, required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--epochs", type=int, default=10)
    ap.add_argument("--n-train", type=int, default=60000)
    ap.add_argument("--unit", type=int, default=2)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    with open(a.out, "x") as f:
        hist = train(a.method, a.seed, a.epochs, a.n_train, a.unit,
                     progress=lambda r: (f.write(json.dumps(r) + "\n"), f.flush()))
    print(json.dumps(hist[-1]))


if __name__ == "__main__":
    main()
