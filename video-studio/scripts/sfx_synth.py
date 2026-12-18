"""Make sound effects by synthesis, in the film's key, each with an exact align point. Free, local, no samples.

    python sfx_synth.py kit --key D --out public/sfx/made      a whole palette + manifest.json + sfx.md
    python sfx_synth.py whoosh --len 1.2 --peak .6 --out w.wav one sound (any kind below)
    python sfx_synth.py --selftest

Kinds (align = the moment the sound is "about", in seconds from the file's start):
  whoosh   something passes the lens: Doppler pitch, distance loudness, a pan through the centre. align = closest point
  hit      low body in the key + crack + room tail (--soft: no crack). align = the attack
  riser    noise + a rising fifth, stops dead. align = the end (put it on the hit)
  suckback reversed room, swelling into the hit. align = the end
  braam    trailer brass blast in the key. align = the attack
  tick     foley: switch, relay or tap (--variant). align = the first click
  chime    a designed UI chime / sonic logo in the key: --notes '7,12' (semitones over the key's root, octave 5), glassy, soft.
           Synthesis is right here (a designed sound with no real-world source). align = the first note
  room     room tone: never leave digital silence under picture. Loops cleanly.
  city     night city bed: rumble, distant traffic swells, far hum.
  wind     gusting wind.
  engine   TEMP engine for animatics only (rpm curve idle-rev-idle). Swap for a real recording before delivery.

Place in Remotion with the align point: <Sfx at={beatOfEvent - align / secondsPerBeat} src="sfx/made/whoosh-1.wav"/>.
Rotate 2-3 takes (`-1`, `-2`, `-3`) of anything heard more than twice. Mixing levels: references/sound.md §9.
Needs numpy, scipy (and compose.py beside it).
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compose import PC, SR, bp, braam, hp, lp, mtof, reverb, saw, shaped_noise, sub, taiko, ts, write_wav   # noqa: E402


def stereo(x, pan=0.):
    pan = np.broadcast_to(pan, x.shape)
    return np.stack([x * np.sqrt(.5 - pan / 2), x * np.sqrt(.5 + pan / 2)], 1)


def whoosh(length=1.2, peak=.55, seed=0, low=False):
    """A source flying past: distance d(t) = sqrt(near^2 + (v(t - tp))^2); loudness ~ 1/d, pitch by Doppler."""
    n = int(length * SR)
    t = ts(n)
    tp = peak * length
    v, near, c = 30., 1.2, 343.
    x = v * (t - tp)
    d = np.sqrt(near ** 2 + x ** 2)
    radial = v * x / d                                          # m/s away from us
    dop = c / (c + radial)
    g = (near / d) ** 1.4
    g = g * np.clip(t / .04, 0, 1) * np.clip((length - t) / .05, 0, 1)
    u = np.linspace(0, 1, 80)
    du = np.interp(u * length, t, dop)
    gu = np.interp(u * length, t, g)
    air = shaped_noise(length, (900 if low else 2200) * du, 1.8 + 0 * u, gu, seed)
    body = shaped_noise(length, (160 if low else 380) * du, 1.2 + 0 * u, gu, seed + 1)
    tone = shaped_noise(length, (500 if low else 1100) * du ** 2, .25 + 0 * u, gu ** 1.5, seed + 2)
    y = air * .6 + body * (.9 if low else .5) + tone * .35
    return stereo(y, np.clip(x / 6, -.85, .85)), tp


def hit(key="D", soft=False, seed=0):
    root = PC[key] + 36
    n = int(3.2 * SR)
    y = np.zeros(n)
    s = sub(mtof(root - 12), 1.8, .8 if soft else 1., .35 if soft else .6)
    y[:len(s)] += s
    tk = taiko(.7 if soft else 1.1, mtof(root))
    y[:len(tk)] += tk * .7
    if not soft:
        crack = bp(np.random.default_rng(seed).standard_normal(int(.25 * SR)), 900, 5000) * np.exp(-ts(int(.25 * SR)) / .03)
        y[:len(crack)] += crack * .5
    y = lp(y, 2500 if soft else 9000)
    x = stereo(y)
    x = x + (.35 if soft else .5) * reverb(x, 2.8, seed + 3)
    return x, 0.


def riser(length=3., key="D", seed=0):
    n = int(length * SR)
    u = np.linspace(0, 1, 60)
    y = shaped_noise(length, 250 * 2 ** (5.5 * u ** 1.7), 1.7 - .8 * u, u ** 2.4, seed) * .8
    r = np.linspace(0, 1, n)
    f = mtof(PC[key] + 48) * 2 ** (r ** 2)
    tone = lp(saw(f, n) + saw(f * 1.5, n, .4) + saw(f * 1.003, n, .7), 4000) * r ** 3 * .12
    y = y + tone
    y[-int(.004 * SR):] *= np.linspace(1, 0, int(.004 * SR))     # stops dead, no click
    x = stereo(y)
    w = .3 * reverb(x, 1.8, seed + 4)
    return x + w * np.linspace(0, 1, n)[:, None], length


def suckback(length=.7, seed=0):
    burst = bp(np.random.default_rng(seed).standard_normal(int(.12 * SR)), 300, 8000) * np.exp(-ts(int(.12 * SR)) / .03)
    x = reverb(stereo(np.r_[burst, np.zeros(int(length * SR))]), 2.4, seed)[int(.022 * SR):int(.022 * SR) + int(length * SR)][::-1]
    x = hp(x, 250) * (np.linspace(0, 1, len(x)) ** 2)[:, None]
    return x / (np.abs(x).max() + 1e-9) * .5, length


def tick(variant="switch", seed=0):
    rng = np.random.default_rng(seed)
    n = int(.4 * SR)
    t = ts(n)
    y = np.zeros(n)
    clicks = {"switch": [(0, 1.), (.018, .55)], "relay": [(0, .8), (.006, .5), (.031, .7)], "tap": [(0, 1.)]}[variant]
    ring = {"switch": 2900, "relay": 4100, "tap": 1500}[variant]
    for at, a in clicks:
        i = int(at * SR)
        k = n - i
        tt = t[:k]
        y[i:] += a * (bp(rng.standard_normal(k), 1500, 9000) * np.exp(-tt / .0015)
                      + .25 * np.sin(2 * np.pi * ring * tt) * np.exp(-tt / .012)
                      + .35 * np.sin(2 * np.pi * 190 * tt) * np.exp(-tt / .01))
    return stereo(y * .6, rng.uniform(-.2, .2)), 0.


def chime(key="E", notes=(7, 12), gap=.075, seed=0):
    """Soft glass chime: near-harmonic partials, 5 ms attack, ~1 s decay, a hair of detune; quiet high-pass so phones keep it."""
    n = int((1.4 + gap * len(notes)) * SR)
    y = np.zeros(n)
    for k, st in enumerate(notes):
        f = mtof(PC[key] + 72 + st)
        i = int(k * gap * SR)
        t = ts(n - i)
        tone = sum(a * np.sin(2 * np.pi * f * r * t + k) * np.exp(-t / d) for r, a, d in [(1, 1, .9), (2.0, .25, .35), (3.01, .08, .18), (1.003, .5, .9)])
        y[i:] += tone * np.clip(t / .005, 0, 1) * (1 - .15 * k)
    y = hp(lp(y, 7000), 300)
    return stereo(y / np.abs(y).max() * .5), 0.


def room(length=10., seed=0):
    rng = np.random.default_rng(seed)
    n = int(length * SR)
    z = rng.standard_normal((n, 2))
    z = lp(np.cumsum(z, 0) * .02 - lp(np.cumsum(z, 0) * .02, 20), 2500)        # brown-ish, no DC
    z += .3 * lp(rng.standard_normal((n, 2)), 4000)
    f = int(.5 * SR)                                                             # crossfade the ends: loops cleanly
    z[:f] = z[:f] * np.linspace(0, 1, f)[:, None] + z[-f:] * np.linspace(1, 0, f)[:, None]
    z = z[:-f]
    return z / np.sqrt((z ** 2).mean()) * 10 ** (-48 / 20), 0.


def wind(length=10., seed=0):
    rng = np.random.default_rng(seed)
    u = np.linspace(0, 1, 200)
    gust = np.clip(.35 + .65 * np.convolve(rng.random(200), np.ones(25) / 25, "same") ** 2 * 2.2, 0, 1)
    c = 380 + 420 * gust
    L = shaped_noise(length, c, 1.1 + 0 * u, gust, seed)
    R = shaped_noise(length, c * 1.05, 1.1 + 0 * u, gust[::-1] * .5 + gust * .5, seed + 1)
    x = np.stack([L, R], 1)
    return x / np.abs(x).max() * .3, 0.


def city(length=10., seed=0):
    rng = np.random.default_rng(seed)
    n = int(length * SR)
    x = room(length + .5, seed)[0][:n] * 6
    rum = lp(rng.standard_normal((n, 2)), 120) * (1 + .3 * np.sin(2 * np.pi * .07 * ts(n)))[:, None]
    x += rum / np.abs(rum).max() * .05
    for _ in range(max(1, int(length / 3))):                                      # distant cars, far apart
        L = rng.uniform(2.5, 5.)
        w, tp = whoosh(L, rng.uniform(.4, .6), int(rng.integers(1000)), low=True)
        w = lp(w, 1400) * rng.uniform(.04, .09)
        i = int(rng.uniform(0, max(.1, length - L)) * SR)
        x[i:i + len(w)] += w[:n - i]
    x += stereo(np.sin(2 * np.pi * 100 * ts(n)) * .004)                           # far hum
    return x, 0.


def engine(length=6., cylinders=10, idle=1100, top=7800, seed=0):
    """TEMP. rpm: idle, a rev to `top` at 25-55 % of the length, back to idle. Firing rate = rpm / 60 * cylinders / 2."""
    rng = np.random.default_rng(seed)
    n = int(length * SR)
    t = ts(n)
    r = np.interp(t / length, [0, .25, .5, .55, .8, 1], [idle, idle, top, top * .9, idle * 1.1, idle])
    fire = r / 60 * cylinders / 2
    ph = np.cumsum(fire / SR)
    k = ph % 1
    jitter = 1 + .15 * rng.standard_normal(int(ph[-1]) + 2)[ph.astype(int)]
    pulse = np.exp(-k / .12) * jitter
    load = np.clip(np.gradient(r) * SR / 4000, 0, 1)
    y = bp(pulse, 60, 900) + .5 * bp(pulse, 900, 3500) * (.3 + load) + .15 * bp(rng.standard_normal(n), 300, 3000) * pulse
    y = np.tanh(2.2 * y / np.abs(y).max())
    return stereo(y * .5), 0.


KINDS = dict(whoosh=whoosh, hit=hit, riser=riser, suckback=suckback, braam=None, tick=tick, chime=None, room=room, city=city, wind=wind, engine=engine)


def make(kind, key="D", length=None, peak=.55, soft=False, variant="switch", seed=0):
    if kind == "whoosh":
        return whoosh(length or 1.2, peak, seed)
    if kind == "hit":
        return hit(key, soft, seed)
    if kind == "riser":
        return riser(length or 3., key, seed)
    if kind == "suckback":
        return suckback(length or .7, seed)
    if kind == "braam":
        x = stereo(braam(PC[key] + 36, length or 2.8))
        return x + .4 * reverb(x, 3.2, seed), 0.
    if kind == "tick":
        return tick(variant, seed)
    if kind == "chime":
        return chime(key, tuple(int(v) for v in variant.split(",")) if "," in str(variant) else (7, 12), seed=seed)
    if kind == "engine":
        return engine(length or 6., seed=seed)
    return KINDS[kind](length or 10., seed)


def save(path, x, align, kind):
    pk = np.abs(x).max()
    if pk > .89:
        x = x / pk * .89
    write_wav(path, x)
    return {"file": os.path.basename(path), "kind": kind, "seconds": round(len(x) / SR, 3), "align": round(align, 4),
            "peak_db": round(20 * np.log10(np.abs(x).max() + 1e-9), 1)}


def kit(key, out):
    os.makedirs(out, exist_ok=True)
    jobs = [("whoosh", dict(length=.8, peak=.55), 3), ("whoosh", dict(length=1.6, peak=.6), 2), ("hit", {}, 2),
            ("hit", dict(soft=True), 2), ("riser", dict(length=3.), 1), ("suckback", {}, 2), ("braam", {}, 1),
            ("tick", dict(variant="switch"), 3), ("tick", dict(variant="relay"), 2), ("room", {}, 1), ("city", {}, 1), ("wind", {}, 1)]
    man = []
    for kind, kw, takes in jobs:
        name = kind + ("-soft" if kw.get("soft") else "") + (f"-{kw['variant']}" if "variant" in kw else "") + (
            "-long" if kind == "whoosh" and kw["length"] > 1 else "")
        for k in range(takes):
            x, al = make(kind, key, seed=k * 17 + 1, **kw)
            man.append(save(os.path.join(out, f"{name}-{k + 1}.wav"), x, al, kind))
    with open(os.path.join(out, "manifest.json"), "w") as f:
        json.dump({"key": key, "sounds": man}, f, indent=1)
    with open(os.path.join(out, "sfx.md"), "w", encoding="utf-8") as f:
        f.write(f"# Made SFX (key {key})\n\n| file | kind | seconds | align s | peak dB |\n|---|---|---|---|---|\n")
        f.writelines(f"| {m['file']} | {m['kind']} | {m['seconds']} | {m['align']} | {m['peak_db']} |\n" for m in man)
    print(f"{len(man)} sounds -> {out} (manifest.json, sfx.md)")
    return man


def selftest():
    def env(x, win=.01):
        m = x.mean(1) ** 2
        k = int(win * SR)
        return np.sqrt(np.convolve(m, np.ones(k) / k, "same"))

    w, tp = whoosh(1.2, .6, 1)
    e = env(w, .05)
    assert abs(e.argmax() / SR - tp) < .04, (e.argmax() / SR, tp)                # loudest at the closest point
    side = (w[:, 1] ** 2 - w[:, 0] ** 2)
    a, b = int((tp - .25) * SR), int((tp + .25) * SR)
    assert side[a - 2000:a].sum() < 0 < side[b:b + 2000].sum()                     # passes left to right
    r, al = riser(3., "D", 1)
    q = len(r) // 4
    from scipy import signal
    f, _, S = signal.stft(r.mean(1), SR, nperseg=2048)
    S = np.abs(S)
    cen = (f[:, None] * S).sum(0) / (S.sum(0) + 1e-9)
    assert cen[-len(cen) // 5:].mean() > 2.5 * cen[:len(cen) // 5].mean()           # rises
    assert env(r).argmax() > .85 * len(r) and abs(al - 3.) < 1e-9
    c, _ = chime("E", (7, 12))
    sp = np.abs(np.fft.rfft(c[:int(.06 * SR), 0] * np.hanning(int(.06 * SR)), 1 << 18))
    fr = np.fft.rfftfreq(1 << 18, 1 / SR)
    assert abs(fr[sp.argmax()] / mtof(PC["E"] + 79) - 1) < .02                     # first note: B5 over an E root
    h, al = hit("A", seed=1)
    i = np.argmax(np.abs(h[:, 0]) > .2 * np.abs(h[:, 0]).max())
    assert i / SR < .006, i / SR                                                   # attack at the align point
    seg = h[:int(.6 * SR), 0]
    sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), 1 << 18))
    fr = np.fft.rfftfreq(1 << 18, 1 / SR)
    band = (fr > 30) & (fr < 80)
    f0 = fr[band][sp[band].argmax()]
    assert abs(f0 / mtof(PC["A"] + 24) - 1) < .03, f0                             # body sits on the key's root
    rm, _ = room(4.)
    assert abs(20 * np.log10(np.sqrt((rm ** 2).mean())) + 48) < 1
    eg, _ = engine(6.)
    seg = eg[int(.05 * SR):int(1.3 * SR), 0]                                       # idle: 1100 rpm, V10
    sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), 1 << 18))
    band = (fr > 50) & (fr < 150)
    assert abs(fr[band][sp[band].argmax()] / (1100 / 60 * 5) - 1) < .04
    for kind in KINDS:
        x, _ = make(kind, "D", seed=2)
        assert np.isfinite(x).all() and x.shape[1] == 2 and np.abs(x).max() > 1e-4, kind
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        man = kit("D", d)
        assert len(man) == 21 and all(m["peak_db"] <= -.9 for m in man)
    print("selftest ok")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("kind", nargs="?", choices=["kit", *KINDS])
    ap.add_argument("--key", default="D")
    ap.add_argument("--len", type=float)
    ap.add_argument("--peak", type=float, default=.55)
    ap.add_argument("--soft", action="store_true")
    ap.add_argument("--variant", default="switch", help="tick: switch|relay|tap; chime: semitones, e.g. 7,12")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
    elif a.kind == "kit":
        kit(a.key, a.out or "public/sfx/made")
    elif a.kind:
        x, al = make(a.kind, a.key, a.len, a.peak, a.soft, a.variant, a.seed)
        print(json.dumps(save(a.out or f"{a.kind}.wav", x, al, a.kind)))
    else:
        ap.error("give a kind, kit or --selftest")
