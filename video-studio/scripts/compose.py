"""Compose an original score cue to the film's spotting: level line, hit points, stop-downs and a button.
Free and local: numpy + scipy synthesis, no samples, no downloads, nothing to license. It also writes the
notes as MIDI, so the cue can be re-voiced in any DAW or with a soundfont later.

    python compose.py cue.json --out public/score.wav [--stems] [--lufs -16]
        -> score.wav, score.mid, score-sync.json (bpm, kicks, hits, notes: drop-in for out/sync.json), score-meter.txt
    python compose.py --example trailer > cue.json     a starting cue sheet: trailer | tender | drive | launch
    python compose.py --meter any.wav --cue cue.json   measure a cue (yours or a library track) against the level line
    python compose.py --selftest

cue.json (times in seconds; levels 0-10 come straight from brief/spotting.md):
  {"style": "trailer", "key": "D", "bpm": 92, "length": 20,
   "level": [[0, 1], [4, 3], [9, 6], [12, 8]],   linear between points; it sets layers, loudness and brightness
   "stops": [[12.6, 13.6]],                     stop-down: everything out, only the room rings
   "hits":  [13.6],                             hit points: a hit lands here to the sample
   "button": 18.5,                              the last small sound (the motif, smaller), then the ring-out
   "seed": 3}                                   another seed = another motif and voicing; audition 2-3
The tempo moves up to 6 % so the first hit falls on a downbeat.

Styles: trailer (minor, pedal drone, pulse ostinato, taiko, braam hits) · tender (felt piano, pads, strings, no
drums) · drive (dark synth: arp, offbeat bass, four-on-the-floor) · launch (bright major: pluck arp, claps, bell).
How it stays musical: one shared room reverb, low end kept mono and owned by one part, the level line drives
layers AND a low-pass that opens with the story, voice-led chords, a motif that returns smaller at the end.
Claude cannot hear: the meter (level-line match, brightness, stop depth, hit timing, mono low end) is the check,
and the user's ear has the last word. Needs numpy, scipy, ffmpeg.
"""
import argparse
import json
import os
import struct
import subprocess
import sys
import tempfile
import wave
from functools import lru_cache

import numpy as np
from scipy import signal

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SR = 48000
PC = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8,
      "A": 9, "A#": 10, "Bb": 10, "B": 11}
MODES = {"minor": [0, 2, 3, 5, 7, 8, 10], "major": [0, 2, 4, 5, 7, 9, 11], "dorian": [0, 2, 3, 5, 7, 9, 10],
         "phrygian": [0, 1, 3, 5, 7, 8, 10]}
# role: (enters at level, gain, pan, reverb send)
STYLES = {
    "trailer": dict(mode="minor", bpm=92, prog=[[0, 5, 2, 6], [0, 5, 3, 4], [0, 3, 5, 4], [0, 0, 5, 6]], roles=dict(
        drone=(0, .2, 0, .3), pad=(1, .5, 0, .5), piano=(2, .6, .2, .5), ostinato=(4, .4, 0, .12),
        strings=(5, .45, 0, .45), perc=(5, .85, 0, .22), ticks=(7, .09, .35, .1))),
    "tender": dict(mode="major", bpm=74, prog=[[5, 3, 0, 4], [0, 4, 5, 3], [3, 0, 4, 5], [0, 5, 3, 4]], roles=dict(
        piano=(0, .55, .1, .5), drone=(1, .3, 0, .3), pad=(2, .32, 0, .55), strings=(4, .34, 0, .5), bell=(7, .16, -.3, .6))),
    "drive": dict(mode="minor", bpm=112, prog=[[0, 5, 2, 6], [0, 6, 5, 6], [0, 3, 5, 6]], roles=dict(
        pad=(0, .5, 0, .45), arp=(2, .42, .25, .3), bass=(3, .4, 0, .05), hats=(4, .12, -.2, .05),
        kick=(5, .4, 0, .03), clap=(6, .45, 0, .2), strings=(7, .34, 0, .4))),
    "launch": dict(mode="major", bpm=122, prog=[[0, 4, 5, 3], [3, 4, 0, 5], [0, 5, 3, 4]], roles=dict(
        arp=(0, .42, .2, .3), pad=(2, .45, 0, .45), bass=(3, .4, 0, .05), hats=(4, .12, -.2, .05),
        kick=(4, .4, 0, .03), clap=(5, .45, 0, .2), bell=(6, .2, -.3, .5))),
}
GM = dict(drone=89, pad=89, piano=0, ostinato=38, strings=48, arp=81, bass=38, bell=14)   # MIDI programs
DRUM = dict(perc=41, ticks=42, kick=36, clap=39, hats=42)


# ---------- sound sources ----------
def ts(n):
    return np.arange(n) / SR


@lru_cache(None)
def _sos(kind, fc, order=2):
    return signal.butter(order, fc, kind, fs=SR, output="sos")


def lp(x, fc, order=2):
    return signal.sosfilt(_sos("lowpass", min(float(fc), SR * .45), order), x, axis=0)


