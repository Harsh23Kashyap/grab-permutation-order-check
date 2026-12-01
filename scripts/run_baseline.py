"""Development-slice baseline: RR, SO and GraB, seeds 0 and 1, 10 epochs. Writes results/baseline/ and refuses to overwrite."""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, "../../toolkit")
from prt import integrity  # noqa: E402

PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
SRC = os.path.join(PKG, "src", "grab_lr.py")
OUT = os.path.join(PKG, "results", "baseline")


def main():
    os.makedirs(OUT, exist_ok=False)
    for seed in (0, 1):
        for method in ("rr", "so", "grab"):
            tag = f"{method}-seed{seed}"
            cmd = [PY, SRC, "--method", method, "--seed", str(seed), "--epochs", "10",
                   "--out", os.path.join(OUT, f"{tag}.jsonl")]
            r = integrity.run_with_receipt(cmd, os.path.join(OUT, f"{tag}.receipt.json.gz"), timeout=900, inputs=[SRC])
            integrity.append_progress(os.path.join(OUT, "progress.jsonl"),
                                      {"tag": tag, "returncode": r["returncode"], "seconds": r["seconds"]})
            if r["returncode"] != 0:
                sys.exit(f"{tag} failed: {r['stderr'][-500:]}")
    print(json.dumps({"done": True, "out": OUT}))


if __name__ == "__main__":
    main()
