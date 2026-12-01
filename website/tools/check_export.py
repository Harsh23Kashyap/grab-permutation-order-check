"""Check an exported seed comparison against the published data.json. Exit 0 only if every field matches."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CANDIDATES = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]
METHODS = {"rr", "so"}


def load_data():
    for path in CANDIDATES:
        if os.path.exists(path):
            with open(path) as f:
                return json.load(f)
    sys.exit("FAIL no data.json found beside this checker")


def main(path):
    with open(path) as f:
        exp = json.load(f)
    data = load_data()
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own sha256")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("export data_sha256 differs from data.json")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    known = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= known:
        problems.append("claim_ids missing or unknown")
    methods = exp.get("methods", [])
    if len(methods) != 2 or methods[0] != "grab" or methods[1] not in METHODS:
        problems.append("methods must be ['grab', 'rr'] or ['grab', 'so']")
    seed = next((s for s in data["seeds"] if s["seed"] == exp.get("seed")), None)
    if seed is None:
        problems.append(f"seed {exp.get('seed')} not in data.json")
    elif not problems:
        for field in ("train_loss", "test_acc", "max_prefix_norm"):
            for m in methods:
                if exp.get(field, {}).get(m) != seed[field][m]:
                    problems.append(f"{field}.{m} differs from data.json")
        lower = seed["train_loss"]["grab"] < seed["train_loss"][methods[1]]
        if exp.get("grab_loss_lower") is not lower:
            problems.append("grab_loss_lower does not follow from the losses")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", os.path.basename(path))
    return 1 if problems else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: python3 check_export.py <export.json>")
    sys.exit(main(sys.argv[1]))
