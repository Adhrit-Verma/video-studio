"""Generate free neural narration WAVs + exact timeline.json (edge-tts with Windows SAPI fallback).

CLI usage:
    python tts_vo.py --beats beats.json --out out/vo --timeline timeline.json
    python tts_vo.py --beats beats.json --out out/vo --timeline timeline.json --voice en-US-AndrewNeural --rate "+6%" --tail 0.85

beats.json format:
    [
      {"id": "hook", "text": "Spoken line.", "caption": "Optional <em>styled</em> caption", "pre_pad": 0.25, "post_pad": 0.30},
      ...
    ]

Also importable from Python build scripts:
    from tts_vo import synthesize_beats
"""
from __future__ import annotations

import argparse
import asyncio
import json
import subprocess
import wave
from pathlib import Path
from typing import Any, Dict, List

import numpy as np


def _wav_duration(path: Path) -> float:
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / float(w.getframerate())


def _trim_silence(wav_in: Path, wav_out: Path, thresh: float = 0.012, keep_pad: float = 0.04) -> float:
    """Trim excessive leading/trailing silence gently so beat pacing stays crisp."""
    with wave.open(str(wav_in), "rb") as w:
        sr = w.getframerate()
        ch = w.getnchannels()
        sw = w.getsampwidth()
        raw = w.readframes(w.getnframes())
    if sw != 2:
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(wav_in), "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(wav_out)],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        return _wav_duration(wav_out)

    data = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if ch > 1:
        data = data.reshape(-1, ch).mean(axis=1)

    mask = np.abs(data) > thresh
    if np.any(mask):
        idx = np.where(mask)[0]
        pad = int(keep_pad * sr)
        start = max(0, int(idx[0]) - pad)
        end = min(len(data), int(idx[-1]) + pad)
        data = data[start:end]

    fade = min(int(0.008 * sr), len(data) // 4)
    if fade > 0:
        data[:fade] *= np.linspace(0.0, 1.0, fade)
        data[-fade:] *= np.linspace(1.0, 0.0, fade)

    pcm = np.clip(data * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(wav_out), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())
    return len(pcm) / float(sr)


async def _edge_tts_to_mp3(text: str, mp3_path: Path, voice: str, rate: str) -> None:
    import edge_tts
    communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate)
    await communicate.save(str(mp3_path))


def _sapi_fallback_wav(text: str, wav_path: Path, rate_int: int = 1) -> None:
    """Offline Windows System.Speech fallback when edge-tts is unavailable."""
    safe_text = text.replace("'", "''")
    safe_path = str(wav_path).replace("'", "''")
    ps = (
        "Add-Type -AssemblyName System.Speech; "
        "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
        f"$s.Rate = {rate_int}; "
        f"$s.SetOutputToWaveFile('{safe_path}'); "
        f"$s.Speak('{safe_text}'); "
        "$s.Dispose()"
    )
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True)


def synthesize_beats(
    beats: List[Dict[str, Any]],
    out_dir: str | Path,
    timeline_path: str | Path,
    voice: str = "en-US-AndrewNeural",
    rate: str = "+6%",
    tail_pad: float = 0.85,
) -> Dict[str, Any]:
    """Synthesize each narration beat to trimmed 48 kHz mono WAV and write timeline.json."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    timeline_path = Path(timeline_path)

    cursor = 0.0
    tl_beats = []
    engine_used = "edge-tts"

    for beat in beats:
        bid = beat["id"]
        text = beat["text"].strip()
        pre_pad = float(beat.get("pre_pad", 0.25))
        post_pad = float(beat.get("post_pad", 0.30))

        mp3_tmp = out_dir / f"vo_{bid}.mp3"
        raw_wav = out_dir / f"vo_{bid}_raw.wav"
        clean_wav = out_dir / f"vo_{bid}.wav"

        try:
            asyncio.run(_edge_tts_to_mp3(text, mp3_tmp, voice=voice, rate=rate))
            subprocess.run(
                ["ffmpeg", "-y", "-i", str(mp3_tmp), "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(raw_wav)],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            if mp3_tmp.exists():
                mp3_tmp.unlink()
        except Exception as exc:
            engine_used = f"sapi-fallback ({exc})"
            print(f"[tts] edge-tts failed for '{bid}' ({exc}); using Windows SAPI fallback.")
            sapi_tmp = out_dir / f"vo_{bid}_sapi.wav"
            _sapi_fallback_wav(text, sapi_tmp, rate_int=1)
            subprocess.run(
                ["ffmpeg", "-y", "-i", str(sapi_tmp), "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(raw_wav)],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            if sapi_tmp.exists():
                sapi_tmp.unlink()

        dur = _trim_silence(raw_wav, clean_wav)
        if raw_wav.exists():
            raw_wav.unlink()

        start = cursor
        speech_start = cursor + pre_pad
        speech_end = speech_start + dur
        end = speech_end + post_pad
        cursor = end

        tl_beats.append({
            "id": bid,
            "text": text,
            "caption": beat.get("caption", text),
            "start": round(start, 4),
            "speech_start": round(speech_start, 4),
            "speech_end": round(speech_end, 4),
            "end": round(end, 4),
            "duration": round(dur, 4),
            "wav_path": str(clean_wav.resolve()),
        })
        print(f"[tts] {bid}: {speech_start:.2f}s -> {speech_end:.2f}s ({dur:.2f}s)")

    total_duration = round(cursor + tail_pad, 4)
    timeline = {
        "engine": engine_used,
        "voice": voice,
        "rate": rate,
        "total_duration": total_duration,
        "beats": tl_beats,
    }
    timeline_path.parent.mkdir(parents=True, exist_ok=True)
    base = timeline_path.parent.resolve()  # the saved file holds relative paths; the returned dict keeps absolute ones
    rel = lambda w: Path(w).relative_to(base).as_posix() if Path(w).is_relative_to(base) else w
    saved = {**timeline, "beats": [{**b, "wav_path": rel(b["wav_path"])} for b in tl_beats]}
    timeline_path.write_text(json.dumps(saved, indent=2), encoding="utf-8")
    print(f"[tts] Wrote timeline: {timeline_path} (total {total_duration:.2f}s)")
    return timeline


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate neural VO WAVs + timeline.json via edge-tts (with SAPI fallback).")
    ap.add_argument("--beats", required=True, help="Path to JSON array of {id, text, caption?, pre_pad?, post_pad?} objects.")
    ap.add_argument("--out", required=True, help="Output directory for vo_<id>.wav files.")
    ap.add_argument("--timeline", required=True, help="Output path for timeline.json.")
    ap.add_argument("--voice", default="en-US-AndrewNeural", help="edge-tts neural voice name.")
    ap.add_argument("--rate", default="+6%", help="Speech rate adjustment, e.g. '+6%%' or '-4%%'.")
    ap.add_argument("--tail", type=float, default=0.85, help="Trailing padding seconds after the final beat.")
    args = ap.parse_args()

    beats_data = json.loads(Path(args.beats).read_text(encoding="utf-8"))
    if not isinstance(beats_data, list) or not beats_data:
        raise ValueError("--beats must point to a non-empty JSON list of beat dicts.")

    synthesize_beats(
        beats_data,
        out_dir=args.out,
        timeline_path=args.timeline,
        voice=args.voice,
        rate=args.rate,
        tail_pad=args.tail,
    )


if __name__ == "__main__":
    main()
