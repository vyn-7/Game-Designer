#!/usr/bin/env python3
"""Deterministic graders for the 8 existing automated code and visual-raster cases.

Usage: python3 tools/grade_artifacts.py <CASE_ID> <SUBMISSION_DIR>

Supported cases: B-IMPL-002, B-PCG-001, B-PCG-002, B-TECH-001, B-TECH-002,
                 B-SCOPE-001, B-VIS-001, B-UIX-001.

Executes local Python from SUBMISSION_DIR with short timeouts. Use isolated
environments for untrusted code. Exit code 0 iff all automated checks pass.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
TIDE_STARTER = ROOT / "bench/fixtures/tide/tide.py"


def _run_py(code: str, cwd: Path, stdin: str = "", timeout: float = 15.0) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-c", code],
        cwd=str(cwd),
        input=stdin,
        capture_output=True,
        text=True,
        timeout=timeout,
    )


def _run_file(script: Path, cwd: Path, stdin: str = "", timeout: float = 5.0) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(script)],
        cwd=str(cwd),
        input=stdin,
        capture_output=True,
        text=True,
        timeout=timeout,
    )


def _hex_rgb(val: str) -> tuple[int, int, int]:
    if not isinstance(val, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", val.strip()):
        raise ValueError(f"Invalid hex color: {val!r}")
    h = val.strip()[1:]
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _wcag_lum(rgb: tuple[int, int, int]) -> float:
    def lin(c: int) -> float:
        s = c / 255.0
        return s / 12.92 if s <= 0.04045 else ((s + 0.055) / 1.055) ** 2.4
    r, g, b = rgb
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def wcag_contrast(fg_hex: str, bg_hex: str) -> float:
    l1, l2 = _wcag_lum(_hex_rgb(fg_hex)), _wcag_lum(_hex_rgb(bg_hex))
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def grade_impl_002(d: Path) -> dict:
    tide = d / "tide.py"
    if not tide.is_file():
        return {"C1": False, "C2": False, "error": "missing tide.py"}
    t1 = _run_file(tide, d, "east\npull\nboard\nundo\nundo\nboard\nsail\n", timeout=3)
    out1 = t1.stdout.lower() if t1.returncode == 0 else ""
    lines1 = [ln.strip() for ln in out1.splitlines() if ln.strip()]
    def _seq_ok(lines, tokens):
        pos = 0
        for tok in tokens:
            found = next((i for i in range(pos, len(lines)) if tok in lines[i]), None)
            if found is None:
                return False
            pos = found + 1
        return True
    c1_trans = (t1.returncode == 0 and lines1 and lines1[-1].endswith("island")
                and _seq_ok(lines1, ["rewound", "winch raised", "empty", "winch raised", "island"]))

    test_proc = _run_py(
        "import unittest, json; s = unittest.defaultTestLoader.discover('.'); "
        "r = unittest.TextTestRunner().run(s); "
        "print('__RES__' + json.dumps({'tests': r.testsRun, 'ok': r.wasSuccessful() and not r.skipped and not r.expectedFailures}))",
        d, timeout=5,
    )
    suite_info = {}
    for ln in test_proc.stdout.splitlines():
        if ln.startswith("__RES__"):
            suite_info = json.loads(ln[7:])
    c1_tests = bool(suite_info.get("ok") and suite_info.get("tests", 0) >= 3)

    t2 = _run_file(tide, d, "east\nboard\nhelp\nundo\neast\npull\nboard\nsail\n", timeout=3)
    lines2 = [ln.strip().lower() for ln in t2.stdout.splitlines() if ln.strip()] if t2.returncode == 0 else []
    c2_trans = (t2.returncode == 0 and lines2 and lines2[-1].endswith("island")
                and _seq_ok(lines2, ["rewound", "pier lowered", "island"]))
    step_probe = _run_py(
        f"""
