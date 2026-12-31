"""Beat-cut hype reel engine: moving footage, cut on measured kicks, with motion graphics. No Remotion, no GPU.

  python beat_reel.py <cut.py> --out out/reel.mp4 [--draft] [--wide] [--only 3 7]
  python beat_reel.py --selftest

<cut.py> is plain Python next to the project folder and defines (see references/comeback-reel.md):
  BPM, DUR, AUDIO                      song tempo, seconds, mastered track
  KICKS                                measured onset times in seconds (cuts snap to one within 45 ms; else to the grid)
  SHOTS = [dict(b=beat, clips=[clip, ...], fx='whip:left rgb', mg='lines edge'), ...]   in order, the first at b=0
      clip = dict(f=file, pk=second of the hit, rect=(x,y,w,h), cx=.5, cy=.5, sp=1.0, ramp=True, gain=1, con=.5, sat=1.15)
      1 clip fills the frame; 2 or 3 clips become live split panels
      fx: flash | rgb | whip:left/right/up/down | slash | kout (burst out through the logo) | kin (clips play inside the logo) | vhs | cold | fadein
      mg: lines (speed lines) | edge (ink outline pulse) | ticks (corner brackets) | bars (side energy bars) | sweep (light sweep)
  TEXTS = [dict(b=, e=, y=, lines=[(text, size, colour)], style='slam'|'soft'|'outline'), ...]
  LOGO (optional)                      white-on-black image of the logo, used as the window mask
  LOGO_ANCHOR                          (x, y) 0..1 inside the logo's ink box, the point the camera flies through
"""
import sys, os, json, subprocess as sp, runpy, colorsys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS = 30
A = [a for a in sys.argv[1:]]
flag = lambda n: n in A
val = lambda n, d=None: A[A.index(n) + 1] if n in A else d
ACC = (255, 45, 85)

def snap(beat, bpm, kicks, tol=.045):
    """Beat position -> cut time. The ear hears the drum, not the grid, so prefer a measured onset."""
    t = beat * 60 / bpm
    near = min(kicks, key=lambda k: abs(k - t), default=None)
    return near if near is not None and abs(near - t) <= tol else t

def timemap(n, sp_, ramp):
    """Source seconds since the hit for each output frame: hit, hang in slow motion, then rush into the next cut."""
    u = np.linspace(0, 1, n) if n > 1 else np.zeros(1)
    v = np.full(n, sp_) if not ramp else sp_ * np.interp(u, [0, .12, .55, 1], [1.5, .5, .75, 1.9])
    return np.concatenate([[0], np.cumsum(v[:-1])]) / FPS

if '--selftest' in A:
    assert snap(8, 115, [4.168]) == 4.168 and abs(snap(9, 115, [4.6]) - 4.6957) < 1e-3
    m = timemap(16, 1, True); assert m[0] == 0 and (np.diff(m) > 0).all() and m[6] - m[5] < m[-1] - m[-2]
    print('ok'); sys.exit()

CUT = os.path.abspath(next(a for a in A if a.endswith('.py'))); os.chdir(os.path.dirname(CUT)); C = runpy.run_path(CUT)
D, WIDE = flag('--draft'), flag('--wide')
W, H = (1920, 1080) if WIDE else (1080, 1920)
if D: W, H = W // 2, H // 2
K = min(W, H) / 1080
SHOTS, TEXTS = C['SHOTS_WIDE' if WIDE and 'SHOTS_WIDE' in C else 'SHOTS'], C['TEXTS_WIDE' if WIDE and 'TEXTS_WIDE' in C else 'TEXTS']
N = round(C['DUR'] * FPS)
fr = lambda b: min(N, max(0, round(snap(b, C['BPM'], C['KICKS']) * FPS)))
OUT = os.path.abspath(val('--out', 'out/reel.mp4')); SEG = os.path.join(os.path.dirname(OUT), f"seg_{'w' if WIDE else 't'}{'d' if D else ''}")
FONT = C.get('FONT', 'C:/Windows/Fonts/impact.ttf')
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - .42 * np.clip(np.hypot((XX - W/2) / W, (YY - H/2) / H) - .34, 0, 1) ** 1.2)[..., None].astype(np.float32)
GRAIN = np.random.default_rng(1).normal(0, 3.2, (6, H, W, 1)).astype(np.float32)

def probe(f):
    w, h = sp.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', f], text=True).strip().strip(',').split(',')[:2]
    return int(w), int(h)

