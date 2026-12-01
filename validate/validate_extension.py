"""Independent validator for the sealed extension run.

Reads only raw JSONL, gzip receipts, results/freeze.json and the summary.
Recomputes the primary endpoint and every reported count from PROTOCOL.md
definitions, then plants corruptions and checks each one is rejected.
Usage: python3 validate/validate_extension.py [results_dir] [out_json]
"""
import copy
import gzip
import hashlib
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEEDS = list(range(1000, 1007))
METHODS = ("rr", "grab", "so")
EPOCHS = 10
N_TRAIN, N_TEST = 60000, 10000
T975_DF6 = 2.4469118511449692  # two-sided 95% t quantile, df 6
FIELDS = ("method", "seed", "epoch", "train_loss", "train_acc", "test_loss", "test_acc", "max_prefix_norm", "seconds")


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load(rdir):
    runs, receipts = {}, {}
    for m in METHODS:
        for s in SEEDS:
            tag = f"{m}-seed{s}"
            with open(os.path.join(rdir, f"{tag}.jsonl")) as f:
                runs[tag] = [json.loads(line) for line in f if line.strip()]
            with gzip.open(os.path.join(rdir, f"{tag}.receipt.json.gz"), "rt") as f:
                receipts[tag] = json.load(f)
    extra = sorted(f for f in os.listdir(rdir) if f.endswith(".jsonl") and f != "progress.jsonl"
                   and f[:-6] not in runs)
    return {"runs": runs, "receipts": receipts, "extra_files": extra}


def stats(data):
    r = data["runs"]
    last = {tag: rows[-1] for tag, rows in r.items()}
    d = [last[f"rr-seed{s}"]["train_loss"] - last[f"grab-seed{s}"]["train_loss"] for s in SEEDS]
    n = len(d)
    mean = sum(d) / n
    sd = math.sqrt(sum((x - mean) ** 2 for x in d) / (n - 1))
    hw = T975_DF6 * sd / math.sqrt(n)
    pos = sum(x > 0 for x in d)
    neg = sum(x < 0 for x in d)
    k = min(pos, neg)
    p = min(1.0, 2 * sum(math.comb(pos + neg, i) for i in range(k + 1)) / 2 ** (pos + neg))
    ta = [last[f"grab-seed{s}"]["test_acc"] - last[f"rr-seed{s}"]["test_acc"] for s in SEEDS]
    pn = {m: [last[f"{m}-seed{s}"]["max_prefix_norm"] for s in SEEDS] for m in METHODS}
    secs = {m: sum(data["receipts"][f"{m}-seed{s}"]["seconds"] for s in SEEDS) / n for m in METHODS}
    return {
        "D": d, "mean_D": mean, "sd_D": sd, "ci95": [mean - hw, mean + hw], "half_width": hw,
        "seeds_D_positive": pos, "seeds_D_negative": neg, "sign_test_p_two_sided": p,
        "target_met": mean > 0 and mean - hw > 0 and pos == n,
        "seeds_grab_prefix_below_rr": sum(g < q for g, q in zip(pn["grab"], pn["rr"])),
        "test_acc_grab_minus_rr": {"mean": sum(ta) / n, "min": min(ta), "max": max(ta)},
        "seeds_so_loss_below_rr": sum(last[f"so-seed{s}"]["train_loss"] < last[f"rr-seed{s}"]["train_loss"] for s in SEEDS),
        "seeds_so_prefix_below_rr": sum(a < b for a, b in zip(pn["so"], pn["rr"])),
        "seeds_so_prefix_below_grab": sum(a < b for a, b in zip(pn["so"], pn["grab"])),
        "mean_seconds": secs,
    }


