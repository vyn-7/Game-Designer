"""Zero-API-key deterministic procedural game SFX & seamless ambience synthesizer (.wav)."""
from __future__ import annotations

import json
import math
import random
import struct
import wave
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

from .style_profiles import get_style_profile

SAMPLE_RATE = 44100

SFX_NAMES = (
    "weapon_fire",
    "melee_slash",
    "impact_hit",
    "explosion_heavy",
    "magic_cast",
    "footstep_01",
    "footstep_02",
    "jump_whoosh",
    "ui_hover",
    "ui_click",
    "loot_pickup",
    "level_up",
    "ambience_loop",
)


def _acoustic_profile(style: str) -> dict[str, Any]:
    if style in ("cyberpunk_neon", "mecha_scifi"):
        return {"family": "synth", "root": 220.0, "bitcrush": 0, "bright": 1.25}
    if style in ("voxel_craft", "pixel_3d_hd2d", "retro_psx_horror"):
        return {"family": "retro", "root": 196.0 if style != "retro_psx_horror" else 110.0, "bitcrush": 6, "bright": 0.95}
    if style in ("mythic_eastern", "anime_action"):
        return {"family": "eastern", "root": 293.66, "bitcrush": 0, "bright": 1.15}
    if style in ("dark_fantasy", "medieval_fantasy", "desert_nomad"):
        return {"family": "acoustic", "root": 164.81, "bitcrush": 0, "bright": 0.90}
    if style == "realistic_industrial":
        return {"family": "industrial", "root": 146.83, "bitcrush": 0, "bright": 0.85}
    return {"family": "stylized", "root": 261.63, "bitcrush": 0, "bright": 1.10}


def _env_ad(t: float, attack: float, decay: float) -> float:
    if t < 0.0:
        return 0.0
    if attack > 0.0 and t < attack:
        return t / attack
    return math.exp(-(t - attack) / max(1e-4, decay))


def _soft_clip(x: float) -> float:
    return math.tanh(x)