def hp(x, fc, order=2):
    return signal.sosfilt(_sos("highpass", float(fc), order), x, axis=0)


def bp(x, lo, hi):
    return signal.sosfilt(_sos("bandpass", (float(lo), min(float(hi), SR * .45))), x, axis=0)


def saw(f, n, ph=0.):
    """Band-limited saw (polyBLEP); f may be an array (glides, vibrato)."""
    dt = np.broadcast_to(np.asarray(f, float) / SR, (n,))
    p = (ph + np.cumsum(dt)) % 1.
    y = 2 * p - 1
    m = p < dt
    x = p[m] / dt[m]
    y[m] -= x + x - x * x - 1
    m = p > 1 - dt
    x = (p[m] - 1) / dt[m]
    y[m] -= x * x + x + x + 1
    return y


def adsr(n, a=.01, r=.2):
    e = np.ones(n)
    na, nr = min(n, int(a * SR)), min(n, int(r * SR))
    e[:na] = np.sin(np.linspace(0, np.pi / 2, na)) ** 2
    if nr:
        e[n - nr:] *= np.cos(np.linspace(0, np.pi / 2, nr)) ** 2
    return e


def mtof(m):
    return 440. * 2 ** ((m - 69) / 12)


def ensemble(f, dur, rng, voices=5, cents=14, a=1., r=1.2, cut=(500, 3500), vib=0.):
    """Detuned saws spread across the stereo field. Returns (dark, bright) so the level can morph between them."""
    n = int((dur + r) * SR)
    t = ts(n)
    out = np.zeros((n, 2))
    for k in range(voices):
        d = (k - (voices - 1) / 2) / max(1, (voices - 1) / 2)
        ff = f * 2 ** (d * cents / 1200) * (1 + vib * np.sin(2 * np.pi * 5.1 * t + k) * np.clip(t / .6, 0, 1))
        s = saw(ff, n, rng.random())
        out += np.outer(s, [.5 - .4 * d, .5 + .4 * d])
    out *= adsr(n, a, r)[:, None] / voices
    return lp(out, cut[0]), lp(out, cut[1])


def piano(f, vel, dur, rng):
    """Felt piano: stretched (inharmonic) partials, two detuned strings each, hammer thump, damper on release."""
    tail = min(5., 1.6 + 2.2 * (262 / f) ** .5)
    n = int((dur + .5) * SR) if dur < tail else int(tail * SR)
    t = ts(n)
    y = np.zeros(n)
    top = min(9000., 2200 + 5500 * vel)
    for k in range(1, 18):
        fk = k * f * np.sqrt(1 + .00035 * k * k)
        if fk > top:
            break
        amp = (1 / k ** 1.15) * vel ** (.15 * k)
        dec = tail / (1 + .45 * (k - 1))
        y += amp * np.exp(-6.9 * t / dec) * (np.sin(2 * np.pi * fk * t) + np.sin(2 * np.pi * fk * 1.0004 * t + k))
    y += .06 * vel * lp(rng.standard_normal(n), 900) * np.exp(-t / .01)
    y *= adsr(n, .003, 0)
    if dur < tail:                                                  # damper
        i = int(dur * SR)
        y[i:] *= np.exp(-ts(n - i) / .09)
    return lp(y, 1500 + 3500 * vel) * .22


def pluck(f, vel, dur, top=6000.):
    n = int(min(dur + .3, 1.2) * SR)
    t = ts(n)
    s = saw(f, n) + saw(f * 1.004, n, .3)
    k = np.exp(-t / .07)
    return (lp(s, 700) * (1 - k) + lp(s, top) * k) * np.exp(-t / (.18 + .2 * dur)) * vel * .5


def bell(f, vel):
    n = int(2.5 * SR)
    t = ts(n)
    y = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / d) for r, a, d in [(1, 1, 1.4), (2.76, .4, .5), (5.4, .2, .25), (8.9, .1, .12)])
    return y * adsr(n, .002, .2) * vel * .3


def sub(f, dur, vel=1., decay=None):
    n = int((dur + .2) * SR)
    t = ts(n)
    y = np.sin(2 * np.pi * np.cumsum(f * (1 + .25 * np.exp(-t / .02))) / SR)
    e = np.exp(-t / decay) if decay else 1.                   # hits decay; drones hold
    return np.tanh(1.6 * y) / np.tanh(1.6) * adsr(n, .005, .2) * vel * e


def pulse_bass(f, vel, dur):
    n = int((dur + .05) * SR)
    t = ts(n)
    s = saw(f, n) + .7 * saw(f * 1.006, n, .5)
    k = np.exp(-t / .05)
    return (lp(s, 420) * (1 - k) + lp(s, 2400) * k) * adsr(n, .004, .04) * vel * .45


def taiko(vel=1., f0=64.):
    n = int(1.3 * SR)
    t = ts(n)
    rng = np.random.default_rng(int(f0 * 10 + vel * 100))
    body = np.sin(2 * np.pi * np.cumsum(f0 * (1 + 1.3 * np.exp(-t / .028))) / SR) * np.exp(-t / .32)
    skin = bp(rng.standard_normal(n), 160, 1200) * np.exp(-t / .06) * .6
    slap = hp(rng.standard_normal(n), 2500) * np.exp(-t / .005) * .18
    return np.tanh(1.5 * (body + skin + slap)) * vel