def structural_checks(data, src_sha):
    """Identity, ordering, split and receipt checks; returns list of (name, ok, detail)."""
    out = []
    bad = []
    for tag, rows in data["runs"].items():
        m, s = tag.split("-seed")
        s = int(s)
        if [row.get("epoch") for row in rows] != list(range(1, EPOCHS + 1)):
            bad.append(f"{tag}: epochs {[row.get('epoch') for row in rows]}")
        for row in rows:
            if set(row) != set(FIELDS):
                bad.append(f"{tag}: fields {sorted(row)}")
            if row.get("method") != m or row.get("seed") != s:
                bad.append(f"{tag} e{row.get('epoch')}: identity {row.get('method')}/{row.get('seed')}")
    out.append(("identity and epoch order (21 runs x 10 epochs)", not bad, "; ".join(bad[:5]) or "210 of 210 rows ok"))

    split_bad = []
    for tag, rows in data["runs"].items():
        for row in rows:
            for key, n in (("train_acc", N_TRAIN), ("test_acc", N_TEST)):
                v = row[key] * n
                if abs(v - round(v)) > 1e-6 or not 0 <= row[key] <= 1:
                    split_bad.append(f"{tag} e{row['epoch']} {key}={row[key]}")
    out.append(("accuracies are counts over 60,000 train and 10,000 test images", not split_bad,
                "; ".join(split_bad[:5]) or "420 of 420 values are k/60000 or k/10000"))

    cohort = sorted({int(t.split("-seed")[1]) for t in data["runs"]})
    out.append(("cohort is seeds 1000 to 1006, no extra run files",
                cohort == SEEDS and not data["extra_files"], f"seeds {cohort}, extra {data['extra_files']}"))

    rbad = []
    for tag, rec in data["receipts"].items():
        m, s = tag.split("-seed")
        cmd = rec.get("cmd", [])
        if rec.get("returncode") != 0 or rec.get("timed_out"):
            rbad.append(f"{tag}: returncode {rec.get('returncode')}")
        if cmd[cmd.index("--method") + 1] != m or cmd[cmd.index("--seed") + 1] != s or cmd[cmd.index("--epochs") + 1] != str(EPOCHS):
            rbad.append(f"{tag}: receipt cmd args")
        if not cmd[cmd.index("--out") + 1].endswith(f"{tag}.jsonl"):
            rbad.append(f"{tag}: receipt out path")
        if list(rec.get("input_sha256", {}).values()) != [src_sha]:
            rbad.append(f"{tag}: src sha {rec.get('input_sha256')}")
        try:
            printed = json.loads(rec["stdout"].strip().splitlines()[-1])
        except (KeyError, IndexError, ValueError):
            printed = None
        if printed != data["runs"][tag][-1]:
            rbad.append(f"{tag}: receipt stdout differs from JSONL epoch 10")
    out.append(("receipts: exit 0, args, sealed src sha, stdout equals JSONL epoch 10", not rbad,
                "; ".join(rbad[:5]) or "21 of 21 receipts ok"))
    return out


def summary_checks(st, summary):
    out = []
    p = summary["primary"]
    close = lambda a, b: abs(a - b) <= 1e-12
    out.append(("primary mean_D, sd, CI, half-width match summary",
                close(st["mean_D"], p["mean_D"]) and close(st["sd_D"], p["sd_D"]) and close(st["half_width"], p["half_width"])
                and all(close(a, b) for a, b in zip(st["ci95"], p["ci95"])),
                f"recomputed mean {st['mean_D']:.6f}, CI {st['ci95'][0]:.6f} to {st['ci95'][1]:.6f}"))
    out.append(("sign counts, sign test p and verdict match",
                st["seeds_D_positive"] == p["seeds_D_positive"] and st["seeds_D_negative"] == p["seeds_D_negative"]
                and close(st["sign_test_p_two_sided"], p["sign_test_p_two_sided"])
                and st["target_met"] == p["target_met"] and p["verdict"] == ("holds" if st["target_met"] else p["verdict"]),
                f"{st['seeds_D_positive']} of 7 positive, p = {st['sign_test_p_two_sided']}"))
    sec = summary["secondary"]
    out.append(("mechanism and secondary counts match",
                st["seeds_grab_prefix_below_rr"] == summary["mechanism"]["seeds_grab_prefix_below_rr"]
                and all(st[k] == sec[k] for k in ("seeds_so_loss_below_rr", "seeds_so_prefix_below_rr", "seeds_so_prefix_below_grab"))
                and all(close(st["test_acc_grab_minus_rr"][k], sec["test_acc_grab_minus_rr"][k]) for k in ("mean", "min", "max"))
                and all(abs(st["mean_seconds"][m] - sec["mean_seconds"][m]) < 1e-9 for m in METHODS),
                f"grab prefix below rr {st['seeds_grab_prefix_below_rr']} of 7; so loss below rr {st['seeds_so_loss_below_rr']} of 7"))
    per = {row["seed"]: row for row in summary["per_seed"]}
    out.append(("per-seed D matches", sorted(per) == SEEDS and all(close(per[s]["D"], st["D"][i]) for i, s in enumerate(SEEDS)),
                "7 of 7 seeds"))
    return out


def all_checks(data, summary, src_sha):
    checks = structural_checks(data, src_sha)
    if all(ok for _, ok, _ in checks):
        checks += summary_checks(stats(data), summary)
    return checks