def _postprocess(samples: list[float], bitcrush: int = 0, target_peak: float = 0.88) -> tuple[list[float], float]:
    if not samples:
        return [], 0.0
    # Remove DC offset.
    mean = sum(samples) / len(samples)
    out = [s - mean for s in samples]
    if bitcrush > 0:
        levels = float(1 << bitcrush)
        out = [round(s * levels) / levels for s in out]
    # Gentle soft clip + peak normalization.
    out = [_soft_clip(s) for s in out]
    peak = max(abs(s) for s in out) or 1.0
    scale = target_peak / peak if peak > 1e-6 else 0.0
    out = [s * scale for s in out]
    # Click-free 4ms fade-in/fade-out on one-shots.
    fade = min(len(out) // 6, int(SAMPLE_RATE * 0.004))
    for i in range(fade):
        g = i / max(1, fade)
        out[i] *= g
        out[-1 - i] *= g
    actual_peak = max(abs(s) for s in out) if out else 0.0
    return out, actual_peak


def _write_wav(path: Path, samples: list[float], sample_rate: int = SAMPLE_RATE) -> None:
    pcm = bytearray()
    for s in samples:
        v = max(-32767, min(32767, int(round(s * 32767.0))))
        pcm.extend(struct.pack("<h", v))
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(bytes(pcm))


def _synth_one_shot(name: str, prof: dict[str, Any], rng: random.Random) -> list[float]:
    fam = prof["family"]
    root = prof["root"]
    sr = SAMPLE_RATE
    # Pentatonic ratios for pleasant chimes/fanfares; dark minor for horror.
    scale = (1.0, 1.125, 1.25, 1.5, 1.667, 2.0) if fam != "retro" or root > 150 else (1.0, 1.06, 1.2, 1.41, 1.5, 1.8)

    if name == "weapon_fire":
        dur = 0.28
        n = int(sr * dur)
        out = []
        lp = 0.0
        for i in range(n):
            t = i / sr
            noise = rng.uniform(-1.0, 1.0)
            lp = lp * 0.72 + noise * 0.28
            if fam == "synth":
                freq = 1280.0 * math.exp(-t * 14.0) + 140.0
                body = math.sin(math.tau * freq * t + 1.8 * math.sin(math.tau * 310.0 * t)) * _env_ad(t, 0.002, 0.075)
                out.append(body * 0.9 + lp * _env_ad(t, 0.001, 0.03) * 0.4)
            else:
                punch = math.sin(math.tau * (210.0 * math.exp(-t * 24.0) + 52.0) * t) * _env_ad(t, 0.002, 0.055)
                crack = (noise * 0.6 + lp * 0.6) * _env_ad(t, 0.001, 0.045)
                out.append(punch * 0.85 + crack * 0.95)
        return out

    if name == "melee_slash":
        dur = 0.30
        n = int(sr * dur)
        out = []
        lp1 = lp2 = 0.0
        for i in range(n):
            t = i / sr
            noise = rng.uniform(-1.0, 1.0)
            # Swept resonant bandpass whoosh + metallic ring.
            cut = 0.08 + 0.42 * math.sin(min(1.0, t / dur) * math.pi)
            lp1 += cut * (noise - lp1)
            lp2 += (cut * 0.45) * (lp1 - lp2)
            whoosh = (lp1 - lp2) * 2.2 * _env_ad(t, 0.03, 0.08)
            ring = math.sin(math.tau * (root * 3.2 - t * 420.0) * t) * _env_ad(t, 0.015, 0.055) * 0.35
            out.append(whoosh + ring)
        return out

    if name == "impact_hit":
        dur = 0.24
        n = int(sr * dur)
        out = []
        lp = 0.0
        for i in range(n):
            t = i / sr
            noise = rng.uniform(-1.0, 1.0)
            lp = lp * 0.82 + noise * 0.18
            thud = math.sin(math.tau * (165.0 * math.exp(-t * 22.0) + 42.0) * t) * _env_ad(t, 0.002, 0.065)
            snap = lp * _env_ad(t, 0.001, 0.028)
            out.append(thud * 1.0 + snap * 0.75)
        return out

    if name == "explosion_heavy":
        dur = 0.85
        n = int(sr * dur)
        out = []
        lp1 = lp2 = 0.0
        for i in range(n):
            t = i / sr
            noise = rng.uniform(-1.0, 1.0)
            lp1 = lp1 * 0.90 + noise * 0.10
            lp2 = lp2 * 0.96 + lp1 * 0.04
            sub = math.sin(math.tau * (98.0 * math.exp(-t * 5.2) + 28.0) * t) * _env_ad(t, 0.005, 0.26)
            rumble = (lp1 * 0.55 + lp2 * 1.65) * _env_ad(t, 0.004, 0.24)
            out.append(sub * 0.95 + rumble * 1.1)
        return out

    if name == "magic_cast":
        dur = 0.55
        n = int(sr * dur)
        out = []
        for i in range(n):
            t = i / sr
            env = _env_ad(t, 0.04, 0.18)
            f0 = root * (1.5 + 0.85 * t)
            shimmer = (
                math.sin(math.tau * f0 * t)
                + 0.55 * math.sin(math.tau * (f0 * 1.5) * t + 0.8 * math.sin(math.tau * 7.5 * t))
                + 0.35 * math.sin(math.tau * (f0 * 2.01) * t)
            )
            out.append(shimmer * env * 0.5)
        return out

    if name in ("footstep_01", "footstep_02"):
        dur = 0.14
        n = int(sr * dur)
        pitch = 1.0 if name == "footstep_01" else 1.14
        out = []
        lp = 0.0
        for i in range(n):
            t = i / sr
            noise = rng.uniform(-1.0, 1.0)
            lp = lp * 0.78 + noise * 0.22
            tap = math.sin(math.tau * (120.0 * pitch * math.exp(-t * 30.0) + 48.0) * t) * _env_ad(t, 0.002, 0.028)
            grit = lp * _env_ad(t, 0.003, 0.024)
            out.append(tap * 0.75 + grit * 0.70)
        return out

    if name == "jump_whoosh":
        dur = 0.22
        n = int(sr * dur)
        out = []
        lp = 0.0
        for i in range(n):
            t = i / sr
            freq = root * (0.9 + 1.9 * (t / dur))
            lp = lp * 0.84 + rng.uniform(-1.0, 1.0) * 0.16
            tone = math.sin(math.tau * freq * t) * _env_ad(t, 0.015, 0.065)
            air = lp * _env_ad(t, 0.02, 0.055) * 0.45
            out.append(tone * 0.75 + air)
        return out

    if name == "ui_hover":
        dur = 0.075
        n = int(sr * dur)
        f = root * (3.0 if fam == "synth" else 2.5)
        return [math.sin(math.tau * f * (i / sr)) * _env_ad(i / sr, 0.002, 0.018) * 0.65 for i in range(n)]

    if name == "ui_click":
        dur = 0.11
        n = int(sr * dur)
        f0 = root * 2.0
        f1 = root * 3.0
        return [
            (math.sin(math.tau * f0 * (i / sr)) * _env_ad(i / sr, 0.001, 0.020)
             + 0.6 * math.sin(math.tau * f1 * (i / sr)) * _env_ad(i / sr - 0.012, 0.001, 0.024))
            for i in range(n)
        ]

    if name == "loot_pickup":
        dur = 0.38
        n = int(sr * dur)
        notes = [(0.0, root * 2.0 * scale[0]), (0.08, root * 2.0 * scale[2]), (0.16, root * 2.0 * scale[4])]
        out = [0.0] * n
        for t0, freq in notes:
            start = int(t0 * sr)
            for i in range(start, n):
                dt = (i - start) / sr
                out[i] += (math.sin(math.tau * freq * dt) + 0.35 * math.sin(math.tau * freq * 2.0 * dt)) * _env_ad(dt, 0.004, 0.08) * 0.45
        return out

    if name == "level_up":
        dur = 0.72
        n = int(sr * dur)
        notes = [(0.0, root * scale[0]), (0.09, root * scale[2]), (0.18, root * scale[3]), (0.28, root * scale[5])]
        out = [0.0] * n
        for t0, freq in notes:
            start = int(t0 * sr)
            for i in range(start, n):
                dt = (i - start) / sr
                out[i] += (
                    math.sin(math.tau * freq * dt)
                    + 0.45 * math.sin(math.tau * freq * 2.0 * dt)
                    + 0.20 * math.sin(math.tau * freq * 3.0 * dt)
                ) * _env_ad(dt, 0.008, 0.16) * 0.38
        return out

    # Seamless 3.0s crossfaded environment ambience loop.
    dur = 3.0
    n = int(sr * dur)
    raw = []
    lp1 = lp2 = 0.0
    base_f = max(55.0, root * 0.5)
    # Integer cycle counts guarantee exact phase continuity across the loop seam!
    k1 = max(1, round(base_f * dur))
    k2 = max(1, round(base_f * 1.5 * dur))
    for i in range(n):
        u = i / n
        noise = rng.uniform(-1.0, 1.0)
        lp1 = lp1 * 0.965 + noise * 0.035
        lp2 = lp2 * 0.988 + lp1 * 0.012
        swell = 0.65 + 0.35 * math.sin(math.tau * u)
        bed = (
            0.35 * math.sin(math.tau * k1 * u)
            + 0.20 * math.sin(math.tau * k2 * u + 0.4 * math.sin(math.tau * 2.0 * u))
        ) * (0.55 if fam in ("synth", "retro") else 0.28)
        raw.append((lp2 * 2.2 * swell) + bed)
    # Smoothly crossfade the tail 0.3s into the head 0.3s for clickless looping.
    xf = int(sr * 0.30)
    out = list(raw)
    for i in range(xf):
        a = i / xf
        out[i] = raw[i] * a + raw[n - xf + i] * (1.0 - a)
    return out


def _render_waveform_preview(out_png: Path, style: str, waves: list[tuple[str, list[float]]]) -> None:
    cols, rows = 4, math.ceil(len(waves) / 4)
    tw, th = 220, 74
    pad, bar = 8, 18
    im = Image.new("RGB", (cols * (tw + pad) + pad, rows * (th + bar + pad) + 34), (14, 18, 28))
    draw = ImageDraw.Draw(im)
    draw.text((pad, 9), f"GAME-FORGE PROCEDURAL SFX PACK | {style.upper()} ({len(waves)} WAVS)", fill=(235, 240, 250))
    for idx, (name, samps) in enumerate(waves):
        c, r = idx % cols, idx // cols
        x0 = pad + c * (tw + pad)
        y0 = 32 + r * (th + bar + pad)
        draw.rectangle([x0, y0, x0 + tw, y0 + th], fill=(22, 28, 42), outline=(44, 56, 80))
        mid_y = y0 + th // 2
        draw.line([(x0 + 2, mid_y), (x0 + tw - 2, mid_y)], fill=(48, 60, 84))
        step = max(1, len(samps) // (tw - 8))
        for px in range(tw - 8):
            chunk = samps[px * step:(px + 1) * step]
            if not chunk:
                continue
            lo = min(chunk)
            hi = max(chunk)
            y_hi = int(mid_y - hi * (th * 0.44))
            y_lo = int(mid_y - lo * (th * 0.44))
            draw.line([(x0 + 4 + px, y_hi), (x0 + 4 + px, y_lo)], fill=(86, 212, 255))
        draw.text((x0 + 4, y0 + th + 3), f"{name}.wav ({len(samps)/SAMPLE_RATE:.2f}s)", fill=(208, 220, 238))
    im.save(out_png)


def generate_sfx_pack(
    out_dir: Path,
    style: str = "dark_fantasy",
    seed: int = 42,
    names: tuple[str, ...] | None = None,
) -> dict[str, Any]:
    """Synthesize a deterministic style-calibrated .wav SFX + ambience pack with manifest & waveform preview."""
    profile = get_style_profile(style)
    prof = _acoustic_profile(style)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    targets = tuple(names) if names else SFX_NAMES
    rng = random.Random(int(seed))

    entries: dict[str, Any] = {}
    wave_rows: list[tuple[str, list[float]]] = []
    for name in targets:
        if name not in SFX_NAMES:
            raise ValueError(f"Unknown SFX preset '{name}'. Available: {', '.join(SFX_NAMES)}")
        raw = _synth_one_shot(name, prof, rng)
        is_loop = name == "ambience_loop"
        samps, peak = _postprocess(raw, bitcrush=prof["bitcrush"], target_peak=0.55 if is_loop else 0.88)
        wav_path = out / f"{name}.wav"
        _write_wav(wav_path, samps)
        entries[name] = {
            "file": wav_path.name,
            "duration_sec": round(len(samps) / SAMPLE_RATE, 3),
            "sample_rate": SAMPLE_RATE,
            "loop": is_loop,
            "peak": round(peak, 4),
            "recommended_volume": 0.35 if is_loop else 0.78,
            "pitch_jitter": [0.94, 1.06] if not is_loop else [1.0, 1.0],
        }
        wave_rows.append((name, samps))

    prev_path = out / "sfx_preview.png"
    _render_waveform_preview(prev_path, style, wave_rows)

    manifest = {
        "style": style,
        "style_label": profile["label"],
        "acoustic_family": prof["family"],
        "sample_rate": SAMPLE_RATE,
        "seed": int(seed),
        "preview": prev_path.name,
        "sounds": entries,
    }
    manifest_path = out / "audio_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")

    return {
        "ok": True,
        "style": style,
        "acoustic_family": prof["family"],
        "count": len(entries),
        "out_dir": str(out),
        "manifest": str(manifest_path),
        "preview": str(prev_path),
        "files": [v["file"] for v in entries.values()],
    }