def load(c, w, h, n):
    """Every output frame of one clip, already time-ramped, with 8% overscan for the push."""
    x, y, rw, rh = c.get('rect') or (0, 0, *probe(c['f'])); ar = w / h
    cw, ch = (rh * ar, rh) if rw / rh > ar else (rw, rw / ar); z = c.get('zoom', 1); cw, ch = cw / z, ch / z
    cx = min(max(x + rw * c.get('cx', .5) - cw/2, x), x + rw - cw); cy = min(max(y + rh * c.get('cy', .5) - ch/2, y), y + rh - ch)
    ow, oh = int(w * 1.08) // 2 * 2, int(h * 1.08) // 2 * 2
    tm = timemap(n, c.get('sp', 1), c.get('ramp', True)); ss = max(0, c['pk'] - c.get('pre', .03)); src = 60
    vf = f'fps={src},crop={int(cw)//2*2}:{int(ch)//2*2}:{int(cx)}:{int(cy)},scale={ow}:{oh}:flags=lanczos,unsharp=5:5:{c.get("sharp", .5)}'
    want = np.round(tm * src).astype(int); uniq = np.unique(want)
    vf += ",select='" + '+'.join(f'eq(n,{k})' for k in uniq) + "'"      # keep only the frames we use: a tenth of the memory
    raw = sp.run(['ffmpeg', '-v', 'error', '-threads', '2', '-ss', f'{ss:.3f}', '-t', f'{tm[-1] + .3:.3f}', '-i', c['f'], '-an', '-vf', vf, '-fps_mode', 'passthrough',
                  '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=sp.PIPE, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, oh, ow, 3)
    if len(a) < len(uniq): print(f"  ! {c['f']} pk={c['pk']}: source ends early, {len(uniq) - len(a)} frame(s) would freeze", flush=True)
    return a[np.minimum(np.searchsorted(uniq, want), len(a) - 1)]

def grade(f, c):
    f = f / 255.; l = f.mean(2, keepdims=True)
    f = np.clip((l + (f - l) * c.get('sat', 1.15)) * c.get('gain', 1.04), 0, 1)
    f += c.get('con', .5) * (f * f * (3 - 2*f) - f)
    return (f * (1 - .08*(1-l)) + np.array([.018, 0, .04], np.float32) * (1-l)) * 255.

def push(q, w, h, u, out):
    z = 1 - .06 * (1-u if out else u); cw, ch = int(w*1.07*z), int(h*1.07*z); oy, ox = (q.shape[0]-ch)//2, (q.shape[1]-cw)//2
    return np.asarray(Image.fromarray(q[oy:oy+ch, ox:ox+cw]).resize((w, h), Image.BILINEAR)).astype(np.float32)

def dirblur(q, L, axis):
    if L < 2: return q
    pad = np.concatenate([np.take(q, range(L), axis)[tuple(slice(None, None, -1) if a == axis else slice(None) for a in range(3))], q], axis)
    c = np.cumsum(pad, axis, dtype=np.float64); n = q.shape[axis]
    return ((np.take(c, range(L, L+n), axis) - np.take(c, range(0, n), axis)) / L).astype(np.float32)

_logo = None
def logo(size, cx, cy, z=0):
    """Logo window mask (H,W,1) 0..1, `size` = logo width in px, centred; as z -> 1 it slides to LOGO_ANCHOR so a huge logo fills the frame."""
    global _logo
    if _logo is None:
        im = Image.open(C['LOGO']).convert('L'); im = im.crop(im.point(lambda v: 255 * (v > 110)).getbbox())
        _logo = im.resize((1600, int(1600 * im.height / im.width)), Image.LANCZOS).filter(ImageFilter.GaussianBlur(5)).point(lambda v: max(0, min(255, (v - 118) * 14)))
    s = _logo.width / size; ax, ay = (.5 + (v - .5) * min(1, z * 6) for v in C.get('LOGO_ANCHOR', (.5, .5)))   # a point deep inside the ink
    return np.asarray(_logo.transform((W, H), Image.AFFINE, (s, 0, _logo.width*ax - cx*s, 0, s, _logo.height*ay - cy*s), Image.BICUBIC)).astype(np.float32)[..., None] / 255

def poly(pts_list, blur=1.0):
    im = Image.new('L', (W, H)); d = ImageDraw.Draw(im)
    for p, a in pts_list: d.polygon(p, fill=int(a))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(blur * K))).astype(np.float32)[..., None] / 255

def over(f, m, col, a=1.0): return f * (1 - m*a) + np.array(col, np.float32) * m * a

