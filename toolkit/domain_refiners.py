"""Executable DSP & Texture Auto-Refiners for Audio and VFX domains.

Turns evaluator defect codes (`AUDIO_CLIPPING`, `AUDIO_DC_OFFSET`, `LOOP_SEAM_CLICK`,
`FLIPBOOK_EDGE_CLIP`, `VFX_MISSING_ALPHA`) into deterministic surgical repairs with
before/after evaluation deltas and optional Roblox Luau emitter wiring.
"""

from __future__ import annotations

import math
import re
import struct
import wave
from pathlib import Path
from typing import Any

from PIL import Image, ImageFilter

from .production_evaluators import evaluate_audio_ambience, evaluate_vfx_particles


def refine_audio_wav(
    wav_path: Path,
    out_wav: Path,
    *,
    is_looping: bool = False,
    target_dbfs: float = -1.5,
    crossfade_ms: float = 45.0,
) -> dict[str, Any]:
    """Remove DC offset, normalize headroom cleanly, and crossfade looping boundaries on PCM WAVs."""
    in_p = Path(wav_path)
    out_p = Path(out_wav)
    if not in_p.is_file():
        raise ValueError(f"WAV file not found: {in_p}")
    out_p.parent.mkdir(parents=True, exist_ok=True)

    before = evaluate_audio_ambience(wav_path=in_p, is_looping=is_looping)

    with wave.open(str(in_p), "rb") as wf:
        nch = wf.getnchannels()
        sw = wf.getsampwidth()
        sr = wf.getframerate()
        nf = wf.getnframes()
        raw = wf.readframes(nf)

    if sw == 2:
        raw_s = struct.unpack(f"<{nf * nch}h", raw)
        scale = 32768.0
    elif sw == 1:
        raw_s = tuple(b - 128 for b in raw)
        scale = 128.0
    elif sw == 4:
        raw_s = struct.unpack(f"<{nf * nch}i", raw)
        scale = 2147483648.0
    else:
        raise ValueError(f"Unsupported WAV sample width: {sw}")

    # Deinterleave by channel
    channels: list[list[float]] = [
        [raw_s[i * nch + ch] / scale for i in range(nf)]
        for ch in range(nch)
    ]

    applied: list[str] = []

    # 1. Remove DC offset per channel
    for ch_idx, ch in enumerate(channels):
        if not ch:
            continue
        mean = sum(ch) / len(ch)
        if abs(mean) > 1e-4:
            channels[ch_idx] = [s - mean for s in ch]
    applied.append("remove_dc_offset")

    # 2. Seamless raised-cosine boundary crossfade for looping tracks
    if is_looping and nf >= 64:
        fade_len = min(nf // 4, max(16, int(sr * crossfade_ms / 1000.0)))
        for ch_idx, ch in enumerate(channels):
            head = ch[:fade_len]
            tail = ch[nf - fade_len :]
            out_ch = list(ch)
            # Blend tail into head so sample[nf-1] smoothly approaches sample[0]
            for i in range(fade_len):
                t = i / max(1, fade_len - 1)
                w_in = 0.5 * (1.0 - math.cos(math.pi * t))
                w_out = 1.0 - w_in
                out_ch[nf - fade_len + i] = tail[i] * w_out + head[i] * w_in
            # Pin endpoints cleanly
            avg_edge = 0.5 * (out_ch[0] + out_ch[-1])
            out_ch[0] = avg_edge
            out_ch[-1] = avg_edge
            channels[ch_idx] = out_ch
        applied.append(f"loop_cosine_crossfade({fade_len}smp)")

    # 3. Soft-knee peak normalization to target_dbfs (default -1.5 dBFS = ~0.841)
    target_peak = 10.0 ** (target_dbfs / 20.0)
    cur_peak = max((abs(s) for ch in channels for s in ch), default=0.0)
    if cur_peak > 1e-6:
        gain = target_peak / cur_peak
        for ch_idx, ch in enumerate(channels):
            channels[ch_idx] = [math.tanh(s * gain * 1.05) * (target_peak / math.tanh(target_peak * 1.05)) for s in ch]
        applied.append(f"normalize_peak({target_dbfs:.1f}dBFS)")

    # Re-interleave as 16-bit PCM WAV
    interleaved = bytearray()
    for i in range(nf):
        for ch in channels:
            v = max(-1.0, min(1.0, ch[i]))
            interleaved.extend(struct.pack("<h", max(-32768, min(32767, int(round(v * 32767.0))))))

    with wave.open(str(out_p), "wb") as wf:
        wf.setnchannels(nch)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(bytes(interleaved))

    after = evaluate_audio_ambience(wav_path=out_p, is_looping=is_looping)
    b_codes = {d["code"] for d in before["defects"]}
    a_codes = {d["code"] for d in after["defects"]}
    return {
        "ok": after["passed"],
        "input_wav": str(in_p.resolve()),
        "output_wav": str(out_p.resolve()),
        "applied_operations": applied,
        "before": before,
        "after": after,
        "delta": {
            "score_before": before["score"],
            "score_after": after["score"],
            "resolved_defects": sorted(b_codes - a_codes),
            "remaining_defects": sorted(b_codes & a_codes),
            "new_defects": sorted(a_codes - b_codes),
        },
    }


def refine_vfx_flipbook(
    png_path: Path,
    out_png: Path,
    *,
    grid: tuple[int, int] | None = None,
    margin_ratio: float = 0.14,
    emit_luau_script: Path | None = None,
    asset_id: str = "rbxassetid://1234567890",
    effect_name: str = "ForgeVfxEmitter",
) -> dict[str, Any]:
    """Pad and alpha-feather VFX flipbook cells to eliminate border clipping, plus optional Luau emitter script."""
    in_p = Path(png_path)
    out_p = Path(out_png)
    if not in_p.is_file():
        raise ValueError(f"VFX PNG not found: {in_p}")
    out_p.parent.mkdir(parents=True, exist_ok=True)

    if grid is None:
        m = re.search(r"(\d+)x(\d+)", in_p.stem.lower())
        grid = (int(m.group(1)), int(m.group(2))) if m else (1, 1)
    cols, rows = max(1, grid[0]), max(1, grid[1])

    before = evaluate_vfx_particles(texture_path=in_p, grid=grid)

    src_im = Image.open(in_p).convert("RGBA")
    w, h = src_im.size
    cw, ch = w // cols, h // rows
    out_im = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # Build reusable radial/edge alpha feather mask per cell so borders smoothly reach alpha=0
    margin_x = max(2, int(round(cw * margin_ratio)))
    margin_y = max(2, int(round(ch * margin_ratio)))
    inner_w = max(2, cw - 2 * margin_x)
    inner_h = max(2, ch - 2 * margin_y)

    # Radial/edge soft vignette mask on inner cell
    edge_mask = Image.new("L", (inner_w, inner_h), 255)
    em_px = edge_mask.load()
    for y in range(inner_h):
        ny = (y / max(1, inner_h - 1)) * 2.0 - 1.0
        for x in range(inner_w):
            nx = (x / max(1, inner_w - 1)) * 2.0 - 1.0
            dist = math.hypot(nx, ny)
            fade = max(0.0, min(1.0, (1.0 - dist) / 0.35)) if dist > 0.65 else 1.0
            em_px[x, y] = int(round(255 * fade))
    edge_mask = edge_mask.filter(ImageFilter.GaussianBlur(radius=1.0))

    for r in range(rows):
        for c in range(cols):
            cell = src_im.crop((c * cw, r * ch, (c + 1) * cw, (r + 1) * ch))
            scaled = cell.resize((inner_w, inner_h), Image.Resampling.LANCZOS)
            r_c, g_c, b_c, a_c = scaled.split()
            # Multiply cell alpha with soft radial edge mask so no opaque pixel ever touches cell edges
            a_bytes = a_c.tobytes()
            m_bytes = edge_mask.tobytes()
            new_a = bytes((a_bytes[i] * m_bytes[i]) // 255 for i in range(len(a_bytes)))
            feathered = Image.merge("RGBA", (r_c, g_c, b_c, Image.frombytes("L", (inner_w, inner_h), new_a)))
            out_im.paste(feathered, (c * cw + margin_x, r * ch + margin_y))

    out_im.save(out_p, optimize=True)

    script_out: str | None = None
    if emit_luau_script is not None:
        sp = Path(emit_luau_script)
        sp.parent.mkdir(parents=True, exist_ok=True)
        flip_layout = {
            (2, 2): "Enum.ParticleFlipbookLayout.Grid2x2",
            (4, 4): "Enum.ParticleFlipbookLayout.Grid4x4",
            (8, 8): "Enum.ParticleFlipbookLayout.Grid8x8",
        }.get((cols, rows), "Enum.ParticleFlipbookLayout.None")
        sp.write_text(
            f"""--!strict
-- Generated by Game-Forge VFX Auto-Refiner
local {effect_name} = {{}}

function {effect_name}.EmitBurst(parent: BasePart | Attachment, count: number?)
    local emitter = Instance.new("ParticleEmitter")
    emitter.Name = {effect_name!r}
    emitter.Texture = {asset_id!r}
    emitter.FlipbookLayout = {flip_layout}
    emitter.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
    emitter.Rate = 0
    emitter.Lifetime = NumberRange.new(0.35, 0.75)
    emitter.Speed = NumberRange.new(4, 12)
    emitter.Size = NumberSequence.new({{
        NumberSequenceKeypoint.new(0, 0.6),
        NumberSequenceKeypoint.new(0.35, 2.2),
        NumberSequenceKeypoint.new(1, 0.2),
    }})
    emitter.Transparency = NumberSequence.new({{
        NumberSequenceKeypoint.new(0, 0.05),
        NumberSequenceKeypoint.new(0.7, 0.25),
        NumberSequenceKeypoint.new(1, 1),
    }})
    emitter.LightEmission = 0.65
    emitter.ZOffset = 0.2
    emitter.Parent = parent
    emitter:Emit(count or 14)
    task.delay(1.1, function()
        if emitter.Parent then
            emitter:Destroy()
        end
    end)
    return emitter
end

return {effect_name}
""",
            encoding="utf-8",
        )
        script_out = str(sp.resolve())

    after = evaluate_vfx_particles(
        texture_path=out_p,
        script_path=Path(script_out) if script_out else None,
        grid=grid,
    )
    b_codes = {d["code"] for d in before["defects"]}
    a_codes = {d["code"] for d in after["defects"]}
    return {
        "ok": after["passed"],
        "input_png": str(in_p.resolve()),
        "output_png": str(out_p.resolve()),
        "luau_script": script_out,
        "applied_operations": [f"pad_flipbook_cells({margin_ratio:.0%})", "feather_cell_alpha_edges"] + (["emit_bounded_luau_emitter"] if script_out else []),
        "before": before,
        "after": after,
        "delta": {
            "score_before": before["score"],
            "score_after": after["score"],
            "resolved_defects": sorted(b_codes - a_codes),
            "remaining_defects": sorted(b_codes & a_codes),
            "new_defects": sorted(a_codes - b_codes),
        },
    }