def kick(vel=1.):
    n = int(.5 * SR)
    t = ts(n)
    y = np.sin(2 * np.pi * np.cumsum(55 * (1 + 2.2 * np.exp(-t / .035))) / SR) * np.exp(-t / .16)
    beater = bp(np.random.default_rng(2).standard_normal(n), 1200, 5000) * np.exp(-t / .006) * .5   # the click phones can play
    return np.tanh(1.8 * (y + beater)) * vel


def noise_hit(lo, hi, decay, vel, seed=0):
    n = int(decay * 5 * SR)
    t = ts(n)
    return bp(np.random.default_rng(seed).standard_normal(n), lo, hi) * np.exp(-t / decay) * vel


def clap(vel=1.):
    y = noise_hit(900, 3200, .12, 1, 5)
    for d in (.011, .022):
        y[:int(d * SR)] *= .3 + .7 * (np.arange(int(d * SR)) % int(.011 * SR) < int(.004 * SR))
    return y * vel * .7


def shaped_noise(dur, centre, width_oct, gain, seed=0):
    """Noise whose band moves over time: centre(Hz), width(octaves), gain are arrays over 0..1 of the sound."""
    n = int(dur * SR)
    rng = np.random.default_rng(seed)
    f, tt, Z = signal.stft(rng.standard_normal(n), SR, nperseg=1024)
    u = np.linspace(0, 1, len(tt))
    c = np.interp(u, np.linspace(0, 1, len(centre)), centre)
    w = np.interp(u, np.linspace(0, 1, len(width_oct)), width_oct)
    g = np.interp(u, np.linspace(0, 1, len(gain)), gain)
    lf = np.log2(np.maximum(f, 20))[:, None]
    Z *= np.exp(-.5 * ((lf - np.log2(c)[None]) / (w[None] / 2)) ** 2) * g[None]
    return signal.istft(Z, SR, nperseg=1024)[1][:n]


def braam(root, dur=2.6):
    """Trailer brass: stacked low saws, driven hard, a filter that slams open and slowly closes, a sag in pitch."""
    n = int(dur * SR)
    t = ts(n)
    sag = 1 - .03 * np.clip((t - dur + .7) / .7, 0, 1) ** 2
    y = np.zeros(n)
    for m in (root - 12, root, root + 7):
        for d in (-9, 0, 11):
            y += saw(mtof(m) * 2 ** (d / 1200) * sag, n, abs(d) / 20)
    y = np.tanh(3.5 * y / 9)
    k = np.exp(-t / .5)
    return (lp(y, 380) * (1 - k) + lp(y, 2600) * k) * adsr(n, .012, .6) * .8


def make_ir(rt60=2.6, pre=.022, seed=1):
    n = int(rt60 * SR)
    t = ts(n)
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(2):
        z = rng.standard_normal(n)
        w = np.exp(-t / (rt60 * .2))
        e = (lp(z, 7000) * w + lp(z, 1600) * (1 - w)) * np.exp(-6.9 * t / rt60)
        e = hp(e, 200)
        out.append(np.r_[np.zeros(int(pre * SR)), e / np.sqrt((e ** 2).sum())])
    return out


def reverb(x, rt60=2.6, seed=1):
    ir = make_ir(rt60, seed=seed)
    return np.stack([signal.fftconvolve(x[:, c], ir[c])[:len(x)] for c in range(2)], 1)


# ---------- the score: notes per role ----------
def example(style):
    return {"style": style, "key": "D" if style in ("trailer", "drive") else "C", "bpm": STYLES[style]["bpm"], "length": 20,
            "level": [[0, 1], [4, 3], [9, 6], [12, 8]], "stops": [[12.6, 13.6]], "hits": [13.6], "button": 18.5, "seed": 3}


def plan(cue):
    st = STYLES[cue.get("style", "trailer")]
    bpm = float(cue.get("bpm", st["bpm"]))
    hits = sorted(cue.get("hits", []))
    if hits:                                                    # nudge the tempo so the first hit is a downbeat
        bars = max(1, round(hits[0] / (240 / bpm)))
        b2 = bars * 240 / hits[0]
        bpm = b2 if abs(b2 / bpm - 1) <= .06 else bpm
    beat = 60 / bpm
    button = cue.get("button")
    length = max(cue.get("length", 20.), (button or 0) + 3)
    lv = np.array(cue.get("level", [[0, 5]]), float)
    stops = cue.get("stops", [])

    def level(t):
        t = np.asarray(t, float)
        L = np.interp(t, lv[:, 0], lv[:, 1])
        if button is not None:
            L = np.where(t >= button, L * np.clip(1 - (t - button) / .8, 0, 1), L)
        return L

    def stopped(t):
        return any(a <= t < b for a, b in stops)

    return dict(st=st, bpm=bpm, beat=beat, length=length, level=level, stopped=stopped, hits=hits, button=button, stops=stops)


