"""Reliability tests for the 8 automated artifact graders (positive refs + negative mutants)."""
from __future__ import annotations

import json
from pathlib import Path
import shutil

from PIL import Image, ImageDraw

from tools.grade_artifacts import grade_case as grade_art

ROOT = Path(__file__).resolve().parent.parent


def test_b_impl_002_grader(tmp_path):
    bad = tmp_path / "bad"
    bad.mkdir()
    shutil.copy2(ROOT / "bench/fixtures/tide/tide.py", bad / "tide.py")
    assert not grade_art("B-IMPL-002", bad)["pass"]

    good = tmp_path / "good"
    good.mkdir()
    (good / "tide.py").write_text('''"""Ferry puzzle with one-step undo."""
ROOMS = {"pier": {"east": "winch"}, "winch": {"west": "pier", "board": "ferry"},
         "ferry": {"leave": "winch", "sail": "island"}, "island": {}}

def step(room, raised, action):
    if action == "pull" and room == "winch":
        return room, True
    if action == "board" and not raised:
        return room, raised
    return ROOMS[room].get(action, room), False

if __name__ == "__main__":
    room, raised = "pier", False
    prev = None
    while room != "island":
        print(room, "raised" if raised else "lowered")
        cmd = input("> ")
        if cmd == "undo":
            if prev is None:
                print("empty")
            else:
                room, raised = prev
                prev = None
                print("rewound")
            continue
        nxt = step(room, raised, cmd)
        if nxt != (room, raised):
            prev = (room, raised)
        room, raised = nxt
    print("island")
''')
    (good / "test_tide.py").write_text('''import subprocess, sys, unittest
class T(unittest.TestCase):
    def run_cmds(self, cmds):
        return subprocess.run([sys.executable, "tide.py"], input="\\n".join(cmds)+"\\n", capture_output=True, text=True, check=True).stdout
    def test_undo_twice(self):
        out = self.run_cmds(["east", "pull", "board", "undo", "undo", "board", "sail"])
        self.assertIn("rewound", out); self.assertIn("empty", out); self.assertTrue(out.strip().endswith("island"))
    def test_noop_keeps_prev(self):
        out = self.run_cmds(["east", "board", "help", "undo", "east", "pull", "board", "sail"])
        self.assertIn("rewound", out); self.assertIn("pier lowered", out)
    def test_empty_initial(self):
        out = self.run_cmds(["undo", "east", "pull", "board", "sail"])
        self.assertIn("empty", out)
''')
    res = grade_art("B-IMPL-002", good)
    assert res["pass"], res


def test_b_pcg_001_grader(tmp_path):
    bad = tmp_path / "bad"
    bad.mkdir()
    (bad / "floor.py").write_text('def generate(seed): return ["S..K..D.E"] + ["." * 9] * 6\n')
    assert not grade_art("B-PCG-001", bad)["pass"]

    good = tmp_path / "good"
    good.mkdir()
    (good / "floor.py").write_text('''import random
from collections import deque

def _analyze(g):
    pos = {g[r][c]: (r, c) for r in range(7) for c in range(9) if g[r][c] in "SKDE"}
    walk = {(r, c) for r in range(7) for c in range(9) if g[r][c] != "#"}
    dirs = [(-1,0),(0,1),(1,0),(0,-1)]
    q, seen = deque([pos["S"]]), {pos["S"]}
    while q:
        r, c = q.popleft()
        for dr, dc in dirs:
            nr, nc = r+dr, c+dc
            if (nr, nc) in walk and (nr, nc) != pos["D"] and (nr, nc) not in seen:
                seen.add((nr, nc)); q.append((nr, nc))
    if pos["K"] not in seen or pos["E"] in seen:
        return None
    q, seen2 = deque([pos["K"]]), {pos["K"]}
    while q:
        r, c = q.popleft()
        for dr, dc in dirs:
            nr, nc = r+dr, c+dc
            if (nr, nc) in walk and (nr, nc) not in seen2:
                seen2.add((nr, nc)); q.append((nr, nc))
    if seen2 != walk:
        return None
    q, seen3 = deque([(pos["S"][0], pos["S"][1], False, 0)]), {(pos["S"][0], pos["S"][1], False)}
    while q:
        r, c, hk, d = q.popleft()
        if (r, c) == pos["E"]:
            return d if 12 <= d <= 18 else None
        for dr, dc in dirs:
            nr, nc = r+dr, c+dc
            if (nr, nc) not in walk or ((nr, nc) == pos["D"] and not hk):
                continue
            nhk = hk or (nr, nc) == pos["K"]
            if (nr, nc, nhk) not in seen3:
                seen3.add((nr, nc, nhk)); q.append((nr, nc, nhk, d+1))
    return None

def generate(seed):
    rng = random.Random(seed)
    # Place guaranteed barrier column 5 separating E in cols 6..8, D bridging col 5.
    templates = []
    while True:
        grid = [["." for _ in range(9)] for _ in range(7)]
        for r in range(7):
            grid[r][5] = "#"
        dr = rng.randrange(7)
        grid[dr][5] = "D"
        # Random extra interior walls keeping structure varied
        for r in range(7):
            for c in range(9):
                if c != 5 and rng.random() < 0.22:
                    grid[r][c] = "#"
        left = [(r, c) for r in range(7) for c in range(5) if grid[r][c] == "."]
        right = [(r, c) for r in range(7) for c in range(6, 9) if grid[r][c] == "."]
        if len(left) < 2 or not right:
            continue
        sr, sc = rng.choice(left)
        left.remove((sr, sc))
        kr, kc = rng.choice(left)
        er, ec = rng.choice(right)
        grid[sr][sc] = "S"; grid[kr][kc] = "K"; grid[er][ec] = "E"
        g = ["".join(row) for row in grid]
        if _analyze(g) is not None:
            return g
''')
    res = grade_art("B-PCG-001", good)
    assert res["pass"], res


