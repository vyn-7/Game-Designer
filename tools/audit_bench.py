#!/usr/bin/env python3
"""Benchmark reliability audit: classify every bench case by grader reality.

Usage:
  python3 tools/audit_bench.py             # report (exit 0 if registry is complete)
  python3 tools/audit_bench.py --strict    # exit 1 if any case is human_blocked/archived_probe

Reads bench/cases/*/*.yaml and bench/oracles.yaml (tier registry). This checks that the
repository's reliability claims match implemented graders/oracles. It does not run agents,
does not create game artifacts, and does not substitute for human validation.
"""
from __future__ import annotations

import argparse
import collections
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
TIERS_ORDER = ["deterministic_oracle", "artifact_grader", "fixture_grader", "archived_probe", "human_blocked"]


def load_cases() -> dict:
    cases = {}
    for p in sorted((ROOT / "bench/cases").rglob("*.yaml")):
        c = yaml.safe_load(p.read_text())
        if isinstance(c, dict) and c.get("id"):
            cases[c["id"]] = c
    return cases


def load_registry() -> dict:
    path = ROOT / "bench/oracles.yaml"
    if not path.is_file():
        return {}
    entries = yaml.safe_load(path.read_text()) or []
    return {e["id"]: e for e in entries if isinstance(e, dict) and e.get("id")}


def audit() -> dict:
    cases = load_cases()
    registry = load_registry()
    problems = []
    for cid in sorted(set(cases) - set(registry)):
        problems.append(f"{cid}: missing from bench/oracles.yaml")
    for cid in sorted(set(registry) - set(cases)):
        problems.append(f"{cid}: in bench/oracles.yaml but no such case")
    by_tier = collections.Counter()
    rows = []
    for cid in sorted(cases):
        c = cases[cid]
        e = registry.get(cid, {})
        tier = e.get("tier", "missing")
        by_tier[tier] += 1
        kinds = [ch.get("kind") for ch in c.get("checks") or []]
        oracle = e.get("oracle")
        oracle_paths = [p.strip() for p in str(oracle).split(";")] if oracle else []
        for op in oracle_paths:
            if op and not (ROOT / op).exists():
                problems.append(f"{cid}: oracle path missing: {op}")
        if tier == "deterministic_oracle":
            exp = c.get("expected")
            if kinds != ["auto"] or not isinstance(exp, list) or not all(type(v) is int for v in exp):
                problems.append(f"{cid}: deterministic_oracle requires one auto check and integer expected[]")
        rows.append({"id": cid, "family": c.get("family"), "tier": tier,
                     "grader_status": e.get("grader_status"), "check_kinds": kinds,
                     "human_checks": e.get("human_checks")})
    ceiling = None
    scores = ROOT / "eval/results/decisions/scores.json"
    if scores.is_file():
        try:
            ceiling = json.loads(scores.read_text()).get("summary", {}).get("by_arm")
        except Exception:
            ceiling = None
    blocked = [r["id"] for r in rows if r["tier"] in ("human_blocked", "archived_probe")]
    return {"total_cases": len(cases), "by_tier": dict(by_tier), "rows": rows,
            "problems": problems, "blocked_cases": blocked, "decision_pilot_by_arm": ceiling}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--strict", action="store_true", help="fail if any case is human_blocked or probe-only")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    report = audit()
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"Cases: {report['total_cases']}")
        for tier in TIERS_ORDER:
            if tier in report["by_tier"]:
                print(f"  {tier}: {report['by_tier'][tier]}")
        if report["decision_pilot_by_arm"]:
            print(f"Decision pilot by arm (ceiling warning if all 100%): {report['decision_pilot_by_arm']}")
        print(f"Blocked/probe-only ({len(report['blocked_cases'])}): {', '.join(report['blocked_cases'])}")
        for p in report["problems"]:
            print(f"PROBLEM {p}")
    if report["problems"]:
        return 1
    if args.strict and report["blocked_cases"]:
        print("STRICT FAIL: human-blocked/probe-only cases remain (expected until graders/human review exist).")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
