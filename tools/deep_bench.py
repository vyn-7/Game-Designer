"""Prepare blind design packs, verify the freeze and grade data-only JSON artifacts."""
import argparse
from hashlib import sha256
from importlib import import_module
import json
from pathlib import Path
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.decision_eval import unique
from tools.prepare_calibration import classify

MODULES = {"B-DEEP-001": "deep_economy", "B-DEEP-002": "deep_encounter",
           "B-DEEP-003": "deep_coop", "B-DEEP-004": "deep_ice"}
FREEZE = ROOT / "eval/pilot-v5.yaml"


def case_path(cid):
    path, = (ROOT / "bench/cases").glob(f"*/{cid}.yaml")
    return path


def task(cid):
    spec = yaml.safe_load(case_path(cid).read_text())
    return spec["prompt"].strip() + "\n\n" + spec["deliverable"].strip() + "\n"


def fingerprint():
    files = [Path(__file__), ROOT / "tools/decision_eval.py", ROOT / "tools/prepare_calibration.py"]
    for cid, module in MODULES.items():
        files.extend([case_path(cid), ROOT / f"tools/{module}.py"])
    return sha256(b"".join(sha256(p.read_bytes()).digest() for p in files)).hexdigest()


def verify():
    spec = yaml.safe_load(FREEZE.read_text())
    if spec["pool_fingerprint"] != fingerprint() or spec["cases"] != list(MODULES):
        raise ValueError("Frozen v5 cases or graders changed")


def prepare(root):
    verify()
    for cid in MODULES:
        d = root / cid
        d.mkdir(parents=True, exist_ok=False)
        (d / "task.txt").write_text(task(cid))


def invalid_number(value):
    raise ValueError(f"Invalid JSON constant {value}")


def score(cid, path):
    spec = yaml.safe_load(case_path(cid).read_text())
    keys = {c["id"].split("-")[-1] for c in spec["checks"]}
    try:
        data = json.loads(path.read_text(), object_pairs_hook=unique, parse_constant=invalid_number)
    except (ValueError, RecursionError):
        return {"pass": False, "error": "invalid_json"}
    checks = import_module("tools." + MODULES[cid]).grade(data)
    if not keys or checks.keys() != keys or any(type(v) is not bool for v in checks.values()):
        raise ValueError("Grader output does not match case checks")
    return {"pass": all(checks.values()), "checks": checks}


def replay(root):
    verify()
    results = {}
    for cid in MODULES:
        d = root / cid
        runs = [score(cid, d / "A1.json")]
        if not runs[0]["pass"]:
            runs += [score(cid, d / f"A{i}.json") for i in (2, 3)]
        results[cid] = {"runs": runs, "classification": classify([r["pass"] for r in runs])}
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    cmd = parser.add_mutually_exclusive_group(required=True)
    cmd.add_argument("--prepare", type=Path)
    cmd.add_argument("--replay", type=Path)
    cmd.add_argument("--grade", choices=MODULES)
    parser.add_argument("answer", nargs="?", type=Path)
    args = parser.parse_args()
    if args.prepare:
        prepare(args.prepare)
    elif args.replay:
        print(json.dumps(replay(args.replay), indent=2))
    else:
        if not args.answer:
            parser.error("--grade needs an answer path")
        verify()
        result = score(args.grade, args.answer)
        print(json.dumps(result, indent=2))
        sys.exit(int(not result["pass"]))
