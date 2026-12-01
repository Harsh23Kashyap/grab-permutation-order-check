"""Primary endpoint and secondary measures from results/extension, as PROTOCOL.md defines them. Writes results/extension-summary.json once."""
import gzip
import json
import math
import os
import statistics
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = os.path.join(PKG, "results", "extension")
OUT = os.path.join(PKG, "results", "extension-summary.json")
SEEDS = tuple(range(1000, 1007))
T_CRIT_DF6 = 2.446911851  # two-sided 95%, df 6
TIE = 0.005


def epoch10(method, seed):
    with open(os.path.join(RUN, f"{method}-seed{seed}.jsonl")) as f:
        rows = [json.loads(line) for line in f if line.strip()]
    row = [r for r in rows if r["epoch"] == 10]
    assert len(row) == 1, (method, seed)
    return row[0]


def run_seconds(method, seed):
    with gzip.open(os.path.join(RUN, f"{method}-seed{seed}.receipt.json.gz"), "rt") as f:
        return json.load(f).get("seconds")


def sign_test_two_sided(pos, n):
    k = min(pos, n - pos)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def main():
    if os.path.exists(OUT):
        sys.exit(f"{OUT} exists; never overwritten")
    per_seed = []
    for s in SEEDS:
        rr, gb, so = (epoch10(m, s) for m in ("rr", "grab", "so"))
        per_seed.append({
            "seed": s,
            "D": rr["train_loss"] - gb["train_loss"],
            "train_loss": {"rr": rr["train_loss"], "grab": gb["train_loss"], "so": so["train_loss"]},
            "test_acc": {"rr": rr["test_acc"], "grab": gb["test_acc"], "so": so["test_acc"]},
            "max_prefix_norm": {"rr": rr["max_prefix_norm"], "grab": gb["max_prefix_norm"], "so": so["max_prefix_norm"]},
            "seconds": {m: run_seconds(m, s) for m in ("rr", "grab", "so")},
        })
    d = [p["D"] for p in per_seed]
    n = len(d)
    mean, sd = statistics.mean(d), statistics.stdev(d)
    hw = T_CRIT_DF6 * sd / math.sqrt(n)
    lo, hi = mean - hw, mean + hw
    pos = sum(x > 0 for x in d)
    neg = sum(x < 0 for x in d)
    p_sign = sign_test_two_sided(pos, n)
    mech = sum(p["max_prefix_norm"]["grab"] < p["max_prefix_norm"]["rr"] for p in per_seed)

    if lo > 0 and neg == 0 and pos == n:
        verdict = "holds"
    elif lo > -TIE and hi < TIE:
        verdict = "tie"
    elif neg >= 1 and lo <= 0:
        verdict = "fails"
    elif neg >= 1:
        verdict = "inconclusive (interval above 0, but at least 1 negative seed; every-seed claim fails)"
    else:
        verdict = "inconclusive"
    target_met = lo > 0 and pos == n

    acc_diff = [p["test_acc"]["grab"] - p["test_acc"]["rr"] for p in per_seed]
    summary = {
        "protocol": "PROTOCOL.md (sealed results/freeze.json)",
        "n_seeds": n,
        "primary": {
            "endpoint": "D = RR train loss minus GraB train loss at epoch 10",
            "mean_D": mean, "sd_D": sd, "ci95": [lo, hi], "half_width": hw,
            "seeds_D_positive": pos, "seeds_D_negative": neg,
            "sign_test_p_two_sided": p_sign,
            "target": "mean D > 0, 95% t interval above 0, D > 0 in 7 of 7 seeds",
            "target_met": target_met,
            "verdict": verdict,
        },
        "mechanism": {"seeds_grab_prefix_below_rr": mech, "of": n, "target": "7 of 7", "met": mech == n},
        "secondary": {
            "test_acc_grab_minus_rr": {"mean": statistics.mean(acc_diff), "min": min(acc_diff), "max": max(acc_diff)},
            "seeds_so_loss_below_rr": sum(p["train_loss"]["so"] < p["train_loss"]["rr"] for p in per_seed),
            "seeds_so_prefix_below_rr": sum(p["max_prefix_norm"]["so"] < p["max_prefix_norm"]["rr"] for p in per_seed),
            "seeds_so_prefix_below_grab": sum(p["max_prefix_norm"]["so"] < p["max_prefix_norm"]["grab"] for p in per_seed),
            "mean_seconds": {m: statistics.mean(p["seconds"][m] for p in per_seed) for m in ("rr", "grab", "so")},
        },
        "per_seed": per_seed,
    }
    with open(OUT, "x") as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary["primary"], indent=1))
    print(json.dumps(summary["mechanism"]))
    print(json.dumps(summary["secondary"], indent=1))


if __name__ == "__main__":
    main()
