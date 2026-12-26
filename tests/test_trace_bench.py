import json

import pytest
import yaml

from tools import trace_bench as bench

ARCHIVE = bench.ROOT / "eval/results/calibration-v6"


def test_pack_contents_and_freeze(tmp_path, monkeypatch):
    bench.prepare(tmp_path)
    for cid in bench.MODULES:
        d = tmp_path / cid
        assert [p.name for p in d.iterdir()] == ["task.txt"]
        spec = yaml.safe_load(bench.case_path(cid).read_text())
        assert (d / "task.txt").read_text() == spec["prompt"].strip()+"\n\n"+spec["deliverable"].strip()+"\n"
    monkeypatch.setattr(bench, "fingerprint", lambda: "changed")
    with pytest.raises(ValueError, match="Frozen"):
        bench.replay(ARCHIVE)


@pytest.mark.parametrize("raw", ['{"x":1,"x":2}', '[NaN]', 'null', '[]', '{}', 'not json'])
def test_invalid_submissions(tmp_path, raw):
    path = tmp_path / "answer.json"
    path.write_text(raw)
    for cid in bench.MODULES:
        assert not bench.score(cid, path)["pass"]


def test_archived_scores():
    assert bench.replay(ARCHIVE) == json.loads((ARCHIVE / "scores.json").read_text())


def test_repair_diagnostics():
    from tools.trace_sensitivity import audit

    counts = audit()
    assert counts == json.loads((ARCHIVE / "sensitivity.json").read_text())
    for row in counts.values():
        assert row["total"] == sum(row[k] for k in ("both", "neither", "c3_only", "c4_only"))
        assert min(row.values()) > 0