def corruptions(data):
    def reorder(d):
        rows = d["runs"]["grab-seed1003"]
        rows[8], rows[9] = rows[9], rows[8]

    def score_change(d):
        d["runs"]["grab-seed1002"][-1]["train_loss"] -= 0.01

    def membership_drop(d):
        for m in METHODS:
            d["runs"].pop(f"{m}-seed1006")
            d["receipts"].pop(f"{m}-seed1006")

    def membership_add(d):
        d["extra_files"].append("rr-seed0.jsonl")

    def label_flip(d):
        r = d["runs"]
        r["rr-seed1004"], r["grab-seed1004"] = r["grab-seed1004"], r["rr-seed1004"]

    def label_flip_consistent(d):
        """Swap RR and GraB including the method fields and receipts, so only the summary can catch it."""
        r, rc = d["runs"], d["receipts"]
        r["rr-seed1001"], r["grab-seed1001"] = r["grab-seed1001"], r["rr-seed1001"]
        for tag, m in (("rr-seed1001", "rr"), ("grab-seed1001", "grab")):
            for row in r[tag]:
                row["method"] = m
            rc[tag]["stdout"] = json.dumps(r[tag][-1]) + "\n"

    def test_count(d):
        d["runs"]["rr-seed1000"][-1]["test_acc"] += 0.00003

    return [("reorder two epochs", reorder), ("score change on epoch 10 loss", score_change),
            ("membership change: drop seed 1006", membership_drop), ("membership change: add dev seed 0 file", membership_add),
            ("label flip RR and GraB files", label_flip), ("label flip with consistent method fields", label_flip_consistent),
            ("test accuracy not a count over 10,000", test_count)]


def run_corruption(name, fn, data, summary, src_sha):
    d = copy.deepcopy(data)
    fn(d)
    try:
        checks = all_checks(d, summary, src_sha)
        rejected = not all(ok for _, ok, _ in checks)
    except (KeyError, ValueError, IndexError):
        rejected = True
    return {"name": name, "rejected": rejected}


def main():
    rdir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PKG, "results", "extension")
    out_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(PKG, "results", "extension-validation.json")
    freeze = json.load(open(os.path.join(PKG, "results", "freeze.json")))
    seal_changed = [f for f, h in freeze["files"].items() if sha256(os.path.join(PKG, f)) != h]
    src_sha = freeze["files"]["src/grab_lr.py"]
    summary_path = os.path.join(PKG, "results", "extension-summary.json")
    summary = json.load(open(summary_path))
    data = load(rdir)
    checks = [("sealed files unchanged since freeze", not seal_changed, f"changed: {seal_changed}" if seal_changed else "9 of 9 hashes match")]
    checks += all_checks(data, summary, src_sha)
    st = stats(data)
    ctests = [run_corruption(n, f, data, summary, src_sha) for n, f in corruptions(data)]
    inputs = {os.path.relpath(os.path.join(rdir, f), PKG): sha256(os.path.join(rdir, f))
              for f in sorted(os.listdir(rdir)) if f.endswith((".jsonl", ".gz"))}
    inputs["results/extension-summary.json"] = sha256(summary_path)
    inputs["results/freeze.json"] = sha256(os.path.join(PKG, "results", "freeze.json"))
    rec = {
        "validator": "validate/validate_extension.py",
        "inputs": inputs,
        "passed": all(ok for _, ok, _ in checks) and all(t["rejected"] for t in ctests),
        "checks": [{"name": n, "ok": ok, "detail": d} for n, ok, d in checks],
        "corruption_tests": ctests,
        "recomputed": {"primary_endpoint": st["mean_D"], "ci95": st["ci95"], "sd_D": st["sd_D"],
                       "seeds_D_positive": st["seeds_D_positive"], "sign_test_p_two_sided": st["sign_test_p_two_sided"],
                       "seeds_grab_prefix_below_rr": st["seeds_grab_prefix_below_rr"],
                       "seeds_so_loss_below_rr": st["seeds_so_loss_below_rr"],
                       "test_acc_grab_minus_rr": st["test_acc_grab_minus_rr"]},
    }
    with open(out_path, "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"passed": rec["passed"], "checks_ok": sum(c["ok"] for c in rec["checks"]), "of": len(rec["checks"]),
                      "rejected": sum(t["rejected"] for t in ctests), "of_corruptions": len(ctests)}))


if __name__ == "__main__":
    main()
