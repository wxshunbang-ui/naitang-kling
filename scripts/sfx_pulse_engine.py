#!/usr/bin/env python3
"""
Reusable Studio-Grade SFX / Foley Pulse Synthesizer (Iron Rule 32 Evolution Engine).
Generates crisp, non-fatiguing cinema transition & data-impact SFX cues timed directly
to video/overlay timestamps so phone speakers get unmistakable tactile punch without
clashing with Naitang's pure Taipei Leda voiceover.
"""
import numpy as np
import soundfile as sf


def _env(n: int, sr: int, atk: float, dec: float) -> np.ndarray:
    t = np.arange(n, dtype=np.float64) / sr
    e = np.ones(n, dtype=np.float64)
    if atk > 0:
        a_n = max(1, int(atk * sr))
        e[:a_n] = np.linspace(0.0, 1.0, a_n)
    if dec > 0:
        e *= np.exp(-t / dec)
    return e


def sfx_sub_drop(sr: int = 48000, dur: float = 0.55) -> np.ndarray:
    """Deep cinema sub-bass impact drop (130Hz -> 36Hz) + soft transient punch."""
    n = int(sr * dur)
    t = np.arange(n, dtype=np.float64) / sr
    freq = 36.0 + 98.0 * np.exp(-t / 0.085)
    phase = 2.0 * np.pi * np.cumsum(freq) / sr
    sub = np.sin(phase) * _env(n, sr, 0.004, 0.22)
    rng = np.random.default_rng(101)
    click = rng.normal(0, 1, n) * _env(n, sr, 0.001, 0.014) * 0.22
    sig = 0.78 * sub + click
    return np.stack([sig, sig], axis=-1)


def sfx_whoosh(sr: int = 48000, dur: float = 0.42, pan: float = 0.0) -> np.ndarray:
    """Silky bandpass-swept air whoosh for full-screen cinema cuts & card slams."""
    n = int(sr * dur)
    t = np.arange(n, dtype=np.float64) / sr
    rng = np.random.default_rng(202)
    noise = rng.normal(0, 1, n)
    # Smooth two-stage moving-average lowpass for velvety cinema air texture
    k1 = np.ones(18) / 18.0
    k2 = np.ones(9) / 9.0
    air = np.convolve(np.convolve(noise, k1, mode="same"), k2, mode="same")
    # Bell envelope peaking at 45%
    bell = np.sin(np.pi * (t / dur)) ** 1.7
    # Subtle tonal sweep
    sweep = np.sin(2.0 * np.pi * np.cumsum(240 + 620 * np.sin(np.pi * t / dur)) / sr) * 0.14
    mono = (air * 2.2 + sweep) * bell
    l_gain = np.clip(1.0 - 0.35 * pan, 0.4, 1.0)
    r_gain = np.clip(1.0 + 0.35 * pan, 0.4, 1.0)
    return np.stack([mono * l_gain, mono * r_gain], axis=-1) * 0.55


def sfx_shutter(sr: int = 48000, dur: float = 0.18) -> np.ndarray:
    """Crisp mechanical camera shutter double-click for real news screenshot reveals."""
    n = int(sr * dur)
    rng = np.random.default_rng(303)
    out = np.zeros(n, dtype=np.float64)
    for offset_s, amp in [(0.0, 0.72), (0.048, 0.48)]:
        idx = int(offset_s * sr)
        m = min(int(0.032 * sr), n - idx)
        if m <= 0:
            continue
        t = np.arange(m, dtype=np.float64) / sr
        burst = rng.normal(0, 1, m) * np.exp(-t / 0.0055)
        # Metallic body resonance at 2.1kHz + 4.4kHz
        body = (np.sin(2 * np.pi * 2100 * t) * 0.45 + np.sin(2 * np.pi * 4400 * t) * 0.25) * np.exp(-t / 0.009)
        out[idx:idx + m] += amp * (burst * 0.65 + body * 0.55)
    return np.stack([out, out], axis=-1) * 0.62


def sfx_data_ping(sr: int = 48000, dur: float = 0.34, pitch_hz: float = 1046.5) -> np.ndarray:
    """Clean high-tech glass ping for instant data highlight / stat lock."""
    n = int(sr * dur)
    t = np.arange(n, dtype=np.float64) / sr
    tone = (
        0.65 * np.sin(2 * np.pi * pitch_hz * t)
        + 0.28 * np.sin(2 * np.pi * (pitch_hz * 1.5) * t) * np.exp(-t / 0.07)
        + 0.12 * np.sin(2 * np.pi * (pitch_hz * 2.0) * t) * np.exp(-t / 0.04)
    )
    sig = tone * _env(n, sr, 0.003, 0.11)
    return np.stack([sig, sig * 0.96], axis=-1) * 0.36


def sfx_riser(sr: int = 48000, dur: float = 0.75) -> np.ndarray:
    """Short cinema tension swell leading into a major reveal / mini-movie cut."""
    n = int(sr * dur)
    t = np.arange(n, dtype=np.float64) / sr
    u = t / dur
    freq = 180.0 + 720.0 * (u ** 2.2)
    phase = 2.0 * np.pi * np.cumsum(freq) / sr
    rng = np.random.default_rng(404)
    air = np.convolve(rng.normal(0, 1, n), np.ones(14) / 14.0, mode="same")
    env = (u ** 2.0) * np.clip((1.0 - u) * 18.0, 0.0, 1.0)
    sig = (0.32 * np.sin(phase) + 0.95 * air) * env
    return np.stack([sig, sig], axis=-1) * 0.42


def sfx_chime(sr: int = 48000, dur: float = 0.55) -> np.ndarray:
    """Warm two-note interactive outro chime."""
    n = int(sr * dur)
    out = np.zeros((n, 2), dtype=np.float64)
    for start_s, f0 in [(0.0, 880.0), (0.11, 1174.66)]:
        idx = int(start_s * sr)
        m = n - idx
        t = np.arange(m, dtype=np.float64) / sr
        tone = (np.sin(2 * np.pi * f0 * t) + 0.3 * np.sin(2 * np.pi * f0 * 2 * t)) * _env(m, sr, 0.004, 0.18)
        out[idx:, 0] += tone * 0.32
        out[idx:, 1] += tone * 0.30
    return out


BUILDERS = {
    "sub_drop": sfx_sub_drop,
    "whoosh": sfx_whoosh,
    "shutter": sfx_shutter,
    "data_ping": sfx_data_ping,
    "riser": sfx_riser,
    "chime": sfx_chime,
}


def render_sfx_track(total_sec: float, events: list, out_wav: str, sr: int = 48000) -> str:
    """
    events: list of dicts: {"t": float_sec, "type": str, "gain": float, ...kwargs}
    """
    total_n = int(np.ceil(total_sec * sr))
    buf = np.zeros((total_n, 2), dtype=np.float64)
    for ev in events:
        t0 = float(ev["t"])
        kind = ev["type"]
        gain = float(ev.get("gain", 1.0))
        extra = {k: v for k, v in ev.items() if k not in ("t", "type", "gain")}
        clip = BUILDERS[kind](sr=sr, **extra) * gain
        idx = int(round(t0 * sr))
        if idx < 0 or idx >= total_n:
            continue
        end = min(total_n, idx + len(clip))
        buf[idx:end] += clip[: end - idx]
    peak = float(np.max(np.abs(buf))) if buf.size else 0.0
    if peak > 0.92:
        buf *= 0.92 / peak
    sf.write(out_wav, buf.astype(np.float32), sr, subtype="PCM_16")
    return out_wav