def notes(cue, P):
    st, beat, level, stopped = P["st"], P["beat"], P["level"], P["stopped"]
    rng = np.random.default_rng(cue.get("seed", 3))
    tonic = PC[cue.get("key", "D")]
    scale = MODES[cue.get("mode", st["mode"])]
    roles = st["roles"]

    def deg(d, octave):                                        # scale degree -> midi
        return 12 * (octave + 1) + tonic + scale[d % 7] + 12 * (d // 7)

    prog = st["prog"][rng.integers(len(st["prog"]))]           # the seed picks a progression, a motif and a rhythm
    motif = [int(rng.choice([0, 2, 4]))]                       # starts on a chord tone, moves mostly by step, one leap
    for _ in range(3):
        motif.append(int(np.clip(motif[-1] + rng.choice([-2, -1, -1, 1, 1, 2, 3, -3]), -2, 7)))
    rhythm = [[0, 1.5, 3, 6], [0, 1, 2, 4], [0, .5, 1.5, 4], [0, 2, 3, 4], [0, 1.5, 2, 6]][rng.integers(5)]
    out = {r: [] for r in roles}
    prev = [57, 60, 64]
    bars = int(np.ceil(P["length"] / (4 * beat)))
    chord_ix = 0
    for b in range(bars):
        t0 = b * 4 * beat
        if any(abs(t0 - h) < beat / 2 for h in P["hits"]):
            chord_ix = 0                                       # the hit lands on the home chord
        d = prog[chord_ix % len(prog)]
        chord_ix += 1
        pcs = [deg(d + k, 3) % 12 for k in (0, 2, 4)]
        best = None
        for inv in range(3):                                   # voice leading: the closest inversion
            for base in range(50, 66):
                v = sorted(base + ((p - base) % 12) for p in pcs[inv:] + pcs[:inv])
                v = [v[0]] + [x if x > v[0] else x + 12 for x in v[1:]]
                if v[-1] > 76:
                    continue
                cost = sum(abs(a - c) for a, c in zip(v, prev))
                if best is None or cost < best[0]:
                    best = (cost, v)
        voicing = prev = best[1]
        root = deg(d, 1)
        Lb = float(level(np.linspace(t0, t0 + 4 * beat, 8)).max())

        def on(role, lift=1.):
            return role in roles and Lb >= roles[role][0] - lift

        def add(role, t, dur, m, vel, exact=False):
            if t >= P["length"] or stopped(t) or (P["button"] is not None and t >= P["button"]):
                return
            jit = 0 if exact else rng.normal(0, .005)
            out[role].append((max(0., t + jit), dur, int(m), float(np.clip(vel + rng.normal(0, .05), .1, 1))))

        bar = 4 * beat
        if on("drone") and b % 2 == 0:
            add("drone", t0, 2 * bar, tonic + 36, .8, True)
        if on("pad"):
            for m in voicing:
                add("pad", t0, bar, m, .7, True)
        if on("strings"):
            for m in [root + 12] + [x + 12 for x in voicing]:
                add("strings", t0, bar, m, .7, True)
        if on("piano"):
            if cue.get("style") == "tender":                   # broken chords, bass note first
                for i, m in enumerate([root + 12, voicing[0], voicing[1], voicing[2], voicing[1] + 12, voicing[2], voicing[1], voicing[0]]):
                    add("piano", t0 + i * beat / 2, beat * 1.5, m, .55 if i else .7)
            if b % 2 == 0 and Lb < 8:
                for r_, md in zip(rhythm, motif):
                    m = deg(md, 5 if cue.get("style", "trailer") == "trailer" else 4)
                    if r_ in (0, 4) and m % 12 not in [p % 12 for p in voicing]:
                        m = min((x for x in range(m - 2, m + 3) if x % 12 in [p % 12 for p in voicing]), key=lambda x: abs(x - m), default=m)
                    add("piano", t0 + r_ * beat, beat * (2 if r_ == rhythm[-1] else 1), m, .5)
        if on("ostinato"):
            step = beat / 4 if Lb >= 7.5 else beat / 2
            for i in range(int(bar / step)):
                acc = i % 8 in (0, 3, 6)
                add("ostinato", t0 + i * step, step * .8, root + (24 if i % 8 == 7 else 12), .85 if acc else .55)
        if on("perc", 0):
            pat = [(0, 1.), (2, .8)] + ([(1.5, .6), (3, .7), (3.5, .5)] if Lb >= 6.5 else [])
            for p, v in pat:
                add("perc", t0 + p * beat, .5, 41, v, True)
        if on("ticks", 0):
            for i in range(16):
                add("ticks", t0 + i * beat / 4, .05, 42, .9 if i % 4 == 2 else .5)
        if on("arp"):
            arp = voicing + [voicing[0] + 12, voicing[1] + 12]
            seq = arp + arp[-2:0:-1]
            for i in range(16):
                add("arp", t0 + i * beat / 4, beat / 4, seq[i % len(seq)] + 12, .8 if i % 4 == 0 else .55)
        if on("bass"):
            for i in range(8):
                if cue.get("style") == "drive" and i % 2 == 0:
                    continue
                add("bass", t0 + i * beat / 2, beat / 2 * .8, root + (24 if cue.get("style") == "launch" and i % 2 else 12), .8)
        if on("kick", 0):
            for i in range(4):
                add("kick", t0 + i * beat, .3, 36, 1. if i == 0 else .9, True)
        if on("clap", 0):
            for i in (1, 3):
                add("clap", t0 + i * beat, .2, 39, .8, True)
        if on("hats", 0):
            for i in range(4):
                add("hats", t0 + (i + .5) * beat, .05, 42, .7)
        if on("bell", 0) and b % 2 == 0:
            add("bell", t0, beat, deg(motif[0], 5), .6)
    for h in P["hits"]:                                         # a roll into each hit that has no stop-down before it
        if not any(abs(b_ - h) < .05 for _, b_ in P["stops"]) and "perc" in roles:
            for i in range(8):
                add_t = h - 2 * beat + i * beat / 4
                if add_t > 0:
                    out["perc"].append((add_t, .3, 41, .35 + .6 * i / 7))
    if P["button"] is not None:                                 # the motif again, smaller
        key = "piano" if "piano" in roles else ("bell" if "bell" in roles else "arp")
        for r_, md in list(zip(rhythm, motif))[:2]:
            out.setdefault(key, []).append((P["button"] + r_ * beat, beat * 3, deg(md, 4), .32))
    return out


# ---------- rendering ----------
def place(bus, x, t):
    i = int(round(t * SR))
    if i >= len(bus):
        return
    x = x[:len(bus) - i]
    bus[i:i + len(x)] += x if x.ndim == bus.ndim else (x[:, None] * [1, 1] if bus.ndim == 2 else x.mean(1))


def panned(x, pan):
    return np.stack([x * np.sqrt(.5 - pan / 2), x * np.sqrt(.5 + pan / 2)], 1)


def render(cue, P, score, stems_dir=None):
    st, level = P["st"], P["level"]
    N = int((P["length"] + 3) * SR)
    t = ts(N)
    L = level(t)
    rng = np.random.default_rng(cue.get("seed", 3) + 100)
    mask = np.ones(N)
    for a, b in P["stops"]:
        i, j = int(a * SR), int(b * SR)
        r = int(.012 * SR)
        mask[i:j] = 0
        mask[max(0, i - r):i] *= np.linspace(1, 0, min(r, i))
    dry, send = np.zeros((N, 2)), np.zeros((N, 2))
    duck = np.ones(N)
    stems = {}
    for role, evs in score.items():
        enter, gain, pan, snd = st["roles"][role]
        bus = np.zeros((N, 2))
        for (t0, dur, m, v) in evs:
            f = mtof(m)
            if role in ("pad", "drone", "strings"):
                big = role != "drone"
                dark, bright = ensemble(f, dur, rng, voices=5 if big else 3, cents=14 if role == "pad" else 9,
                                        a=1.2 if role == "pad" else (.35 if role == "strings" else 2.), r=1.4,
                                        cut=(900, 5000) if big else (320, 1300), vib=.0035 if role == "strings" else 0)
                k = np.clip(level(t0 + ts(len(dark)))[:, None] / 10, 0, 1)
                x = dark * (1 - k) + bright * k
                if role == "drone":                            # the pedal: a sine under the saws
                    s = panned(sub(f, dur + 1.2, .3), 0)[:len(x)]
                    x[:len(s)] += s
                if role != "drone":
                    x = hp(x, 140)
                place(bus, x * v, t0)
            elif role == "piano":
                place(bus, panned(piano(f, v, dur, rng), pan), t0)
            elif role == "ostinato":
                place(bus, panned(pulse_bass(f, v, dur), 0), t0)
            elif role == "bass":
                place(bus, panned(pulse_bass(f, v, dur) * 1.3, 0), t0)
            elif role == "arp":
                place(bus, panned(pluck(f, v, dur, 1200 + 5500 * float(level(t0)) / 10), pan * np.sin(t0 * 2.1)), t0)   # the filter opens with the build
            elif role == "bell":
                place(bus, panned(bell(f, v), pan), t0)
            elif role == "perc":
                place(bus, panned(taiko(v, 66 + 12 * (v < .7)), 0), t0)
            elif role == "kick":
                place(bus, panned(kick(v), 0), t0)
                i = int(t0 * SR)
                n = min(N - i, int(.25 * SR))
                duck[i:i + n] = np.minimum(duck[i:i + n], 1 - .5 * np.exp(-ts(n) / .08))
            elif role == "clap":
                place(bus, panned(clap(v), 0), t0)
            elif role in ("ticks", "hats"):
                place(bus, panned(noise_hit(6500, 16000, .018, v, int(t0 * 1000)), pan), t0)
        g = np.clip((L - enter + 1) / 2.5, 0, 1)
        g = g * g * (3 - 2 * g)                                 # smoothstep: layers fade in with the story
        g = g * (.45 + .55 * np.clip(L, 0, 10) / 10)               # and every part plays softer when the story is quiet
        if role in ("pad", "arp", "bass", "strings") and "kick" in st["roles"]:
            g = g * duck
        bus *= (gain * g * mask)[:, None]
        stems[role] = bus
        dry += bus
        send += bus * snd
    wet = reverb(send, 3.2 if cue.get("style") in ("trailer", "tender") else 2.0)
    music = dry + .9 * wet
    # the level line also opens a low-pass on the whole music bus: the "through a wall" lift
    f, tt, Z = signal.stft(music.T, SR, nperseg=2048)
    fc = 2000 * 2 ** (np.interp(tt, t, L) / 10 * 3.4)
    Z *= (1 / np.sqrt(1 + (f[:, None] / fc[None]) ** 4))[None]
    music = signal.istft(Z, SR, nperseg=2048)[1].T[:N]
    fx = np.zeros((N, 2))
    root = PC[cue.get("key", "D")] + 36
    for h in P["hits"]:
        if cue.get("style", "trailer") == "trailer":
            hit = braam(root, 2.8)
            body = np.r_[hit, np.zeros(int(.5 * SR))]
        else:
            body = noise_hit(3000, 12000, .5, .25, 9) + np.r_[kick(1.), np.zeros(int(2.5 * SR) - int(.5 * SR))]
        body = panned(body, 0)
        big = cue.get("style", "trailer") == "trailer"
        boom = sub(mtof(root - 12), 2.2, .55 if big else .3, .7)
        drum = taiko(1.2, 52) if big else taiko(.4, 90)
        layer = np.zeros((len(body) + SR, 2))
        layer[:len(body)] += body
        layer[:len(boom)] += panned(boom, 0)
        layer[:len(drum)] += panned(drum, 0) * .8
        layer += .5 * reverb(layer, 3.5, 7)
        place(fx, layer * .9, h)
        sb = reverb(np.r_[layer[:int(.25 * SR)], np.zeros((int(.7 * SR), 2))], 2.5, 8)[int(.022 * SR):][::-1][-int(.6 * SR):]   # no pre-delay gap
        sb = hp(sb, 300) * (np.linspace(0, 1, len(sb)) ** 2)[:, None]
        place(fx, sb / (np.abs(sb).max() + 1e-9) * .35, h - len(sb) / SR)
        stop_before = [a for a, b in P["stops"] if abs(b - h) < .05]
        end = stop_before[0] if stop_before else h
        dur = 2 * 4 * P["beat"]
        if end - dur > 0:
            u = np.linspace(0, 1, 50)
            rs = shaped_noise(dur, 300 * 2 ** (5 * u ** 1.6), 1.6 - .6 * u, (u ** 2.2), 11)
            fr = mtof(root + 12) * 2 ** (np.linspace(0, 1, int(dur * SR)) ** 2)
            tone = lp(saw(fr, int(dur * SR)) + saw(fr * 1.5, int(dur * SR), .5), 3000) * np.linspace(0, 1, int(dur * SR)) ** 3 * .15
            place(fx, np.stack([rs * .8 + tone, rs * .8 + tone[::1]], 1) * .6, end - dur)
    if P["button"] is not None:
        place(fx, panned(sub(mtof(root - 12), 1.6, .45, .6), 0), P["button"])
    mix = hp(music + fx, 32, 4)                                # no rumble under the music
    mid, side = (mix[:, 0] + mix[:, 1]) / 2, hp((mix[:, 0] - mix[:, 1]) / 2, 150, 4)   # everything under 150 Hz in mono
    mix = np.stack([mid + side, mid - side], 1)
    stems["fx"] = fx
    mix = np.tanh(mix * 1.1) / 1.1                              # soft glue
    fade = int(1.5 * SR)
    mix[-fade:] *= np.linspace(1, 0, fade)[:, None] ** 2
    if stems_dir:
        os.makedirs(stems_dir, exist_ok=True)
        top = max(np.abs(v).max() for v in stems.values()) / .7         # one scale for all: stems keep their balance
        for k, v in stems.items():
            write_wav(os.path.join(stems_dir, f"{k}.wav"), v / top)
    return mix


def lufs(x):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "m.wav")
        write_wav(p, np.clip(x, -1, 1))
        e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    i = e.rfind("Integrated loudness")
    return float(e[i:].split("I:")[1].split("LUFS")[0])


