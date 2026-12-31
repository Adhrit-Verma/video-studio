"""Scout hours of the user's own YouTube videos in seconds, then pull only the moments you want in full quality.

  python yt_scout.py sheets <video-id-or-url> --out scout [--from 600 --to 1800]   timestamped thumbnail sheets (from YouTube's storyboards)
  python yt_scout.py grab   <video-id-or-url> 612.5 8 --out clips/name.mp4         best-quality video-only piece: start, seconds

Needs yt-dlp + Node (`pip install -U yt-dlp`). Only for footage the user owns or may use. Check: python yt_scout.py --selftest
"""
import argparse, io, json, math, os, subprocess as sp, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont

YT = [sys.executable, '-m', 'yt_dlp', '--js-runtimes', 'node', '--no-warnings']
url = lambda v: v if v.startswith('http') else f'https://www.youtube.com/watch?v={v}'
stamp = lambda s: f'{int(s)//3600}:{int(s)//60%60:02}:{int(s)%60:02}'

def tiles(n_frag, cols, rows, frag_dur, t0, t1):
    """(fragment, column, row, time) for every thumbnail between t0 and t1."""
    step = frag_dur / (cols * rows)
    return [(f, i % cols, i // cols, f * frag_dur + i * step) for f in range(n_frag) for i in range(cols * rows)
            if t0 <= f * frag_dur + i * step <= t1]

def sheets(a):
    info = json.loads(sp.run(YT + ['-J', url(a.video)], capture_output=True, text=True, encoding='utf-8', check=True).stdout)
    sb = max((f for f in info['formats'] if f['format_id'].startswith('sb')), key=lambda f: f['width'] * f['height'])
    fr = sb['fragments']; dur = info['duration']; fd = fr[0]['duration']; w, h, c, r = (sb[k] for k in ('width', 'height', 'columns', 'rows'))
    want = tiles(len(fr), c, r, fd, a.t0, min(a.t1, dur - 1))
    keep = want[::max(1, math.ceil(len(want) / a.max))]
    get = lambda i: (i, Image.open(io.BytesIO(urllib.request.urlopen(fr[i]['url'], timeout=30).read())).convert('RGB'))
    with ThreadPoolExecutor(8) as ex: img = dict(ex.map(get, sorted({k[0] for k in keep})))
    os.makedirs(a.out, exist_ok=True); per_row = 1500 // w; per = per_row * (1500 // (h + 12)); font = ImageFont.load_default(11)
    print(f"{info['title']} | {stamp(dur)} | {len(keep)} thumbs, one every {(keep[1][3]-keep[0][3]) if len(keep) > 1 else 0:.0f} s")
    for s in range(0, len(keep), per):
        part = keep[s:s + per]; im = Image.new('RGB', (per_row * w, math.ceil(len(part) / per_row) * (h + 12))); d = ImageDraw.Draw(im)
        for n, (f, x, y, t) in enumerate(part):
            X, Y = n % per_row * w, n // per_row * (h + 12)
            im.paste(img[f].crop((x * w, y * h, x * w + w, y * h + h)), (X, Y)); d.text((X + 2, Y + h), stamp(t), fill='yellow', font=font)
        p = os.path.join(a.out, f"{info['id']}_{s // per}.jpg"); im.save(p, quality=88); print(p)

def grab(a):
    os.makedirs(os.path.dirname(a.out) or '.', exist_ok=True)
    sp.run(YT + ['-q', '--force-overwrites', '-f', 'bv*[height<=1920][ext=mp4]/bv*', '--download-sections', f'*{a.start}-{a.start + a.secs}', '-o', a.out, url(a.video)], check=True)
    print(a.out, sp.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate,duration', '-of', 'csv=p=0', a.out], text=True).strip())

if __name__ == '__main__':
    if '--selftest' in sys.argv:
        t = tiles(3, 5, 5, 250, 240, 270); assert [x[3] for x in t] == [240, 250, 260, 270] and t[1][:3] == (1, 0, 0); print('ok'); sys.exit()
    p = argparse.ArgumentParser(); s = p.add_subparsers(dest='cmd', required=True)
    q = s.add_parser('sheets'); q.add_argument('video'); q.add_argument('--out', default='scout'); q.add_argument('--from', dest='t0', type=float, default=0)
    q.add_argument('--to', dest='t1', type=float, default=1e9); q.add_argument('--max', type=int, default=300); q.set_defaults(f=sheets)
    q = s.add_parser('grab'); q.add_argument('video'); q.add_argument('start', type=float); q.add_argument('secs', type=float); q.add_argument('--out', required=True); q.set_defaults(f=grab)
    a = p.parse_args(); a.f(a)
