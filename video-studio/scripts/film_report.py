"""Measure a film: cuts, shot lengths, light, motion and the shape of its sound. Use it on a reference
(to copy its rhythm, not its look) and on your own animatic BEFORE a long render.

    python film_report.py ref.mp4                     report + contact sheet (one frame per shot)
    python film_report.py animatic.mp4 --gate         also PASS/FAIL the number checks (exit 1 on a fail)
    python film_report.py my.mp4 --gate --cuts 3,5,9  your own edit: give the true cut times in seconds
    python film_report.py --selftest

--median S  longest median shot the gate allows (default 2.0; use 4 for calm films)
--clay      grey-box animatic: skip the light checks

The numbers catch a flat film, not a bad one. The rest of the gate is judged by eye and ear
(references/creative-director.md, "The gate"). CPU only, two threads, safe beside a render.
"""
import argparse
import os
import subprocess
import sys
import tempfile

import numpy as np

FPS, W, H, SR = 24, 160, 90, 16000


def ff(*a):
    r = subprocess.run(["ffmpeg", "-v", "error", "-threads", "2", *a], capture_output=True)
    return r.stdout


def load(path):
    v = np.frombuffer(ff("-i", path, "-vf", f"fps={FPS},scale={W}:{H}:flags=area", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"), np.uint8)
    v = v.reshape(-1, H, W, 3)
    if not len(v):
        sys.exit(f"cannot read video from {path}")
    rows = v[:: max(1, len(v) // 200)].mean((0, 2, 3)) > 2        # drop letterbox bars
    a = np.frombuffer(ff("-i", path, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"), np.float32)
    return v, (v[:, rows] if rows.sum() > 10 else v), a


def find_cuts(v):
    """Frames are compared after removing brightness, so cuts between two dark shots count too."""
    z = np.sqrt(v[:, ::2, ::2].astype(np.float32) / 255).reshape(len(v), -1)
    z -= z.mean(1, keepdims=True)
    n = np.linalg.norm(z, axis=1) + 1e-3 * np.sqrt(z.shape[1])
    s = 1 - (z[1:] * z[:-1]).sum(1) / (n[1:] * n[:-1])
    s[(n[1:] < .02 * np.sqrt(z.shape[1])) & (n[:-1] < .02 * np.sqrt(z.shape[1]))] = 0      # black to black
    cuts = [0]
    for i in np.where(s > .5)[0]:
        near = np.r_[s[max(0, i - 5):i], s[i + 1:i + 6]]
        if s[i] > 1.15 * near.max(initial=0) and i + 1 - cuts[-1] >= 4:      # a spike, not fast motion
            cuts.append(int(i + 1))
    return cuts


def db(a, s, e):
    x = a[int(s * SR):int(e * SR)]
    return 10 * np.log10(float((x ** 2).mean()) + 1e-9) if len(x) else -90.


def measure(v, a, cuts):
    g = v.astype(np.float32).mean(3)
    d = np.r_[0, np.abs(np.diff(g, axis=0)).mean((1, 2))]
    shots = []
    for s, e in zip(cuts, cuts[1:] + [len(v)]):
        x = g[s:e]
        shots.append(dict(t=s / FPS, len=(e - s) / FPS, luma=x.mean(), p95=np.percentile(x, 95), hi=np.percentile(x, 99.5), dark=(x < 16).mean() * 100,
                          motion=d[s + 1:e].mean() if e - s > 1 else 0., db=db(a, s / FPS, e / FPS)))
    dur = len(v) / FPS
    loud = np.array([db(a, t / 4, t / 4 + .25) for t in range(int(dur * 4))])
    return shots, dur, loud


def stop_downs(loud):
    """Moments where the sound falls 10 dB or more under the previous second and then comes back."""
    out, i = [], 4
    while i < len(loud) - 2:
        before = loud[i - 4:i].mean()
        j = i
        while j < len(loud) and loud[j] < before - 10:
            j += 1
        if j > i and before > -45 and j - i <= 12 and j < len(loud) and loud[j:j + 8].max() > before - 4:
            out.append((i / 4, (j - i) / 4, before - loud[i:j].min()))
            i = j + 4
        else:
            i += 1
    return out


def gate(shots, dur, loud, max_median, clay):
    L = np.array([s["len"] for s in shots])
    real = [s for s in shots if s["dark"] < 99]
    two = np.array([np.mean(10 ** (loud[i:i + 8] / 10)) for i in range(max(1, len(loud) - 7))])
    peak_t, peak = two.argmax() / 4 + 1, 10 * np.log10(two.max() + 1e-9)
    opening = 10 * np.log10(np.mean(10 ** (loud[:12] / 10)) + 1e-9)
    stops = [s for s in stop_downs(loud) if s[0] / dur >= .25 and s[0] < peak_t + 1]
    has = peak > -60
    checks = [
        ("pace: median shot", np.median(L) <= max_median, f"{np.median(L):.2f} s (max {max_median})"),
        ("rhythm: shot lengths differ", len(L) < 4 or L.max() >= 2.5 * np.median(L) or L.std() >= .5 * L.mean(), f"{L.min():.2f} to {L.max():.2f} s"),
        ("sound: has any", has, f"peak {peak:.0f} dB"),
        ("sound: opens quieter than its peak", has and peak - opening >= 8, f"{peak - opening:.0f} dB (min 8)"),
        ("sound: the peak is late", has and peak_t / dur >= .55, f"{peak_t:.1f} s = {peak_t / dur:.0%} (min 55%)"),
        ("sound: a stop-down before the peak", bool(stops), ", ".join(f"{t:.1f} s for {n:.2f} s" for t, n, _ in stops) or "none"),
    ]
    if not clay:
        six = [np.mean([s["luma"] for s in real if s["t"] < dur * (k + 1) / 6 and s["t"] + s["len"] > dur * k / 6] or [0]) for k in range(6)]
        six = [x for x in six if x]
        dull = [f"{s['t']:.1f}" for s in real if s["hi"] < 110 and s["len"] > 1]      # 99.5 %: a small bright title or a glint counts
        checks += [
            ("light: not black at the start", shots[0]["dark"] < 60, f"{shots[0]['dark']:.0f}% of the first shot is near black (max 60)"),
            ("light: it changes over the film", max(six) >= 1.6 * min(six), f"sixths {' '.join(f'{x:.0f}' for x in six)} (needs 1.6x)"),
            ("light: every shot over 1 s has a real highlight", not dull, "dull shots at " + " ".join(dull) if dull else "ok"),
        ]
    return checks


def sheet(full, shots, path):
    from PIL import Image, ImageDraw
    cols, tw, th = 6, 320, 180
    im = Image.new("RGB", (cols * tw, -(-len(shots) // cols) * th))
    d = ImageDraw.Draw(im)
    for i, s in enumerate(shots):
        f = full[min(len(full) - 1, int((s["t"] + s["len"] / 2) * FPS))]
        x, y = i % cols * tw, i // cols * th
        im.paste(Image.fromarray(f).resize((tw, th)), (x, y))
        d.text((x + 4, y + 3), f"{i + 1}  {s['t']:.2f}  {s['len']:.2f}s", fill=(255, 255, 0))
    im.save(path, quality=88)


def report(path, cuts=None, do_gate=False, max_median=2., clay=False, out=None):
    full, v, a = load(path)
    cuts = sorted({0, *(round(c * FPS) for c in cuts if 0 < c * FPS < len(v))}) if cuts else find_cuts(v)
    shots, dur, loud = measure(v, a, cuts)
    L = np.array([s["len"] for s in shots])
    print(f"{os.path.basename(path)}: {dur:.1f} s, {len(L)} shots, average {L.mean():.2f} s, median {np.median(L):.2f} s, {L.min():.2f} to {L.max():.2f} s")
    print("  shot   start   len  luma  p95 dark% motion   dB")
    for i, s in enumerate(shots):
        print(f"  {i + 1:4d} {s['t']:7.2f} {s['len']:5.2f} {s['luma']:5.0f} {s['p95']:4.0f} {s['dark']:5.0f} {s['motion']:6.1f} {s['db']:4.0f}")
    print("  loudness, one number per second (dB):", " ".join(f"{loud[i:i + 4].mean():.0f}" for i in range(0, len(loud), 4)))
    for t, n, depth in stop_downs(loud):
        print(f"  stop-down at {t:.2f} s for {n:.2f} s, {depth:.0f} dB deep")
    if out is not False:
        out = out or os.path.splitext(path)[0] + "-shots.jpg"
        sheet(full, shots, out)
        print("  sheet:", out)
    checks = gate(shots, dur, loud, max_median, clay) if do_gate else []
    for name, ok, note in checks:
        print(f"  {'PASS' if ok else 'FAIL'}  {name}: {note}")
    return cuts, shots, loud, checks


def selftest():
    """Six shots, two of them dark, with a swell, a one-second stop-down and a late peak."""
    lens = [1, 2, .5, 1.5, 1, 4]
    src = ["testsrc2", "mandelbrot", "smptebars", "rgbtestsrc", "testsrc", "smptehdbars"]
    dim = [.12, .5, .12, .7, 1, 1]
    t = np.arange(int(sum(lens) * 48000)) / 48000
    env = np.interp(t, [0, 3, 5, 5.01, 6, 6.01, 10], [.01, .05, .1, .001, .001, .5, .5])
    with tempfile.TemporaryDirectory() as d:
        wav, mp4 = os.path.join(d, "a.f32"), os.path.join(d, "t.mp4")
        (np.sin(2 * np.pi * 220 * t) * env).astype(np.float32).tofile(wav)
        cmd = ["-y"]
        for s, n in zip(src, lens):
            cmd += ["-f", "lavfi", "-t", str(n), "-i", f"{s}=s=320x180:r=24"]
        fc = ";".join(f"[{i}]format=gbrp,lutrgb=r=val*{k}:g=val*{k}:b=val*{k},setsar=1[v{i}]" for i, k in enumerate(dim))
        fc += ";" + "".join(f"[v{i}]" for i in range(6)) + "concat=n=6[v]"
        ff(*cmd, "-f", "f32le", "-ar", "48000", "-ac", "1", "-i", wav, "-filter_complex", fc, "-map", "[v]", "-map", "6:a", "-c:v", "libx264",
           "-pix_fmt", "yuv420p", "-c:a", "aac", mp4)
        cuts, shots, loud, checks = report(mp4, do_gate=True, out=os.path.join(d, "s.jpg"))
        want = [0] + [round(x * FPS) for x in np.cumsum(lens)[:-1]]
        assert len(cuts) == len(want) and all(abs(a - b) <= 1 for a, b in zip(cuts, want)), (cuts, want)
        st = stop_downs(loud)
        assert len(st) == 1 and abs(st[0][0] - 5) <= .25 and abs(st[0][1] - 1) <= .25, st
        assert all(ok for n, ok, _ in checks if n.startswith(("sound", "pace", "rhythm"))), checks
        flat = gate(shots, 10., np.full(40, -20.), 2., False)
        assert sum(not ok for n, ok, _ in flat if n.startswith("sound")) == 3, flat       # constant sound must fail
    print("selftest ok")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("film", nargs="?")
    p.add_argument("--gate", action="store_true")
    p.add_argument("--cuts")
    p.add_argument("--median", type=float, default=2.)
    p.add_argument("--clay", action="store_true")
    p.add_argument("--out")
    p.add_argument("--selftest", action="store_true")
    o = p.parse_args()
    if o.selftest:
        selftest()
    elif o.film:
        res = report(o.film, [float(x) for x in o.cuts.split(",")] if o.cuts else None, o.gate, o.median, o.clay, o.out)
        sys.exit(any(not ok for _, ok, _ in res[3]))
    else:
        p.error("give a film, or --selftest")
