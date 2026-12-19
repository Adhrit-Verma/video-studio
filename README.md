<p align="center">
  <img src="docs/banner.png" alt="Video Studio: Films, made in code. Claude Code + Antigravity, three rendering engines: Remotion, Three.js Viral Shorts, and Blender 5.x." width="100%">
</p>

<p align="center">
  <b>Point Claude Code or Antigravity at a codebase, a story, or three reference clips. Get a film back.</b><br>
  Directed, scored, sound-designed, and watched at phone size before you ever press play — across three rendering engines.
</p>

<p align="center">
  <img alt="Claude Code + Antigravity" src="https://img.shields.io/badge/Claude%20Code%20%2B%20Antigravity-dual--agent-d97757?style=for-the-badge">
  <img alt="3 Engines" src="https://img.shields.io/badge/engines-Remotion%20%C2%B7%20Three.js%20%C2%B7%20Blender-0b84f3?style=for-the-badge">
  <img alt="Sync" src="https://img.shields.io/badge/sync-%C2%B120%20ms-34d399?style=for-the-badge">
  <img alt="Loudness" src="https://img.shields.io/badge/master-%E2%88%9214%20LUFS-a78bfa?style=for-the-badge">
  <img alt="Neural VO" src="https://img.shields.io/badge/VO-free%20neural%20TTS-f0abfc?style=for-the-badge">
  <img alt="Formats" src="https://img.shields.io/badge/16%3A9%20%C2%B7%209%3A16%20%C2%B7%201%3A1%20%C2%B7%204%3A5-f5f5f7?style=for-the-badge&labelColor=111">
</p>

<p align="center">
  <a href="#watch">Watch</a> ·
  <a href="#viral-shorts">Viral Shorts</a> ·
  <a href="#engines">Engines</a> ·
  <a href="#sound">Sound</a> ·
  <a href="#direction">Direction</a> ·
  <a href="#gallery">Gallery</a> ·
  <a href="#pipeline">Pipeline</a> ·
  <a href="#quality-bar">Quality bar</a> ·
  <a href="#dual-agent">Dual-agent</a> ·
  <a href="#just-ask">Just ask</a> ·
  <a href="#install">Install</a> ·
  <a href="#whats-inside">What's inside</a>
</p>

---

<a name="watch"></a>

## 🎬 Watch

<p align="center">
  <img src="docs/jimmy-update.gif" alt="The new Jimmy (1.0.12): Is it listening?, status dock, 8h 25m day map, 2.8 s startup, 0.5 MB updates, self-repair, 3D screen tunnel, and download end card" width="100%">
</p>

<p align="center"><sub>
  <b>"The new Jimmy" (1.0.12)</b> — 61-second product update film built on an interactive dot-ripple canvas stage, locked to 146.97 BPM hits.<br>
  Silent preview here. Real cut hits −13.9 LUFS, passes <code>viewer_check.py</code>, and flies through real Jimmy UI captures in 3D.<br>
  61 s · 16:9 · Remotion · Canvas + CSS-3D
</sub></p>

<details>
<summary><b>See all twelve scenes (Jimmy 1.0.12)</b></summary>
<br>
<p align="center"><img src="docs/jimmy-update-scenes.jpg" alt="Twelve frames from The new Jimmy (1.0.12): Is it listening?, status dock, away-only camera lens, Jimmy curtain, deadline spotted card, 8h 25m day map, Out loud voice chips, 2.8 s startup, Fixed itself, It's back heartbeat, The new Jimmy burst, and Version 1.0.12 download end card" width="100%"></p>
</details>

<br>

<p align="center">
  <img src="docs/trailer.gif" alt="Jimmy &quot;Launched&quot;: a question is typed into the ask bar, Jimmy answers from what you saw on Tuesday, and the Jimmy mark resolves" width="100%">
</p>

<p align="center"><sub>
  <b>"Launched"</b> — the 112-second launch film for <b>Jimmy 1.0</b>, a Windows assistant, made directly from its codebase.<br>
  Silent preview here. The real cut plays the creator's song uncut, with a designed sound layer ridden on top (<a href="#sound">how</a>).<br>
  Every UI is rebuilt from the product's own code with invented demo data.
