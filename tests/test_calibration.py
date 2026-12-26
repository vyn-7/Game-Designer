"""Calibration pack partitioning, classification, and fingerprint checks."""
import json

from tools.prepare_calibration import ARCHIVED_A, classify, fingerprint, screening_batches
from tools.decision_eval import inventory


def test_screening_batches_exclude_archived_baseline_cases():
    cases = inventory()
    batches = screening_batches(cases)
    screened = [cid for ids in batches.values() for cid in ids]
    assert len(screened) == 66
    assert len(set(screened)) == 66
    assert not (set(screened) & set(ARCHIVED_A))
    assert set(screened) | set(ARCHIVED_A) == set(cases)


def test_classification_rules():
    assert classify([True]) == "provisional_ceiling"
    assert classify([True, True, True]) == "provisional_ceiling"
    assert classify([False]) == "needs_confirmation"
    assert classify([True, False]) == "needs_confirmation"
    assert classify([True, False, False]) == "retained_pilot"
    assert classify([True, True, False]) == "retained_pilot"
    assert classify([False, False, False]) == "broken_or_too_hard"
    assert classify([False, False, False, False]) == "broken_or_too_hard"


def test_fingerprint_changes_with_prompt():
    cases = inventory()
    ids = ["B-MEC-001"]
    original = fingerprint(cases, ids)
    cases["B-MEC-001"] = dict(cases["B-MEC-001"], prompt="changed prompt")
    assert fingerprint(cases, ids) != original
    assert fingerprint(inventory(), ids) == original


def test_pack_manifest_fingerprints_match_frozen_pool():
    import yaml
    frozen = yaml.safe_load(open("eval/pilot-v1.yaml"))
    cases = inventory()
    assert frozen["pool"]["pool_fingerprint"] == fingerprint(cases, sorted(cases))
