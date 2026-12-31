---
name: 2d-in-3d-story
description: >-
  Use this skill when creating viral storytelling shorts with hand-drawn 2D
  stickman characters inside painterly textured, cinematically lit 3D worlds
  (inspired by Rick's Clips, Part 1 of the Goretska AI workflow). Uses Three.js
  procedural painterly PBR textures, dynamic canvas-drawn stickmen with line
  boil, real shadows, warm-vs-cool room lighting, and VO-synced subtitles.
---

# 2D-in-3D Storytelling Short Skill

Replicates the **Rick's Clips** hybrid aesthetic purely in code: expressive 2D ink-drawn stickman characters moving, gesturing, and reacting inside rich, brushstroke-textured, cinematically lit 3D environments rendered via Three.js.

Before building a scene, read [style-bible.md](./references/style-bible.md) for the stickman canvas rig specs, line-boil cadence, painterly texture recipes, lighting contrast, camera language, and story pacing rules.

## Workflow

1. **Write a crisp 5-beat relatable script (20–28 s total):**
   - `hook`: Relatable question or weird moment in the first 3 seconds.
   - `setup`: Name the phenomenon or premise plainly.
   - `action`: Physical visual metaphor happening inside the 3D space (e.g., crossing a doorway, flipping a switch, opening a box).
   - `reaction`: Comedic freeze / confusion / escalation pose.
   - `payoff`: Simple, memorable punchline or hack that lands cleanly.
2. **Generate VO & exact timing (`build_audio.py`):**
   - Call `engine/tts.py` (`synthesize_beats`) to produce per-beat 48 kHz WAVs + `timeline.json`.
   - Mix warm acoustic/lo-fi chord pad + foley SFX (footsteps, pops, shimmers, comedic stingers, resolution chime) using `engine/audio_utils.py`.
   - Sidechain-duck the music bed by `-10 dB` under narration and master to `-14 LUFS`.
3. **Build the hybrid 2D+3D `scene.html`:**
   - Construct 3D rooms/props with **procedural brushstroke CanvasTextures** (wood grain, plaster walls, woven rugs, tile floors, books, lamps, furniture) — never flat untextured plastic primitives.
   - Light rooms with strong **warm-vs-cool storytelling contrast** and `PCFSoftShadowMap` shadows.
   - Render the 2D stickman onto a dedicated `512×768` offscreen `<canvas>` with **8 FPS organic ink line-boil**, thick rounded ink strokes, expressive eyes/brows, and dynamic arms/legs/props. Upload as a `CanvasTexture` onto a Three.js plane standing strictly on `y = 0` (`alphaTest: 0.45`, casting shadows).
   - Drive every pose, walk position, particle burst, camera cut/dolly, and lower-third subtitle strictly from `window.__TIMELINE__` inside `window.renderFrame(frame, totalFrames, fps)`.
4. **Render & Run Mandatory Visual QA Loop:**
   - Render video + stills:
     `node engine/render.mjs --scene <path>/scene.html --audio <path>/out/audio.wav --timeline <path>/timeline.json --out <path>/out/<name>.mp4 --stills <path>/out/stills`
   - Generate contact sheet:
     `python engine/contact_sheet.py --stills <path>/out/stills --out <path>/out/contact_sheet.png --title "<title>"`
   - Inspect `out/contact_sheet.png`. Check:
     - Stickman feet planted firmly on the floor (no floating or sinking)
     - No clipping through walls, doorframes, or furniture
     - Stickman silhouette clearly readable against the 3D background (warm rim / high contrast)
     - Painterly textures and warm/cool lighting mood clearly visible
     - Subtitles centered, legible, and inside 9:16 safe area
   - Fix and re-render if anything looks off.
5. **Verify Output:**
   - Confirm `1080x1920`, `30 fps`, `h264`/`aac`, and synchronized duration via `ffprobe`.
