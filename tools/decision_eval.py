"""Prepare question-only packs, or grade JSON answers with a frozen case fingerprint."""
import argparse
import hashlib
import json
from pathlib import Path
import random

import yaml

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "eval/results/decisions"


def vector(value):
    return isinstance(value, list) and bool(value) and all(type(i) is int for i in value)


def grade(cases, answers):
    if not isinstance(answers, dict) or set(answers) - cases.keys():
        raise ValueError("Expected an object with known case IDs")
    return {key: vector(answers.get(key)) and answers[key] == case["expected"]
            for key, case in cases.items()}


def unique(pairs):
    data = {}
    for key, value in pairs:
        if key in data:
            raise ValueError(f"Duplicate key {key}")
        data[key] = value
    return data


def inventory():
    cases = {}
    for path in sorted((ROOT / "bench/cases").glob("*/*.yaml")):
        case = yaml.safe_load(path.read_text())
        if "expected" not in case:
            continue
        key = case["id"]
        if key in cases or not vector(case["expected"]) or len(case["checks"]) != 1 or case["checks"][0]["kind"] != "auto":
            raise ValueError(f"Bad decision case {key}")
        cases[key] = case
    return cases


def batches(cases):
    groups = {}
    for key in sorted(cases):
        _, prefix, number = key.split("-")
        for arm in ("ABCD" if prefix in {"MEC", "VISUAL", "WORLD"} and int(number) <= 4 else "C"):
            block = "pilot" if int(number) <= 4 and prefix != "LAB" else "extra"
            if block == "extra":
                # Keep at most two specialist guides in any supplemental pack.
                skill = cases[key]["skills_under_test"][0]
                pair = sorted({c["skills_under_test"][0] for c in cases.values()}).index(skill) // 2
                prefix = f"pair{pair}"
            groups.setdefault(f"{prefix}-{block}-{arm}", []).append(key)
    names = sorted(groups)
    random.Random(261226).shuffle(names)
    return {name: groups[name] for name in names}


def materials(name, cases):
    files = {"questions.json": json.dumps({k: {f: c[f] for f in ("prompt", "deliverable")}
                                            for k, c in cases.items()}, indent=2)}
    arm = name[-1]
    if arm == "B":
        files["general.md"] = "Check each constraint, test boundaries, and verify units and answer order."
    if arm in "CD":
        skills = {s for c in cases.values() for s in c["skills_under_test"]}
        if arm == "D":
            skills.add("game-design-router")
            for doc in ("FAILURE_ATLAS", "RELEASE_CHECKLIST"):
                files[doc+".md"] = (ROOT / "docs" / (doc+".md")).read_text()
        for skill in sorted(skills):
            files[skill+".md"] = (ROOT / "skills" / skill / "SKILL.md").read_text()
    return files


def summarize(results):
    by_arm = {a: {"passed": 0, "total": 0} for a in "ABCD"}
    by_batch = {}
    failed_cases = []
    for batch, rows in sorted(results.items()):
        arm = batch[-1]
        p = sum(rows.values())
        t = len(rows)
        by_batch[batch] = {"passed": p, "total": t}
        by_arm[arm]["passed"] += p
        by_arm[arm]["total"] += t
        for cid, ok in sorted(rows.items()):
            if not ok:
                failed_cases.append({"batch": batch, "arm": arm, "case": cid})
    return {"by_arm": by_arm, "by_batch": by_batch, "failed_cases": failed_cases}


def run(destination=None, report=False, require_arm=None):
    cases = inventory()
    manifest, results = {}, {}
    for name, ids in batches(cases).items():
        subset = {k: cases[k] for k in ids}
        files = materials(name, subset)
        data = json.dumps([subset, files], sort_keys=True).encode()
        manifest[name] = {"ids": ids, "sha256": hashlib.sha256(data).hexdigest()}
        if destination:
            folder = destination / name
            folder.mkdir()
            for filename, content in files.items():
                (folder / filename).write_text(content)
        else:
            path = ARCHIVE / name / "answers.json"
            results[name] = grade(subset, json.loads(path.read_text(), object_pairs_hook=unique))
    frozen = ARCHIVE / "manifest.json"
    if destination:
        with frozen.open("x") as out:
            json.dump(manifest, out, indent=2)
        return 0
    if not manifest or manifest != json.loads(frozen.read_text()):
        raise ValueError("Case or guidance drift since preparation")
    if report:
        summary = summarize(results)
        print(json.dumps({"summary": summary, "results": results}, indent=2))
        if require_arm:
            stats = summary["by_arm"][require_arm]
            return int(stats["passed"] != stats["total"])
        return int(bool(summary["failed_cases"]))
    print(json.dumps(results, indent=2))
    return int(not all(all(rows.values()) for rows in results.values()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare", type=Path, help="Existing empty root for a new experiment")
    parser.add_argument("--report", action="store_true", help="Print per-arm and per-batch summary")
    parser.add_argument("--require-arm", choices=list("ABCD"), help="With --report, exit 0 iff specified arm passes 100%")
    args = parser.parse_args()
    raise SystemExit(run(args.prepare, report=args.report, require_arm=args.require_arm))
