"""Desa Jagad Liya (1996) — Generate Realistic Warung Sweep & Firewood SFX Atlas.

Pure Python stdlib (zero third-party dependencies).
Builds 44.1kHz 16-bit mono SFX packed into 1 Roblox-ready Audio Atlas WAV
with 1.0s silence padding between clips (zero bleed across TimePosition boundaries):
- sweep_stroke_a    (brisk palm-rib sapu lidi push stroke + damp leaf rustle)
- sweep_stroke_b    (return sapu lidi pull stroke, lower resonant timber friction)
- sweep_stroke_c    (crisper dry-leaf crackle sweep)
- leaf_pile_clear   (final sweep scatter whoosh + light dust-off)
- broom_pickup      (dry hollow bamboo shaft grab & light bristle tap)
- wood_stack_thud   (heavy teak firewood log stack thud + hollow clack)
- clue_paper_marble (delicate cracked glass marble clink + paper unfold + eerie warm resonance)

Output:
  build/audio/warung_sq01_sfx_atlas.wav
  build/audio/warung_sq01_sfx_atlas.json
"""

import json
import math
import random
import struct
import wave
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
AUDIO_DIR = ROOT_DIR / "build" / "audio"
ATLAS_WAV = AUDIO_DIR / "warung_sq01_sfx_atlas.wav"
ATLAS_JSON = AUDIO_DIR / "warung_sq01_sfx_atlas.json"

SR = 44100
PAD_SEC = 1.0


def _biquad_bandpass(x: list[float], f0: float, q: float) -> list[float]:
    w0 = 2.0 * math.pi * f0 / SR
    alpha = math.sin(w0) / (2.0 * q)
    b0 = alpha
    b2 = -alpha
    a0 = 1.0 + alpha
    a1 = -2.0 * math.cos(w0)
    a2 = 1.0 - alpha
    b0 /= a0
    b2 /= a0
    a1 /= a0
    a2 /= a0

    y = [0.0] * len(x)
    x1 = x2 = y1 = y2 = 0.0
    for i, xi in enumerate(x):
        yi = b0 * xi + b2 * x2 - a1 * y1 - a2 * y2
        x2, x1 = x1, xi
        y2, y1 = y1, yi
        y[i] = yi
    return y


def _normalize(x: list[float], peak: float = 0.88) -> list[float]:
    m = max((abs(v) for v in x), default=0.0)
    if m < 1e-6:
        return x
    scale = peak / m
    return [v * scale for v in x]


