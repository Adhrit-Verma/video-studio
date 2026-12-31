"""
Procedural 48 kHz stereo DSP toolkit for viral video audio design.
Zero external audio assets required: pure NumPy + SciPy + FFmpeg loudnorm mastering.
"""
from __future__ import annotations

import subprocess
import wave
from pathlib import Path
from typing import Tuple

import numpy as np
from scipy.signal import butter, sosfilt

SR = 48000


def note_freq(name: str) -> float:
    """Convert note name like 'A4', 'C#3', 'Bb2' to Hz."""
    names = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
    n = name[0].upper()
    i = 1
    semi = names[n]
    if len(name) > i and name[i] == "#":
        semi += 1
        i += 1
    elif len(name) > i and name[i].lower() == "b":
        semi -= 1
        i += 1
    octave = int(name[i:])
    midi = (octave + 1) * 12 + semi
    return 440.0 * (2.0 ** ((midi - 69) / 12.0))


def make_buffer(duration: float) -> np.ndarray:
    return np.zeros((int(np.ceil(duration * SR)), 2), dtype=np.float32)


def add_mono(buf: np.ndarray, sig: np.ndarray, start_s: float, gain: float = 1.0, pan: float = 0.0) -> None:
    """Add mono signal to stereo buffer with constant-power pan (-1..+1)."""
    idx = int(round(start_s * SR))
    if idx >= len(buf) or idx + len(sig) <= 0:
        return
    src_start = max(0, -idx)
    dst_start = max(0, idx)
    length = min(len(sig) - src_start, len(buf) - dst_start)
    if length <= 0:
        return
    angle = (np.clip(pan, -1.0, 1.0) + 1.0) * (np.pi / 4.0)
    gl = float(np.cos(angle) * gain)
    gr = float(np.sin(angle) * gain)
    seg = sig[src_start:src_start + length].astype(np.float32)
    buf[dst_start:dst_start + length, 0] += seg * gl
    buf[dst_start:dst_start + length, 1] += seg * gr


def load_wav_mono(path: str | Path) -> np.ndarray:
    with wave.open(str(path), "rb") as w:
        sr = w.getframerate()
        ch = w.getnchannels()
        raw = w.readframes(w.getnframes())
    data = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if ch > 1:
        data = data.reshape(-1, ch).mean(axis=1)
    if sr != SR:
        x_old = np.linspace(0, 1, len(data))
        x_new = np.linspace(0, 1, int(len(data) * SR / sr))
        data = np.interp(x_new, x_old, data).astype(np.float32)
    return data


def env_ad(n: int, attack_s: float = 0.005, decay_s: float = 0.15) -> np.ndarray:
    t = np.arange(n, dtype=np.float32) / SR
    a = np.clip(t / max(attack_s, 1e-4), 0.0, 1.0)
    d = np.exp(-np.maximum(0.0, t - attack_s) / max(decay_s, 1e-4))
    return (a * d).astype(np.float32)


def lowpass(sig: np.ndarray, cutoff_hz: float, order: int = 2) -> np.ndarray:
    nyq = SR * 0.5
    c = np.clip(cutoff_hz / nyq, 0.001, 0.99)
    sos = butter(order, c, btype="low", output="sos")
    return sosfilt(sos, sig).astype(np.float32)


def bandpass(sig: np.ndarray, lo_hz: float, hi_hz: float, order: int = 2) -> np.ndarray:
    nyq = SR * 0.5
    lo = np.clip(lo_hz / nyq, 0.001, 0.95)
    hi = np.clip(hi_hz / nyq, lo + 0.01, 0.99)
    sos = butter(order, [lo, hi], btype="band", output="sos")
    return sosfilt(sos, sig).astype(np.float32)


def highpass(sig: np.ndarray, cutoff_hz: float, order: int = 2) -> np.ndarray:
    nyq = SR * 0.5
    c = np.clip(cutoff_hz / nyq, 0.001, 0.99)
    sos = butter(order, c, btype="high", output="sos")
    return sosfilt(sos, sig).astype(np.float32)


# --- Chiptune / 8-bit Generators ---
def pulse_wave(freq: float, dur: float, duty: float = 0.25) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    phase = (t * freq) % 1.0
    return np.where(phase < duty, 1.0, -1.0).astype(np.float32)


