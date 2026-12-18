"""Cut a talking-head video with the same edit as its voice track, so picture and voice stay in sync.

python cut_video.py <video> <timemap.json> <out.mp4> [--crop W:H:X:Y] [--scale W:H] [--fps 30]
timemap.json comes from edit_voice.py ([orig_start, orig_end, new_start] per kept segment). Each segment becomes
a jump cut; --crop removes letterboxing (find it with ffmpeg cropdetect), --scale upsizes with lanczos + a light
unsharp. Output is silent (the mastered voice.wav is the sound) and constant frame rate.
"""
import argparse, json, subprocess

ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("timemap"); ap.add_argument("out")
ap.add_argument("--crop"); ap.add_argument("--scale"); ap.add_argument("--fps", type=int, default=30)
a = ap.parse_args()
segs = json.load(open(a.timemap))
pre = [f"crop={a.crop}"] if a.crop else []
if a.scale:
    pre += [f"scale={a.scale.replace(':', ':')}:flags=lanczos", "unsharp=5:5:0.6"]
pre += [f"fps={a.fps}", "setsar=1"]
parts = [f"[0:v]trim=start={s:.4f}:end={e:.4f},setpts=PTS-STARTPTS,{','.join(pre)}[v{i}]" for i, (s, e, _) in enumerate(segs)]
graph = ";".join(parts) + ";" + "".join(f"[v{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=0[out]"
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", a.video, "-filter_complex", graph, "-map", "[out]", "-an",
                "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-g", "15", "-pix_fmt", "yuv420p", a.out], check=True)
out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.out], capture_output=True, text=True).stdout.strip()
want = segs[-1][2] + segs[-1][1] - segs[-1][0]
print(f"{len(segs)} segments -> {out}s (voice edit {want:.2f}s)")
