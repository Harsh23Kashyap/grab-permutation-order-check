"""Clean rerun of every cohort run (RR, GraB, SO on seeds 1000 to 1006) into a new directory.

Uses the existing locked venv (no new environment build), runs the sealed src/grab_lr.py as a
subprocess with bytecode writing off, no user site packages and isolated mode, then compares
every logged field except wall time with the sealed results per PROTOCOL.md "Rerun tolerance".
Usage: python3 validate/rerun_clean.py
"""
import hashlib
import json
import os
import subprocess
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
SRC = os.path.join(PKG, "src", "grab_lr.py")
SEALED = os.path.join(PKG, "results", "extension")
OUT = os.path.join(PKG, "results", "rerun-clean")
SEEDS = range(1000, 1007)
METHODS = ("rr", "grab", "so")
TOL = 1e-9  # PROTOCOL.md: same machine, epoch 10 training loss within 1e-9
EXCLUDED = ("seconds",)


def main():
    freeze = json.load(open(os.path.join(PKG, "results", "freeze.json")))
    with open(SRC, "rb") as f:
        if hashlib.sha256(f.read()).hexdigest() != freeze["files"]["src/grab_lr.py"]:
            sys.exit("src/grab_lr.py differs from the seal")
    os.makedirs(OUT)  # fails if it exists; never overwrite
    env = {"PATH": "/usr/bin:/bin", "HOME": os.environ.get("HOME", ""), "PYTHONDONTWRITEBYTECODE": "1",
           "PYTHONNOUSERSITE": "1", "PYTHONHASHSEED": "0"}
    commands, differences, compared, max_abs = [], [], [], 0.0
    exact = 0
    for seed in SEEDS:
        for m in METHODS:
            tag = f"{m}-seed{seed}"
            out = os.path.join(OUT, f"{tag}.jsonl")
            cmd = [PY, "-B", "-I", SRC, "--method", m, "--seed", str(seed), "--epochs", "10", "--out", out]
            commands.append(" ".join(cmd))
            t0 = time.time()
            r = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=900)
            with open(os.path.join(OUT, "progress.jsonl"), "a") as f:
                f.write(json.dumps({"tag": tag, "returncode": r.returncode, "seconds": round(time.time() - t0, 3)}) + "\n")
            if r.returncode != 0:
                differences.append({"run": tag, "error": f"exit {r.returncode}", "stderr": r.stderr[-500:]})
                continue
            new = [json.loads(x) for x in open(out) if x.strip()]
            old = [json.loads(x) for x in open(os.path.join(SEALED, f"{tag}.jsonl")) if x.strip()]
            if len(new) != len(old):
                differences.append({"run": tag, "error": f"{len(new)} rows vs {len(old)}"})
                continue
            for a, b in zip(old, new):
                for k in a:
                    if k in EXCLUDED:
                        continue
                    compared.append(f"{tag}/epoch{a['epoch']}/{k}")
                    va, vb = a[k], b.get(k)
                    if va == vb:
                        exact += 1
                        continue
                    if isinstance(va, float) and isinstance(vb, float):
                        diff = abs(va - vb)
                        max_abs = max(max_abs, diff)
                        if diff <= TOL:
                            continue
                    differences.append({"run": tag, "epoch": a["epoch"], "field": k, "sealed": va, "rerun": vb})
    rec = {
        "label": "clean rerun",
        "environment": "existing locked venv environment/.venv (numpy 2.3.5, Python 3.13.14, from environment/uv.lock); "
                       "no new environment build; python -B -I, PYTHONDONTWRITEBYTECODE=1, PYTHONNOUSERSITE=1, minimal env; "
                       "new output directory results/rerun-clean; same machine",
        "commands": commands,
        "compared": ["<method>-seed<seed>/epoch<1..10>/<field> for fields method, seed, epoch, train_loss, train_acc, "
                     "test_loss, test_acc, max_prefix_norm; 21 runs"],
        "n_values_compared": len(compared),
        "n_exact": exact,
        "max_abs_float_difference": max_abs,
        "excluded_fields": list(EXCLUDED),
        "tolerances": {"float fields": TOL, "other fields": "exact"},
        "matched": not differences and len(compared) == 21 * 10 * 8,
        "differences": differences,
    }
    with open(os.path.join(PKG, "results", "rerun.json"), "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({k: rec[k] for k in ("matched", "n_values_compared", "n_exact", "max_abs_float_difference")}))


if __name__ == "__main__":
    main()