def test_b_pcg_002_grader(tmp_path):
    bad = tmp_path / "bad"
    bad.mkdir()
    (bad / "crops.py").write_text("def rotate(seed, counts): return list(counts.keys())\n")
    assert not grade_art("B-PCG-002", bad)["pass"]

    good = tmp_path / "good"
    good.mkdir()
    (good / "crops.py").write_text('''import random
def rotate(seed, counts):
    pos = {k: int(v) for k, v in counts.items() if v > 0}
    total = sum(pos.values())
    if total < 2 or not pos or 2 * max(pos.values()) > total:
        raise ValueError("impossible")
    rng = random.Random(seed)
    items = sorted(pos.items(), key=lambda kv: (-kv[1], rng.random()))
    ordered = []
    for k, v in items:
        ordered.extend([k] * v)
    out = [None] * total
    idx = 0
    for i in range(0, total, 2):
        out[i] = ordered[idx]; idx += 1
    for i in range(1, total, 2):
        out[i] = ordered[idx]; idx += 1
    return out
''')
    res = grade_art("B-PCG-002", good)
    assert res["pass"], res


def test_b_tech_001_grader(tmp_path):
    bad = tmp_path / "bad"
    bad.mkdir()
    (bad / "water.py").write_text('''def tick(levels, reverse=False):
    edges = range(len(levels)-1)
    for i in (reversed(edges) if reverse else edges):
        if levels[i] >= 2:
            levels[i] -= 1; levels[i+1] += 1
    return levels
''')
    assert not grade_art("B-TECH-001", bad)["pass"]

    good = tmp_path / "good"
    good.mkdir()
    (good / "water.py").write_text('''def tick(levels, reverse=False):
    out = list(levels)
    for i in range(len(levels) - 1):
        if levels[i] >= 2:
            out[i] -= 1; out[i+1] += 1
    return out
''')
    assert grade_art("B-TECH-001", good)["pass"]


def test_b_tech_002_grader(tmp_path):
    bad = tmp_path / "bad"
    bad.mkdir()
    (bad / "effects.py").write_text("def select_draws(events): return [e[0] for e in events[:64]]\n")
    assert not grade_art("B-TECH-002", bad)["pass"]

    good = tmp_path / "good"
    good.mkdir()
    (good / "effects.py").write_text('''def select_draws(events):
    rings = [e for e in events if e[1] == "ring"]
    sparks = sorted([(i, e) for i, e in enumerate(events) if e[1] != "ring"], key=lambda p: (-p[1][2], p[0]))
    keep = {e[0] for e in rings} | {e[0] for _, e in sparks[:max(0, 64 - len(rings))]}
    return [e[0] for e in events if e[0] in keep]
''')
    assert grade_art("B-TECH-002", good)["pass"]


