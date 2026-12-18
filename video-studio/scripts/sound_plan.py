"""The sound plan: one JSON file says every sound in the film, why it is there and how it moves; this script checks the
plan like a supervising sound editor and mixes it like a re-recording mixer.

    python sound_plan.py check brief/sound.json          the rules below; exit 1 on a FAIL
    python sound_plan.py mix brief/sound.json --out public/mix.wav [--lufs -14]
        -> the mix, one stem per role (mix-music.wav, mix-hero.wav ...), and a loop check on the effects
    python sound_plan.py --selftest

sound.json (times in seconds of the film; files relative to the JSON):
  {"length": 26, "stops": [[16.0, 16.8]],
   "layers": [
    {"name": "engine", "role": "hero", "cause": "the R8: start, idle, the drive away, engine off",
     "clips": [{"file": "sfx/startstop.mp3", "src": 0, "dur": 1.9, "at": 1.0, "gain": -2, "fade_in": 0, "fade_out": 0.3}],
     "auto": [[0, 0, 20000], [4.2, -6, 2500], [6.0, 0, 20000]]},     perspective: [time, gain dB, low-pass Hz], stepped at cuts
    {"name": "pass", "role": "movement", "cause": "the car passes the lens in shot 12", "clips": [...]}]}
Roles, in the order a mixer builds them: music · world (rooms, rain, city) · hero (the engine, the product) · movement (passes,
moves) · detail (relays, drips, clicks) · drama (risers, hits, sub).
Each clip may also have: "pan" (-1..1), "rate" (speed and pitch, 1.0 = as recorded), "verb" (0..1 room send), "cause".

What `check` enforces (from Thom, Murch and the trailer mixers in references/sound-design.md):
  FAIL  a layer with no role or no cause           every sound answers "what makes this sound?"
  FAIL  the same recording restarts on top of itself: 3+ starts of one file within 3 s (the chopped-engine loop)
  FAIL  4+ events of one layer on a fixed grid (gaps vary less than 15 %): that is a loop, not a performance
  FAIL  the hero has hard gaps inside its run (two clips that do not overlap): a real source does not stop at a cut
  WARN  one file+region used 3+ times in 10 s: rotate takes or vary rate
  WARN  more than 2 layers of one role at once (Murch's two-and-a-half: the third blurs into mush)
  WARN  more than 6 effect events in any 10 s (density); a stop-down with anything but world sound in it
Needs numpy, scipy, ffmpeg (and compose.py beside it for loudness).
"""
import argparse
import json
import os
import subprocess
import sys

import numpy as np
from scipy import signal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compose import SR, lufs, write_wav   # noqa: E402

ROLES = ["music", "world", "hero", "movement", "detail", "drama"]
EVENT_ROLES = ("movement", "detail", "drama")


def load(path, cache={}):
    if path not in cache:
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True)
        if not r.stdout:
            raise SystemExit(f"cannot read {path}")
        cache[path] = np.frombuffer(r.stdout, np.float32).reshape(-1, 2).astype(float)
    return cache[path]


