import json
import shutil

from PIL import Image
import pytest

from tools.replay_hud import ARCHIVE, CASE, replay, verify_pack


@pytest.fixture
def copy_run(tmp_path):
    return shutil.copytree(ARCHIVE / f"{CASE}-A1", tmp_path / "run")


def test_screening_pack_rejects_drift(copy_run):
    task = copy_run / "task.txt"
    task.write_text(task.read_text().replace("an object holding ", ""))
    with pytest.raises(ValueError, match="Frozen"):
        verify_pack(task)


def test_missing_bait_is_not_the_zero_in_100(copy_run):
    manifest = copy_run / "layout.json"
    data = json.loads(manifest.read_text())
    elements = data["desktop_slack"]["elements"]
    elements[:] = [e for e in elements if e["id"] != "bait"]
    manifest.write_text(json.dumps(data))
    result = replay(copy_run)
    assert result["frozen"]["pass"]
    assert result["diagnostics"] == ["desktop_slack: missing explicit bait count"]


def test_blank_panel_detected_despite_valid_metadata(copy_run):
    frame = "portrait_release"
    panel = json.loads((copy_run / "layout.json").read_text())[frame]["elements"][0]
    path = copy_run / f"{frame}.png"
    x, y, w, h = panel["box"]
    with Image.open(path) as img:
        img = img.convert("RGB")
    img.paste(panel["bg"], (x, y, x+w, y+h))
    img.save(path)
    result = replay(copy_run)
    assert result["frozen"]["pass"]
    assert result["diagnostics"] == [f"{frame}/{panel['id']}: no declared foreground pixels"]


def test_unchanged_warning_state(copy_run):
    shutil.copyfile(copy_run / "desktop_slack.png", copy_run / "desktop_release.png")
    assert "desktop: identical rendered states" in replay(copy_run)["diagnostics"]


def test_frozen_scores_and_screening_classification():
    import yaml
    from tools.replay_hud import ROOT, replay_all
    from tools.prepare_calibration import classify

    scores = replay_all()
    assert scores == json.loads((ARCHIVE / "scores.json").read_text())
    outcome = yaml.safe_load((ROOT / "eval/pilot-v4-outcome.yaml").read_text())
    baseline = [scores[f"{CASE}-{run}"]["frozen"]["pass"] for run in outcome["screening"]]
    assert baseline == [record["pass"] for record in outcome["screening"].values()]
    assert classify(baseline[:1]) == classify(baseline) == outcome["classification"]
    assert scores[f"{CASE}-C1"]["frozen"]["pass"] == outcome["supplemental"]["C1"]["pass"]
