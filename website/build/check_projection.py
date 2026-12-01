"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    summary = json.load(open(os.path.join(PKG, "results", "extension-summary.json")))
    by_seed = {s["seed"]: s for s in summary["per_seed"]}
    if len(data["seeds"]) != len(by_seed) or data["n_seeds"] != summary["n_seeds"]:
        problems.append("seed count differs from results/extension-summary.json")
    for s in data["seeds"]:
        src = by_seed.get(s["seed"])
        if not src or any(s[k] != src[k] for k in ("D", "train_loss", "test_acc", "max_prefix_norm")):
            problems.append(f"seed {s['seed']} differs from results/extension-summary.json")
    for k, v in data["primary"].items():
        if summary["primary"][k] != v:
            problems.append(f"primary.{k} differs from results/extension-summary.json")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