</sub></p>

<details>
<summary><b>See all twelve chapters (Jimmy 1.0)</b></summary>
<br>
<p align="center"><img src="docs/scenes.jpg" alt="Twelve frames from Launched: ask bar, answer with evidence, Jimmy mark, cards, scrubbing the day, Private, Encrypted, Keep 30 days, feature tiles, 95 percent, how was my day, download end card" width="100%"></p>
</details>

---

<a name="viral-shorts"></a>

## ⚡ Viral 3D & Editorial Shorts — Zero Blender

A second, code-only rendering engine (`viral-video-skills/`) builds stylized 9:16 viral shorts frame-by-frame in headless Chromium and pipes them straight to FFmpeg H.264/AAC MP4. No Blender install. No paid video model. Three reusable style packs ship ready to use:

<table>
<tr>
  <td width="33.3%" align="center" valign="top">
    <img src="docs/viral-8bit.gif" alt="8-bit pixel 3D cutaway of a 4-stroke bike engine" width="100%"><br><br>
    <b><code>8bit-pixel-explainer</code></b><br>
    <sub><i>4-Stroke Bike Engine · 20.5 s · 1080×1920</i></sub><br><br>
    <sub><code>216×384</code> Three.js cutaway upscaled 5× with <code>NearestFilter</code> and Bayer 4×4 dithering, slider-crank kinematics, voxel particles, micro-shake HUD, and 128 BPM chiptune + mechanical SFX.</sub>
  </td>
  <td width="33.3%" align="center" valign="top">
    <img src="docs/viral-2d3d.gif" alt="2D ink stickman inside a painterly 3D room explaining the Doorway Effect" width="100%"><br><br>
    <b><code>2d-in-3d-story</code></b><br>
    <sub><i>The Doorway Effect · 24.1 s · 1080×1920</i></sub><br><br>
    <sub>8 FPS line-boil 2D ink stickman casting real shadows inside painterly <code>CanvasTexture</code> 3D rooms, warm-vs-cool lighting split, dust motes, comedic <code>?</code> freezes, and neural VO + foley.</sub>
  </td>
  <td width="33.3%" align="center" valign="top">
    <img src="docs/viral-vox.gif" alt="Vox-style editorial documentary reel about the Nine Unknown Men of Ashoka" width="100%"><br><br>
    <b><code>vox-doc-reel</code></b><br>
    <sub><i>9 Unknown Men of Ashoka · 39.4 s · 1080×1920</i></sub><br><br>
    <sub>Archival newsprint (<code>#F4EFE6</code>), animated paper grain, yellow highlighter sweeps, custom SVG cartography, 9-book red-string dossier, rubber-stamp slam, and marimba/sub pulse.</sub>
  </td>
</tr>
</table>

- **Reverse-Engineer Any Style (REAS):** Drop in 2–3 reference clips of a new viral format. Video Studio measures framing, palette, texture, motion cadence, type, and audio rhythm — then writes a reusable `SKILL.md` + `references/style-bible.md` pack and builds a 10–15 s demo scene verified via a labelled 4×3 contact sheet.
- **Free Neural Voiceover (`tts_vo.py`):** Generates trimmed 48 kHz mono narration WAVs and exact beat timings into `timeline.json` using Microsoft `edge-tts`, with an automatic offline Windows `System.Speech` SAPI fallback. Sidechain-ducks music beds by −10 to −11 dB and masters to −14 LUFS.
- **Same Quality Gate:** Every viral reel bridges straight back through `film_report.py`, `finish.py`, and `viewer_check.py --where reels`.

---

<a name="engines"></a>

## 🏗️ Three Engines. One Creative Director.

<p align="center"><img src="docs/engines.png" alt="Three rendering engines — Remotion, Viral Shorts (Three.js/Canvas/SVG), and Blender 5.x + Hybrid — with Antigravity and Claude Code partnership bridge" width="100%"></p>

| Engine | Best for | Stack | Speed / hardware |
|---|---|---|---|
| **Remotion** (`video-studio/assets/template/`) | Launch films, product demos, real UI walkthroughs, kinetic type, voice-note reels, handwritten lyric edits, personal gift films | React + CSS-3D (`kit.jsx`) | Fast CPU · default concurrency · 4 aspect ratios |
| **Viral Shorts Engine** (`viral-video-skills/`) | Stylized 3D/2D shorts: 8-bit cutaways, 2D-in-3D stickman stories, Vox documentaries, new REAS style packs | Three.js WebGL / Canvas / SVG + Playwright + FFmpeg | Zero Blender · SwiftShader CPU safe · 4×3 contact sheets |
| **Blender + Hybrid** (`scripts/blender_*.py`) | Photoreal device hero shots, vetted real-asset car films with driving rig, and **Previs → Generate → Fix** hybrid shots | Blender 4.2+/5.x (EEVEE / Cycles) + Sculta + C++ | OptiX GPU · animatic gate mandatory · chunked renders |

---

<a name="sound"></a>

## 🎧 Sound, Designed — Not Decorated

<p align="center"><img src="docs/sound-plan.png" alt="Loudness of Launched v7.2 (flat wall, peak at 17 percent) versus v8 (build, two stop-downs, peak at 87 percent), and every sound of v8 by role" width="100%"></p>

A real film sound team works one role at a time, and the creative director signs off the mix before anything ships. Random sound effects sprinkled on cuts read as a loop; these rules prevent that:

| Rule | In practice |
|---|---|
| **Spot it first** | Watch the cut silent; write whose ears we're in, where it goes quiet, and the one sound we'll remember. |
| **Real recordings first** | Engines, tyres, keys, and clicks come from real recordings (with your OK to download). Synthesis is for chimes, subs, risers, and drones. |
| **The hero is a performance** | An engine or product sound is one continuous take across cuts — perspective changes, it never restarts. |
| **Effects follow the action** | Never a beat grid. A whoosh only when something passes the lens; a click only where something is clicked. |
| **Two and a half** | At most two sounds of one kind at once (Walter Murch); the third turns to mush. |
| **Your song stays uncut** | Level rides and one-beat stop-downs replace cuts, so the film still builds to a late peak. |
| **Checked, then signed off** | `sound_plan.py` refuses sounds with no cause, loops, grids, and gaps; the director scores the mix eyes-closed, muted, on a phone, and on headphones. |

- **No song? Write one:** `compose.py` scores an original cue to the film's exact spotting (build, stop-down, hit point, button) with MIDI and stems, and checks that it survives a phone speaker the same way library tracks do. Three seeds rendered; you pick by ear.
- **Effects in the film's key:** `sfx_synth.py` builds hits, risers, suck-backs, chimes, foley, and room tone tuned to the score's key, each with its exact align frame.
- **Free neural narration:** `tts_vo.py` turns scripted beats into trimmed 48 kHz WAVs + `timeline.json` (`edge-tts` with offline Windows SAPI fallback).

---

<a name="direction"></a>

## 🧭 Directed, Gated, and Watched Like a Viewer

Before a single frame renders, a creative-director persona checks the idea the way a real one would:

<table>
<tr>
  <td width="50%" valign="top">
    <h4>🎯 Audience card</h4>
    Who is watching, where it plays, what they were doing one second before, what they must feel at second 2 and at the end, the one action to take, and what would make them cringe.
  </td>
  <td width="50%" valign="top">
    <h4>⚡ Safe vs. bold</h4>
    Every brief brings both. When being ignored costs most (a launch in a crowded feed), it argues for bold. When being misunderstood costs most (an apology, a pitch), clarity wins.
  </td>
</tr>
<tr>
  <td valign="top">
    <h4>🚦 Animatic gate (before long renders)</h4>
    No job over ~30 minutes starts without passing <code>film_report.py --gate</code> (shot rhythm, quiet open, late peak, stop-down, changing light) and a 10-point scorecard.
  </td>
  <td valign="top">
    <h4>📱 End-viewer check</h4>
    <code>viewer_check.py</code> places the finished film inside the target app's phone UI, plays audio through a phone-speaker model, and scores it as that viewer. Below <b>12/16</b>, it goes back for fixes.
  </td>
</tr>
</table>

---

<a name="gallery"></a>

## 🎞️ More Films From the Same Studio

Same workflow, same quality bar, completely different crafts:

<table>
<tr>
  <td width="38%" valign="top"><img src="docs/showreel.gif" alt="Motion design showreel: bold type, easing curves, dot grids, orange end card" width="100%"></td>
  <td valign="top">
    <h3>Motion-design showreel</h3>
    <i>"make me a 15-second motion showreel"</i><br><br>
    Six scenes, each a different craft: squash &amp; stretch, easing curves, staggered dot grids, layered depth, path animation, and a type-led end card on a 120 BPM grid.
    <br><br><sub>15 s · 16:9 · Remotion</sub>
  </td>
</tr>
<tr>
  <td valign="top"><img src="docs/kafy.gif" alt="Creator trailer: KAFY IS LIVE, stat counters, game titles, Adhrit Verma aka Kafy" width="100%"></td>
  <td valign="top">
    <h3>Creator / channel trailer</h3>
    <i>"a trailer for my streaming channel, type and graphics only"</i><br><br>
    Live badge, game-title walls, mock stream, counters, bar charts, and interests as cards — real channel facts only, SFX locked to 120 BPM with a stem so the creator can drop in their own track.
    <br><br><sub>20 s · 16:9 + 9:16 · <a href="https://www.youtube.com/@kafydier">@kafydier</a></sub>
  </td>
</tr>
<tr>
  <td valign="top" align="center"><img src="docs/expression-360.gif" alt="Blender reel: coloured ring rolls down a neon track into the EXPRESSION 360 logo" width="58%"></td>
  <td valign="top">
    <h3>3D logo reel in Blender</h3>
    <i>"a vertical 3D reveal for our event logo"</i><br><br>
    One headless Blender scene: a ring rolls down a glowing track, leaps, and lands as the "O" of the logo settling into a reflective floor. Camera cuts on storyboard panels, rendered with EEVEE.
    <br><br><sub>12 s · 9:16 · Blender</sub>
  </td>
</tr>
</table>

### Every other format it builds

| Format | What it does |
|---|---|
| 🎙️ **Voice-note reels** | Cleans and levels a spoken voice note, tightens pauses, and forced-aligns every word (`faster-whisper` + MMS aligner) — Hinglish on screen with English subtitles beneath. |
| ✍️ **Handwritten lyric edits** | One sung line at a time, traced by a glowing nib in script. Aligned to the separated vocal, not guessed by speech recognition, so words hit on the syllable. |
| 💌 **Personal gift films** | Birthdays, apologies, and memory films built from a story interview, the sender's own words, and curated clips logged by eye (`clip_moments.py` + `brief/shots.md`). |
| 🎬 **Commentary reels** | Spoken opinion pieces with word-synced captions, chaptered over curated stills, closing on a single line of type. |
| 🔁 **Template fills** | Send a reference reel; it measures the cuts and keeps the original timing and animated bands while filling the photo slots with your moments. |
| 🚗 **Car films & 3D worlds** | Artist-made assets vetted for scale and safety, photographed HDRIs, driving car rig (`blender_drive.py`), Sculta hard-surface filler, clay previs gate, and layered engine sound. |
| 🧪 **Previs → Generate → Fix** | Blocks impossible shots (acting people, storms, crowds) in grey 3D first, guides paid video models only with your OK on a written cost estimate, then fixes single faults in code (no regenerating). |

<sub>Personal films stay private: the gallery shows only work its owner chose to share.</sub>

---

<a name="pipeline"></a>

## ⚙️ How It Works

<p align="center"><img src="docs/pipeline.png" alt="Eight-stage pipeline: Discover, Direct, Sound, Board, Gate, Build, Review, Verify" width="100%"></p>

<table>
  <tr>
    <td width="33%" valign="top">
      <h3>🔎 Studies first</h3>
      Reads your README, real UI labels, and user flow — or logs personal footage by eye. Never generic filler or invented metrics.
    </td>
    <td width="33%" valign="top">
      <h3>🎵 Measures the real grid</h3>
      Kicks, tempo, and drops are measured from the audio itself (even syncopated 3-3-2 phonk). Songs stay uncut, or an original score is composed to the exact spotting.
    </td>
    <td width="33%" valign="top">
      <h3>🎥 Moves like a camera</h3>
      Every camera move is one continuous eased glide. Beats drive <i>elements</i> and <i>transitions</i> — never a shaky lens.
    </td>
  </tr>
  <tr>
    <td valign="top">
      <h3>🧩 Builds in code</h3>
      Remotion CSS-3D UI, Three.js / Canvas / SVG stylized reels, or headless Blender 5.x — versioned outputs so earlier renders are never overwritten.
    </td>
    <td valign="top">
      <h3>🖼️ Looks before rendering</h3>
      Phone-size style frames and contact sheets cost seconds; renders cost minutes. Long jobs never start before passing the gate.
    </td>
    <td valign="top">
      <h3>✅ Verifies on the MP4</h3>
      Sync is cross-correlated on the final video, loudness is mastered two-pass, frame 0 holds the poster, and the viewer scorecard decides if it ships.
    </td>
  </tr>
</table>

---

<a name="quality-bar"></a>

## 📏 The Quality Bar

Every render is checked against numbers, not vibes:

| Check | Target | How |
|---|---|---|
| **Music sync** | within ±20 ms, no drift | `verify_sync.py` cross-correlates the rendered audio with the master |
| **Loudness** | −14 LUFS, ≤ −1 dBTP | two-pass `loudnorm`; `finish.py` re-normalizes if effects push it off |
| **Readability** | ≥ 0.3 s per word, once settled | `[readability]` warnings in the render log |
| **Layout** | nothing off-frame, no orphaned word | `[layout]` warnings from `kit.jsx`, printed on every contact sheet |
| **Song edits** | joins ≥ 0.93 similarity, on bar lines | `edit_song.py --join` scores each join before use |
| **Sound design** | every sound has a cause; no loops or grids | `sound_plan.py check`, then director's sign-off (**13/16**) |
| **Film gate** | varied lengths, quiet open, late peak, stop-down | `film_report.py --gate` before any long render |
| **Viewer check** | works muted and on a phone speaker | `viewer_check.py` phone sheet + scorecard (**12/16**) |
| **Original music** | follows level line, hits ±12 ms, survives phone | `compose.py` meter measured against real library tracks |
| **Viral shorts & VO** | crisp 4×3 sheet + exact `timeline.json` | `contact_sheet.py` + `tts_vo.py` → bridged through `viewer_check.py` |
| **Honesty** | real features, invented demo data | built into discovery; secrets and real user data are never read or shown |

---

<a name="dual-agent"></a>

## 🤝 Dual-Agent Studio: Claude Code + Antigravity

Video Studio runs standalone in either **Claude Code** or **Antigravity** — or as a paired studio where each handles what it's best at:

| Role | Owner | Reviewer |
|---|---|---|
| Reference video study, research, REAS first drafts, style variants, AI image generation (`shared-assets/`) | **Antigravity** | Claude Code |
| Story & direction, flagship `video-studio` films, sound design, beat/voice sync, loudness & final QA | **Claude Code** | Antigravity |

- **Auto-discovery:** Claude Code loads from `~/.claude/skills/video-studio` (linked by the installer). Antigravity auto-loads `video-studio` plus all three viral style packs (`8bit-pixel-explainer`, `2d-in-3d-story`, `vox-doc-reel`) from `.agents/skills.json`.
- **Shared handoff:** Jobs pass through `_handoff/NNN-short-name.md` (`open` → `doing` → `done`). Only one agent renders at a time on a 6 GB GPU laptop.
- **Shared assets:** Generated imagery lives in `shared-assets/` (git-ignored) with a running `INDEX.md` so neither agent regenerates what already exists.

---

<a name="just-ask"></a>

## 💬 Just Ask

No templates to fill out. Talk to Claude Code or Antigravity from any project:

<table>
<tr>
  <td width="50%" valign="top">
    <code>make a launch video for this app</code><br>
    <sub>Reads the README and UI, picks the flow worth showing, proposes a story.</sub>
  </td>
  <td width="50%" valign="top">
    <code>cut it to my song, raya.mp3</code><br>
    <sub>Measures the real tempo and drops; lands the reveal on the hit.</sub>
  </td>
</tr>
<tr>
  <td valign="top">
    <code>8-bit reel: how a disc brake works</code><br>
    <sub>Uses <code>8bit-pixel-explainer</code> — zero Blender, Bayer dither, 128 BPM chiptune.</sub>
  </td>
  <td valign="top">
    <code>2d-in-3d short: why we cringe at old memories</code><br>
    <sub>Line-boil stickman in a painterly 3D room, free neural VO synced to captions.</sub>
  </td>
</tr>
<tr>
  <td valign="top">
    <code>vox reel about Roopkund Skeleton Lake</code><br>
    <sub>Archival newsprint, yellow highlighters, SVG map, red-string dossier, stamp slam.</sub>
  </td>
  <td valign="top">
    <code>reverse-engineer this style from 3 clips</code><br>
    <sub>REAS workflow: extracts a new reusable style pack + demo render + contact sheet.</sub>
  </td>
</tr>
<tr>
  <td valign="top">
    <code>score it yourself, no library track</code><br>
    <sub>Writes three seeds of an original cue to the film's exact hit points; you pick by ear.</sub>
  </td>
  <td valign="top">
    <code>/brag</code><br>
    <sub>Quick mode: picks style, tone, and sound from the repo and tells you what it chose.</sub>
  </td>
</tr>
</table>

---

<a name="install"></a>

## 📦 Install

### Claude Code
```bash
git clone https://github.com/Adhrit-Verma/video-studio.git
cd video-studio
bash install/install.sh                                         # macOS / Linux
powershell -ExecutionPolicy Bypass -File install\install.ps1    # Windows
```

Add `--voice` / `-Voice` for voice-note and lyric tools, `--blender` / `-Blender` for photoreal 3D shots, or `--all` / `-All` to install missing Node, ffmpeg, and Python. Or tell Claude Code on a new machine: *"install the video-studio skill from github.com/Adhrit-Verma/video-studio"*. Full guide in **[INSTALL.md](INSTALL.md)**.

### Antigravity + Viral Shorts Engine *(optional)*
Open the cloned repo folder in Antigravity — `.agents/skills.json` registers `video-studio` and all 3 viral style skills automatically. To enable headless Three.js rendering and free neural voiceovers:
```bash
cd viral-video-skills && npm install
pip install edge-tts
```

### Requirements

| Part | Needs |
|---|---|
| **Core** | Node 18+ · ffmpeg + ffprobe · Python 3.10+ with `numpy`, `Pillow`, `scipy` |
| **Viral Shorts + Neural VO** *(optional)* | `three` + `playwright-core` (in `viral-video-skills/`) · `edge-tts` (Windows SAPI fallback built in) |
| **Voice notes / lyrics** *(optional)* | Python 3.10–3.12 · `faster-whisper` · `torch` + `torchaudio` |
| **Photoreal 3D / car films** *(optional)* | Blender 4.2+ (tested 5.2 LTS) · optional Sculta CLI |

Verify any machine anytime with:
```bash
python video-studio/scripts/doctor.py
```

**claude.ai / Claude Desktop:** download [`dist/video-studio.skill`](dist/video-studio.skill) and add it under **Settings → Capabilities → Skills**.

> **Laptop-friendly by design.** Iterate with stills, contact sheets, and `--scale=0.5` drafts. Render full-res once at Remotion's default concurrency (no `--gl=angle`).

---

<a name="whats-inside"></a>

## 🗂️ What's Inside

<details open>
<summary><b>Repository layout</b></summary>

```text
video-studio/                       core skill (Remotion + Blender + sound + QA)
├── SKILL.md                        end-to-end workflow (discover → brief → … → deliver)
├── references/                     21 craft guides: styles, camera, tones, moods, editing,
│                                   personal films, trends, techniques, sound, sound-design,
│                                   music-direction, creative-director, car-films, blender,
│                                   viral-shorts, previs-generate-fix, formats, honesty
├── scripts/                        31 Python helpers:
│   ├── discover.py                 scan a repo or website into a product brief
│   ├── analyze_music.py            measure tempo + phase from kicks (any pattern)
│   ├── edit_song.py                map song structure, score joins, build clean edits
│   ├── arrange_music.py            reorder whole sections on the measured grid
│   ├── compose.py                  original score cue to spotting (+ MIDI, stems, meter)
│   ├── gen_beat.py                 original phonk / minimal beat on request
│   ├── master_audio.py             master + energy/bass envelopes + cues.md
│   ├── sfx_synth.py                key-matched hits, risers, chimes, room tone (align pts)
│   ├── sound_plan.py               checks cause/loops/grids/continuity; mixes by role
│   ├── tts_vo.py                   free neural VO (edge-tts + SAPI fallback) → timeline.json
│   ├── mix_voice.py                duck music under narration + reverb tail + master
│   ├── clip_moments.py             shortlist footage moments + duplicate detection
│   ├── speed_ramp.py               velocity edits and smooth slow motion
│   ├── contact_sheet.py            labelled stills sheet + layout/readability checks
│   ├── film_report.py              cuts, light & sound shape; --gate before long renders
│   ├── verify_sync.py              cross-correlates rendered MP4 vs master (±20 ms)
│   ├── finish.py                   two-pass loudness, poster, poster baked as frame 0
│   ├── viewer_check.py             phone-size UI sheet, phone-speaker audio, scorecard
│   ├── transcribe.py, align.py, onsets.py, specview.py     voice & lyric forced alignment
│   ├── master_voice.py, edit_voice.py, *_captions.py       voice notes → timed captions
│   ├── cut_video.py                cut talking-head footage using the voice timemap
│   ├── blender_product_shot.py     photoreal device hero shots (headless Blender)
│   ├── blender_drive.py, blender_kit.py                    car rig, cameras, asset checks
│   └── doctor.py                   checks every core, voice, 3D, and viral dependency
├── requirements.txt                core Python deps (+ requirements-voice.txt)
└── assets/
    ├── template/                   Remotion starter: kit.jsx, theme.js, 4 formats
    └── sfx/                        260 CC0 sound effects, analyzed for safe reuse
viral-video-skills/                 zero-Blender Three.js / Canvas / SVG viral shorts engine
├── engine/                         render.mjs, preview.mjs, tts.py, audio_utils.py, contact_sheet.py
├── skills/                         8bit-pixel-explainer · 2d-in-3d-story · vox-doc-reel
└── examples/                       3 reference reels + 4×3 QA contact sheets
.agents/skills.json                 auto-registers video-studio + 3 viral skills in Antigravity
install/                            install.ps1 (Windows) · install.sh (macOS / Linux)
INSTALL.md                          step-by-step setup guide
dist/video-studio.skill             packaged skill for Claude Desktop / claude.ai
examples/jimmy-trailer/             public Jimmy trailer source
docs/                               README visual art & live GIF previews
```
</details>

---

## 🙏 Credits

- Tones, creative laws (hook, reading-time floors, "show the product in use"), planning rubric, strong-cue scoring, SFX selection, poster-as-frame-0, and share copy are adapted from [latent-spaces/brag](https://github.com/latent-spaces/brag) (MIT, © Shunit Haviv Hakimi).
- Viral 3D shorts style-bible & code-only rendering methodology inspired by *Goretska AI* ([How I Make ANY Style of Viral 3D Shorts with Antigravity for Free](https://www.youtube.com/watch?v=JmR5zS42Bt8)).
- Sound effects: [Kenney](https://kenney.nl/) (CC0) and Keyboard Soundpack #1 by unicae_games (CC0).
- Sound-design craft draws on Randy Thom (*Designing a Movie for Sound*), Walter Murch (*Dense Clarity, Clear Density*), and Apple WWDC17 *Designing Sound*.
- Built with [Remotion](https://www.remotion.dev/) (commercial use may require a [Remotion company license](https://www.remotion.dev/license)), [Three.js](https://threejs.org/), [Playwright](https://playwright.dev/), [FFmpeg](https://ffmpeg.org/), [Blender](https://www.blender.org/), and [edge-tts](https://github.com/rany2/edge-tts).

<p align="center"><sub>MIT licensed · built with Claude Code &amp; Antigravity</sub></p>
