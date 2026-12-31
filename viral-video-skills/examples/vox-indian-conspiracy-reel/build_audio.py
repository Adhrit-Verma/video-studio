"""
Generate neural VO narration + timeline.json + Vox marimba/pulse documentary bed
+ marker/paper/pop/whoosh/stamp SFX for Example 3:
Vox Documentary Reel — The 9 Unknown Men of Emperor Ashoka.
"""
from __future__ import annotations

import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from engine.tts import synthesize_beats
from engine.audio_utils import (
    SR,
    note_freq,
    make_buffer,
    add_mono,
    load_wav_mono,
    env_ad,
    sfx_marimba,
    sfx_marker_sweep,
    sfx_paper_rustle,
    sfx_pop,
    sfx_whoosh,
    sfx_stamp_thud,
    duck_envelope,
    write_and_master,
)

BEATS = [
    {
        "id": "hook",
        "text": "In 273 BCE, India's greatest emperor allegedly built a secret society to hide nine books of forbidden science.",
        "caption": "In 273 BCE, India's greatest emperor allegedly hid <em>9 books of forbidden science.</em>",
        "pre_pad": 0.30,
        "post_pad": 0.30,
    },
    {
        "id": "kalinga",
        "text": "After the brutal Kalinga War, Emperor Ashoka renounced violence — and legend says he feared what advanced knowledge could do in the wrong hands.",
        "caption": "After the brutal <em>Kalinga War</em>, legend says Ashoka feared weaponized knowledge.",
        "pre_pad": 0.18,
        "post_pad": 0.30,
    },
    {
        "id": "books",
        "text": "So he handpicked nine anonymous guardians. Each guarded one book — from microbiology and propaganda, to gravity and light weapons.",
        "caption": "Nine anonymous guardians. Each protecting a book — from <em>gravity</em> to <em>light weapons.</em>",
        "pre_pad": 0.18,
        "post_pad": 0.35,
    },
    {
        "id": "twist",
        "text": "There's just one catch. Historians have found zero ancient evidence they existed. The whole story traces back to a 1923 adventure novel by Talbot Mundy.",
        "caption": "One catch: <em>zero ancient evidence.</em> It traces back to a 1923 novel.",
        "pre_pad": 0.20,
        "post_pad": 0.35,
    },
    {
        "id": "verdict",
        "text": "Real emperor. Real remorse. A fictional secret society — that became one of India's favorite conspiracies.",
        "caption": "Real emperor. Real remorse. <em>A fictional secret society.</em>",
        "pre_pad": 0.20,
        "post_pad": 0.65,
    },
]


