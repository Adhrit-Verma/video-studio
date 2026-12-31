"""
Build 128 BPM 8-bit chiptune track + beat-synced 4-stroke motorcycle engine SFX.
Duration: 20.5 seconds (48 kHz stereo WAV, mastered to -14 LUFS).
"""
from __future__ import annotations

import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from engine.audio_utils import (
    SR,
    note_freq,
    make_buffer,
    add_mono,
    env_ad,
    pulse_wave,
    triangle_wave,
    chip_kick,
    chip_snare,
    chip_hat,
    sfx_whoosh,
    sfx_spark,
    sfx_combustion,
    sfx_engine_rev,
    bandpass,
    lowpass,
    write_and_master,
)

DURATION = 20.5
BPM = 128.0
BEAT = 60.0 / BPM          # 0.46875 s
STEP = BEAT / 2.0          # 8th note


def main() -> None:
    out_wav = Path(__file__).parent / "out" / "audio.wav"
    mix = make_buffer(DURATION)

    # Chord progression in A minor / cyber-arcade feel (1 bar per chord, 4 beats)
    # Am -> F -> C -> G
    bass_prog = ["A2", "A2", "F2", "F2", "C3", "C3", "G2", "G2"]
    lead_riff = [
        "A4", "C5", "E5", "A5", "G5", "E5", "C5", "E5",
        "F4", "A4", "C5", "F5", "E5", "C5", "A4", "C5",
        "G4", "C5", "E5", "G5", "F5", "E5", "C5", "G4",
        "G4", "B4", "D5", "G5", "F5", "D5", "B4", "D5",
    ]
    arp_chords = [
        ["A4", "C5", "E5"],
        ["F4", "A4", "C5"],
        ["C5", "E5", "G5"],
        ["G4", "B4", "D5"],
    ]

    kick = chip_kick()
    snare = chip_snare()
    hat = chip_hat()

    # 1. Driving 128 BPM Chiptune Bed
    total_steps = int(DURATION / STEP)
    for i in range(total_steps):
        t = i * STEP
        if t >= DURATION - 0.15:
            break
        bar = (i // 8) % 4
        step_in_bar = i % 8

        # Fade energy slightly on intro & peak on finale
        if t < 2.6:
            energy = 0.55
        elif t >= 17.2:
            energy = 1.12
        else:
            energy = 0.85

        # Drums
        if step_in_bar in (0, 4):
            add_mono(mix, kick, t, gain=0.40 * energy)
        if step_in_bar in (2, 6):
            add_mono(mix, snare, t, gain=0.22 * energy)
        if step_in_bar % 2 == 1:
            add_mono(mix, hat, t, gain=0.14 * energy, pan=0.25 if i % 4 == 1 else -0.25)
        elif t >= 17.2:
            add_mono(mix, hat, t, gain=0.10 * energy, pan=0.1)

        # Triangle bass (driving 8ths)
        b_note = bass_prog[(i // 4) % len(bass_prog)]
        bf = note_freq(b_note)
        bass = triangle_wave(bf, STEP * 0.9) * env_ad(int(STEP * 0.9 * SR), 0.004, 0.17)
        add_mono(mix, bass, t, gain=0.30 * energy)

        # Lead melody (pulse 25%) enters gently after 1.2s
        if t >= 1.0:
            l_note = lead_riff[i % len(lead_riff)]
            lf = note_freq(l_note)
            if t >= 17.2:
                lf *= 1.0  # Keep crisp octave, add extra arp shimmer below
            lead = pulse_wave(lf, STEP * 0.72, duty=0.25) * env_ad(int(STEP * 0.72 * SR), 0.004, 0.11)
            lead = lowpass(lead, 3400.0)
            add_mono(mix, lead, t, gain=0.115 * energy, pan=-0.18 if i % 2 == 0 else 0.18)

        # Fast 16th-note pulse 12.5% arp shimmer on Compression & Redline
        if (6.5 <= t < 10.2) or (t >= 17.2):
            chord = arp_chords[bar]
            for sub in range(2):
                st = t + sub * (STEP * 0.5)
                an = chord[(i * 2 + sub) % 3]
                af = note_freq(an) * (2.0 if t >= 17.2 else 1.0)
                arp = pulse_wave(af, STEP * 0.42, duty=0.125) * env_ad(int(STEP * 0.42 * SR), 0.002, 0.055)
                add_mono(mix, arp, st, gain=0.055 * energy, pan=0.35 if sub == 0 else -0.35)

    # 2. Beat-Synced Mechanical 4-Stroke SFX
    # Intro engine idle thump
    add_mono(mix, sfx_engine_rev(2.6, 22.0, 28.0), 0.1, gain=0.22)

    # Stage 1: INTAKE (2.8 -> 6.5s) — cool rushing air + suction whoosh
    intake_air = sfx_whoosh(3.2, lo=400.0, hi=2800.0, seed=101)
    add_mono(mix, intake_air, 3.0, gain=0.32, pan=-0.25)
    # Crisp 8-bit beep on stage transition
    for st, f in [(2.8, 523.25), (6.5, 659.25), (10.2, 783.99), (14.0, 659.25), (17.2, 1046.5)]:
        beep = pulse_wave(f, 0.09, duty=0.5) * env_ad(int(0.09 * SR), 0.003, 0.06)
        add_mono(mix, beep, st, gain=0.16)

    # Stage 2: COMPRESSION (6.5 -> 10.2s) — rising pressure tone
    n_comp = int(3.55 * SR)
    tc = np.arange(n_comp, dtype=np.float32) / SR
    f_comp = 110.0 * (2.0 ** (tc / 3.55 * 2.15))
    comp_sig = np.sin(2 * np.pi * np.cumsum(f_comp / SR)) * (0.25 + 0.75 * (tc / 3.55))
    comp_env = np.clip(tc / 0.12, 0, 1) * np.clip((3.55 - tc) / 0.06, 0, 1)
    add_mono(mix, (comp_sig * comp_env).astype(np.float32), 6.6, gain=0.19)

    # Stage 3: POWER (10.2 -> 14.0s) — electric spark crack + huge combustion boom!
    add_mono(mix, sfx_spark(0.18, seed=19), 10.28, gain=0.45)
    add_mono(mix, sfx_combustion(0.55, seed=29), 10.34, gain=0.62)
    # Secondary low sub punch
    sub_boom = triangle_wave(58.0, 0.35) * env_ad(int(0.35 * SR), 0.002, 0.18)
    add_mono(mix, sub_boom, 10.34, gain=0.35)

    # Stage 4: EXHAUST (14.0 -> 17.2s) — husky exhaust puff & whoosh out pipe
    ex_puff = sfx_whoosh(1.4, lo=160.0, hi=950.0, seed=55)
    add_mono(mix, ex_puff, 14.15, gain=0.36, pan=0.28)
    ex_puff2 = bandpass(np.random.default_rng(66).standard_normal(int(1.6 * SR)).astype(np.float32), 180, 1100)
    t_ex = np.arange(len(ex_puff2), dtype=np.float32) / SR
    add_mono(mix, (ex_puff2 * np.sin(np.pi * t_ex / 1.6)).astype(np.float32), 14.5, gain=0.16, pan=0.3)

    # Stage 5: REDLINE FINALE (17.2 -> 20.5s) — soaring single-cylinder bike engine rev!
    rev = sfx_engine_rev(3.15, f_start=36.0, f_end=155.0)
    add_mono(mix, rev, 17.2, gain=0.34)
    # Closing victory power chord
    for fn in ["A4", "E5", "A5"]:
        ch = pulse_wave(note_freq(fn), 0.65, duty=0.25) * env_ad(int(0.65 * SR), 0.006, 0.28)
        add_mono(mix, ch, 19.75, gain=0.09)

    # Gentle fade out tail
    fade_n = int(0.4 * SR)
    mix[-fade_n:] *= np.linspace(1.0, 0.0, fade_n, dtype=np.float32)[:, None]

    write_and_master(mix, out_wav, target_lufs=-14.0)


if __name__ == "__main__":
    main()