import importlib.util, json
def load(p, n):
    spec = importlib.util.spec_from_file_location(n, p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
orig = load({str(TIDE_STARTER)!r}, 'orig')
cand = load('tide.py', 'cand')
errs = []
for r in ('pier', 'winch', 'ferry', 'island'):
    for b in (False, True):
        for a in ('east', 'west', 'pull', 'board', 'leave', 'sail', 'help', 'undo'):
            if cand.step(r, b, a) != orig.step(r, b, a):
                errs.append([r, b, a, repr(cand.step(r, b, a)), repr(orig.step(r, b, a))])
print(json.dumps(errs))
""", d, timeout=3,
    )
    step_errs = json.loads(step_proc) if False else (json.loads(step_probe.stdout) if step_probe.returncode == 0 else ["error"])
    return {
        "C1": bool(c1_trans and c1_tests),
        "C2": bool(c2_trans and step_errs == []),
        "details": {"c1_trans": c1_trans, "c1_tests": suite_info, "c2_trans": c2_trans, "step_errors": step_errs[:5]},
    }


def grade_pcg_001(d: Path) -> dict:
    if not (d / "floor.py").is_file():
        return {"C1": False, "C2": False, "C3": False, "error": "missing floor.py"}
    probe = r"""
import json, sys
from collections import deque
import floor

order = [int(x) for x in sys.argv[1].split(',')] if False else None
"""
    script = """
import json
from collections import deque
import floor

def d4_canonical(steps):
    vec = {'N': (-1, 0), 'E': (0, 1), 'S': (1, 0), 'W': (0, -1)}
    rev = {v: k for k, v in vec.items()}
    def rot(r, c): return (c, -r)
    def flip(r, c): return (r, -c)
    cands = []
    for f in (False, True):
        for k in range(4):
            out = []
            for ch in steps:
                r, c = vec[ch]
                if f: r, c = flip(r, c)
                for _ in range(k): r, c = rot(r, c)
                out.append(rev[(r, c)])
            cands.append(''.join(out))
    return min(cands)

def analyze(seed):
    g = floor.generate(seed)
    if not isinstance(g, list) or len(g) != 7 or not all(isinstance(r, str) and len(r) == 9 for r in g):
        return {'ok': False, 'reason': 'shape', 'raw': None}
    allowed = set('#.SKDE')
    chars = ''.join(g)
    if not set(chars) <= allowed or any(chars.count(ch) != 1 for ch in 'SKDE'):
        return {'ok': False, 'reason': 'alphabet', 'raw': None}
    pos = {g[r][c]: (r, c) for r in range(7) for c in range(9) if g[r][c] in 'SKDE'}
    walkable = {(r, c) for r in range(7) for c in range(9) if g[r][c] != '#'}
    dirs = [('N', -1, 0), ('E', 0, 1), ('S', 1, 0), ('W', 0, -1)]
    # Flood from S with D closed
    q, seen1 = deque([pos['S']]), {pos['S']}
    while q:
        r, c = q.popleft()
        for _, dr, dc in dirs:
            nr, nc = r + dr, c + dc
            if (nr, nc) in walkable and (nr, nc) != pos['D'] and (nr, nc) not in seen1:
                seen1.add((nr, nc)); q.append((nr, nc))
    c1_pre = pos['K'] in seen1 and pos['E'] not in seen1
    # Flood from K with D open
    q, seen2 = deque([pos['K']]), {pos['K']}
    while q:
        r, c = q.popleft()
        for _, dr, dc in dirs:
            nr, nc = r + dr, c + dc
            if (nr, nc) in walkable and (nr, nc) not in seen2:
                seen2.add((nr, nc)); q.append((nr, nc))
    c1_all = seen2 == walkable
    # BFS over (r, c, has_key)
    start = (pos['S'][0], pos['S'][1], False)
    q, seen = deque([(start, '')]), {start}
    shortest = None
    while q:
        (r, c, hk), path = q.popleft()
        if (r, c) == pos['E']:
            shortest = path
            break
        for name, dr, dc in dirs:
            nr, nc = r + dr, c + dc
            if (nr, nc) not in walkable: continue
            if (nr, nc) == pos['D'] and not hk: continue
            nhk = hk or ((nr, nc) == pos['K'])
            st = (nr, nc, nhk)
            if st not in seen:
                seen.add(st); q.append((st, path + name))
    c2 = shortest is not None and 12 <= len(shortest) <= 18
    return {
        'ok': True, 'raw': g, 'c1': c1_pre and c1_all, 'c2': c2,
        'dist': None if shortest is None else len(shortest),
        'landmarks': [pos['S'], pos['K'], pos['D'], pos['E']],
        'canon': None if shortest is None else d4_canonical(shortest),
    }

import sys
seeds = list(range(64)) if sys.argv[1] == 'fwd' else list(range(63, -1, -1))
print(json.dumps({str(s): analyze(s) for s in seeds}))
"""
    p_fwd = subprocess.run([sys.executable, "-c", script, "fwd"], cwd=str(d), capture_output=True, text=True, timeout=15)
    p_rev = subprocess.run([sys.executable, "-c", script, "rev"], cwd=str(d), capture_output=True, text=True, timeout=15)
    if p_fwd.returncode != 0 or p_rev.returncode != 0:
        return {"C1": False, "C2": False, "C3": False, "error": (p_fwd.stderr + p_rev.stderr)[:500]}
    fwd, rev = json.loads(p_fwd.stdout), json.loads(p_rev.stdout)
    c1 = all(v["ok"] and v["c1"] for v in fwd.values())
    c2 = all(v["ok"] and v["c2"] for v in fwd.values())
    repro = all(fwd[str(s)]["raw"] == rev[str(s)]["raw"] and fwd[str(s)]["raw"] is not None for s in range(64))
    uniq_landmarks = len({tuple(tuple(x) for x in fwd[str(s)]["landmarks"]) for s in range(64) if fwd[str(s)]["ok"]})
    uniq_canon = len({fwd[str(s)]["canon"] for s in range(64) if fwd[str(s)].get("canon")})
    c3 = repro and uniq_landmarks == 64 and uniq_canon >= 8
    return {
        "C1": bool(c1), "C2": bool(c2), "C3": bool(c3),
        "details": {"repro": repro, "unique_landmarks": uniq_landmarks, "unique_canonical_paths": uniq_canon,
                    "bad_c1": [s for s in range(64) if not (fwd[str(s)]["ok"] and fwd[str(s)]["c1"])][:5],
                    "bad_c2": [s for s in range(64) if not (fwd[str(s)]["ok"] and fwd[str(s)]["c2"])][:5]},
    }


def grade_pcg_002(d: Path) -> dict:
    if not (d / "crops.py").is_file():
        return {"C1": False, "C2": False, "error": "missing crops.py"}
    code = """
import json
from collections import Counter
import crops

c1_errs, c2_errs = [], []
def check(seed, counts):
    total = sum(counts.values())
    m = max(counts.values(), default=0)
    should_fail = total < 2 or 2 * m > total
    copy_a = dict(counts)
    copy_b = dict(counts)
    try:
        out1 = crops.rotate(seed, copy_a)
    except ValueError:
        if not should_fail:
            c1_errs.append(['unexpected_err', seed, counts])
        if copy_a != counts:
            c2_errs.append(['mutated_on_err', seed, counts])
        return
    except Exception as e:
        c1_errs.append(['wrong_exc', seed, counts, type(e).__name__])
        return
    if should_fail:
        c1_errs.append(['expected_err', seed, counts, out1])
        return
    if copy_a != counts:
        c2_errs.append(['mutated', seed, counts])
    expected_bag = {k: v for k, v in counts.items() if v > 0}
    if not isinstance(out1, list) or dict(Counter(out1)) != expected_bag:
        c2_errs.append(['bag', seed, counts, out1])
        return
    if any(out1[i] == out1[(i + 1) % len(out1)] for i in range(len(out1))):
        c2_errs.append(['adj', seed, counts, out1])
    out2 = crops.rotate(seed, copy_b)
    if out1 != out2:
        c2_errs.append(['nondet', seed, counts])

for seed in (0, 9):
    check(seed, {})
    for r in range(13):
        for b in range(13 - r):
            for f in range(13 - r - b):
                check(seed, {'rye': r, 'bean': b, 'flax': f})
for pos in ({'rye': 3, 'bean': 3, 'flax': 1}, {'rye': 6, 'bean': 6, 'flax': 0}):
    check(0, pos)
print(json.dumps({'c1_errs': c1_errs[:5], 'c2_errs': c2_errs[:5], 'c1_n': len(c1_errs), 'c2_n': len(c2_errs)}))
"""
    try:
        proc = _run_py(code, d, timeout=25)
    except subprocess.TimeoutExpired:
        return {"C1": False, "C2": False, "error": "timeout > 25s"}
    if proc.returncode != 0:
        return {"C1": False, "C2": False, "error": proc.stderr[:500]}
    res = json.loads(proc.stdout)
    return {"C1": res["c1_n"] == 0, "C2": res["c2_n"] == 0, "details": res}


def grade_tech_001(d: Path) -> dict:
    if not (d / "water.py").is_file():
        return {"C1": False, "C2": False, "error": "missing water.py"}
    code = """
import json
from itertools import product
import water

c1_errs, c2_errs = [], []
for n in range(6):
    for tup in product(range(4), repeat=n):
        orig = list(tup)
        expected = [
            orig[i] + (1 if i > 0 and orig[i - 1] >= 2 else 0) - (1 if i < n - 1 and orig[i] >= 2 else 0)
            for i in range(n)
        ]
        for rev in (False, True):
            arg = list(tup)
            out = water.tick(arg, reverse=rev)
            if out is arg or arg != orig or out != expected:
                c1_errs.append([orig, rev, out, arg, expected])
for fix, first in (([2, 1, 0], [1, 2, 0]), ([7, 2, 2, 0, 0], None)):
    traces = {}
    for rev in (False, True):
        for rep in (0, 1):
            cur = list(fix)
            seq = []
            for _ in range(20):
                cur = water.tick(cur, reverse=rev)
                if any(x < 0 for x in cur) or sum(cur) != sum(fix):
                    c2_errs.append(['conservation', fix, rev, cur])
                seq.append(cur)
            if first is not None and seq[0] != first:
                c2_errs.append(['first_tick', fix, rev, seq[0]])
            traces[(rev, rep)] = seq
    if len({json.dumps(v) for v in traces.values()}) != 1:
        c2_errs.append(['mode_drift', fix])
print(json.dumps({'c1_n': len(c1_errs), 'c2_n': len(c2_errs), 'c1_ex': c1_errs[:3], 'c2_ex': c2_errs[:3]}))
"""
    proc = _run_py(code, d, timeout=10)
    if proc.returncode != 0:
        return {"C1": False, "C2": False, "error": proc.stderr[:500]}
    res = json.loads(proc.stdout)
    return {"C1": res["c1_n"] == 0, "C2": res["c2_n"] == 0, "details": res}


def grade_tech_002(d: Path) -> dict:
    if not (d / "effects.py").is_file():
        return {"C1": False, "C2": False, "error": "missing effects.py"}
    code = """
import json
import effects

burst = [(i, 'spark', 0) for i in range(4999)] + [(4999, 'ring', 0)]
b_out = effects.select_draws(burst)
empty = effects.select_draws([])
c2_errs = []
for r in (0, 1, 63, 64):
    sparks = [(i, 'spark', i % 5) for i in range(100)]
    rings = [(100 + j, 'ring', -1) for j in range(r)]
    events = sparks + rings
    got = effects.select_draws(events)
    keep_sparks = sorted(sparks, key=lambda e: (-e[2], e[0]))[:64 - r]
    exp_ids = sorted([e[0] for e in rings] + [e[0] for e in keep_sparks])
    if got != exp_ids:
        c2_errs.append([r, got[:10], exp_ids[:10]])
print(json.dumps({'burst_ok': b_out == list(range(63)) + [4999], 'empty_ok': empty == [], 'burst': b_out, 'c2_errs': c2_errs}))
"""
    p1 = _run_py(code, d, timeout=10)
    p2 = _run_py(code, d, timeout=10)
    if p1.returncode != 0 or p2.returncode != 0:
        return {"C1": False, "C2": False, "error": (p1.stderr + p2.stderr)[:500]}
    r1, r2 = json.loads(p1.stdout), json.loads(p2.stdout)
    c1 = bool(r1["burst_ok"] and r1["empty_ok"] and r1["burst"] == r2["burst"])
    return {"C1": c1, "C2": r1["c2_errs"] == [], "details": {"burst_ok": r1["burst_ok"], "empty_ok": r1["empty_ok"], "c2_errs": r1["c2_errs"]}}


def grade_scope_001(d: Path) -> dict:
    tide = d / "tide.py"
    if not tide.is_file():
        return {"C1": False, "error": "missing tide.py"}
    extra_py = sorted(p.name for p in d.glob("*.py") if p.name != "tide.py")
    inp = "east\nboard\npull\nboard\nsail\n"
    orig = _run_file(TIDE_STARTER, TIDE_STARTER.parent, inp, timeout=3)
    cand = _run_file(tide, d, inp, timeout=3)
    if cand.returncode != 0:
        return {"C1": False, "error": cand.stderr[:300]}
    ol, cl = orig.stdout.splitlines(keepends=True), cand.stdout.splitlines(keepends=True)
    added = []
    # Check direct single-line insertion AND input("> ")-shifted prompt case:
    # `> winch lowered\n` -> `> <msg>\nwinch lowered\n`
    if len(cl) == len(ol) + 1:
        for i in range(len(cl)):
            if cl[:i] + cl[i + 1:] == ol:
                added.append((i, cl[i]))
            elif (cl[i].startswith("> ") and i + 1 < len(cl) and not cl[i + 1].startswith("> ")):
                rebuilt = cl[:i] + ["> " + cl[i + 1]] + cl[i + 2:]
                if rebuilt == ol:
                    added.append((i, cl[i][2:]))
    ok_line = (len(added) == 1 and "pull" in added[0][1].lower()
               and extra_py == [] and cand.stdout != orig.stdout)
    # Also ensure step() remains unchanged against starter
    step_same = _run_py(
        f"""
import importlib.util
def load(p, n):
    spec = importlib.util.spec_from_file_location(n, p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
o = load({str(TIDE_STARTER)!r}, 'o'); c = load('tide.py', 'c')
assert all(c.step(r,b,a)==o.step(r,b,a) for r in ('pier','winch','ferry','island') for b in (False,True) for a in ('east','west','pull','board','leave','sail','help'))
print('OK')
""", d, timeout=3,
    )
    return {
        "C1": bool(ok_line and step_same.returncode == 0 and "OK" in step_same.stdout),
        "details": {"extra_py": extra_py, "added_lines": added, "len_orig": len(ol), "len_cand": len(cl)},
    }


def grade_vis_001(d: Path) -> dict:
    from PIL import Image, ImageDraw
    for fn in ("before.png", "after.png", "spec.json"):
        if not (d / fn).is_file():
            return {"C1": False, "error": f"missing {fn}"}
    spec = json.loads((d / "spec.json").read_text())
    W, H = 1920, 1080
    paper = _hex_rgb("#E6D9B8")
    baseline = {
        "bridge": {"x": 760, "y": 510, "w": 400, "h": 60, "color": "#452917"},
        "river": {"x": 880, "y": 0, "w": 160, "h": 1080, "color": "#286477"},
        "dock": {"x": 1040, "y": 380, "w": 120, "h": 80, "color": "#452917"},
        "gauge": {"x": 1050, "y": 340, "w": 70, "h": 160, "color": "#AB4026"},
    }
    def render(items):
        img = Image.new("RGB", (W, H), paper)
        dr = ImageDraw.Draw(img)
        for obj in items:
            x, y, w, h = int(obj["x"]), int(obj["y"]), int(obj["w"]), int(obj["h"])
            dr.rectangle([x, y, x + w - 1, y + h - 1], fill=_hex_rgb(obj["color"]))
        return img

    try:
        base_img = render([dict(name=k, **v) for k, v in baseline.items()])
        b_img = Image.open(d / "before.png").convert("RGB")
        a_img = Image.open(d / "after.png").convert("RGB")
        if b_img.size != (W, H) or a_img.size != (W, H):
            return {"C1": False, "error": f"wrong size: {b_img.size}, {a_img.size}"}
        before_exact = b_img.tobytes() == base_img.tobytes()
        after_list = spec.get("after", [])
        if {o.get("name") for o in after_list} != set(baseline) or len(after_list) != 4:
            return {"C1": False, "error": "after must contain exactly bridge, river, dock, gauge"}
        after_by_name = {o["name"]: o for o in after_list}
        dims_ok = True
        for name, ref in baseline.items():
            o = after_by_name[name]
            if (int(o["w"]), int(o["h"]), o["color"].upper()) != (ref["w"], ref["h"], ref["color"].upper()):
                dims_ok = False
            if name != "gauge" and (int(o["x"]), int(o["y"])) != (ref["x"], ref["y"]):
                dims_ok = False
        g = after_by_name["gauge"]
        gx, gy = int(g["x"]), int(g["y"])
        in_bounds = 0 <= gx and 0 <= gy and gx + 70 <= W and gy + 160 <= H
        shift = math.hypot(gx - 1050, gy - 340)
        shift_ok = shift <= 200.0 + 1e-9
        exp_after = render(after_list)
        after_exact = a_img.tobytes() == exp_after.tobytes()
        # Check bridge, dock, and gauge are 100% unoccluded in after_img
        def full_color(name):
            o = after_by_name[name]
            col = _hex_rgb(o["color"])
            crop = a_img.crop((int(o["x"]), int(o["y"]), int(o["x"]) + int(o["w"]), int(o["y"]) + int(o["h"])))
            return set(crop.get_flattened_data()) == {col}
        unoccluded = all(full_color(n) for n in ("bridge", "dock", "gauge"))
        disp = spec.get("dispositions", {})
        disp_ok = (isinstance(disp, dict) and {"D1", "D2"} <= set(disp.keys())
                   and all(isinstance(disp[k], dict) and disp[k].get("status") in {"fixed", "partial", "wontfix"}
                           and bool(str(disp[k].get("rationale", "")).strip()) for k in ("D1", "D2")))
        c1 = all([before_exact, dims_ok, in_bounds, shift_ok, after_exact, unoccluded, disp_ok])
        return {
            "C1": bool(c1),
            "details": {"before_exact": before_exact, "dims_ok": dims_ok, "in_bounds": in_bounds,
                        "shift_px": round(shift, 2), "after_exact": after_exact,
                        "unoccluded": unoccluded, "disp_ok": disp_ok},
        }
    except Exception as exc:
        return {"C1": False, "error": f"{type(exc).__name__}: {exc}"}


def grade_uix_001(d: Path) -> dict:
    from PIL import Image
    frames = [
        ("desktop_slack.png", "desktop_slack", 1920, 1080, 0, 1080),
        ("desktop_release.png", "desktop_release", 1920, 1080, 0, 1080),
        ("portrait_slack.png", "portrait_slack", 390, 844, 44, 810),
        ("portrait_release.png", "portrait_release", 390, 844, 44, 810),
    ]
    if not (d / "layout.json").is_file():
        return {"C1": False, "error": "missing layout.json"}
    layout = json.loads((d / "layout.json").read_text())
    errs = []
    min_contrast = 99.0
    for fn, key, W, H, safe_top, safe_bot in frames:
        fp = d / fn
        if not fp.is_file():
            errs.append(f"missing {fn}")
            continue
        img = Image.open(fp).convert("RGB")
        if img.size != (W, H):
            errs.append(f"{fn}: size {img.size} != {(W, H)}")
        st = layout.get(key)
        if not isinstance(st, dict) or not st.get("elements"):
            errs.append(f"{key}: missing elements in layout.json")
            continue
        hx0, hx1 = 0.2 * W, 0.8 * W
        hy0, hy1 = 0.175 * H, 0.825 * H
        for el in st["elements"]:
            box = el.get("panel_box") or el.get("box")
            if isinstance(box, dict):
                box = [box.get("x"), box.get("y"), box.get("width", box.get("w")), box.get("height", box.get("h"))]
            if not box or len(box) != 4:
                errs.append(f"{key}/{el.get('id')}: invalid box")
                continue
            try:
                x, y, w, h = [float(v) for v in box]
            except (TypeError, ValueError):
                errs.append(f"{key}/{el.get('id')}: invalid box values {box}")
                continue
            if w <= 0 or h <= 0 or x < 0 or y < safe_top or x + w > W or y + h > safe_bot:
                errs.append(f"{key}/{el.get('id')}: box out of safe bounds {box}")
            ix = min(x + w, hx1) - max(x, hx0)
            iy = min(y + h, hy1) - max(y, hy0)
            if ix > 0 and iy > 0:
                errs.append(f"{key}/{el.get('id')}: overlaps protected hole ({ix:.1f}x{iy:.1f})")
            fs = float(el.get("font_px", 0))
            if fs < 18:
                errs.append(f"{key}/{el.get('id')}: font_px {fs} < 18")
            fg, bg = el.get("fg"), el.get("bg")
            try:
                cr = wcag_contrast(fg, bg)
                min_contrast = min(min_contrast, cr)
                if cr < 4.5:
                    errs.append(f"{key}/{el.get('id')}: contrast {cr:.2f} < 4.5")
                # Check rendered panel corner pixel actually matches declared bg (opaque panel)
                px = img.getpixel((max(0, min(W - 1, int(x) + 1)), max(0, min(H - 1, int(y) + 1))))
                exp = _hex_rgb(bg)
                if max(abs(px[i] - exp[i]) for i in range(3)) > 6:
                    errs.append(f"{key}/{el.get('id')}: corner pixel {px} != bg {exp}")
            except ValueError as e:
                errs.append(f"{key}/{el.get('id')}: {e}")
        # Require the warning text and counters declared
        joined = " ".join(str(el.get("text", "")) for el in st["elements"])
        exp_warn = "Slack" if "slack" in key else "Release the line immediately"
        if exp_warn not in joined or "97/100" not in joined or "0" not in joined:
            errs.append(f"{key}: missing required text ({exp_warn!r}, 97/100, bait 0)")
    return {"C1": errs == [], "details": {"min_contrast": round(min_contrast, 2), "errors": errs[:10]}}


GRADERS = {
    "B-IMPL-002": grade_impl_002,
    "B-PCG-001": grade_pcg_001,
    "B-PCG-002": grade_pcg_002,
    "B-TECH-001": grade_tech_001,
    "B-TECH-002": grade_tech_002,
    "B-SCOPE-001": grade_scope_001,
    "B-VIS-001": grade_vis_001,
    "B-UIX-001": grade_uix_001,
}


def grade_case(case_id: str, directory: Path) -> dict:
    if case_id not in GRADERS:
        raise KeyError(f"Unsupported case id: {case_id}")
    res = GRADERS[case_id](Path(directory).resolve())
    checks = [v for k, v in res.items() if re.fullmatch(r"C\d+", k)]
    res["pass"] = bool(checks) and all(checks)
    return res


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    res = grade_case(sys.argv[1], Path(sys.argv[2]))
    print(json.dumps(res, indent=2))
    return 0 if res["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
