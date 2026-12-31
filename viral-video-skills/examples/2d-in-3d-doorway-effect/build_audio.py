"""
Generate neural VO narration + timeline.json + warm lo-fi bed + foley SFX
for Example 2: 2D-in-3D Story — The Doorway Effect.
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
    lowpass,
    sfx_footstep,
    sfx_pop,
    sfx_whoosh,
    sfx_chime,
    duck_envelope,
    write_and_master,
)

BEATS = [
    {
        "id": "hook",
        "text": "Ever walk into a room... and instantly forget why you went in there?",
        "caption": "Ever walk into a room... and INSTANTLY forget why?",
        "pre_pad": 0.35,
        "post_pad": 0.35,
    },
    {
        "id": "setup",
        "text": "You aren't losing your mind. You just hit a brain glitch called the Doorway Effect.",
        "caption": "You just hit a brain glitch: THE DOORWAY EFFECT.",
        "pre_pad": 0.15,
        "post_pad": 0.30,
    },
    {
        "id": "threshold",
        "text": "When you cross a doorway, your brain treats it as an event boundary, closing the old chapter to open a new one.",
        "caption": "Your brain marks doorways as an EVENT BOUNDARY.",
        "pre_pad": 0.20,
        "post_pad": 0.35,
    },
    {
        "id": "kitchen",
        "text": "So your working memory literally dumps what you were holding in the last room.",
        "caption": "Working memory literally DUMPS the last room's task.",
        "pre_pad": 0.20,
        "post_pad": 0.45,
    },
    {
        "id": "payoff",
        "text": "Next time it happens, just step back through the door. Half the time, your brain reloads the file.",
        "caption": "Step back through the door — your brain RELOADS the file.",
        "pre_pad": 0.20,
        "post_pad": 0.65,
    },
]


def soft_pad_chord(freqs: list[float], dur: float) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    sig = np.zeros(n, dtype=np.float32)
    for f in freqs:
        sig += (
            np.sin(2 * np.pi * f * t) * 0.55
            + np.sin(2 * np.pi * f * 1.003 * t) * 0.28
            + np.sin(2 * np.pi * f * 2.0 * t) * 0.12
        )
    sig /= max(1, len(freqs))
    env = np.clip(t / 0.45, 0, 1) * np.clip((dur - t) / 0.55, 0, 1)
    return lowpass((sig * env).astype(np.float32), 1600.0)


def build_shatter_sfx() -> np.ndarray:
    dur = 0.55
    n = int(dur * SR)
    out = np.zeros(n, dtype=np.float32)
    # Shimmering crystalline pops as the thought orb shatters!
    for i, (off, f0) in enumerate([(0.0, 920), (0.04, 1320), (0.09, 1760), (0.14, 1180), (0.20, 2100)]):
        p = sfx_pop(f0, f0 * 0.55, 0.14) * 0.45
        idx = int(off * SR)
        end = min(n, idx + len(p))
        out[idx:end] += p[:end - idx]
    sh = sfx_whoosh(0.45, lo=600, hi=4200, seed=88) * 0.35
    out[:len(sh)] += sh
    return out


def main() -> None:
    out_dir = Path(__file__).parent / "out"
    vo_dir = out_dir / "vo"
    tl_path = Path(__file__).parent / "timeline.json"

    timeline = synthesize_beats(
        BEATS,
        out_dir=vo_dir,
        timeline_path=tl_path,
        voice="en-US-AndrewNeural",
        rate="+5%",
        tail_pad=0.95,
    )

    total_dur = float(timeline["total_duration"])
    beats = {b["id"]: b for b in timeline["beats"]}

    mix_music = make_buffer(total_dur)
    mix_sfx = make_buffer(total_dur)
    mix_vo = make_buffer(total_dur)

    # 1. Warm Lo-Fi Electric-Piano Pad Progression (Fmaj7 - Em7 - Dm7 - Cmaj7)
    chords = [
        ["F3", "A3", "C4", "E4"],
        ["E3", "G3", "B3", "D4"],
        ["D3", "F3", "A3", "C4"],
        ["C3", "E3", "G3", "B3"],
    ]
    chord_dur = 2.8
    t_cur = 0.0
    ci = 0
    while t_cur < total_dur:
        ch = chords[ci % len(chords)]
        d = min(chord_dur + 0.35, total_dur - t_cur)
        if d > 0.3:
            pad = soft_pad_chord([note_freq(n) for n in ch], d)
            add_mono(mix_music, pad, t_cur, gain=0.22)
        # Gentle bass root note
        bf = note_freq(ch[0]) * 0.5
        bd = min(chord_dur, total_dur - t_cur)
        t_b = np.arange(int(bd * SR), dtype=np.float32) / SR
        bass = np.sin(2 * np.pi * bf * t_b) * np.exp(-t_b * 0.9) * np.clip(t_b / 0.08, 0, 1)
        add_mono(mix_music, bass.astype(np.float32), t_cur, gain=0.16)
        t_cur += chord_dur
        ci += 1

    # 2. Place Narration WAVs
    speech_intervals = []
    for b in timeline["beats"]:
        wav = load_wav_mono(b["wav_path"])
        add_mono(mix_vo, wav, b["speech_start"], gain=0.95)
        speech_intervals.append((b["speech_start"], b["speech_end"]))

    # 3. Story-Synced Foley SFX
    # Soft footsteps walking through study into doorway (during setup -> threshold)
    walk_start = beats["setup"]["start"] + 0.8
    walk_end = beats["threshold"]["start"] + 1.15
    ft = walk_start
    step_i = 0
    while ft < walk_end:
        add_mono(mix_sfx, sfx_footstep(0.11, seed=10 + step_i), ft, gain=0.24, pan=-0.12 if step_i % 2 == 0 else 0.12)
        ft += 0.36
        step_i += 1

    # Event boundary threshold shimmer + shatter RIGHT as stickman crosses z=0
    thresh_cross = beats["threshold"]["start"] + (beats["threshold"]["end"] - beats["threshold"]["start"]) * 0.32
    add_mono(mix_sfx, build_shatter_sfx(), thresh_cross, gain=0.45)

    # Comedic "?" pops in kitchen
    k0 = beats["kitchen"]["start"]
    add_mono(mix_sfx, sfx_pop(320, 620, 0.14), k0 + 0.35, gain=0.30, pan=-0.25)
    add_mono(mix_sfx, sfx_pop(380, 740, 0.14), k0 + 0.72, gain=0.26, pan=0.25)
    add_mono(mix_sfx, sfx_pop(260, 520, 0.14), k0 + 1.05, gain=0.22, pan=0.05)

    # Walk back footsteps during payoff
    p0 = beats["payoff"]["start"]
    for i in range(4):
        add_mono(mix_sfx, sfx_footstep(0.11, seed=40 + i), p0 + 0.4 + i * 0.34, gain=0.22)

    # Golden "AHA! KEYS!" reload chime
    aha_t = p0 + (beats["payoff"]["end"] - p0) * 0.56
    add_mono(mix_sfx, sfx_chime(880.0, 1.0), aha_t, gain=0.32, pan=-0.1)
    add_mono(mix_sfx, sfx_chime(1318.5, 1.2), aha_t + 0.08, gain=0.28, pan=0.1)

    # Sidechain-duck music smoothly under VO
    duck = duck_envelope(len(mix_music), speech_intervals, duck_db=-10.0, fade_s=0.20)
    mix_music *= duck[:, None]

    final_mix = mix_music + mix_sfx + mix_vo
    fade_n = int(0.45 * SR)
    final_mix[-fade_n:] *= np.linspace(1.0, 0.0, fade_n, dtype=np.float32)[:, None]

    write_and_master(final_mix, out_dir / "audio.wav", target_lufs=-14.0)


if __name__ == "__main__":
    main()
