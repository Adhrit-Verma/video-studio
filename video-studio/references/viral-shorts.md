# Viral 3D & Editorial Shorts Engine (Three.js / HTML-Canvas, No Blender)

An additional code-only rendering engine lives in `../viral-video-skills/` alongside Remotion (`assets/template/`) and Blender (`scripts/blender_*.py`). It is designed for rapid, reusable viral short-form styles rendered deterministically frame-by-frame in headless Chromium and piped directly to FFmpeg H.264/AAC MP4.

## 1. Engine Decision Matrix

| Engine | Best For | Stack | Speed / GPU |
|---|---|---|---|
| **Remotion (`assets/template/`)** | Launch films, product demos, kinetic type, personal footage edits, beat-synced UI | React + CSS-3D | Fast CPU, default concurrency |
| **Blender (`scripts/blender_*.py`)** | Photoreal product shots, realistic 3D car films, cinematic lighting & assets | Blender 4.2+/5.x (EEVEE / Cycles) | Heavy GPU (needs gate first) |
| **Viral Shorts Engine (`../viral-video-skills/`)** | Stylized viral 3D/2D shorts: 8-bit pixel cutaways, 2D stickmen in painterly 3D rooms, Vox editorial documentaries | Three.js WebGL / HTML5 Canvas / SVG + Playwright + FFmpeg | Zero Blender overhead; SwiftShader CPU safe |

## 2. Three Built-In Style Packs (`../viral-video-skills/skills/`)

All three skills are auto-registered for Antigravity via `../.agents/skills.json`:

1. **`8bit-pixel-explainer`** (*Engineered Within* style)
   - Low-res `216×384` Three.js `WebGLRenderTarget` (`NearestFilter`) upscaled exactly **5×** to `1080×1920` with 4×4 Bayer ordered dithering and 5% CRT scanlines.
   - Cutaway mechanical kinematics, phase-coded voxel particles, crisp pixel HUD telemetry, and 128 BPM chiptune + mechanical SFX.
   - Reference example: `../viral-video-skills/examples/8bit-bike-engine/`
2. **`2d-in-3d-story`** (*Rick's Clips* style)
   - Hand-drawn 2D ink stickman rig rendered on a `512×768` canvas with **8 FPS line-boil**, white halo cutout, and real shadow casting inside painterly CanvasTexture 3D rooms.
   - Warm-vs-cool room lighting contrast, volumetric lamp cones, dust motes, camera push-ins/orbits, and VO-synced subtitles.
   - Reference example: `../viral-video-skills/examples/2d-in-3d-doorway-effect/`
3. **`vox-doc-reel`** (*Vox / Netflix Explained* style)
   - Archival cream newsprint (`#F4EFE6`), newsroom charcoal (`#141416`), Vox yellow (`#FFF200`), and investigative red (`#D93829`).
   - Animated paper grain, angled yellow highlighter sweeps, custom SVG cartography with zoom & pulsing markers, red-string dossier boards, rubber-stamp slams, and marimba/sub investigative beds.
   - Reference example: `../viral-video-skills/examples/vox-indian-conspiracy-reel/`

## 3. Reverse-Engineer Any Style (REAS) Workflow

When the user supplies 2–3 reference clips of a new viral style:
1. Study framing, palette, texture, motion cadence, typography, audio rhythm, and shot lengths frame-by-frame.
2. Write a reusable style pack under `../viral-video-skills/skills/<style-name>/`:
   - `SKILL.md` (frontmatter + step-by-step workflow + QA checklist)
   - `references/style-bible.md` (exact tokens, shader/texture recipes, camera rules, safe zones, audio design)
3. Build a standalone 10–15 s demo `scene.html` exposing `window.renderFrame(frame, totalFrames, fps)` and setting `window.__SCENE_READY__ = true`.
4. Render stills + contact sheet, critique every tile, fix clipping/lighting/contrast, then scale up to the full video.

## 4. Free Neural Voiceover (`scripts/tts_vo.py`)

`video-studio/scripts/tts_vo.py` generates crisp 48 kHz mono narration WAVs per beat and measures exact durations into `timeline.json` using Microsoft `edge-tts` (with automatic offline Windows `System.Speech` SAPI fallback):

```powershell
python video-studio/scripts/tts_vo.py --beats beats.json --out out/vo --timeline timeline.json --voice en-US-AndrewNeural --rate "+6%"
```

Mix the generated WAVs with your music bed using `../viral-video-skills/engine/audio_utils.py` (or `scripts/mix_voice.py`), sidechain-ducking the bed by `-10` to `-11 dB` under narration and mastering to `-14 LUFS`.

## 5. Rendering & Video Studio Quality-Gate Bridge

Render any standalone HTML/Three.js scene directly from `../viral-video-skills/`:

```powershell
cd viral-video-skills
node engine/render.mjs --scene examples/<name>/scene.html --audio examples/<name>/out/audio.wav --timeline examples/<name>/timeline.json --out examples/<name>/out/<name>.mp4 --stills examples/<name>/out/stills
python engine/contact_sheet.py --stills examples/<name>/out/stills --out examples/<name>/out/contact_sheet.png --title "<Title>"
```

Then run Video Studio's own QA & mastering checks on the finished MP4:

```powershell
python video-studio/scripts/film_report.py <path/to/video.mp4>
python video-studio/scripts/finish.py <path/to/video.mp4> --beat <best_second>
python video-studio/scripts/viewer_check.py <path/to/video.mp4> --where reels
```

Interactive browser scrubbing preview for any example:

```powershell
cd viral-video-skills
npm run preview
# Open http://127.0.0.1:4173/
```