def master(mix, target):
    mix = mix / (np.abs(mix).max() + 1e-9) * .5
    for _ in range(2):
        mix = mix * 10 ** ((target - lufs(mix)) / 20)
        ceil = 10 ** (-2. / 20)                                # soft limit to -2 dBFS: AAC adds ~1 dB of inter-sample peaks
        over = np.abs(mix) > ceil * .8
        mix = np.where(over, np.sign(mix) * (ceil * .8 + ceil * .2 * np.tanh((np.abs(mix) - ceil * .8) / (ceil * .2))), mix)
    return mix


def write_wav(path, x):
    x = np.atleast_2d(x.T).T if x.ndim == 1 else x
    d = (np.random.default_rng(0).random(x.shape) - np.random.default_rng(1).random(x.shape)) / 32768   # TPDF dither
    with wave.open(path, "wb") as w:
        w.setnchannels(x.shape[1])
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x + d, -1, 1) * 32767).astype("<i2").tobytes())


def write_midi(path, score, bpm):
    tpq = 480

    def vlq(n):
        b = [n & 0x7F]
        while n > 127:
            n >>= 7
            b.insert(0, (n & 0x7F) | 0x80)
        return bytes(b)

    def track(evs, name, ch, prog):
        e = [(0, b"\xff\x03" + vlq(len(name)) + name.encode())]
        if ch != 9:
            e.append((0, bytes([0xC0 | ch, prog])))
        for t0, dur, m, v in evs:
            a, b = int(t0 * bpm / 60 * tpq), int((t0 + dur) * bpm / 60 * tpq)
            e += [(a, bytes([0x90 | ch, m, max(1, int(v * 127))])), (max(a + 1, b), bytes([0x80 | ch, m, 0]))]
        e.sort(key=lambda z: (z[0], z[1][0] & 0xF0 == 0x90))
        body, last = b"", 0
        for tk, ev in e:
            body += vlq(tk - last) + ev
            last = tk
        body += b"\x00\xff\x2f\x00"
        return b"MTrk" + struct.pack(">I", len(body)) + body

    tempo = b"\x00\xff\x51\x03" + int(60e6 / bpm).to_bytes(3, "big") + b"\x00\xff\x2f\x00"
    tracks = [b"MTrk" + struct.pack(">I", len(tempo)) + tempo]
    ch = 0
    for role, evs in score.items():
        drum = role in DRUM
        tracks.append(track([(a, b, DRUM[role] if drum else m, v) for a, b, m, v in evs], role, 9 if drum else ch, GM.get(role, 0)))
        if not drum:
            ch = ch + 1 if ch + 1 != 9 else 10
    with open(path, "wb") as f:
        f.write(b"MThd" + struct.pack(">IHHH", 6, 1, len(tracks), tpq) + b"".join(tracks))