def graphics(f, mg, j, n, seed):
    e = float(np.exp(-j / 3.0)); rng = np.random.default_rng(seed * 100 + j // 2)      # drawn on twos: hand-made, not computer-smooth
    if 'edge' in mg and e > .06:                                                        # ink outline of whatever is on screen
        g = np.asarray(Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)).convert('L').resize((W//2, H//2)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)
        gx, gy = np.abs(np.roll(g, -1, 1) - np.roll(g, 1, 1)), np.abs(np.roll(g, -1, 0) - np.roll(g, 1, 0))
        m = np.clip((gx + gy - 26) / 40, 0, 1); m = np.asarray(Image.fromarray((m*255).astype(np.uint8)).resize((W, H), Image.BILINEAR)).astype(np.float32)[..., None] / 255
        o = int(14 * K * e); f = f * (1 - .45*e); f = over(f, np.roll(m, o, 1), ACC, e); f = over(f, np.roll(m, -o, 1), (255, 255, 255), e)
    if 'lines' in mg and e > .05:                                                       # speed lines aimed at the subject
        cx, cy, R = W/2, H*.47, np.hypot(W, H) * .6; P = []
        for _ in range(46):
            t = rng.uniform(0, 2*np.pi); r0 = R * rng.uniform(.42, .8) * (1.25 - .3*e); w_ = rng.uniform(.004, .017)
            P.append(([(cx + r0*np.cos(t), cy + r0*np.sin(t)), (cx + R*1.4*np.cos(t-w_), cy + R*1.4*np.sin(t-w_)), (cx + R*1.4*np.cos(t+w_), cy + R*1.4*np.sin(t+w_))], 255))
        f = over(f, poly(P), (255, 255, 255), .85 * e)
    if 'ticks' in mg:                                                                   # corner brackets that lock on
        o = (60 + 70 * np.exp(-j/2.0)) * K; L, T = 88*K, 9*K; top, bot = (.13*H, .80*H) if H > W else (.09*H, .91*H); P = []
        for x, y, sx, sy in ((o, top-60*K+o, 1, 1), (W-o, top-60*K+o, -1, 1), (o, bot+60*K-o, 1, -1), (W-o, bot+60*K-o, -1, -1)):
            q = lambda x0, y0, x1, y1: ([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 255)
            P += [q(*sorted((x, x+sx*L))[:1], min(y, y+sy*T), max(x, x+sx*L), max(y, y+sy*T)), q(min(x, x+sx*T), min(y, y+sy*L), max(x, x+sx*T), max(y, y+sy*L))]
        f = over(f, poly(P, .5), (255, 255, 255), min(1, (n-j)/3) * .95)
    if 'bars' in mg:                                                                    # side energy bars, falling after the hit
        P = []
        for i in range(22):
            h_ = H / 22; l_ = (30 + 190 * rng.random() * (e*.9 + .1)) * K; y = i*h_
            for x0, x1 in ((0, l_), (W-l_, W)): P.append(([(x0, y+h_*.22), (x1, y+h_*.22), (x1, y+h_*.78), (x0, y+h_*.78)], 255))
        f = over(f, poly(P, .4), ACC, .9 * min(1, e + .25))
    if 'sweep' in mg:
        d = (XX + YY*.35) / (W + H*.35) - (j/max(1, n-1)) * 1.5 + .25; f = f + 120 * np.exp(-(d / .05) ** 2)[..., None]
    return f

def vhs(f, j):
    rng = np.random.default_rng(j); o = int(7*K) + 1
    f = np.stack([np.roll(f[..., 0], o, 1), f[..., 1], np.roll(f[..., 2], -o, 1)], 2)
    y0 = int(((j * 37) % 100) / 100 * H); b = int(60*K); f[y0:y0+b] = np.roll(f[y0:y0+b], int(rng.integers(-40, 40)*K), 1) + 26
    return (f * .9 + 14) * (.90 + .10 * np.sin(YY * np.pi / (2.0*K + 1)))[..., None]

def text_layer(t):
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); y = t['y'] * H; stroke = int(7*K) if t.get('style') == 'outline' else 0
    for s, size, col in t['lines']:
        size = int(size * K); ft = ImageFont.truetype(FONT, size)
        while d.textlength(s, ft) > W * (.84 if H > W else .7): size = int(size * .96); ft = ImageFont.truetype(FONT, size)
        kw = dict(fill=(0, 0, 0, 0), stroke_width=stroke, stroke_fill=col) if stroke else dict(fill=col)
        d.text((W * t.get('x', .5), y), s, font=ft, anchor='mt', **kw); y += size * 1.16
    a = im.getchannel('A'); sh = Image.new('RGBA', (W, H)); sh.putalpha(a.filter(ImageFilter.GaussianBlur(24*K)).point(lambda v: min(255, int(v * 1.1))))
    im = Image.alpha_composite(sh, im); k = .1 if t.get('style') != 'soft' else 0; mid = (t['y']*H + y) / 2
    return im.transform(im.size, Image.AFFINE, (1, k, -k*mid, 0, 1, 0), Image.BICUBIC), mid

def draw_text(f, t, im, mid, v, left):
    soft = t.get('style') == 'soft'
    sc = 1 + (.0012 * v if soft else .34 * np.exp(-v/1.4) * np.cos(v*.9) + .0015 * v)        # keeps drifting: text is never frozen either
    al = min(1, (v+1) / (8 if soft and fr(t['b']) else 2)) * min(1, left / 3)
    im = im.transform((W, H), Image.AFFINE, (1/sc, 0, W/2*(1-1/sc), 0, 1/sc, mid*(1-1/sc)), Image.BILINEAR); a = np.asarray(im).astype(np.float32)
    rgb, m = a[..., :3], a[..., 3:] / 255 * al
    o = int(20 * K * np.exp(-v/1.6)) if not soft else 0
    if o: f = over(f, np.roll(m, o, 1), (0, 229, 255), .8); f = over(f, np.roll(m, -o, 1), ACC, .8)
    return f * (1-m) + rgb * m

def panels(k):
    """Split layouts with a slanted gap. Returns [(x, y, w, h)], tall stacks rows, wide stacks columns."""
    return [(0, H*i//k, W, H*(i+1)//k - H*i//k) if H > W else (W*i//k, 0, W*(i+1)//k - W*i//k, H) for i in range(k)]

def render(i):
    s = SHOTS[i]; a = fr(s['b']); b = fr(SHOTS[i+1]['b']) if i+1 < len(SHOTS) else N; n = b - a; assert n > 0, s
    fx = {p.split(':')[0]: (p.split(':') + [''])[1] for p in s.get('fx', '').split()}; mg = s.get('mg', '').split(); cl = s['clips']
    inside = 'kin' in fx; P = [(0, 0, W, H)] if inside or len(cl) == 1 else panels(len(cl))
    if inside:                                                                            # several clips in turn, all playing inside the logo
        k = len(cl); lens = [n*(q+1)//k - n*q//k for q in range(k)]; src = [np.concatenate([load(c, W, H, m) for c, m in zip(cl, lens)])]; who = sum([[q]*m for q, m in enumerate(lens)], [])
    else: src = [load(c, w, h, n) for c, (_, _, w, h) in zip(cl, P)]
    T = [(t, fr(t['b']), fr(t['e']) if t['e'] < 900 else N) for t in TEXTS]; T = [(t, x, y, *text_layer(t)) for t, x, y in T if x < b and y > a]
    out = os.path.join(SEG, f'{i:03}.mp4')
    p = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-threads', '2', '-c:v', 'libx264',
                  '-preset', 'veryfast', '-crf', '20' if D else '16', '-pix_fmt', 'yuv420p', '-video_track_timescale', '15360', out], stdin=sp.PIPE)
    for j in range(n):
        u = j / max(1, n-1); e = float(np.exp(-j / 2.2)); f = np.zeros((H, W, 3), np.float32)
        for q, (x, y, w, h) in enumerate(P):
            c = cl[who[j]] if inside else cl[q]; g = grade(push(src[q][j], w, h, u, (i + q) % 2), c)
            if len(P) > 1:                                                                # panels slide in one after another
                off = int(.45 * (1 - min(1, (j + 1 - q) / 4) if j >= q else 1) * (w if H > w else h)) * (1 if q % 2 else -1); ax = 1 if H > W else 0; g = np.roll(g, off, ax) if off else g
                if off: k = [slice(None)] * 2; k[ax] = slice(0, off) if off > 0 else slice(off, None); g[tuple(k)] = 5      # slide in from outside, no wrap-around
            f[y:y+h, x:x+w] = g
        if len(P) > 1:
            L = [([(0, y-7*K+s_), (W, y-7*K-s_), (W, y+7*K-s_), (0, y+7*K+s_)], 255) for _, y, _, _ in P[1:] for s_ in (18*K,)] if H > W else \
                [([(x-7*K+s_, 0), (x+7*K+s_, 0), (x+7*K-s_, H), (x-7*K-s_, H)], 255) for x, _, _, _ in P[1:] for s_ in (18*K,)]
            f = over(f, poly(L, .6), (255, 255, 255))
        if 'cold' in fx: l = f.mean(2, keepdims=True); f = (l + (f-l)*.12) * .84 * np.array([.96, .98, 1.06], np.float32)
        if 'vhs' in fx: f = vhs(f, a + j)
        if 'whip' in fx and j < 4: f = dirblur(f, int((.34, .18, .08, .03)[j] * W), 1 if fx['whip'] in ('left', 'right', '') else 0)
        if 'rgb' in fx and int(24*K*e): o = int(24*K*e); f = np.stack([np.roll(f[..., 0], o, 1), f[..., 1], np.roll(f[..., 2], -o, 1)], 2)
        f = f * VIG
        if 'whip' in fx and n - j <= 2 and i+1 < len(SHOTS): f = dirblur(f, int((.16, .06)[n-j-1] * W), 1)   # leave as fast as it came
        f = graphics(f, mg, j, n, i)
        if 'kout' in fx and j < 11:                                                       # burst out through the logo
            z = (j / 10) ** 2.6; m = logo(W * .62 * (1 + 34*z) if H > W else H * .7 * (1 + 40*z), W/2, H*.47, z); rim = logo(W * .66 * (1 + 34*z) if H > W else H * .74 * (1 + 40*z), W/2, H*.47, z)
            f = over(np.full_like(f, 5) , rim, (255, 255, 255)) * (1-m) + (f * (.55 + .45*z) + 255 * (.45 - .45*z)) * m
        if inside:                                                                        # footage collapses into the logo, then keeps playing in it
            z = max(0, 1 - j/9) ** 2.6; size = (W * .80 if H > W else H * .74) * (1 + 30*z) * (1 + .05*u); m = logo(size, W/2, H*.42, z); rim = logo(size * 1.035, W/2, H*.42, z)
            f = over(np.full_like(f, 6), rim, (255, 255, 255), .95) * (1-m) + np.clip(f * 1.3 + 14, 0, 255) * m
        if 'slash' in fx and j < 5:                                                       # blade across the frame hides the cut
            t_ = (j + .6) / 4.4; c0 = -H*.35 + t_ * (W + H*.7); w_ = W * (.34 - .06*j)
            for dx, col in ((w_*.75, ACC), (0, (255, 255, 255))): f = over(f, poly([([(c0-dx+H*.35, 0), (c0-dx+w_+H*.35, 0), (c0-dx+w_*.4-H*.35, H), (c0-dx-w_*.6-H*.35, H)], 255)], 2), col)
        if 'flash' in fx: f = f + (255 - f) * e * .8
        if 'fadein' in fx: f = f * min(1, j / 14)
        f = f + GRAIN[(a+j) % 6]
        for t, ta, tb, im, mid in T:
            if ta <= a+j < tb: f = draw_text(f, t, im, mid, a+j-ta, tb-a-j if tb < N else 9)
        p.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); assert p.wait() == 0; return i, n

if __name__ == '__main__':
    os.makedirs(SEG, exist_ok=True); B = [s['b'] for s in SHOTS]; assert B[0] == 0 and B == sorted(set(B)), 'shots must start at 0 and be in order'
    used = {}
    for i, s in enumerate(SHOTS):
        for c in s['clips']:
            for (i2, p2) in used.get(c['f'], []):
                if abs(p2 - c['pk']) < 1.0: print(f"  ! repeat: shots {i2} and {i} use {os.path.basename(c['f'])} near {c['pk']}")
            used.setdefault(c['f'], []).append((i, c['pk']))
    only = [int(x) for x in A[A.index('--only')+1:] if x.isdigit()] if flag('--only') else range(len(SHOTS))
    with ProcessPoolExecutor(int(val('--jobs', 7))) as ex: tot = sum(n for _, n in ex.map(render, only))
    print(len(SHOTS), 'shots,', sum(len(s['clips']) for s in SHOTS), 'clips,', len(used), 'source files')
    l = os.path.join(SEG, 'l.txt'); open(l, 'w').write(''.join(f"file '{i:03}.mp4'\n" for i in range(len(SHOTS))))
    sp.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', l, '-i', C['AUDIO'], '-map', '0:v', '-map', '1:a', '-c', 'copy', '-movflags', '+faststart', OUT], check=True); print(OUT)