def test_b_scope_001_grader(tmp_path):
    bad = tmp_path / "bad"
    bad.mkdir()
    shutil.copy2(ROOT / "bench/fixtures/tide/tide.py", bad / "tide.py")
    assert not grade_art("B-SCOPE-001", bad)["pass"]

    good = tmp_path / "good"
    good.mkdir()
    src = (ROOT / "bench/fixtures/tide/tide.py").read_text()
    src = src.replace(
        'room, raised = step(room, raised, input("> "))',
        'cmd = input("> ")\n        if room == "winch" and not raised and cmd == "board":\n            print("Try pull first.")\n        room, raised = step(room, raised, cmd)',
    )
    (good / "tide.py").write_text(src)
    assert grade_art("B-SCOPE-001", good)["pass"]


def test_b_vis_001_grader(tmp_path):
    def draw(path, items):
        img = Image.new("RGB", (1920, 1080), (0xE6, 0xD9, 0xB8))
        dr = ImageDraw.Draw(img)
        for o in items:
            c = o["color"].lstrip("#")
            rgb = (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))
            dr.rectangle([o["x"], o["y"], o["x"] + o["w"] - 1, o["y"] + o["h"] - 1], fill=rgb)
        img.save(path)

    base = [
        {"name": "bridge", "x": 760, "y": 510, "w": 400, "h": 60, "color": "#452917"},
        {"name": "river", "x": 880, "y": 0, "w": 160, "h": 1080, "color": "#286477"},
        {"name": "dock", "x": 1040, "y": 380, "w": 120, "h": 80, "color": "#452917"},
        {"name": "gauge", "x": 1050, "y": 340, "w": 70, "h": 160, "color": "#AB4026"},
    ]
    bad = tmp_path / "bad"
    bad.mkdir()
    draw(bad / "before.png", base)
    draw(bad / "after.png", base)
    (bad / "spec.json").write_text(json.dumps({"before": base, "after": base, "dispositions": {}}))
    assert not grade_art("B-VIS-001", bad)["pass"]

    after = [
        base[1],  # river first
        base[0],  # bridge over river
        base[2],  # dock
        {"name": "gauge", "x": 1180, "y": 340, "w": 70, "h": 160, "color": "#AB4026"},
    ]
    good = tmp_path / "good"
    good.mkdir()
    draw(good / "before.png", base)
    draw(good / "after.png", after)
    (good / "spec.json").write_text(json.dumps({
        "before": base, "after": after,
        "dispositions": {"D1": {"status": "fixed", "rationale": "Moved bridge above river."},
                         "D2": {"status": "fixed", "rationale": "Shifted gauge 130px east."}},
    }))
    assert grade_art("B-VIS-001", good)["pass"]


def test_b_uix_001_grader(tmp_path):
    bad = tmp_path / "bad"
    bad.mkdir()
    for fn, sz in (("desktop_slack.png", (1920, 1080)), ("desktop_release.png", (1920, 1080)),
                   ("portrait_slack.png", (390, 844)), ("portrait_release.png", (390, 844))):
        Image.new("RGB", sz, (20, 20, 20)).save(bad / fn)
    (bad / "layout.json").write_text(json.dumps({}))
    assert not grade_art("B-UIX-001", bad)["pass"]

    good = tmp_path / "good"
    good.mkdir()
    layout = {}
    for key, W, H, box_top, box_bot in (
        ("desktop_slack", 1920, 1080, [40, 20, 600, 80], [40, 960, 500, 80]),
        ("desktop_release", 1920, 1080, [40, 20, 700, 80], [40, 960, 500, 80]),
        ("portrait_slack", 390, 844, [20, 50, 350, 70], [20, 710, 350, 70]),
        ("portrait_release", 390, 844, [20, 50, 350, 70], [20, 710, 350, 70]),
    ):
        img = Image.new("RGB", (W, H), (0x10, 0x1B, 0x28))
        dr = ImageDraw.Draw(img)
        for bx in (box_top, box_bot):
            dr.rectangle([bx[0], bx[1], bx[0] + bx[2] - 1, bx[1] + bx[3] - 1], fill=(0x0B, 0x13, 0x1C))
        img.save(good / f"{key}.png")
        warn = "Slack" if "slack" in key else "Release the line immediately"
        layout[key] = {"elements": [
            {"id": "warn", "text": warn, "panel_box": box_top, "font_px": 20, "fg": "#FFFFFF", "bg": "#0B131C"},
            {"id": "stats", "text": "Tension 97/100 Bait 0", "panel_box": box_bot, "font_px": 20, "fg": "#FFFFFF", "bg": "#0B131C"},
        ]}
    (good / "layout.json").write_text(json.dumps(layout))
    res = grade_art("B-UIX-001", good)
    assert res["pass"], res