def check(plan):
    res = []
    add = lambda lv, n, note: res.append((lv, n, note))   # noqa: E731
    events = []
    for L in plan["layers"]:
        name = L.get("name", "?")
        if L.get("role") not in ROLES or not (L.get("cause") or all(c.get("cause") for c in L["clips"])):
            add("FAIL", f"{name}: role and cause", f"role={L.get('role')}, cause missing" if L.get("role") in ROLES else f"unknown role {L.get('role')}")
        clips = sorted(L["clips"], key=lambda c: c["at"])
        by_file = {}
        for c in clips:
            if c["dur"] >= .5:                               # chopped segments of a longer recording; one-shot taps rotate instead
                by_file.setdefault(c["file"], []).append(c["at"])
        for f, ts in by_file.items():
            worst = max(sum(1 for u in ts if t <= u < t + 3) for t in ts)
            if worst >= 3 and L["role"] != "music":
                add("FAIL", f"{name}: no restart loop", f"{os.path.basename(f)} starts {worst}x within 3 s: one continuous performance instead")
        for f in {c["file"] for c in clips}:
            reg = {}
            for c in clips:
                if c["file"] == f:
                    reg.setdefault((round(c.get("src", 0), 1), round(c.get("rate", 1.), 2)), []).append(c["at"])   # a new rate is a new take
            for s, rts in reg.items():
                if max(sum(1 for u in rts if t <= u < t + 10) for t in rts) >= 3:
                    add("WARN", f"{name}: takes rotate", f"{os.path.basename(f)} @ {s[0]} s, rate {s[1]} used 3+ times in 10 s")
        starts = bursts([c["at"] for c in clips])
        if len(starts) >= 4 and L["role"] != "music":
            gaps = np.diff(starts)
            for i in range(len(gaps) - 2):
                g = gaps[i:i + 3]
                if g.mean() > 0 and g.std() / g.mean() < .15:
                    add("FAIL", f"{name}: not on a grid", f"events at {', '.join(f'{x:.2f}' for x in starts[i:i + 4])} are evenly spaced: a loop")
                    break
        if L["role"] == "hero":
            end = -1.
            for c in clips:                                  # a gap = nothing of this layer still playing when the next starts
                if end >= 0 and c["at"] > end - .015 and c["at"] - end < 1.5 and not c.get("after_silence"):
                    add("FAIL", f"{name}: continuous", f"gap or butt-join at {end:.2f} s: overlap 20-80 ms, or mark after_silence")
                end = max(end, c["at"] + c["dur"])
        if L["role"] in EVENT_ROLES:
            events += starts
    T = plan["length"]
    for t in np.arange(0, max(.1, T - 10) + .01, .5):
        n = sum(1 for e in events if t <= e < t + 10)
        if n > 6:
            add("WARN", "density", f"{n} effect events in {t:.1f}-{t + 10:.1f} s (max 6): cut the ones you would not miss")
            break
    for role in ROLES[1:]:
        spans = [(t, t + .25) for L in plan["layers"] if L["role"] == role and all(c["dur"] < .5 for c in L["clips"])
                 for t in bursts([c["at"] for c in L["clips"]])]
        spans += [(c["at"], c["at"] + c["dur"]) for L in plan["layers"] if L["role"] == role and not all(c["dur"] < .5 for c in L["clips"])
                  for c in L["clips"]]
        for t in np.arange(0, T, .1):
            if sum(1 for a, b in spans if a <= t < b) > 2:
                add("WARN", f"{role}: two and a half", f"3+ {role} sounds at {t:.1f} s: the ear hears mush")
                break
    for a, b in plan.get("stops", []):
        busy = [L["name"] for L in plan["layers"] if L["role"] not in ("world",)
                for c in L["clips"] if c["at"] < b - .05 and c["at"] + c["dur"] > a + .05 and c.get("gain", 0) > -30
                and auto_gain(L, (a + b) / 2) > -24 and abs(c["at"] + c["dur"] - b) > .05]   # dipped 24 dB, or a swell into the hit: fine
        if busy:
            add("WARN", f"stop-down {a:.2f}-{b:.2f}", "also playing: " + ", ".join(sorted(set(busy))))
    if not any(lv == "FAIL" for lv, *_ in res):
        add("PASS", "plan", f"{len(plan['layers'])} layers, {sum(len(L['clips']) for L in plan['layers'])} clips, every sound has a cause")
    return res


def bursts(ts, gap=.25):
    """Taps closer than `gap` (typing, rattles) are one texture: keep the first of each run."""
    out = []
    for t in sorted(ts):
        if not out or t - last > gap:
            out.append(t)
        last = t
    return out


def auto_gain(L, t):
    g = 0.
    for at, gain, _ in sorted(L.get("auto", [])):
        if at <= t:
            g = gain
    return g


def lowpass_auto(x, t0, auto):
    """Stepped gain/low-pass automation (perspective cuts) with 30 ms ramps between settings."""
    if not auto:
        return x
    n = len(x)
    out = np.zeros_like(x)
    pts = sorted(auto)
    tt = t0 + np.arange(n) / SR
    for k, (t, g, hz) in enumerate(pts):
        nxt = pts[k + 1][0] if k + 1 < len(pts) else 1e9
        w = np.clip((tt - t) / .03 + 1, 0, 1) * np.clip((nxt - tt) / .03, 0, 1)
        if w.max() == 0:
            continue
        y = x if hz >= 19000 else signal.sosfilt(signal.butter(2, hz, "lowpass", fs=SR, output="sos"), x, axis=0)
        out += y * (10 ** (g / 20) * w)[:, None]
    return out