def _fade_edges(x: list[float], fade_in_s: float = 0.012, fade_out_s: float = 0.015):
    fi = min(len(x) // 4, int(SR * fade_in_s))
    fo = min(len(x) // 4, int(SR * fade_out_s))
    for i in range(fi):
        x[i] *= i / max(1, fi)
    for i in range(fo):
        x[-1 - i] *= i / max(1, fo)


def gen_sweep_stroke(rng: random.Random, dur: float, center_hz: float, grain_hz: float, crackle: float) -> list[float]:
    n = int(SR * dur)
    white = [rng.gauss(0.0, 1.0) for _ in range(n)]
    b_hi = _biquad_bandpass(white, center_hz * 1.65, 1.1)
    b_mid = _biquad_bandpass(white, center_hz * 0.62, 1.4)
    b_air = _biquad_bandpass(white, 4200.0, 0.9)

    phase0 = rng.uniform(0.0, 6.283)
    sig = [0.0] * n
    for i in range(n):
        t = i / SR
        u = i / n
        env = (math.sin(math.pi * u) ** 1.25) * (1.0 - 0.30 * u)
        chatter = 0.75 + 0.25 * math.sin(2.0 * math.pi * grain_hz * t + phase0)
        sig[i] = (b_hi[i] * 0.72 + b_mid[i] * 0.55 + b_air[i] * 0.35) * env * chatter

    num_clicks = max(4, int(crackle * 14))
    for _ in range(num_clicks):
        pos = int(rng.uniform(0.08 * n, 0.85 * n))
        w = int(0.008 * SR)
        if pos + w < n:
            imp_raw = [rng.gauss(0.0, 1.0) * math.exp(-6.0 * (j / w)) for j in range(w)]
            imp = _biquad_bandpass(imp_raw, rng.uniform(2200.0, 4800.0), 1.8)
            for j in range(w):
                sig[pos + j] += imp[j] * 0.65

    _fade_edges(sig, 0.015, 0.018)
    return _normalize(sig, 0.86)


def gen_leaf_clear(rng: random.Random) -> list[float]:
    dur = 0.52
    n = int(SR * dur)
    white = [rng.gauss(0.0, 1.0) for _ in range(n)]
    whoosh = _biquad_bandpass(white, 1550.0, 1.0)
    tail = _biquad_bandpass(white, 3100.0, 1.3)

    sig = [0.0] * n
    for i in range(n):
        t = i / SR
        w_env = math.exp(-t * 6.5) * math.sin(min(1.0, t / 0.12) * math.pi * 0.5)
        sig[i] = whoosh[i] * w_env * 1.1 + tail[i] * math.exp(-t * 5.0) * 0.6

    for k in range(18):
        pos = int(rng.uniform(0.04 * n, 0.82 * n))
        w = int(0.012 * SR)
        if pos + w < n:
            burst = _biquad_bandpass([rng.gauss(0.0, 1.0) for _ in range(w)], rng.uniform(2400.0, 5600.0), 1.6)
            gain = 0.55 if k < 8 else 0.35
            for j in range(w):
                sig[pos + j] += burst[j] * math.exp(-5.0 * (j / w)) * gain

    _fade_edges(sig, 0.010, 0.020)
    return _normalize(sig, 0.86)


def gen_broom_pickup(rng: random.Random) -> list[float]:
    dur = 0.32
    n = int(SR * dur)
    rustle = _biquad_bandpass([rng.gauss(0.0, 1.0) for _ in range(n)], 2100.0, 1.2)
    sig = [0.0] * n
    for i in range(n):
        t = i / SR
        sig[i] = (
            math.sin(2.0 * math.pi * 395.0 * t) * math.exp(-t * 28.0) * 0.60
            + math.sin(2.0 * math.pi * 810.0 * t) * math.exp(-t * 36.0) * 0.35
            + rustle[i] * math.exp(-t * 14.0) * 0.55
        )
    _fade_edges(sig, 0.005, 0.015)
    return _normalize(sig, 0.82)


def gen_wood_stack_thud(rng: random.Random) -> list[float]:
    dur = 0.44
    n = int(SR * dur)
    grit = _biquad_bandpass([rng.gauss(0.0, 1.0) for _ in range(n)], 950.0, 1.5)
    sig = [0.0] * n
    for i in range(n):
        t = i / SR
        val = 0.0
        for t0, fl, fk, g in [(0.008, 128.0, 315.0, 1.0), (0.135, 165.0, 420.0, 0.65)]:
            if t >= t0:
                dt = t - t0
                body = math.sin(2.0 * math.pi * fl * dt * (1.0 - 0.15 * math.exp(-dt * 25.0))) * math.exp(-dt * 18.0)
                knock = math.sin(2.0 * math.pi * fk * dt) * math.exp(-dt * 34.0)
                val += g * (body * 0.85 + knock * 0.50 + grit[i] * math.exp(-dt * 28.0) * 0.35)
        sig[i] = val
    _fade_edges(sig, 0.004, 0.018)
    return _normalize(sig, 0.88)


def gen_clue_paper_marble(rng: random.Random) -> list[float]:
    dur = 1.15
    n = int(SR * dur)
    white = [rng.gauss(0.0, 1.0) for _ in range(n)]
    p_hi = _biquad_bandpass(white, 3200.0, 1.1)
    p_lo = _biquad_bandpass(white, 1150.0, 1.4)
    sig = [0.0] * n
    for i in range(n):
        t = i / SR
        val = 0.0
        for t0, amp in [(0.03, 0.48), (0.12, 0.25)]:
            if t >= t0:
                dt = t - t0
                clink = (
                    math.sin(2.0 * math.pi * 2840.0 * dt) * math.exp(-dt * 16.0)
                    + math.sin(2.0 * math.pi * 4120.0 * dt) * math.exp(-dt * 22.0) * 0.6
                )
                val += clink * amp

        paper_env = math.exp(-(((t - 0.42) / 0.19) ** 2))
        val += p_hi[i] * paper_env * 0.55 + p_lo[i] * paper_env * 0.30

        if t >= 0.32:
            dt = t - 0.32
            m_env = min(1.0, dt / 0.15) * math.exp(-dt * 2.2)
            sting = (
                math.sin(2.0 * math.pi * 329.6 * t) * 0.28
                + math.sin(2.0 * math.pi * 493.9 * t) * 0.22
                + math.sin(2.0 * math.pi * 659.2 * t) * 0.12
            ) * m_env
            val += sting
        sig[i] = val

    _fade_edges(sig, 0.006, 0.030)
    return _normalize(sig, 0.86)


def build_atlas():
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    rng = random.Random(1996)

    clips = [
        ("sweep_stroke_a", gen_sweep_stroke(rng, 0.40, 1750.0, 26.0, 0.55)),
        ("sweep_stroke_b", gen_sweep_stroke(rng, 0.38, 1420.0, 22.0, 0.40)),
        ("sweep_stroke_c", gen_sweep_stroke(rng, 0.42, 2050.0, 31.0, 0.85)),
        ("leaf_pile_clear", gen_leaf_clear(rng)),
        ("broom_pickup", gen_broom_pickup(rng)),
        ("wood_stack_thud", gen_wood_stack_thud(rng)),
        ("clue_paper_marble", gen_clue_paper_marble(rng)),
    ]

    pad_len = int(SR * PAD_SEC)
    full: list[float] = [0.0] * pad_len
    cursor = float(PAD_SEC)
    manifest = {
        "sampleRate": SR,
        "padSeconds": PAD_SEC,
        "clips": {},
    }

    for name, wav_arr in clips:
        dur = len(wav_arr) / float(SR)
        manifest["clips"][name] = {
            "start": round(cursor, 3),
            "end": round(cursor + dur, 3),
            "duration": round(dur, 3),
        }
        full.extend(wav_arr)
        full.extend([0.0] * pad_len)
        cursor += dur + PAD_SEC

    pcm = struct.pack(
        "<" + str(len(full)) + "h",
        *[max(-32767, min(32767, int(v * 32767.0))) for v in full],
    )

    with wave.open(str(ATLAS_WAV), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm)

    manifest["totalDurationSec"] = round(cursor, 3)
    ATLAS_JSON.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"BUILT {ATLAS_WAV} ({manifest['totalDurationSec']}s, {len(clips)} clips)")
    return manifest


if __name__ == "__main__":
    build_atlas()