# ---------- the meter: what Claude can check without ears ----------
def load_audio(path):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).astype(float)


def meter(x, cue=None, P=None):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from film_report import stop_downs
    mono = x.mean(1)
    q = SR // 4
    loud = np.array([10 * np.log10((mono[i:i + q] ** 2).mean() + 1e-9) for i in range(0, len(mono) - q + 1, q)])
    f, tt, S = signal.stft(mono, SR, nperseg=4096)
    S = np.abs(S) * (f > 150)[:, None]                          # brightness above the sub: the sub would pin it low
    cen = (f[:, None] * S).sum(0) / (S.sum(0) + 1e-9)
    lo = lp(x, 150, 4)
    mono_low = float(np.corrcoef(lo[:, 0], lo[:, 1])[0, 1])
    res = dict(peak_db=20 * np.log10(np.abs(x).max() + 1e-9), lufs=lufs(x), low_end_mono=mono_low, stops=stop_downs(loud), loud=loud)
    lines = [f"peak {res['peak_db']:.1f} dBFS · {res['lufs']:.1f} LUFS · low end L/R correlation {mono_low:.2f}",
             "loudness per second: " + " ".join(f"{loud[i:i + 4].mean():.0f}" for i in range(0, len(loud), 4))]
    ph = signal.sosfilt(_sos("bandpass", (200., 8000.), 4), mono)          # a phone speaker, roughly
    phone_loss = 10 * np.log10((mono ** 2).mean() / ((ph ** 2).mean() + 1e-12))
    fw, pw = signal.welch(mono, SR, nperseg=8192)
    mids = pw[(fw >= 500) & (fw < 6000)].sum() / pw[fw >= 20].sum() * 100
    res.update(phone_loss=phone_loss, mids=mids)
    lines.insert(1, f"phone speaker loses {phone_loss:.1f} dB · 500 Hz-6 kHz holds {mids:.0f}% of the energy "
                    "(two library tracks measured 5.5-6.7 dB and 12-17%)")
    checks = [("no clipping", res["peak_db"] <= -.9, f"{res['peak_db']:.1f} dBFS"),
              ("low end is mono (phones)", mono_low >= .9, f"{mono_low:.2f} (min 0.90)"),
              ("survives a phone speaker", phone_loss <= 7.5, f"loses {phone_loss:.1f} dB (max 7.5)"),
              ("mids carry it", mids >= 8, f"{mids:.0f}% in 500 Hz-6 kHz (min 8)")]
    if P is not None:
        tq = np.arange(len(loud)) / 4 + .125
        L = P["level"](tq)
        live = (L > .3) & ~np.array([P["stopped"](a) for a in tq]) & (tq < (P["button"] or 1e9))
        r = float(np.corrcoef(L[live], loud[live])[0, 1]) if live.sum() > 4 else 1.
        cq = np.interp(tq, tt, cen)
        rb = float(np.corrcoef(L[live], cq[live])[0, 1]) if live.sum() > 4 else 1.
        res.update(level_match=r, brightness_match=rb)
        checks += [("loudness follows the level line", r >= .7, f"r = {r:.2f} (min 0.70)"),
                   ("brightness follows the level line", rb >= .5, f"r = {rb:.2f} (min 0.50)")]
        env = np.sqrt(np.convolve(mono ** 2, np.ones(240) / 240, "same"))
        for h in P["hits"]:
            i = int(h * SR)
            w = env[i - int(.08 * SR):i + int(.08 * SR)]
            j = np.argmax(np.diff(w)) - int(.08 * SR)
            ok = abs(j) / SR <= .012
            res.setdefault("hit_ms", []).append(j / SR * 1000)
            checks.append((f"hit lands at {h:.2f} s", ok, f"{j / SR * 1000:+.0f} ms (max ±12)"))
        for a, b in P["stops"]:
            before = loud[max(0, int(a * 4) - 4):int(a * 4)].mean()
            inside = loud[int(a * 4) + 1:max(int(a * 4) + 2, int(b * 4))].min()
            checks.append((f"stop-down at {a:.2f} s is deep", before - inside >= 12, f"{before - inside:.0f} dB (min 12)"))
        peak_t = (np.convolve(10 ** (loud / 10), np.ones(8), "valid").argmax() + 4) / 4
        checks.append(("opens quieter than its peak", loud.max() - loud[:8].mean() >= 8, f"{loud.max() - loud[:8].mean():.0f} dB (min 8)"))
        checks.append(("the peak is in the back half", peak_t / P["length"] >= .5, f"{peak_t:.1f} s"))
    res["checks"] = checks
    res["text"] = "\n".join(lines + [f"  {'PASS' if ok else 'FAIL'}  {n}: {v}" for n, ok, v in checks])
    return res


