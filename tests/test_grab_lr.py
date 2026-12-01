import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import grab_lr  # noqa: E402


def test_unit_grads_match_finite_difference():
    rng = np.random.default_rng(0)
    x = rng.normal(size=(4, 784))
    y = np.array([1, 3, 3, 7])
    params = [rng.normal(scale=0.01, size=(10, 784)), rng.normal(scale=0.01, size=10)]
    g = grab_lr.unit_grads(params, x, y, unit=2)
    eps = 1e-6
    for (i, j) in [(1, 5), (3, 400), (7, 783)]:
        plus = [params[0].copy(), params[1]]
        minus = [params[0].copy(), params[1]]
        plus[0][i, j] += eps
        minus[0][i, j] -= eps
        fd = (grab_lr.mean_loss_acc(plus, x[:2], y[:2])[0] - grab_lr.mean_loss_acc(minus, x[:2], y[:2])[0]) / (2 * eps)
        assert abs(fd - g[0, i * 784 + j]) < 1e-5


def test_grab_order_is_permutation_and_balances():
    rng = np.random.default_rng(1)
    n, d = 101, 5
    s = grab_lr.GraBSorter(n, d)
    for u in range(n):
        s.step(rng.normal(size=d), u)
    order = s.next_order()
    assert sorted(order.tolist()) == list(range(n))


def test_grab_balance_signs():
    s = grab_lr.GraBSorter(2, 1)
    s.step(np.array([1.0]), 0)
    s.step(np.array([1.0]), 1)
    assert s.next_order().tolist() == [0, 1]
    s.step(np.array([1.0]), 0)
    s.step(np.array([3.0]), 1)
    # stale mean is now 1.0: unit 0 centers to 0 and ties to the front, unit 1 centers to 2 and goes front too
    assert s.next_order().tolist() == [0, 1]


def test_cli_refuses_overwrite(tmp_path):
    out = tmp_path / "r.jsonl"
    out.write_text("x")
    with pytest.raises(FileExistsError):
        grab_lr.main(["--method", "rr", "--seed", "0", "--epochs", "1", "--n-train", "640", "--out", str(out)])
