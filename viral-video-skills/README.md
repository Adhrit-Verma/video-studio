# Viral Video Skills Suite

Built from the methodology in **[How I Make ANY Style of Viral 3D Shorts with Antigravity for Free](https://www.youtube.com/watch?v=JmR5zS42Bt8)** (*Goretska AI*):

1. **Reusable Style Bible Skills** (`skills/<name>/SKILL.md` + `references/style-bible.md`), auto-registered for Antigravity via `.agents/skills.json`.
2. **Code-Only Rendering Pipeline** (`engine/`): Three.js / HTML5 Canvas / SVG scenes rendered deterministically frame-by-frame in headless Chromium and piped directly to FFmpeg H.264/AAC MP4 — no Blender, no paid video generators.
3. **Contact Sheet Visual QA Loop**: Every render produces a labelled 4×3 `contact_sheet.png` so layout, framing, shadows, kinematics, and safe zones are visually verified before delivery.

---

## Folder Structure

```text
viral-video-skills/                     # ../.agents/skills.json registers all 3 skills with Antigravity
├── engine/
│   ├── render.mjs                      # Deterministic Chromium + FFmpeg MP4 & stills renderer
│   ├── preview.mjs                     # Interactive local preview server with scrubber UI
│   ├── tts.py                          # edge-tts neural narration + Windows SAPI fallback -> timeline.json
│   ├── audio_utils.py                  # Procedural 48 kHz DSP (chiptune, foley, marimba, ducking, -14 LUFS)
│   └── contact_sheet.py                # Builds labelled 4×3 PNG contact sheets for visual QA
├── skills/
│   ├── 8bit-pixel-explainer/           # Part 3: Engineered Within pixelated 3D explainer style
│   ├── 2d-in-3d-story/                 # Part 1: Rick's Clips 2D stickman in painterly 3D world style
│   └── vox-doc-reel/                   # Part 2: Vox editorial documentary reel (9:16) style
└── examples/
    ├── 8bit-bike-engine/               # 1080×1920 · 20.5 s · How a 4-Stroke Bike Engine Works
    ├── 2d-in-3d-doorway-effect/        # 1080×1920 · 24.1 s · The Doorway Effect (Psychology Short)
    └── vox-indian-conspiracy-reel/     # 1080×1920 · 39.4 s · The 9 Unknown Men of Ashoka (Reel)
```

---

## The 3 Examples

| Style Skill | Example | Output Video | Contact Sheet |
|---|---|---|---|
| `8bit-pixel-explainer` | **4-Stroke Bike Engine** (cutaway slider-crank kinematics, 216×384 Bayer-dithered 5× integer pixel upscale, 128 BPM chiptune + mechanical SFX) | `examples/8bit-bike-engine/out/bike_engine_8bit.mp4` | `examples/8bit-bike-engine/out/contact_sheet.png` |
| `2d-in-3d-story` | **The Doorway Effect** (8 FPS line-boil 2D ink stickman inside painterly textured 3D Study + Doorway + Kitchen, warm/cool lighting split, neural VO + foley) | `examples/2d-in-3d-doorway-effect/out/doorway_effect_2d_in_3d.mp4` | `examples/2d-in-3d-doorway-effect/out/contact_sheet.png` |
| `vox-doc-reel` | **The 9 Unknown Men of Ashoka** (archival cream newsprint, animated yellow highlighter sweeps, Kalinga SVG map, 9-Books red-string dossier, 1923 Talbot Mundy stamp slam) | `examples/vox-indian-conspiracy-reel/out/nine_unknown_men_vox_reel.mp4` | `examples/vox-indian-conspiracy-reel/out/contact_sheet.png` |

---

## Commands

### Interactive Browser Preview
```powershell
cd viral-video-skills
npm install   # first time only
npm run preview
# Open http://127.0.0.1:4173/
```

### Re-generate Audio & Re-render Any Example
```powershell
# 1. 8-bit Bike Engine
python examples/8bit-bike-engine/build_audio.py
npm run render:8bit

# 2. 2D-in-3D Doorway Effect
python examples/2d-in-3d-doorway-effect/build_audio.py
npm run render:2d3d

# 3. Vox Ashoka Conspiracy Reel
python examples/vox-indian-conspiracy-reel/build_audio.py
npm run render:vox
```

### Create a New Video With Any Skill
Open this folder in Antigravity and ask, for example:
- *"Using the `8bit-pixel-explainer` skill, make a 20s reel explaining how a disc brake works."*
- *"Using the `2d-in-3d-story` skill, make a short about why we cringe at old memories."*
- *"Using the `vox-doc-reel` skill, make a reel about the Roopkund Skeleton Lake mystery in India."*
