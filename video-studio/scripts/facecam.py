"""Face-cam tools: make a webcam look like a DSLR, or put the person in costume for a story scene. Guide: references/face-cam.md

    python facecam.py clean   in.mp4 work/shot --start 12 --dur 5     -> shot_c.mp4 (cleaned) + shot_a.mp4 (matte). NVIDIA GPU
    python facecam.py dslr    work/shot out.mp4                       -> graded clip, no cut-out edge anywhere
    python facecam.py track   work/shot                               -> shot_track.json (head + shoulders). Needs mediapipe
    python facecam.py costume work/shot work/cos --hat --cloth 15,99,117 -> PNGs with alpha, T-shirt recoloured into a kurta

Everything is 1920x1080 at 30 fps, silent: frame k of a shot is original picture time start + k/30. Add sound afterwards; `clean`
prints how late the audio stream starts in the file, which shifts every time you read from an extracted wav.
clean needs torch, spandrel, ComfyUI's code, and two model files: --comfy, --matte, --upscale, or the environment variables
FACECAM_COMFY, FACECAM_MATTE (birefnet.safetensors), FACECAM_UPSCALE (RealESRGAN_x2.pth). dslr and costume need opencv + numpy, CPU only.
"""
import argparse, json, os, subprocess as sp, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
W, H, FPS = 1920, 1080, 30
BT709 = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709']