def main() -> None:
    out_dir = Path(__file__).parent / "out"
    vo_dir = out_dir / "vo"
    tl_path = Path(__file__).parent / "timeline.json"

    timeline = synthesize_beats(
        BEATS,
        out_dir=vo_dir,
        timeline_path=tl_path,
        voice="en-US-AndrewNeural",
        rate="+8%",
        tail_pad=0.95,
    )

    total_dur = float(timeline["total_duration"])
    beats = {b["id"]: b for b in timeline["beats"]}

    mix_music = make_buffer(total_dur)
    mix_sfx = make_buffer(total_dur)
    mix_vo = make_buffer(total_dur)

    # 1. Signature Vox Investigative Bed (~112 BPM muted marimba ostinato in D minor + sub pulse)
    step = 60.0 / 112.0 / 2.0  # 8th note (~0.268s)
    pattern = [
        "D4", "F4", "A4", "F4", "D4", "A4", "C5", "A4",
        "Bb3", "D4", "F4", "D4", "Bb3", "F4", "A4", "F4",
        "C4", "E4", "G4", "E4", "C4", "G4", "Bb4", "G4",
        "A3", "C#4", "E4", "A4", "G4", "E4", "C#4", "E4",
    ]
    roots = ["D2", "Bb1", "C2", "A1"]
    total_steps = int(total_dur / step)
    for i in range(total_steps):
        t = i * step
        if t >= total_dur - 0.35:
            break
        note = pattern[i % len(pattern)]
        m = sfx_marimba(note_freq(note), dur=0.22)
        pan = -0.22 if i % 2 == 0 else 0.22
        add_mono(mix_music, m, t, gain=0.145 if i % 4 == 0 else 0.095, pan=pan)

        # Warm investigative sub pulse on downbeats
        if i % 8 == 0:
            rn = roots[(i // 8) % len(roots)]
            rf = note_freq(rn)
            sd = min(step * 7.5, total_dur - t)
            ts = np.arange(int(sd * SR), dtype=np.float32) / SR
            sub = np.sin(2 * np.pi * rf * ts) * env_ad(len(ts), 0.04, 1.35)
            add_mono(mix_music, sub, t, gain=0.26)

        # Subtle newsroom tick on off-beats
        if i % 2 == 1 and t >= beats["kalinga"]["start"]:
            tick = np.random.default_rng(1000 + i).standard_normal(int(0.018 * SR)).astype(np.float32)
            t_k = np.arange(len(tick), dtype=np.float32) / SR
            tick *= np.exp(-t_k * 280.0)
            add_mono(mix_music, tick, t, gain=0.045, pan=0.32 if i % 4 == 1 else -0.32)

    # 2. Place Narration WAVs
    speech_intervals = []
    for b in timeline["beats"]:
        wav = load_wav_mono(b["wav_path"])
        add_mono(mix_vo, wav, b["speech_start"], gain=0.96)
        speech_intervals.append((b["speech_start"], b["speech_end"]))

    # 3. Tactile Documentary Foley SFX
    # Act 1: Hook highlighter sweeps
    add_mono(mix_sfx, sfx_paper_rustle(0.24, seed=1), 0.08, gain=0.32)
    add_mono(mix_sfx, sfx_marker_sweep(0.26, seed=2), beats["hook"]["start"] + 0.65, gain=0.28, pan=-0.1)
    add_mono(mix_sfx, sfx_marker_sweep(0.28, seed=3), beats["hook"]["start"] + 2.35, gain=0.28, pan=0.1)

    # Act 2: Kalinga Map slide + pin pop
    k0 = beats["kalinga"]["start"]
    add_mono(mix_sfx, sfx_paper_rustle(0.25, seed=4), k0, gain=0.32)
    add_mono(mix_sfx, sfx_whoosh(0.45, lo=320, hi=1800, seed=5), k0 + 0.25, gain=0.20)
    add_mono(mix_sfx, sfx_pop(340, 720, 0.14), k0 + 1.0, gain=0.26)

    # Act 3: 9 Books dossier sequential card pops
    bk0 = beats["books"]["start"]
    add_mono(mix_sfx, sfx_paper_rustle(0.22, seed=6), bk0, gain=0.30)
    for i in range(9):
        pt = bk0 + 0.25 + i * 0.26
        if pt < beats["books"]["end"] - 0.15:
            add_mono(mix_sfx, sfx_pop(300 + i * 32, 540 + i * 35, 0.09), pt, gain=0.17, pan=-0.3 + (i % 3) * 0.3)

    # Act 4: 1923 Timeline scrub whoosh + paper + heavy crimson rubber STAMP SLAM!
    tw0 = beats["twist"]["start"]
    add_mono(mix_sfx, sfx_whoosh(0.55, lo=250, hi=2400, seed=7), tw0, gain=0.34)
    add_mono(mix_sfx, sfx_paper_rustle(0.25, seed=8), tw0 + 0.55, gain=0.30)
    stamp_t = tw0 + (beats["twist"]["end"] - tw0) * 0.52
    add_mono(mix_sfx, sfx_stamp_thud(0.32), stamp_t, gain=0.68)

    # Act 5: Verdict card slam + final highlighter sweep
    v0 = beats["verdict"]["start"]
    add_mono(mix_sfx, sfx_paper_rustle(0.28, seed=9), v0, gain=0.32)
    add_mono(mix_sfx, sfx_marker_sweep(0.32, seed=10), v0 + 1.15, gain=0.26)

    # Duck bed smoothly under narration
    duck = duck_envelope(len(mix_music), speech_intervals, duck_db=-11.0, fade_s=0.18)
    mix_music *= duck[:, None]

    final_mix = mix_music + mix_sfx + mix_vo
    fade_n = int(0.5 * SR)
    final_mix[-fade_n:] *= np.linspace(1.0, 0.0, fade_n, dtype=np.float32)[:, None]

    write_and_master(final_mix, out_dir / "audio.wav", target_lufs=-14.0)


if __name__ == "__main__":
    main()
