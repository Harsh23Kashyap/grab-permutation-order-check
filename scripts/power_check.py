"""Discriminating-power check on the development slice (seeds 0 and 1). Writes results/power-check.json once."""
import json
import math
import os
import statistics as st

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(PKG, "results", "baseline")


def curve(m, s):
    return [json.loads(l) for l in open(os.path.join(B, f"{m}-seed{s}.jsonl"))]


T95 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306}  # two-sided 95% t quantile by df
out = {"dev_seeds": [0, 1]}
d = [curve("rr", s)[9]["train_loss"] - curve("grab", s)[9]["train_loss"] for s in (0, 1)]
out["dev_D_epoch10"] = d
# Noise proxy: spread of RR training loss across epochs 5 to 10 within each dev run (RR is the noisy arm).
rr_sd = [st.stdev([r["train_loss"] for r in curve("rr", s)[4:10]]) for s in (0, 1)]
grab_sd = [st.stdev([r["train_loss"] for r in curve("grab", s)[4:10]]) for s in (0, 1)]
out["rr_within_run_sd_ep5_10"] = rr_sd
out["grab_within_run_sd_ep5_10"] = grab_sd
sd_d = max(rr_sd) + max(grab_sd)  # conservative: sum rather than root-sum-square
out["assumed_sd_of_D"] = sd_d
out["precision_floor_halfwidth"] = 0.005
rows = []
for n in range(2, 10):
    hw = T95[n - 1] * sd_d / math.sqrt(n)
    rows.append({"n": n, "ci95_halfwidth": round(hw, 5), "sign_test_two_sided_p_if_all_positive": 2 * 0.5 ** n})
out["by_n"] = rows
ok = [r["n"] for r in rows if r["ci95_halfwidth"] <= 0.005 and r["sign_test_two_sided_p_if_all_positive"] < 0.05]
out["smallest_n_clearing_both"] = min(ok) if ok else None
out["can_show_ordering"] = all(x > 0 for x in d)
with open(os.path.join(PKG, "results", "power-check.json"), "x") as f:
    json.dump(out, f, indent=1)
print(json.dumps(out, indent=1))