def st(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def pipe_in(cmd, pix, ch):
    d = sp.Popen(['ffmpeg', '-v', 'error', *cmd, '-f', 'rawvideo', '-pix_fmt', pix, '-'], stdout=sp.PIPE); size = W * H * ch
    while len(b := d.stdout.read(size)) == size: yield np.frombuffer(b, np.uint8).reshape(H, W, ch)
    if d.wait(): sys.exit('ffmpeg could not read the video')


def pipe_out(path, pix, extra): return sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', pix, '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', *extra, path], stdin=sp.PIPE)


def read(prefix): return [list(pipe_in(['-i', f'{prefix}_{k}.mp4'], p, c)) for k, p, c in (('c', 'bgr24', 3), ('a', 'gray', 1))]


def clean(A):
    need = {k: getattr(A, k) or os.environ.get('FACECAM_' + k.upper()) for k in ('comfy', 'matte', 'upscale')}
    for k, v in need.items():
        if not v or not os.path.exists(v): sys.exit(f'clean needs --{k} (or FACECAM_{k.upper()}): {v or "not set"}')
    sys.argv = sys.argv[:1]; sys.path.insert(0, need['comfy'])
    import torch
    from comfy.bg_removal_model import load
    from spandrel import ModelLoader
    F = torch.nn.functional; bg = load(need['matte']).model.cuda(); up = ModelLoader().load_from_file(need['upscale']).model.cuda().half().eval()
    M, S = (torch.tensor(v, device='cuda').view(1, 3, 1, 1) for v in ([.485, .456, .406], [.229, .224, .225])); n = round(A.dur * FPS)
    os.makedirs(os.path.dirname(os.path.abspath(A.out)), exist_ok=True)
    e1 = pipe_out(A.out + '_c.mp4', 'rgb24', ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '11', '-pix_fmt', 'yuv444p', '-vf', 'scale=out_color_matrix=bt709', *BT709])
    e2 = pipe_out(A.out + '_a.mp4', 'gray', ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '8', '-pix_fmt', 'gray']); got = 0
    vf = f"fps={FPS}:start_time=0,trim=start={A.start - .001:.4f},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"       # absolute timestamps: webcams record a variable frame rate
    with torch.inference_mode():
        for fr in pipe_in(['-ss', str(max(0, A.start - 1)), '-copyts', '-i', A.video, '-vf', vf, '-frames:v', str(n)], 'rgb24', 3):
            x = torch.from_numpy(fr.copy()).cuda().permute(2, 0, 1)[None].float() / 255
            with torch.autocast('cuda', torch.float16): m = bg(pixel_values=(F.interpolate(x, size=(768, 768), mode='bicubic', antialias=True) - M) / S)
            m = F.interpolate(m.float(), size=(H, W), mode='bicubic').sigmoid(); sm = F.max_pool2d(m, 8)[0, 0] > .1; ys, xs = torch.where(sm.any(1))[0], torch.where(sm.any(0))[0]; o = x.clone()
            if len(ys):         # restore only the person: shrink (drops the noise), then the 2x model rebuilds detail. The 40 px grid keeps tile sizes few
                y0, x0 = (max(0, int(v[0]) * 8 - 40) // 40 * 40 for v in (ys, xs)); y1, x1 = (min(q, (int(v[-1]) * 8 + 88) // 40 * 40) for v, q in ((ys, H), (xs, W))); c = x[..., y0:y1, x0:x1]; h, w = c.shape[-2:]
                o[..., y0:y1, x0:x1] = F.interpolate(up(F.interpolate(c, size=(h * 2 // 5, w * 2 // 5), mode='area').half()).float(), size=(h, w), mode='bicubic').clamp(0, 1)
            for e, t in ((e1, o[0].permute(1, 2, 0)), (e2, m[0, 0])): e.stdin.write((t * 255 + .5).clamp(0, 255).byte().cpu().numpy().tobytes())
            got += 1
    for e in (e1, e2): e.stdin.close(); e.wait()
    a = sp.run(['ffprobe', '-v', 'error', '-select_streams', 'a:0', '-show_entries', 'stream=start_time', '-of', 'csv=p=0', A.video], capture_output=True, text=True).stdout.strip().strip(',')
    print(f'{got} of {n} frames | audio stream starts at {a or "n/a"} s'); sys.exit(got != n)


def dslr(A):
    import cv2; cv2.setNumThreads(2); X, M = read(A.prefix); n = len(X); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); xx = xx[..., None] / W; yy = yy[..., None] / H
    g = lambda x, r: cv2.GaussianBlur(x, (0, 0), r).reshape(x.shape[0], x.shape[1], -1)
    def one(i):
        x = X[i].astype(np.float32) / 255; m = np.maximum.reduce([M[j][..., 0] for j in range(max(0, i - 1), min(n, i + 2))])       # neighbours too: a moving hand never dips into the soft zone
        d = cv2.distanceTransform((m < 12).astype(np.uint8), cv2.DIST_L2, 5)[..., None]; far = st(14, 75, d); hard = (d <= 3).astype(np.float32); small = lambda v: cv2.resize(v, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        s, w = small(x * (1 - hard)), small(1 - hard)[..., None]; soft = cv2.resize(g(s, 3.2) / np.maximum(g(w, 3.2), 1e-3), (W, H), interpolation=cv2.INTER_CUBIC); x = x * (1 - far) + soft * far
        inside = g(cv2.erode(M[i][..., 0], np.ones((9, 9))).astype(np.float32) / 255, 5); dn = cv2.bilateralFilter(x, 7, .04, 5)
        x = x + inside * ((dn - x) + .55 * (dn - g(dn, 2)) + .10 * (dn - g(dn, 30)))                                                # detail fades out before the edge
        x = np.clip(x * np.array([.985, .985, 1], np.float32), 0, 1) ** A.gamma; x = .8 * x + .2 * (3 * x * x - 2 * x ** 3); y = x.mean(2, keepdims=True); x = y + (x - y) * 1.10     # ONE curve for everything
        x = x * (1.03 - A.falloff * np.clip(np.hypot((xx - .5) * 1.05, (yy - .42) * .8) - .16, 0, 1) / .5)
        return (np.clip(x, 0, 1) * 255 + np.random.default_rng(i).normal(0, .8, (H, W, 1))).clip(0, 255).astype(np.uint8)
    p = pipe_out(A.out, 'bgr24', ['-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-crf', '15', '-pix_fmt', 'yuv420p', *BT709])
    with ThreadPoolExecutor(6) as ex:
        for y in ex.map(one, range(n)): p.stdin.write(y.tobytes())
    p.stdin.close(); p.wait(); print(n, 'frames ->', A.out)


def track(A):
    import mediapipe as mp
    F = mp.solutions.face_mesh.FaceMesh(max_num_faces=1, refine_landmarks=True, min_detection_confidence=.3, min_tracking_confidence=.3); P = mp.solutions.pose.Pose(model_complexity=1); R = []
    for im in pipe_in(['-i', A.prefix + '_c.mp4'], 'rgb24', 3):
        f, p = F.process(im).multi_face_landmarks, P.process(im).pose_landmarks; last = R[-1] if R else None
        R.append({'f': {j: [getattr(f[0].landmark[j], a) * s for a, s in (('x', W), ('y', H), ('z', W))] for j in (1, 10, 33, 152, 234, 263, 454)} if f else last and last['f'],
                  'p': {j: [p.landmark[j].x * W, p.landmark[j].y * H] for j in (11, 12)} if p else last and last['p'], 'held': not (f and p)})
    held = sum(r['held'] for r in R)
    if not R or not R[0]['f'] or not R[0]['p']: sys.exit('no face or shoulders in the first frame: start the shot a little later')
    json.dump(R, open(A.prefix + '_track.json', 'w')); print(f'{len(R)} frames, {held} without a detection (previous position kept)')


def costume(A):
    import cv2; cv2.setNumThreads(2); X, M = read(A.prefix); T = json.load(open(A.prefix + '_track.json')); n = len(X); assert len(T) == n, 'track does not match the shot'; os.makedirs(A.out, exist_ok=True)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); cloth, trim = (np.array([int(v) / 255 for v in c.split(',')][::-1], np.float32) for c in (A.cloth, A.trim))
    nk = np.array([np.mean([r['p']['11'], r['p']['12']], 0) for r in T]); K = np.hanning(9)[1:-1]; K /= K.sum(); nk = np.stack([np.convolve(np.pad(nk[:, k], 3, 'edge'), K, 'valid') for k in (0, 1)], 1)
    u = float(np.median([np.hypot(*(np.array(r['f']['454']) - r['f']['234'])[:2]) for r in T])) / 255; lab = lambda c: cv2.cvtColor(cv2.bilateralFilter(c, 7, .08, 5), cv2.COLOR_BGR2LAB)[..., 1:]
    sk, ga = [], []         # learn this person's skin and shirt colours (a*, b*) from the shot itself
    for i in range(0, n, max(1, n // 8)):
        L = lab(X[i].astype(np.float32) / 255); a = M[i][..., 0] > 240; fx, fy = T[i]['f']['1'][:2]
        for box, out in (((fx - 60 * u, fy - 25 * u, fx + 60 * u, fy + 20 * u), sk), ((nk[i][0] - 150 * u, nk[i][1] + 110 * u, nk[i][0] + 150 * u, nk[i][1] + 230 * u), ga)):
            x0, y0, x1, y1 = (int(max(0, v)) for v in box); z = L[y0:y1, x0:x1][a[y0:y1, x0:x1]]
            if len(z): out.append(np.median(z, 0))
    if not sk or not ga: sys.exit('the shirt or the face is out of shot')
    sk, ga = np.median(sk, 0), np.median(ga, 0); D = float(np.hypot(*(sk - ga))); print('skin', sk.round(1), 'shirt', ga.round(1), 'apart', round(D, 1))
    if D < 9: sys.exit('shirt and skin colours are too close to separate: film in a different shirt')
    def one(i):
        x = X[i].astype(np.float32) / 255; a = M[i][..., 0].astype(np.float32) / 255; q = (W // 8, H // 8); b = (cv2.resize(1 - a, q, interpolation=cv2.INTER_AREA) > .98).astype(np.float32)[..., None]
        wall = cv2.resize(cv2.GaussianBlur(cv2.resize(x, q, interpolation=cv2.INTER_AREA) * b, (0, 0), 6) / np.maximum(cv2.GaussianBlur(b, (0, 0), 6)[..., None], 1e-3), (W, H)); a = st(.08, .94, a)
        c = np.clip((x - (1 - a[..., None]) * wall) / np.maximum(a[..., None], .12), 0, 1); s = cv2.cvtColor(c, cv2.COLOR_BGR2HSV)[..., 1]                  # take the old wall out of soft edges
        L = lab(c); z = (np.hypot(*np.moveaxis(L - sk, 2, 0)) - np.hypot(*np.moveaxis(L - ga, 2, 0))) / D; chin = T[i]['f']['152'][1]; x0, y0 = nk[i]
        m = st(-.08, .22, z) * (yy > chin - 60 * u) * (abs(xx - x0) < 700 * u); k = lambda v: np.ones((v, v)); m = cv2.morphologyEx(cv2.morphologyEx(m.astype(np.float32), cv2.MORPH_CLOSE, k(17)), cv2.MORPH_OPEN, k(7)); m = cv2.GaussianBlur(m, (0, 0), 1.6)[..., None]
        y = c.mean(2); on = (m[..., 0] > .9) & (a > .9); y = y / max(1e-3, np.median(y[on]) if on.any() else 1); new = cloth * (np.clip(y, 0, 1.7) ** 2.1 * (1 + .05 * np.sin(xx * 1.3) * np.sin(yy * 1.3)))[..., None]       # the real folds, a new colour
        skin = ((z < -.12) & (s > .14) & (a > .6) & (abs(xx - x0) < 170 * u) & (yy < y0 + 95 * u) & (yy > chin)).astype(np.uint8); skin = cv2.morphologyEx(skin, cv2.MORPH_OPEN, k(7)); _, cc = cv2.connectedComponents(skin); under = cc[int(chin):int(chin + 60 * u) + 1, int(max(0, x0 - 60 * u)):int(x0 + 60 * u)]; under = under[under > 0]
        skin = (cc == np.bincount(under).argmax()).astype(np.uint8) if len(under) else skin * 0; d = cv2.distanceTransform(1 - skin, cv2.DIST_L2, 5) / u if skin.any() else np.full((H, W), 999, np.float32)
        r = np.where(skin.any(1))[0]; ny = r.max() if len(r) else y0 + 40 * u; bx, by = (xx - x0) / u, (yy - ny) / u
        band = st(1, 4, d) * (1 - st(27, 31, d)) * (abs(bx) < 230) * (yy < y0 + 190 * u); pl = (1 - st(24, 28, abs(bx))) * (by > 4) * (by < 290); t = np.maximum(band, pl)[..., None]
        pat = np.where(pl > band, .75 + .3 * np.cos(by * .23) * np.cos(bx * .23), .72 + .28 * np.sin(d * .62) + .22 * np.sin(bx * .33) * np.sin(by * .33)); new = new * (1 - t) + trim * (np.clip(pat, .35, 1.25) * np.clip(y, .3, 1.8))[..., None] * t
        bt = np.maximum.reduce([1 - st(6.5, 9, np.hypot(bx, by - 38 - v * 56)) for v in range(5)])[..., None]; new = new * (1 - bt) + np.array([.80, .92, .98], np.float32) * bt
        c = c * (1 - m) + new * m; c = np.clip(c ** 1.25 * np.array([1 - .20 * A.warm, 1 - .02 * A.warm, 1 + .14 * A.warm], np.float32), 0, 1)
        if A.hat:            # hair above the forehead would poke out over a hat when the head bows
            tp, ch = np.array(T[i]['f']['10'][:2]), np.array(T[i]['f']['152'][:2]); v = (tp - ch) / np.linalg.norm(tp - ch); hx, hy = xx - tp[0], yy - tp[1]; a = a * (1 - st(.22, .32, (hx * v[0] + hy * v[1]) / (255 * u)) * (abs(hx * v[1] - hy * v[0]) < 190 * u))
        cv2.imwrite(f'{A.out}/{i:04d}.png', (np.dstack([c, a]) * 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 2])
    with ThreadPoolExecutor(6) as ex: list(ex.map(one, range(n)))
    print(n, 'frames ->', A.out)


if __name__ == '__main__':
    P = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); S = P.add_subparsers(dest='cmd', required=True)
    p = S.add_parser('clean'); p.add_argument('video'); p.add_argument('out'); p.add_argument('--start', type=float, default=0); p.add_argument('--dur', type=float, required=True); [p.add_argument('--' + k) for k in ('comfy', 'matte', 'upscale')]
    p = S.add_parser('dslr'); p.add_argument('prefix'); p.add_argument('out'); p.add_argument('--gamma', type=float, default=1.07, help='higher = darker, moodier wall'); p.add_argument('--falloff', type=float, default=.13, help='how much the corners darken')
    p = S.add_parser('track'); p.add_argument('prefix')
    p = S.add_parser('costume'); p.add_argument('prefix'); p.add_argument('out'); p.add_argument('--cloth', default='15,99,117', help='R,G,B'); p.add_argument('--trim', default='224,143,43', help='R,G,B'); p.add_argument('--warm', type=float, default=1, help='1 = sunset light, 0 = neutral'); p.add_argument('--hat', action='store_true', help='hide the top hair: use when a pagdi or hat goes on')
    A = P.parse_args(); globals()[A.cmd](A)
