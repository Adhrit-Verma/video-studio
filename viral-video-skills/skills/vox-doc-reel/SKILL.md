---
name: vox-doc-reel
description: >-
  Use this skill when creating viral Vox-style editorial documentary reels
  (9:16 vertical, inspired by Vox / Netflix documentaries, Part 2 of the
  Goretska AI workflow). Features archival cream newsprint aesthetics,
  signature yellow highlighter sweeps, custom SVG maps, red-string dossier
  boards, rubber-stamp reveals, animated paper grain, and brisk narrated audio.
---

# Vox Editorial Documentary Reel Skill

Replicates the **Vox / Netflix Explainer** visual journalism aesthetic tailored specifically for high-retention **9:16 Instagram Reels & YouTube Shorts**, built purely with HTML/CSS/SVG + Canvas paper grain, rendered deterministically frame-by-frame to MP4.

Before building a scene, read [style-bible.md](./references/style-bible.md) for the exact Vox color palette, typography pairing, motion grammar, 5-act script structure, mobile safe zones, and documentary audio rules.

## Workflow

1. **Structure a tight 5-Act investigative script (24–32 s total):**
   - `Act 1 — Hook`: Bold claim or mystery with an anchored year/number.
   - `Act 2 — Historical Anchor`: Place the story on a map or timeline (who, where, when).
   - `Act 3 — Breakdown / Dossier`: Unpack the core myth, conspiracy, or mechanism in punchy visual cards.
   - `Act 4 — The Twist / Evidence Pivot`: Contrast legend vs. primary evidence with a dramatic timeline scrub and visual stamp.
   - `Act 5 — Closing Thesis`: One razor-sharp editorial takeaway line.
2. **Generate brisk documentary VO & exact timing (`build_audio.py`):**
   - Call `engine/tts.py` (`en-US-AndrewNeural` or regional voice like `en-IN-PrabhatNeural`, rate `+7%` to `+9%`) to output WAVs + `timeline.json`.
   - Build a signature Vox investigative bed using `engine/audio_utils.py`: crisp muted marimba/synth 16th-note pulse + warm sub bass, sidechain-ducked `-11 dB` under narration.
   - Place tactile SFX exactly on motion cues: highlighter marker swish, paper rustle on card flips, soft pops on evidence cards, timeline whoosh, heavy crimson stamp thud.
   - Master to `-14 LUFS`.
3. **Build the editorial `scene.html` (1080×1920):**
   - Persistent **archival chrome**: top case header (`ARCHIVE FILE #XX`), live animated timeline scrubber bar, subtle procedural Canvas paper grain + halftone vignette.
   - Implement Vox motion primitives purely via `renderFrame(frame, totalFrames, fps)` reading `window.__TIMELINE__`:
     - Angled yellow highlighter sweeps (`transform: scaleX(...) skewX(-8deg)`)
     - Custom SVG cartography with smooth viewBox pan/zoom + pulsing red locator rings
     - Staggered archival index cards + animated SVG red dashed connector strings
     - Heavy angled crimson rubber stamp slam with micro-shake
     - High-contrast dark charcoal closing thesis card with bold yellow bar
   - Keep **every critical element inside 9:16 Reel safe zones** (`top: 150px .. bottom: 260px`, `left/right: 60px`).
4. **Render & Run Mandatory Visual QA Loop:**
   - Render video + stills:
     `node engine/render.mjs --scene <path>/scene.html --audio <path>/out/audio.wav --timeline <path>/timeline.json --out <path>/out/<name>.mp4 --stills <path>/out/stills`
   - Build contact sheet:
     `python engine/contact_sheet.py --stills <path>/out/stills --out <path>/out/contact_sheet.png --title "<title>"`
   - Inspect `out/contact_sheet.png`. Check:
     - Zero text clipping or overlap with Reel UI top/bottom safe zones
     - Strong readability contrast on both cream newsprint and charcoal cards
     - Maps, highlighter sweeps, cards, and stamp aligned precisely to their beats
     - Editorial polish (looks like a real newsroom motion graphic, not a slideshow)
   - Refine any visual defects and re-render.
5. **Verify Output:**
   - Confirm `1080x1920`, `30 fps`, `h264`/`aac`, and duration match via `ffprobe`.