def compose(cue, out, stems=False, target=-16.):
    P = plan(cue)
    score = notes(cue, P)
    mix = master(render(cue, P, score, os.path.splitext(out)[0] + "-stems" if stems else None), target)
    write_wav(out, mix)
    base = os.path.splitext(out)[0]
    write_midi(base + ".mid", score, P["bpm"])
    beat_roles = [r for r in ("kick", "perc") if r in score]
    kicks = sorted({round(e[0], 4) for r in beat_roles for e in score[r] if e[3] >= .8} | {round(h, 4) for h in P["hits"]})
    sync = {"music": os.path.basename(out), "bpm": round(P["bpm"], 4), "offset": 0, "generated": True,
            "kicks": kicks, "kickWeights": [1. if k in P["hits"] else .8 for k in kicks], "hits": P["hits"],
            "stops": P["stops"], "button": P["button"], "style": cue.get("style", "trailer"), "seed": cue.get("seed", 3),
            "notes": sorted([round(e[0], 3), round(e[1], 3), e[2], r] for r, evs in score.items() for e in evs)}   # picture can land on notes
    with open(base + "-sync.json", "w") as f:
        json.dump(sync, f)
    m = meter(mix, cue, P)
    with open(base + "-meter.txt", "w", encoding="utf-8") as f:
        f.write(m["text"] + "\n")
    print(f"{out}: {len(mix) / SR:.1f} s at {P['bpm']:.2f} BPM, {sum(map(len, score.values()))} notes in {len(score)} parts")
    print(m["text"])
    return m


