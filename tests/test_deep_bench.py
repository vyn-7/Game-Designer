import json
import pytest
import yaml

from tools import deep_bench as bench
from tools.deep_sensitivity import ARCHIVE, audit


def test_blind_pack_and_replay(tmp_path):
    bench.prepare(tmp_path)
    for cid in bench.MODULES:
        d = tmp_path / cid
        assert [p.name for p in d.iterdir()] == ["task.txt"]
        spec = yaml.safe_load(bench.case_path(cid).read_text())
        assert (d / "task.txt").read_text() == spec["prompt"].strip()+"\n\n"+spec["deliverable"].strip()+"\n"
    assert bench.replay(ARCHIVE) == json.loads((ARCHIVE / "scores.json").read_text())
    assert audit() == json.loads((ARCHIVE / "sensitivity.json").read_text())


@pytest.mark.parametrize("raw", ['{"x":1,"x":2}', '[NaN]', 'null', '[]', '{}', 'not json'])
def test_invalid_artifacts_fail_closed(tmp_path, raw):
    path = tmp_path / "answer.json"
    path.write_text(raw)
    for cid in bench.MODULES:
        assert not bench.score(cid, path)["pass"]
