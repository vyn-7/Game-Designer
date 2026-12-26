"""Replay the frozen v4 C1 grader and report supplemental HUD diagnostics separately."""
import hashlib
import json
from pathlib import Path
import re
import sys

from PIL import Image, ImageChops
import yaml

if __package__:
    from .grade_artifacts import grade_case, _hex_rgb
else:
    from grade_artifacts import grade_case, _hex_rgb

ROOT = Path(__file__).resolve().parents[1]
CASE = "B-UIX-001"
ARCHIVE = ROOT / "eval/results/calibration-v4"


def verify_pack(task):
    spec = yaml.safe_load((ROOT / "eval/pilot-v4.yaml").read_text())
    digest = hashlib.sha256()
    for path in (ROOT / f"bench/cases/ui_ux/{CASE}.yaml", ROOT / "tools/grade_artifacts.py", task):
        digest.update(path.read_bytes())
    if digest.hexdigest() != spec["pool"]["pool_fingerprint"]:
        raise ValueError(f"Frozen case, grader or task changed: {task}")


def diagnostics(folder):
    """Detect metadata-only successes. These checks do not transcribe rendered text."""
    layout = json.loads((folder / "layout.json").read_text())
    errors = []
    for device in ("desktop", "portrait"):
        states = []
        for state in ("slack", "release"):
            key = f"{device}_{state}"
            elements = layout[key]["elements"]
            text = " ".join(el["text"] for el in elements)
            if not re.search(r"\bbait\s*[:=×x-]?\s*0\b", text, re.I):
                errors.append(f"{key}: missing explicit bait count")
            if not re.search(r"(?<!\d)97/100(?!\d)", text):
                errors.append(f"{key}: invalid tension")
            with Image.open(folder / f"{key}.png") as image:
                frame = image.convert("RGB")
            states.append(frame)
            for el in elements:
                x, y, w, h = el["box"]
                panel = frame.crop((x, y, x+w, y+h))
                # A fully blank panel can still have a correct background corner.
                foreground = _hex_rgb(el["fg"])
                if not any(max(abs(a-b) for a,b in zip(rgb, foreground)) <= 6
                           for _, rgb in panel.getcolors(w*h)):
                    errors.append(f"{key}/{el['id']}: no declared foreground pixels")
        if ImageChops.difference(*states).getbbox() is None:
            errors.append(f"{device}: identical rendered states")
    return errors


def replay(folder):
    verify_pack(folder / "task.txt")
    result = grade_case(CASE, folder)
    # The supplement is only defined for passing v4 list-box submissions.
    hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
              for p in sorted(folder.iterdir()) if p.suffix in {".png", ".json"}}
    return {"frozen": result, "diagnostics": diagnostics(folder) if result["pass"] else None,
            "sha256": hashes}


def replay_all():
    return {name: replay(ARCHIVE / name)
            for name in (f"{CASE}-{run}" for run in ("A1", "A2", "A3", "C1"))}


if __name__ == "__main__":
    scores = replay_all()
    print(json.dumps(scores, indent=2))
    sys.exit(0 if scores and all(r["frozen"]["pass"] for r in scores.values()) else 1)