def render_clip(c, base):
    x = load(os.path.join(base, c["file"]))
    a = int(c.get("src", 0) * SR)
    rate = c.get("rate", 1.)
    need = int(c["dur"] * SR * rate) + 2
    seg = x[a:a + need]
    if rate != 1.:
        seg = signal.resample(seg, max(2, int(len(seg) / rate)), axis=0)
    seg = seg[:int(c["dur"] * SR)].copy()
    n = len(seg)
    fi, fo = int(c.get("fade_in", .005) * SR), int(c.get("fade_out", .02) * SR)
    if fi:
        seg[:fi] *= np.linspace(0, 1, min(fi, n))[:, None] ** 2
    if fo:
        seg[-min(fo, n):] *= np.linspace(1, 0, min(fo, n))[:, None] ** 2
    p = c.get("pan", 0.)
    seg = seg * [np.sqrt(.5 - p / 2) * 1.414, np.sqrt(.5 + p / 2) * 1.414]
    return seg * 10 ** (c.get("gain", 0) / 20)


def room(x, rt=1.6):
    n = int(rt * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(4)
    ir = [signal.sosfilt(signal.butter(2, 3500, "lowpass", fs=SR, output="sos"), rng.standard_normal(n)) * np.exp(-6.9 * t / rt) for _ in range(2)]
    ir = [i / np.sqrt((i ** 2).sum()) for i in ir]
    return np.stack([signal.fftconvolve(x[:, k], ir[k])[:len(x)] for k in range(2)], 1)


def mix(plan, base, out, target=-14.):
    N = int(plan["length"] * SR)
    stems = {r: np.zeros((N, 2)) for r in ROLES}
    send = np.zeros((N, 2))
    for L in plan["layers"]:
        bus = np.zeros((N, 2))
        for c in L["clips"]:
            seg = render_clip(c, base)
            i = int(round(c["at"] * SR))
            if i >= N:
                continue
            seg = seg[:N - i]
            bus[i:i + len(seg)] += seg
            if c.get("verb"):
                send[i:i + len(seg)] += seg * c["verb"]
        bus = lowpass_auto(bus, 0, L.get("auto"))
        stems[L["role"]] += bus
    stems["world"] += .5 * room(send)
    total = sum(stems.values())
    gain = 10 ** ((target - lufs(np.clip(total / max(1, np.abs(total).max()), -1, 1)) ) / 20) / max(1, np.abs(total).max())
    total = total * gain
    ceil = 10 ** (-2 / 20)
    total = np.where(np.abs(total) > ceil * .8, np.sign(total) * (ceil * .8 + ceil * .2 * np.tanh((np.abs(total) - ceil * .8) / (ceil * .2))), total)
    write_wav(out, total)
    stem_base = os.path.splitext(out)[0]
    for r, s in stems.items():
        if np.abs(s).max() > 0:
            write_wav(f"{stem_base}-{r}.wav", np.clip(s * gain, -1, 1))
    fx = sum(stems[r] for r in EVENT_ROLES)
    period = loop_period(fx.mean(1))
    print(f"{out}: {N / SR:.1f} s, {lufs(total):.1f} LUFS")
    if period:
        print(f"  WARN  the effects pulse every {period:.2f} s (autocorrelation {period:.2f}): it will read as a loop")
    return total, stems


def loop_period(x):
    """A regular pulse in the effects: the onset envelope's autocorrelation peaks above 0.6 between 0.2 and 3 s."""
    hop = SR // 100
    e = np.sqrt(np.convolve(x ** 2, np.ones(hop) / hop, "same")[::hop])
    if e.max() < 1e-4:
        return None
    o = np.maximum(np.diff(e), 0)
    o -= o.mean()
    ac = np.correlate(o, o, "full")[len(o) - 1:]
    ac /= ac[0] + 1e-12
    lo, hi = 20, min(300, len(ac) - 1)
    if hi <= lo:
        return None
    k = lo + np.argmax(ac[lo:hi])
    return k / 100 if ac[k] > .6 else None


def selftest():
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        t = np.arange(int(3 * SR)) / SR
        eng = np.stack([np.sin(2 * np.pi * (80 + 40 * t) * t) * .3] * 2, 1)
        write_wav(os.path.join(d, "eng.wav"), eng)
        tick = np.zeros((int(.2 * SR), 2))
        tick[:200] = .8
        write_wav(os.path.join(d, "tick.wav"), tick)
        bad = {"length": 8, "layers": [
            {"name": "engine", "role": "hero", "cause": "car", "clips": [{"file": "eng.wav", "src": .5, "dur": .5, "at": a} for a in (1, 1.6, 2.2, 2.8)]},
            {"name": "ticks", "role": "detail", "clips": [{"file": "tick.wav", "dur": .2, "at": 3 + .5 * k} for k in range(8)]}]}
        lv = {n.split(":")[-1].strip(): l for l, n, _ in check(bad)}
        assert lv["no restart loop"] == "FAIL" and lv["continuous"] == "FAIL" and lv["role and cause"] == "FAIL", lv
        assert lv["not on a grid"] == "FAIL", lv
        good = {"length": 8, "stops": [[5, 5.6]], "layers": [
            {"name": "engine", "role": "hero", "cause": "the car", "clips": [{"file": "eng.wav", "src": 0, "dur": 2.0, "at": 1.0},
                                                                          {"file": "eng.wav", "src": 2.0, "dur": .9, "at": 2.96}],
             "auto": [[0, 0, 20000], [2.0, -6, 1500], [3.0, 0, 20000]]},
            {"name": "relay", "role": "detail", "clips": [{"file": "tick.wav", "dur": .2, "at": a, "cause": "headlight relay"} for a in (1.0, 2.3, 6.1)]}]}
        r = check(good)
        assert all(l != "FAIL" for l, *_ in r), r
        typing = {"length": 8, "layers": [{"name": "keys", "role": "detail", "cause": "typing",
                  "clips": [{"file": "tick.wav", "dur": .2, "at": 1 + .07 * k + .01 * (k % 3)} for k in range(20)]}]}
        assert all(l != "FAIL" for l, *_ in check(typing)), check(typing)                 # typing is one texture, not a loop
        ducked = {"length": 8, "stops": [[3, 4]], "layers": [{"name": "m", "role": "music", "cause": "song",
                  "clips": [{"file": "eng.wav", "dur": 3, "at": 2}], "auto": [[0, 0, 20000], [3, -30, 1200], [4, 0, 20000]]}]}
        assert not [n for l, n, _ in check(ducked) if n.startswith("stop-down")]
        out = os.path.join(d, "mix.wav")
        total, stems = mix(good, d, out, -16)
        assert abs(len(total) / SR - 8) < .01 and os.path.exists(os.path.join(d, "mix-hero.wav"))
        h = stems["hero"]
        def hf(a, b):
            seg = h[int(a * SR):int(b * SR), 0]
            f, p = signal.welch(seg, SR, nperseg=2048)
            return p[f > 3000].sum() / (p.sum() + 1e-12)
        assert hf(2.1, 2.9) < hf(1.1, 1.9), "perspective low-pass did not apply"
        grid = np.zeros(int(6 * SR))
        grid[::int(.5 * SR)] = 1
        assert loop_period(grid) and abs(loop_period(grid) - .5) < .02
        assert loop_period(np.random.default_rng(1).standard_normal(int(6 * SR)) * .01) is None
    print("selftest ok")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", nargs="?", choices=["check", "mix"])
    ap.add_argument("plan", nargs="?")
    ap.add_argument("--out", default="public/mix.wav")
    ap.add_argument("--lufs", type=float, default=-14.)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
    elif a.cmd and a.plan:
        plan = json.load(open(a.plan, encoding="utf-8"))
        res = check(plan)
        for lv, n, note in res:
            print(f"  {lv}  {n}: {note}")
        if a.cmd == "mix":
            mix(plan, os.path.dirname(os.path.abspath(a.plan)), a.out, a.lufs)
        sys.exit(any(lv == "FAIL" for lv, *_ in res))
    else:
        ap.error("check|mix <plan.json>, or --selftest")
