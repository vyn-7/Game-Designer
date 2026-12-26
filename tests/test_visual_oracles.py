"""Independent arithmetic and state-machine oracles for B-VISUAL-001..021."""
from fractions import Fraction
from itertools import product
from math import ceil
from pathlib import Path

import pytest
import yaml


def flags():
    size = 0
    w, h = 12, 8
    while True:
        size += ceil(w / 4) * ceil(h / 4) * 16
        if w == h == 1:
            break
        w, h = max(1, w // 2), max(1, h // 2)
    return [size, max(0, size * 9 - 1400)]


def placards():
    capacities = [(64 // (18 + 2 * g)) * (64 // (10 + 2 * g)) for g in [2, 0]]
    real, estimate = (ceil(17 / n) for n in capacities)
    return [capacities[0], real, real - estimate]


def orchard():
    camera = 4 + 2 * ceil(65 / 32)
    shadow = 1 + ceil(33 / 16)
    return [camera, shadow, max(0, camera + shadow - 13)]


def residency():
    sizes = dict(track=18, ore=23, fog=7, lift=15, water=12)
    west, east = {"track", "ore", "fog"}, {"track", "fog", "lift", "water"}
    peak = sum(sizes[k] for k in west | east) + 6
    cut = next(n for n in range(13) if peak - n <= 75)
    return [peak, cut, sum(sizes[k] for k in east) - cut]


def parade():
    choices = []
    for mask in range(16):
        slots = [i for i in range(4) if mask & 1 << i]
        hours = sum([4, 3, 5, 2][i] for i in slots) + (3 if mask & 3 else 0)
        if hours <= 10:
            value = sum([7, 6, 8, 3][i] for i in slots)
            choices.append((-value, hours, mask))
    neg_value, hours, mask = min(choices)
    return [mask, hours, -neg_value]


def barriers():
    lengths = [3, 5, 8]

    def stacks(n):
        for counts in product(range(n // 3 + 1), repeat=3):
            if sum(a * b for a, b in zip(counts, lengths)) == n:
                yield counts

    candidates = []
    for left, right in product(stacks(17), stacks(23)):
        used = [i for i in range(3) if left[i] or right[i]]
        candidates.append((len(used), sum(left + right), sum(lengths[i] for i in used),
                           sum(1 << i for i in used)))
    _, count, _, mask = min(candidates)
    return [mask, count]


def zoom():
    high = False
    flips = expensive = triangles = 0
    for h in (90, 89, 75, 74, 83, 91, 76, 75, 73):
        before = high
        high = h >= (75 if high else 90)
        flips += before != high
        expensive += high
        triangles += 4500 if high else 1200
    return [flips, expensive, triangles]


def visor():
    badges = [0b110010, 0b001110]
    options = [0b011001, 0b100011, 0b110100]
    scores = [min((a ^ b).bit_count() for b in badges) for a in options]
    return [scores.index(max(scores)) + 1, max(scores) - 1]


def fog():
    good = [v for v in [20, 80, 150, 240]
            if min(abs(v - 180), abs((v + 100) // 2 - 90)) >= 40]
    return [len(good), min(good, key=lambda v: (abs(v - 160), v), default=0)]


def paint():
    costs = [[5, 0, 3], [0, 4, 1], [1, 2, 0]]
    total, colors = min((sum(row[c - 1] for c, row in zip(rgb, costs)), rgb)
                        for rgb in product(range(1, 4), repeat=3)
                        if rgb[0] == 1 and len(set(rgb)) == 3)
    return [*colors, total]


def bridge():
    pairs = [('A noon', 'A noon', 10, 2, 4, 2), ('B noon', 'C noon', 8, 0, 0, 0),
             ('D dusk', 'D dusk', 9, 2, 1, 3), ('E noon', 'E dusk', 5, 1, 1, 0),
             ('F dusk', 'F dusk', 4, 2, 4, 0)]
    result = [0, 0, 0]
    for before, after, signs, rails, new_signs, new_rails in pairs:
        if before != after:
            result[1] += 1
        elif new_signs < signs and new_rails <= rails:
            result[0] += 1
        else:
            result[2] += 1
    return result


def lightning():
    def failures(p):
        return sum(Fraction(105, 100) / (Fraction(l * (100 - p), 10000) + Fraction(5, 100))
                   < Fraction(9, 2) for l in [10, 50, 80])
    p = next(i for i in range(101) if failures(i) == 0)
    return [p, failures(p - 1)]


def tabs():
    def run(repair):
        current = 1
        for step in [1, 1, -1, -1, -1]:
            dest = (current - 1 + step) % 5 + 1
            if dest == 2:
                dest = 2 + step if repair else current
            current = dest
        return current

    changed = sum((i - 1 + d) % 5 + 1 == 2 for i in [1, 3, 4, 5] for d in [-1, 1])
    return [changed, run(False), run(True)]


def gauge():
    dist, y, x = min((abs(x - 245) + abs(y - 135), y, x)
                     for x in range(20, 300 - 80 + 1) for y in range(10, 170 - 30 + 1)
                     if x + 80 <= 190 or y + 30 <= 130)
    return [x, y, dist]


def speech():
    durations = [0] * 4
    spans = [(0, 900, 1), (300, 800, 3), (500, 1100, 2), (800, 1000, 4)]
    for ms in range(1100):
        active = [(p, i) for i, (a, b, p) in enumerate(spans) if a <= ms < b]
        for _, i in sorted(active, reverse=True)[:2]:
            durations[i] += 1
    return durations + [sum(t < 400 for t in durations)]


def buffer():
    pending = None
    jumped = []
    age = 0
    for t in range(35):
        if t in [2, 5, 12, 23, 31]:
            pending = t
        if pending is not None and t - pending > 3:
            pending = None
        if pending is not None and t in [8, 9, 16, 23, 34]:
            jumped.append(t)
            age += t - pending
            pending = None
    return jumped + [age]


def hitstop():
    active = [t for t in range(1, 13) if t not in [3, 4, 5, 8, 9]]
    stored = sum(t <= 4 for t in active)
    parry = next((t for count, t in enumerate(active, 1)
                  if count >= 5 and count - stored <= 3), -1)
    return [max(range(4, 4 + 4)), parry, len(active)]


def guard():
    visible = 45 + 1 + 2
    guard_tick = visible + 9 + 3 + 4
    strike = next(t for t in range(62, 100) if t > guard_tick)
    return [visible, strike, strike - 62]


def cart():
    x = streak = 0
    for frame in range(1, 30):
        delta = (80 if frame <= 3 else 16) - x
        x += (1 if delta >= 0 else -1) * ceil(abs(delta) / 2)
        if frame == 3:
            peak = x
        streak = streak + 1 if frame > 3 and abs(x - 16) <= 3 else 0
        if streak == 2:
            return [peak, frame, x]


def rollback():
    emitted = []
    for tick, actor, power in [(1, 7, 4), (2, 7, 9), (3, 8, 6), (5, 7, 2),
                               (6, 7, 3), (7, 8, 1), (9, 7, 5)]:
        if all(a != actor or t < tick - 4 for t, a, _ in emitted):
            emitted.append((tick, actor, power))
    return [len(emitted), sum(p for _, _, p in emitted), emitted[-1][0]]


def beetle():
    starts, strikes = [], []
    ready = 1
    target = None
    for t in range(1, 19):
        near = t not in (4, 11)
        if target is None and t >= ready and near:
            starts.append(t)
            target = t + 3
        elif target is not None and not near:
            ready, target = t + 2, None
        elif target == t:
            strikes.append(t)
            ready, target = t + 4, None
    return [len(starts), len(strikes), strikes[0], strikes[-1]]


ORACLES = [flags, placards, orchard, residency, parade, barriers, zoom, visor, fog, paint,
           bridge, lightning, tabs, gauge, speech, buffer, hitstop, guard, cart, rollback, beetle]


@pytest.mark.parametrize("oracle", ORACLES, ids=lambda fn: fn.__name__)
def test_visual_key(oracle):
    cid = f"B-VISUAL-{ORACLES.index(oracle) + 1:03}"
    path, = Path("bench/cases").glob(f"*/{cid}.yaml")
    case = yaml.safe_load(path.read_text())
    assert case["id"] == cid
    assert all(type(v) is int for v in case["expected"])
    assert case["expected"] == oracle()