def selftest():
    with tempfile.TemporaryDirectory() as d:
        for style in ("trailer", "tender", "drive", "launch"):
            cue = example(style)
            m = compose(cue, os.path.join(d, f"{style}.wav"))
            bad = [c for c in m["checks"] if not c[1]]
            assert not bad, (style, bad)
            with open(os.path.join(d, f"{style}.mid"), "rb") as f:
                assert f.read(4) == b"MThd"
            sync = json.load(open(os.path.join(d, f"{style}-sync.json")))
            assert abs(sync["hits"][0] - 13.6) < 1e-6 and sync["kicks"], sync
        P = plan({"bpm": 92, "hits": [13.6]})
        assert abs(13.6 / (240 / P["bpm"]) - round(13.6 / (240 / P["bpm"]))) < 1e-9          # hit on a downbeat
    print("selftest ok")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cue", nargs="?")
    ap.add_argument("--out", default="public/score.wav")
    ap.add_argument("--stems", action="store_true")
    ap.add_argument("--lufs", type=float, default=-16.)
    ap.add_argument("--example", choices=list(STYLES))
    ap.add_argument("--meter")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
    elif a.example:
        print(json.dumps(example(a.example), indent=1))
    elif a.meter:
        cue = json.load(open(a.cue)) if a.cue else None
        print(meter(load_audio(a.meter), cue, plan(cue) if cue else None)["text"])
    elif a.cue:
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
        compose(json.load(open(a.cue)), a.out, a.stems, a.lufs)
    else:
        ap.error("give a cue.json, --example, --meter or --selftest")
