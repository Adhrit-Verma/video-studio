"""The end-viewer check: watch the finished film as the person it is for, on a phone, muted and with sound.

    python viewer_check.py out/film.mp4 --where reels [--cuts 2,3.5,...] [--out out/viewer]
    python viewer_check.py --selftest

--where  reels | tiktok | shorts | x | linkedin | youtube | site | gift   (sets the UI zones, the sound state, the targets)

Writes to --out (default: beside the film, in viewer/):
  phone-sheet.jpg   the film at real phone size inside the app's UI: the hook strip (0, .5, 1, 1.5, 2, 3 s),
                    one frame per shot, the peak and the last frame. LOOK at it: this is what the viewer sees.
  phone-preview.mp4 phone-sized, phone-speaker sound: send it to the user's phone for the real test
  phone-audio.wav   the mix as a phone speaker plays it (mono, no lows, no air)
  viewer-check.md   the numbers below + the scorecard to fill in as the target viewer
Numbers (FAIL = fix before delivery, WARN = look and decide):
  hook     something visible moves or changes in the first second; frame 0 is not black; sound starts early in feeds
  frames   per shot: subject position (saliency), clutter (edge density), palette size, contrast, clipped / crushed;
           shots that look alike; every shot composed the same way
  sound    loss on a phone speaker, loss when folded to mono, loudness and true peak for the platform
  ending   the last second holds (no cut, little motion), the sound rings out instead of stopping
The numbers catch what eyes skip when tired. Taste is judged by looking at the sheet and filling the scorecard.
CPU only, two threads: safe beside a render.
"""
import argparse
import os
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage, signal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from contact_sheet import SAFE                     # noqa: E402  covered areas on 1080x1920
from film_report import find_cuts                 # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

FPS, SR = 24, 48000
WHERE = {   # sound on at start? loudness target, true peak, feed (a swipe decides)?
    "reels": dict(sound=True, lufs=(-16, -12), feed=True), "tiktok": dict(sound=True, lufs=(-16, -12), feed=True),
    "shorts": dict(sound=True, lufs=(-16, -12), feed=True), "x": dict(sound=False, lufs=(-16, -12), feed=True),
    "linkedin": dict(sound=False, lufs=(-16, -12), feed=True), "youtube": dict(sound=True, lufs=(-16, -12), feed=False),
    "site": dict(sound=False, lufs=(-30, -12), feed=False), "gift": dict(sound=True, lufs=(-18, -12), feed=False)}


def ff(*a):
    return subprocess.run(["ffmpeg", "-v", "error", "-threads", "2", *a], capture_output=True).stdout


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    w, h = map(int, r.stdout.strip().split(",")[:2])
    return w, h


