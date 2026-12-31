---
name: 8bit-pixel-explainer
description: >-
  Use this skill when creating viral 8-bit or pixelated 3D mechanical/science
  explainer shorts (inspired by Engineered Within, Part 3 of the Goretska AI
  workflow). Builds crisp low-resolution Three.js scenes with ordered Bayer
  dithering, cutaway kinematics, retro HUD overlays, and beat-synced chiptune
  plus mechanical SFX rendered cleanly to 1080x1920 MP4.
---

# 8-Bit Pixel 3D Explainer Skill

Replicates the high-retention **pixelated 3D explainer** aesthetic purely in code using Three.js, an integer-scaled low-resolution render target, a custom Bayer dithering shader, crisp pixel HUD overlays, and procedural 8-bit audio.

Before building a scene, read [style-bible.md](./references/style-bible.md) for the exact pixel resolution, palette, lighting, cutaway geometry, HUD, and audio specifications.

## Workflow

1. **Break down the mechanism into 5–6 timed beats (18–25 s total):**
   - `Beat 1 (Hook, ~2.5–3s)`: Slow orbital hero shot with bold title banner.
   - `Beats 2–5 (Core Stages, ~3–4s each)`: Dedicated camera angle per stage, isolated color-coded particle flow, live numeric gauge.
   - `Beat 6 (Redline / Finale, ~3–4s)`: Pullback to 3/4 view as the mechanism accelerates dramatically + punchy closing takeaway.
2. **Design the audio first (`build_audio.py`):**
   - Use `engine/audio_utils.py` to generate a driving 128 BPM chiptune track (pulse lead, arpeggio, triangle bass, retro noise drums).
   - Layer beat-locked mechanical SFX (intake hiss, compression rise, spark zap, combustion boom, exhaust puff, RPM sweep) keyed to exact scene timestamps.
   - Master to `-14 LUFS` at `out/audio.wav`.
3. **Build the standalone `scene.html`:**
   - Import Three.js from `/node_modules/three/build/three.module.js`.
   - Render the 3D scene into a `216×384` `WebGLRenderTarget` (`NearestFilter`, no mipmaps) for an exact 5× integer upscale to `1080×1920`.
   - Blit to screen with a fullscreen orthographic quad applying subtle 4×4 Bayer ordered dithering, gentle palette quantization, and faint 5% CRT scanlines.
   - Expose deterministic `window.renderFrame(frame, totalFrames, fps)` and set `window.__SCENE_READY__ = true`.
   - Overlay crisp pixel HUD elements (stage pips, live telemetry gauge, caption box inside 9:16 safe area `y: 170..1620`).
4. **Render & Run Mandatory Visual QA Loop:**
   - Render video + stills:
     `node engine/render.mjs --scene <path>/scene.html --audio <path>/out/audio.wav --out <path>/out/<name>.mp4 --stills <path>/out/stills`
   - Build labelled contact sheet:
     `python engine/contact_sheet.py --stills <path>/out/stills --out <path>/out/contact_sheet.png --title "<title>"`
   - Visually inspect `out/contact_sheet.png`. Check:
     - Crisp pixels (no blurry bilinear upscaling)
     - Cutaway internals unobstructed and readable
     - Connecting rods/pistons/valves obey exact kinematics with zero clipping
     - HUD stays cleanly inside the 9:16 safe zone and never covers the focal cutaway
     - Color coding distinguishes every phase clearly
   - Fix any issues and re-render before delivering.
5. **Verify Output:**
   - Confirm `1080x1920`, `30 fps`, `h264`/`aac`, matching audio/video duration via `ffprobe`.