def triangle_wave(freq: float, dur: float) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    phase = (t * freq) % 1.0
    return (4.0 * np.abs(phase - 0.5) - 1.0).astype(np.float32)


def retro_noise(dur: float, downsample: int = 8, seed: int = 42) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    steps = max(1, n // max(1, downsample))
    vals = rng.choice([-1.0, 1.0], size=steps).astype(np.float32)
    return np.repeat(vals, downsample)[:n].astype(np.float32)


def chip_kick(dur: float = 0.14) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    f = 165.0 * np.exp(-t * 24.0) + 42.0
    phase = np.cumsum(f / SR)
    env = np.exp(-t * 22.0)
    return (np.sin(2 * np.pi * phase) * env).astype(np.float32)


def chip_snare(dur: float = 0.12) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    noise = retro_noise(dur, downsample=4, seed=7) * np.exp(-t * 28.0)
    body = np.sin(2 * np.pi * 190.0 * t) * np.exp(-t * 36.0) * 0.4
    return (noise * 0.6 + body).astype(np.float32)


def chip_hat(dur: float = 0.045) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    return (highpass(retro_noise(dur, downsample=2, seed=99), 5000.0) * np.exp(-t * 65.0)).astype(np.float32)


# --- Mechanical / Foley / Documentary SFX ---
def sfx_whoosh(dur: float = 0.35, lo: float = 280.0, hi: float = 1800.0, seed: int = 11) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    noise = rng.standard_normal(n).astype(np.float32)
    w = np.hanning(n).astype(np.float32) ** 0.7
    return (bandpass(noise, lo, hi, order=2) * w).astype(np.float32)


def sfx_marker_sweep(dur: float = 0.24, seed: int = 17) -> np.ndarray:
    """Felt-tip highlighter swipe across paper."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    noise = rng.standard_normal(n).astype(np.float32)
    t = np.arange(n, dtype=np.float32) / SR
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 0.6
    return (bandpass(noise, 1400, 4800, order=2) * env).astype(np.float32)


def sfx_paper_rustle(dur: float = 0.22, seed: int = 23) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    noise = rng.standard_normal(n).astype(np.float32)
    t = np.arange(n, dtype=np.float32) / SR
    mod = 0.55 + 0.45 * np.sin(2 * np.pi * 22.0 * t + 0.4)
    env = np.exp(-t * 14.0) * np.clip(t / 0.015, 0, 1) * mod
    return (highpass(bandpass(noise, 1800, 7500), 1200) * env).astype(np.float32)


def sfx_stamp_thud(dur: float = 0.28) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    f = 135.0 * np.exp(-t * 20.0) + 48.0
    sub = np.sin(2 * np.pi * np.cumsum(f / SR)) * np.exp(-t * 15.0)
    slap = bandpass(np.random.default_rng(31).standard_normal(n).astype(np.float32), 600, 2600) * np.exp(-t * 38.0) * 0.5
    return np.tanh((sub * 0.9 + slap) * 1.4).astype(np.float32)


def sfx_pop(freq_start: float = 280.0, freq_end: float = 680.0, dur: float = 0.11) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    f = np.linspace(freq_start, freq_end, n)
    return (np.sin(2 * np.pi * np.cumsum(f / SR)) * np.exp(-t * 28.0) * np.clip(t / 0.004, 0, 1)).astype(np.float32)


def sfx_chime(freq: float = 880.0, dur: float = 0.9) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    s = (
        np.sin(2 * np.pi * freq * t) * 0.65
        + np.sin(2 * np.pi * freq * 2.0 * t) * 0.22 * np.exp(-t * 3.5)
        + np.sin(2 * np.pi * freq * 3.0 * t) * 0.08 * np.exp(-t * 6.0)
    )
    return (s * env_ad(n, 0.005, 0.36)).astype(np.float32)


def sfx_marimba(freq: float, dur: float = 0.24) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    s = np.sin(2 * np.pi * freq * t) + 0.25 * np.sin(2 * np.pi * freq * 4.0 * t) * np.exp(-t * 35.0)
    return (s * env_ad(n, 0.003, 0.095)).astype(np.float32)


def sfx_footstep(dur: float = 0.12, seed: int = 5) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    thud = np.sin(2 * np.pi * (110 * np.exp(-t * 18) + 45) * t) * np.exp(-t * 32)
    scuff = bandpass(rng.standard_normal(n).astype(np.float32), 400, 1900) * np.exp(-t * 45) * 0.35
    return (thud * 0.7 + scuff).astype(np.float32)


def sfx_spark(dur: float = 0.16, seed: int = 12) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    zap = pulse_wave(1800.0, dur, 0.12) * np.exp(-t * 35.0)
    freq = 2200.0 * np.exp(-t * 18.0) + 280.0
    sweep = np.sin(2 * np.pi * np.cumsum(freq / SR)) * np.exp(-t * 25.0)
    crackle = highpass(retro_noise(dur, downsample=2, seed=seed), 2400.0) * np.exp(-t * 30.0)
    return (zap * 0.28 + sweep * 0.42 + crackle * 0.45).astype(np.float32)


def sfx_combustion(dur: float = 0.42, seed: int = 44) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    f = 130.0 * np.exp(-t * 12.0) + 38.0
    boom = np.sin(2 * np.pi * np.cumsum(f / SR)) * np.exp(-t * 9.5)
    blast = lowpass(retro_noise(dur, downsample=3, seed=seed), 950.0) * np.exp(-t * 11.0)
    return np.tanh((boom * 1.1 + blast * 0.75) * 1.4).astype(np.float32)


def sfx_engine_rev(dur: float, f_start: float = 38.0, f_end: float = 165.0) -> np.ndarray:
    """Synthesized motorcycle single-cylinder exhaust pulse train sweeping RPM."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    frac = t / max(dur, 1e-4)
    freq = f_start + (f_end - f_start) * (frac ** 1.35)
    phase = np.cumsum(freq / SR)
    # Sharp asymmetric exhaust pulse
    pulse = np.exp(-((phase % 1.0) * 6.5)) * 2.0 - 0.35
    sub = np.sin(2 * np.pi * phase) * 0.4
    grit = lowpass(retro_noise(dur, downsample=4, seed=77), 1200.0) * (np.exp(-((phase % 1.0) * 9.0))) * 0.45
    env = np.clip(t / 0.15, 0, 1) * np.clip((dur - t) / 0.25, 0, 1)
    return (lowpass(pulse * 0.55 + sub + grit, 1400.0) * env).astype(np.float32)


def duck_envelope(length: int, speech_intervals: list[Tuple[float, float]], duck_db: float = -10.5, fade_s: float = 0.18) -> np.ndarray:
    """Create smooth sidechain ducking envelope (1.0 outside speech, ducked inside)."""
    env = np.ones(length, dtype=np.float32)
    duck_lin = float(10.0 ** (duck_db / 20.0))
    for s, e in speech_intervals:
        i0 = max(0, int(s * SR))
        i1 = min(length, int(e * SR))
        env[i0:i1] = duck_lin
    # Smooth with a moving-average kernel
    win = max(1, int(fade_s * SR))
    kernel = np.hanning(win * 2 + 1).astype(np.float32)
    kernel /= kernel.sum()
    return np.convolve(env, kernel, mode="same").astype(np.float32)


def write_and_master(mix: np.ndarray, out_wav: str | Path, target_lufs: float = -14.0) -> Path:
    """Soft-limit stereo float32 buffer, write temp WAV, and master via FFmpeg loudnorm."""
    out_wav = Path(out_wav)
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    raw_tmp = out_wav.with_name(out_wav.stem + "_raw.wav")

    # Gentle soft limiter so peaks never hard-clip before loudnorm
    peak = float(np.max(np.abs(mix))) if mix.size else 0.0
    if peak > 0.001:
        mix = np.tanh(mix / max(peak, 0.95) * 1.15) * 0.88

    pcm = np.clip(mix * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(raw_tmp), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())

    af = f"loudnorm=I={target_lufs}:TP=-1.5:LRA=11"
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(raw_tmp), "-af", af, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(out_wav)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    if raw_tmp.exists():
        raw_tmp.unlink()
    dur = len(mix) / float(SR)
    print(f"[audio] Mastered {out_wav} ({dur:.2f}s, {target_lufs} LUFS)")
    return out_wav