def frames(path, w, h):
    v = np.frombuffer(ff("-i", path, "-vf", f"fps={FPS},scale={w}:{h}:flags=area", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"), np.uint8)
    return v.reshape(-1, h, w, 3)


def audio(path):
    a = np.frombuffer(ff("-i", path, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"), np.float32)
    return a.reshape(-1, 2).astype(float) if len(a) else np.zeros((0, 2))


def lufs_tp(path):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    try:
        i = float(e[e.rfind("Integrated loudness"):].split("I:")[1].split("LUFS")[0])
        tp = float(e[e.rfind("True peak"):].split("Peak:")[1].split("dBFS")[0])
        return i, tp
    except (IndexError, ValueError):
        return None, None


# ---------- frame design ----------
def saliency(rgb):
    """Spectral residual saliency (Hou & Zhang 2007) on a 64-px grey image; returns a map in 0..1."""
    g = np.asarray(Image.fromarray(rgb).convert("L").resize((64, round(64 * rgb.shape[0] / rgb.shape[1]))), float)
    F = np.fft.fft2(g)
    la = np.log(np.abs(F) + 1e-9)
    res = la - ndimage.uniform_filter(la, 3)
    s = np.abs(np.fft.ifft2(np.exp(res + 1j * np.angle(F)))) ** 2
    s = ndimage.gaussian_filter(s, 2.5)
    return s / (s.max() + 1e-12)


def design(rgb):
    x = rgb.astype(float) / 255
    luma = x @ [.2126, .7152, .0722]
    s = saliency(rgb)
    ys, xs = np.mgrid[0:s.shape[0], 0:s.shape[1]]
    w = s ** 2
    cy, cx = (w * ys).sum() / w.sum() / s.shape[0], (w * xs).sum() / w.sum() / s.shape[1]
    gx, gy = ndimage.sobel(luma, 1), ndimage.sobel(luma, 0)
    clutter = float((np.hypot(gx, gy) > .35).mean())
    mx, mn = x.max(2), x.min(2)
    sat = (mx - mn) / (mx + 1e-6)
    d = mx - mn + 1e-6
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    hue = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) / 6
    col = (sat > .25) & (mx > .15)
    hist = np.bincount((hue[col] * 12).astype(int) % 12, minlength=12) / max(1, col.sum())
    hues = int((hist > .08).sum()) if col.mean() > .03 else 0
    rg, yb = r - g, (r + g) / 2 - b
    colourful = float(np.hypot(rg.std(), yb.std()) + .3 * np.hypot(rg.mean(), yb.mean())) * 100
    return dict(cx=cx, cy=cy, clutter=clutter, hues=hues, colourful=colourful, contrast=float(np.percentile(luma, 99.5) - np.percentile(luma, 1)),   # 99.5: small bright type on a dark frame counts
                clipped=float((luma > .985).mean()), crushed=float((luma < .03).mean()), luma=float(luma.mean()),
                thumb=np.asarray(Image.fromarray(rgb).convert("L").resize((16, 9)), float).ravel())


def placement(cx, cy):
    if abs(cx - .5) < .1 and abs(cy - .5) < .12:
        return "centre"
    thirds = min(np.hypot(cx - a, cy - b) for a in (1 / 3, 2 / 3) for b in (1 / 3, 2 / 3))
    return "thirds" if thirds < .1 else "edge" if min(cx, cy, 1 - cx, 1 - cy) < .15 else "free"


# ---------- the check ----------
def check(path, where="reels", cuts=None, out=None):
    cfg = WHERE[where]
    W, H = probe(path)
    tall = H > W
    aw, ah = (90, 160) if tall else (160, 90)
    v = frames(path, aw, ah)
    n = len(v)
    dur = n / FPS
    cut_f = sorted({0, *(round(c * FPS) for c in cuts)}) if cuts else find_cuts(v)
    a = audio(path)
    res, rows = [], []

    def add(level, name, note):
        res.append((level, name, note))

    # hook
    g = v.astype(float).mean(3)
    motion = np.r_[0, np.abs(np.diff(g, axis=0)).mean((1, 2))]
    first = motion[2:FPS + 1]                           # skip frame 0: finish.py swaps the poster in there
    change = first.max() if len(first) else 0
    cut_early = any(0 < c <= FPS for c in cut_f)
    dark0 = float((g[0] < 16).mean())
    add("PASS" if change > 1.5 or cut_early else "FAIL", "hook: something changes in the first second",
        f"largest frame change {change:.1f} (min 1.5){', a cut' if cut_early else ''}")
    add("PASS" if dark0 < .6 else ("FAIL" if cfg["feed"] else "WARN"), "hook: frame 0 is not black", f"{dark0:.0%} near black")
    # shots
    shots = []
    for s, e in zip(cut_f, cut_f[1:] + [n]):
        m = (s + e) // 2
        d = design(v[m])
        d.update(t=s / FPS, len=(e - s) / FPS, mid=m / FPS)
        shots.append(d)
    clut = np.array([d["clutter"] for d in shots])
    med = np.median(clut)
    for i, d in enumerate(shots):
        d["place"] = placement(d["cx"], d["cy"])
        flags = []
        if d["clutter"] > max(.2, 2 * med):
            flags.append("busy")
        if d["hues"] > 3:
            flags.append(f"{d['hues']} hues")
        if d["clipped"] > .05 and d["luma"] < .9:
            flags.append(f"{d['clipped']:.0%} clipped")
        if d["contrast"] < .2 and d["luma"] > .06:
            flags.append("flat")
        d["flags"] = flags
        rows.append(f"| {i + 1} | {d['t']:.2f} | {d['len']:.2f} | {d['place']} ({d['cx']:.2f}, {d['cy']:.2f}) | {d['clutter']:.2f} | {d['hues']} | "
                    f"{d['colourful']:.0f} | {d['contrast']:.2f} | {', '.join(flags) or '-'} |")
    alike = []
    for i in range(len(shots)):
        for j in range(i + 2, len(shots)):
            if shots[i]["thumb"].std() > 1 and shots[j]["thumb"].std() > 1 and np.corrcoef(shots[i]["thumb"], shots[j]["thumb"])[0, 1] > .95 and abs(shots[i]["luma"] - shots[j]["luma"]) < .05:
                alike.append(f"{i + 1}&{j + 1}")
    add("WARN" if alike else "PASS", "frames: no two shots look alike", ", ".join(alike) or "ok")
    places = [d["place"] for d in shots if d["luma"] > .04]
    same = max((places.count(p) for p in set(places)), default=0) / max(1, len(places))
    add("WARN" if len(places) >= 5 and same > .8 else "PASS", "frames: composition varies", f"{same:.0%} of shots '{max(set(places), key=places.count) if places else '-'}'")
    busy = [str(i + 1) for i, d in enumerate(shots) if d["flags"]]
    add("WARN" if busy else "PASS", "frames: no busy, garish, clipped or flat shots", ("shots " + " ".join(busy)) if busy else "ok")
    allh = max((d["hues"] for d in shots), default=0)
    add("WARN" if allh > 3 else "PASS", "frames: palette held (two colours and a guest)", f"most hues in one shot: {allh}")
    # sound
    if len(a) > SR // 2:
        mono = a.mean(1)
        sos = signal.butter(4, (200, 8000), "bandpass", fs=SR, output="sos")
        ph = signal.sosfilt(sos, mono)
        loss = 10 * np.log10((mono ** 2).mean() / ((ph ** 2).mean() + 1e-12) + 1e-12)
        fold = 10 * np.log10(((a ** 2).mean() + 1e-12) / ((mono ** 2).mean() + 1e-12))
        I, tp = lufs_tp(path)
        add("PASS" if loss <= 9 else "FAIL", "sound: survives a phone speaker", f"loses {loss:.1f} dB (max 9; library music 5.5-6.7)")
        add("PASS" if fold <= 3 else "FAIL", "sound: survives mono", f"loses {fold:.1f} dB folded to mono (max 3)")
        if I is not None:
            lo, hi = cfg["lufs"]
            add("PASS" if lo <= I <= hi and tp <= -.9 else "FAIL", "sound: loudness for the platform", f"{I:.1f} LUFS, {tp:.1f} dBTP (want {lo}..{hi}, ≤ -1)")
        q = SR // 10
        env = np.array([10 * np.log10((mono[i:i + q] ** 2).mean() + 1e-12) for i in range(0, len(mono) - q, q)])
        if cfg["feed"] and cfg["sound"]:
            early = env[:10].max() if len(env) else -90
            add("PASS" if env.max() - 20 < early <= env.max() - 8 and early > -60 else "WARN", "sound: heard in the first second, still under the peak",
                f"{early - env.max():.0f} dB under the peak (want 8-20 under: audible, but the top is saved for later)")
        tail = env[-2:].mean() if len(env) > 2 else -90
        add("PASS" if tail < env.max() - 25 else "WARN", "ending: the sound rings out, not stops", f"last 0.2 s at {tail - env.max():.0f} dB under the peak (want -25)")
        if out:
            write_phone(out, path)
    else:
        add("WARN" if cfg["sound"] else "PASS", "sound: has any", "silent")
    last_cut = max(cut_f) / FPS
    hold = dur - last_cut
    add("PASS" if hold >= 1. and motion[-FPS:].mean() < 2 * max(.5, np.median(motion)) else "WARN", "ending: the last shot holds",
        f"last shot {hold:.1f} s (min 1.0)")
    report = {"res": res, "shots": shots, "dur": dur, "cuts": cut_f}
    if out:
        os.makedirs(out, exist_ok=True)
        sheet(path, shots, W, H, where, os.path.join(out, "phone-sheet.jpg"), dur, a)
        write_md(path, where, res, rows, os.path.join(out, "viewer-check.md"))
        print(f"  -> {out}: phone-sheet.jpg, phone-preview.mp4, phone-audio.wav, viewer-check.md")
    for lv, name, note in res:
        print(f"  {lv}  {name}: {note}")
    return report


def write_phone(out, path):
    """What a phone plays: mono, no lows, no air, a little squash; and a phone-sized preview to send to a real phone."""
    os.makedirs(out, exist_ok=True)
    af = "pan=mono|c0=0.5*c0+0.5*c1,highpass=f=200:poles=2,highpass=f=200:poles=2,lowpass=f=8000,acompressor=threshold=-18dB:ratio=3"
    ff("-y", "-i", path, "-vn", "-af", af, os.path.join(out, "phone-audio.wav"))
    W, H = probe(path)
    scale = "scale=390:-2" if H > W else "scale=390:-2,pad=390:693:0:(oh-ih)/2:black"
    ff("-y", "-i", path, "-vf", scale, "-af", af, "-c:v", "libx264", "-crf", "26", "-preset", "veryfast", "-c:a", "aac",
       os.path.join(out, "phone-preview.mp4"))


def grab(path, t, w):
    raw = ff("-ss", f"{max(0, t):.3f}", "-i", path, "-frames:v", "1", "-vf", f"scale={w}:-2", "-pix_fmt", "rgb24", "-f", "rawvideo", "-")
    hh = len(raw) // (w * 3)
    return Image.frombytes("RGB", (w, hh), raw[:w * 3 * hh]) if hh else Image.new("RGB", (w, w * 9 // 16))


def phone(img, tall, where):
    """Put a frame inside a 390x693 phone screen with the app's covered areas shaded."""
    scr = Image.new("RGB", (390, 693), "#000")
    if tall:
        scr.paste(img.resize((390, 693)), (0, 0))
    else:
        im = img.resize((390, 219))
        scr.paste(im, (0, (693 - 219) // 2))
    if where in SAFE:
        bot, right, top = (x * 693 / 1920 for x in SAFE[where])
        ov = Image.new("RGBA", scr.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        d.rectangle([0, 693 - bot, 389, 692], fill=(0, 0, 0, 110))
        d.rectangle([390 - right, 693 * .45, 389, 693 - bot], fill=(0, 0, 0, 110))
        d.rectangle([0, 0, 389, top], fill=(0, 0, 0, 70))
        scr = Image.alpha_composite(scr.convert("RGBA"), ov).convert("RGB")
    return scr


def sheet(path, shots, W, H, where, out, dur, a):
    tall = H > W
    times = [("hook 0.0", 0.), ("0.5", .5), ("1.0", 1.), ("1.5", 1.5), ("2.0", 2.), ("3.0", 3.)]
    times += [(f"shot {i + 1}", d["mid"]) for i, d in enumerate(shots)]
    if len(a):
        q = SR // 4
        mono = a.mean(1)
        env = np.array([(mono[i:i + q] ** 2).mean() for i in range(0, len(mono) - q, q)])
        times.append(("peak (loudest)", (env.argmax() + .5) / 4))
    times.append(("last frame", dur - .15))                  # a seek right at the end returns nothing
    cols = 6
    rows = -(-len(times) // cols)
    im = Image.new("RGB", (cols * 400, rows * 720), "#1a1a1a")
    d = ImageDraw.Draw(im)
    for k, (label, t) in enumerate(times):
        x, y = (k % cols) * 400 + 5, (k // cols) * 720 + 22
        im.paste(phone(grab(path, min(t, dur - .15), 1080 if tall else 1280), tall, where), (x, y))
        d.text((x, y - 18), f"{label}  ({t:.1f} s)", fill="#ffd400")
    im.save(out, quality=86)


SCORE = """
## Scorecard: fill it in AS the viewer on the audience card, after looking at phone-sheet.jpg (and phone-preview.mp4 on a phone)
Be the person, in their moment (scrolling at work, opening a gift link). 0 = fails, 1 = fine, 2 = I'd stop / feel it.
| | 0 | 2 | score | why (one line) |
|---|---|---|---|---|
| Stop at 1 s | I'd swipe | I need to see what happens | | |
| Muted: I get it | I don't know what this is | I could tell a friend what it was | | |
| Sound on: it lifts | same film, louder | the sound made it bigger or closer | | |
| Readable on the phone | squinting, words under the UI | every word read at a glance, in the clear zone | | |
| No cringe | something on the cringe list | nothing I'd roll my eyes at | | |
| The peak | nothing I'd remember | one frame I'd screenshot | | |
| The ending | it just stops | it lands; I know what to do next | | |
| I'd send it | no | yes, to ___ because ___ | | |
**Go: 12 of 16 or more, no zero, nothing in the swipe list before 3 s.** Below that, fix and run the check again.

**Where I'd swipe away (time and why):**
-
**What made me cringe (time and what):**
-
**Fixes, in order (each names the time and the change):**
1.
"""


def write_md(path, where, res, rows, out):
    with open(out, "w", encoding="utf-8") as f:
        f.write(f"# Viewer check: {os.path.basename(path)} as seen on {where}\n\n")
        f.writelines(f"- **{lv}** {n}: {note}\n" for lv, n, note in res)
        f.write("\n| shot | start | len | subject | clutter | hues | colourful | contrast | flags |\n|---|---|---|---|---|---|---|---|---|\n")
        f.writelines(r + "\n" for r in rows)
        f.write(SCORE)


def selftest():
    with tempfile.TemporaryDirectory() as d:
        t = np.arange(6 * SR) / SR
        tone = np.sin(2 * np.pi * 440 * t) * np.interp(t, [0, 5, 5.9, 6], [.05, .3, .3, 0]) + .1 * np.sin(2 * np.pi * 1200 * t)
        good_a, bad_a = os.path.join(d, "g.f32"), os.path.join(d, "b.f32")
        np.stack([tone, tone], 1).astype(np.float32).tofile(good_a)
        np.stack([tone, -tone], 1).astype(np.float32).tofile(bad_a)        # out of phase: vanishes in mono
        good, bad = os.path.join(d, "good.mp4"), os.path.join(d, "bad.mp4")
        vg = ("[0]scale=1080:1920,setsar=1[a];[1]scale=1080:1920,setsar=1[b];[2]scale=1080:1920,setsar=1[c];"
              "[a][b][c]concat=n=3[v]")
        ff("-y", "-f", "lavfi", "-t", "1.5", "-i", "testsrc2=s=540x960:r=24", "-f", "lavfi", "-t", "2", "-i", "mandelbrot=s=540x960:r=24",
           "-f", "lavfi", "-t", "2.5", "-i", "gradients=s=540x960:r=24:speed=0.001", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", good_a,
           "-filter_complex", vg, "-map", "[v]", "-map", "3:a", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", good)
        ff("-y", "-f", "lavfi", "-t", "6", "-i", "color=c=black:s=540x960:r=24", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", bad_a,
           "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", bad)
        g = {n: lv for lv, n, _ in check(good, "reels", out=os.path.join(d, "vg"))["res"]}
        b = {n: lv for lv, n, _ in check(bad, "reels")["res"]}
        assert g["hook: something changes in the first second"] == "PASS" and g["hook: frame 0 is not black"] == "PASS", g
        assert g["sound: survives mono"] == "PASS" and g["sound: survives a phone speaker"] == "PASS", g
        assert b["hook: something changes in the first second"] == "FAIL" and b["hook: frame 0 is not black"] == "FAIL", b
        assert b["sound: survives mono"] == "FAIL", b
        for f in ("phone-sheet.jpg", "viewer-check.md", "phone-audio.wav", "phone-preview.mp4"):
            assert os.path.getsize(os.path.join(d, "vg", f)) > 1000, f
        s = design(np.full((90, 160, 3), 128, np.uint8))
        assert s["hues"] == 0 and s["clutter"] < .01
        stripes = np.zeros((90, 160, 3), np.uint8)
        stripes[:, ::4] = 255
        assert design(stripes)["clutter"] > .2
    print("selftest ok")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("film", nargs="?")
    ap.add_argument("--where", default="reels", choices=list(WHERE))
    ap.add_argument("--cuts")
    ap.add_argument("--out")
    ap.add_argument("--selftest", action="store_true")
    o = ap.parse_args()
    if o.selftest:
        selftest()
    elif o.film:
        r = check(o.film, o.where, [float(x) for x in o.cuts.split(",")] if o.cuts else None,
                  o.out or os.path.join(os.path.dirname(os.path.abspath(o.film)), "viewer"))
        sys.exit(any(lv == "FAIL" for lv, _, _ in r["res"]))
    else:
        ap.error("give a film, or --selftest")
