#!/usr/bin/env python3
"""Prepare baseline calibration packs and grade answers.

Usage:
  python3 tools/prepare_calibration.py --prepare OUTDIR
  python3 tools/prepare_calibration.py --prepare OUTDIR --ids-file IDS.json
  python3 tools/prepare_calibration.py --grade ROOT

Screening packs hold prompt and deliverable only.
Expected values never enter pack files.
Grading reuses tools.decision_eval grading.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tools.decision_eval import grade, inventory, unique  # noqa: E402

ARCHIVED_A = [f"B-{p}-{i:03d}" for p in ("MEC", "VISUAL", "WORLD") for i in range(1, 5)]


def screening_batches(cases: dict) -> dict:
    """Remaining deterministic cases grouped by prefix. Archived A cases excluded."""
    batches = {}
    for cid in sorted(cases):
        if cid in ARCHIVED_A:
            continue
        prefix = cid.split("-")[1]
        batches.setdefault(f"CAL-{prefix}-A1", []).append(cid)
    return batches


def fingerprint(cases: dict, ids: list) -> str:
    payload = [
        {"id": cid, "prompt": cases[cid]["prompt"],
         "deliverable": cases[cid]["deliverable"], "expected": cases[cid]["expected"]}
        for cid in sorted(ids)
    ]
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


def questions_only(cases: dict, ids: list) -> dict:
    return {cid: {"prompt": cases[cid]["prompt"], "deliverable": cases[cid]["deliverable"]}
            for cid in ids}


def prepare(outdir: Path, batches: dict, cases: dict | None = None) -> dict:
    cases = cases or inventory()
    manifest = {}
    for name, ids in sorted(batches.items()):
        unknown = [c for c in ids if c not in cases]
        if unknown:
            raise ValueError(f"{name}: unknown case ids {unknown}")
        folder = outdir / name
        folder.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(questions_only(cases, ids), indent=2, sort_keys=True)
        (folder / "questions.json").write_text(payload)
        blob = (payload + fingerprint(cases, ids)).encode()
        manifest[name] = {"ids": ids, "sha256": hashlib.sha256(blob).hexdigest(),
                          "fingerprint": fingerprint(cases, ids)}
    return manifest


def grade_root(root: Path, cases: dict | None = None) -> dict:
    cases = cases or inventory()
    results = {}
    for folder in sorted(p for p in root.iterdir() if p.is_dir()):
        answers_path = folder / "answers.json"
        questions_path = folder / "questions.json"
        if not answers_path.is_file() or not questions_path.is_file():
            continue
        ids = list(json.loads(questions_path.read_text()))
        subset = {cid: cases[cid] for cid in ids}
        answers = json.loads(answers_path.read_text(), object_pairs_hook=unique)
        results[folder.name] = grade(subset, answers)
    return results


def classify(passes: list) -> str:
    """Pilot retention rule frozen in eval/pilot-v1.yaml before calibration runs."""
    total = len(passes)
    won = sum(1 for p in passes if p)
    lost = total - won
    if total >= 3 and won == 0:
        return "broken_or_too_hard"
    if won and lost and total >= 3:
        return "retained_pilot"
    if won and lost:
        return "needs_confirmation"
    if won:
        return "provisional_ceiling"
    return "needs_confirmation"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    group = ap.add_mutually_exclusive_group(required=True)
    group.add_argument("--prepare", type=Path)
    group.add_argument("--grade", type=Path)
    ap.add_argument("--ids-file", type=Path, help="JSON object mapping batch name to case id list")
    args = ap.parse_args(argv)
    cases = inventory()
    if args.grade:
        print(json.dumps(grade_root(args.grade, cases), indent=2, sort_keys=True))
        return 0
    if args.ids_file:
        batches = json.loads(args.ids_file.read_text(), object_pairs_hook=unique)
    else:
        batches = screening_batches(cases)
    manifest = prepare(args.prepare, batches, cases)
    manifest_path = args.prepare / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True))
    total = sum(len(v["ids"]) for v in manifest.values())
    print(f"Prepared {len(manifest)} batches covering {total} cases in {args.prepare}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
