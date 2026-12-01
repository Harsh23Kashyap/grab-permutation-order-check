"""Sealed evaluation run: RR, SO and GraB on cohort seeds 1000 to 1006, 10 epochs. Checks the seal, refuses to overwrite."""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, "../../toolkit")
from prt import integrity  # noqa: E402

PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
SRC = os.path.join(PKG, "src", "grab_lr.py")
OUT = os.path.join(PKG, "results", "extension")
SEEDS = tuple(range(1000, 1007))
METHODS = ("rr", "grab", "so")


def preflight():
    changed = integrity.check_seal(PKG)
    if changed:
        sys.exit(f"seal check failed: {changed}")
    if os.path.exists(OUT):
        sys.exit(f"{OUT} exists; results are never overwritten")


def main():
    preflight()
    os.makedirs(OUT)
    for seed in SEEDS:
        for method in METHODS:
            tag = f"{method}-seed{seed}"
            cmd = [PY, SRC, "--method", method, "--seed", str(seed), "--epochs", "10",
                   "--out", os.path.join(OUT, f"{tag}.jsonl")]
            r = integrity.run_with_receipt(cmd, os.path.join(OUT, f"{tag}.receipt.json.gz"), timeout=900, inputs=[SRC])
            integrity.append_progress(os.path.join(OUT, "progress.jsonl"),
                                      {"tag": tag, "returncode": r["returncode"], "seconds": r["seconds"]})
            if r["returncode"] != 0:
                sys.exit(f"{tag} failed; kept receipt")
    print(json.dumps({"done": True, "out": OUT}))


if __name__ == "__main__":
    main()
