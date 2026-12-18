<p align="center">
  <img src="docs/banner.png" alt="Video Studio: launch films, made in code. A skill for Claude Code." width="100%">
</p>

<p align="center">
  <b>Point Claude at your project. Get a film back: directed, scored and sound-designed.</b><br>
  Video Studio reads your repo, decides who the film is for, cuts to your song's real beats,<br>
  designs every sound, and watches the result the way your viewer will before you ever press play.
</p>

<p align="center">
  <img alt="Claude Code skill" src="https://img.shields.io/badge/Claude%20Code-skill-d97757?style=for-the-badge">
  <img alt="Remotion" src="https://img.shields.io/badge/Remotion-React-0b84f3?style=for-the-badge">
  <img alt="Sync" src="https://img.shields.io/badge/sync-%C2%B120%20ms-34d399?style=for-the-badge">
  <img alt="Loudness" src="https://img.shields.io/badge/master-%E2%88%9214%20LUFS-a78bfa?style=for-the-badge">
  <img alt="Sound designed" src="https://img.shields.io/badge/sound-designed%2C%20not%20looped-f0abfc?style=for-the-badge">
  <img alt="Formats" src="https://img.shields.io/badge/16%3A9%20%C2%B7%209%3A16%20%C2%B7%201%3A1%20%C2%B7%204%3A5-f5f5f7?style=for-the-badge&labelColor=111">
</p>

<p align="center">
  <a href="#watch">Watch</a> ·
  <a href="#sound">Sound</a> ·
  <a href="#direction">Direction</a> ·
  <a href="#gallery">Gallery</a> ·
  <a href="#just-ask">Just ask</a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="#quality-bar">Quality bar</a> ·
  <a href="#install">Install</a> ·
  <a href="#whats-inside">What's inside</a>
</p>

---

<a name="watch"></a>

## 🎬 Watch

<p align="center">
  <img src="docs/trailer.gif" alt="Jimmy &quot;Launched&quot;: a question is typed into the ask bar, Jimmy answers from what you saw on Tuesday, and the Jimmy mark resolves" width="100%">
</p>

<p align="center"><sub>
  <b>"Launched"</b>: the 112-second launch film for <b>Jimmy 1.0</b>, a Windows assistant, made with this skill from its codebase.<br>
  Silent preview here. The real cut plays the creator's song uncut, with a designed sound layer on top (<a href="#sound">how</a>).<br>
  Every UI is rebuilt from the product's code with invented demo data.
</sub></p>

<details>
<summary><b>See every chapter</b></summary>
<br>
<p align="center"><img src="docs/scenes.jpg" alt="Twelve frames from Launched: the ask bar, the answer with evidence, the Jimmy mark, cards, scrubbing the day, Private, Encrypted, Keep 30 days, feature tiles, 95 percent, how was my day, the download end card" width="100%"></p>
</details>

---

<a name="sound"></a>

## 🎧 Sound, designed (not decorated)

<p align="center"><img src="docs/sound-plan.png" alt="Loudness of Launched v7.2 (a flat wall, peak at 17 percent) against v8 (a build, two stop-downs, peak at 87 percent), and every sound of v8 by role" width="100%"></p>

The skill works the way a film sound team does, one role at a time, and its creative director signs the sound off
before anything ships. Random effects sprinkled on cuts read as a loop; these rules are why it doesn't do that:

| The rule | In practice |
|---|---|
| **Spot it first** | Watch the cut silent; write whose ears we're in, where it goes quiet, and the one sound we'll remember. |
| **Real recordings first** | Engines, tyres, keys and clicks come from real recordings (with your OK to download). Synthesis is for chimes, subs, risers and drones. |
| **The hero is a performance** | An engine or a product sound is one continuous take across the cuts: it changes perspective, it never restarts. |
| **Effects follow the action** | Never a beat grid. A whoosh only when something passes the lens; a click where something is clicked. |
| **Two and a half** | At most two sounds of one kind at once (Walter Murch); the third turns to mush. |
| **Your song stays uncut** | It gets level rides and one-beat stop-downs instead of cuts, so the film still builds to a late peak. |
| **Checked, then signed off** | `sound_plan.py` refuses sounds with no cause, loops, grids and gaps; the director scores the mix eyes-closed, muted, on a phone and on headphones. |

**No song? It writes one.** `compose.py` scores an original cue to the film's exact moments (the build, the stop-down,
the hit, the closing note) with MIDI and stems, and checks that it survives a phone speaker the way library tracks do.
You hear the versions and pick, or pick a library track instead. `sfx_synth.py` makes hits, risers, chimes and room
tone in the film's key, each with the exact frame it lands on.

---

<a name="direction"></a>

## 🧭 Directed, then watched like a viewer

Before a frame is built, a creative-director persona asks the questions a real one would:

- **Who is it for, and where will they see it?** An audience card: the person, the platform, their moment, what they must
  feel at second 2 and at the end, the one thing they should do, and what would make them cringe.
- **Safe or bold?** It brings both. When being ignored is the risk (a launch in a crowded feed) it argues for bold;
  when being misunderstood is (an apology, a pitch), clarity wins. Bold still has to fit the mood.
- **Does the idea survive the gate?** Before any long render, `film_report.py --gate` measures the animatic (shot
  rhythm, a quiet open, a late peak, a stop-down, light that changes) and a 10-point scorecard has to pass.
- **Would the viewer keep watching?** `viewer_check.py` puts the finished film inside a phone's app UI, plays it through a
  phone-speaker model, checks the hook, the frames and the ending, and the director fills in a scorecard as that
  viewer: where they'd swipe, what they'd cringe at, whether they'd send it. Below 12 of 16, it goes back for fixes.

---

<a name="gallery"></a>

## 🎞️ Not just launch films

Same skill, same quality checks, very different films. Ask for a mood, a format or a feeling and it picks the craft.

<table>
<tr>
  <td width="40%" valign="top"><img src="docs/showreel.gif" alt="Motion design showreel: bold type, easing curves, dot grids, an orange end card" width="100%"></td>
  <td valign="top">
    <h3>Motion-design showreel</h3>
    <i>"make me a 15-second motion showreel"</i><br><br>
    Six scenes, each a different craft: squash &amp; stretch, easing curves, staggered dot
    grids, layered depth, path animation, a type-led end card. Bold editorial type on a
    120 BPM grid, every move landing on the beat.
    <br><br><sub>15 s · 16:9 · Remotion</sub>
  </td>
</tr>
<tr>
  <td valign="top"><img src="docs/kafy.gif" alt="Creator trailer: KAFY IS LIVE, stat counters, game titles, Adhrit Verma aka Kafy" width="100%"></td>
  <td valign="top">
    <h3>Creator / channel trailer</h3>
    <i>"a trailer for my streaming channel, type and graphics only"</i><br><br>
    A person as a brand: live badge, game-title walls, a mock stream, counters that count
    up, bar charts, interests as cards, then the name. Real channel facts only. Sound
    effects locked to a 120 BPM grid, with a stem and cue times so the creator can drop in
    their own music.
    <br><br><sub>20 s · 16:9 + 9:16 · <a href="https://www.youtube.com/@kafydier">@kafydier</a></sub>
  </td>
</tr>
<tr>
  <td valign="top" align="center"><img src="docs/expression-360.gif" alt="Blender reel: a coloured ring rolls down a neon track into the EXPRESSION 360 logo" width="60%"></td>
  <td valign="top">
    <h3>3D logo reel in Blender</h3>
    <i>"a vertical 3D reveal for our event logo"</i><br><br>
    The whole film is one headless Blender scene: a ring rolls down a glowing track,
    leaps, and lands as the "O" of the logo, which settles into a reflective floor. Camera
    cuts on the storyboard panels, rendered with EEVEE.
    <br><br><sub>12 s · 9:16 · Blender</sub>
  </td>
</tr>
</table>

### More formats it has made

| Format | What it does |
|---|---|
| 🎙️ **Voice-note reels** | Turns a spoken voice note into a reel: the voice is cleaned and levelled, pauses tightened, and every word appears as it's spoken (forced-aligned), Hinglish on screen with English subtitles beneath. Scenes are illustrated (a plant that grows across the week) or built from the speaker's own clips. |
| ✍️ **Handwritten lyric edits** | One sung line at a time, written by a glowing nib in script as it's sung. Lyrics are aligned to the separated vocal, not guessed by speech recognition, so each word lands on the syllable. |
| 💌 **Personal gift films** | Birthdays, apologies, "I'm proud of you" films built from a short story interview, the sender's own words and the recipient's photos and clips: cuts on every beat, memory walls, split strips, a slow-motion smile, a handwritten last line. |
| 🎬 **Commentary reels** | A spoken opinion piece with word-synced captions, chaptered, over relevant stills, ending on a single line of type. |
| 🔁 **Template fills** | Send a reel you like as a template; it keeps that reel's timing and structure and fills it with your moments. |

<sub>Personal films stay private: the gallery above shows only work its owner chose to share.</sub>

---

<a name="just-ask"></a>

## 💬 Just ask

No templates to fill in. Talk to Claude Code from inside any project:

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
    <code>a 15-second Reel about the new search</code><br>
    <sub>9:16 with platform safe areas, a hook in the first 2 seconds.</sub>
  </td>
  <td valign="top">
    <code>more adrenaline, one skill per shot</code><br>
    <sub>Re-cuts only the named scenes, re-checks, re-renders as v2.</sub>
  </td>
</tr>
<tr>
  <td valign="top">
    <code>score it yourself, no library track</code><br>
    <sub>Writes three versions of an original cue to the film's moments; you pick by ear.</sub>
  </td>
  <td valign="top">
    <code>the sound feels random, fix it</code><br>
    <sub>Rebuilds the sound plan: every sound gets a cause, the loops go, the engine plays through.</sub>
  </td>
</tr>
<tr>
  <td valign="top">
    <code>/brag</code><br>
    <sub>Quick mode: it decides style, tone and sound and tells you what it chose.</sub>
  </td>
  <td valign="top">
    <code>end on "Coming soon" instead</code><br>
    <sub>Small notes, small diffs. Earlier versions are never overwritten.</sub>
  </td>
</tr>
</table>

---

<a name="how-it-works"></a>

## ⚙️ How it works

<p align="center"><img src="docs/pipeline.png" alt="Discover, Brief, Sound, Build, Review, Verify" width="100%"></p>

<table>
  <tr>
    <td width="33%" valign="top">
      <h3>🔎 It studies first</h3>
      Your README, your real UI labels, your flow. The film is about the actual product:
      real features, true numbers, no generic SaaS filler.
    </td>
    <td width="33%" valign="top">
      <h3>🎵 It hears the song</h3>
      Kicks, tempo and drops are <b>measured</b>, even syncopated 3‑3‑2 phonk. Your song
      plays uncut, or it writes an original score to the film's exact moments.
      Every effect has a cause on screen.
    </td>
    <td width="33%" valign="top">
      <h3>🎥 It moves like a camera</h3>
      The camera always glides. The beat drives the <i>elements</i> and the
      <i>transitions</i>, never a shaky lens.
    </td>
  </tr>
  <tr>
    <td valign="top">
      <h3>🧩 It builds in React</h3>
      Remotion scenes with a theme-driven kit: CSS-3D UI, kinetic type, counting
      numbers, light, and four aspect ratios from one storyboard.
    </td>
    <td valign="top">
      <h3>🖼️ It looks before it renders</h3>
      Stills at phone size cost seconds; renders cost minutes. A go/no-go gate runs
      before anything long, and every frame is judged like a designer would.
    </td>
    <td valign="top">
      <h3>✅ It watches like a viewer</h3>
      Sync is measured on the rendered MP4, the mix is mastered, and the film is checked
      on a phone, muted and with sound, before it's called done.
    </td>
  </tr>
</table>

---

<a name="quality-bar"></a>

## 📏 The quality bar

Every render is checked against numbers, not vibes:

| Check | Target | How |
|---|---|---|
| **Music sync** | within ±20 ms, no drift | `verify_sync.py` cross-correlates the rendered audio with the master |
| **Loudness** | −14 LUFS, ≤ −1 dBTP | two-pass `loudnorm`; `finish.py` re-normalises if effects push it off |
| **Readability** | ≥ 0.3 s per word, once settled | `[readability]` warnings in the render log |
| **Layout** | nothing off the frame, no orphaned last word | `[layout]` warnings from the kit, shown on every contact sheet |
| **Song edits** | joins ≥ 0.93 similarity, on bar lines | `edit_song.py --join` scores each join before it is used |
| **Sound design** | every sound has a cause; no restart loops, no grids, the hero never stops at a cut | `sound_plan.py check`, then the creative director's sound sign-off (13/16) |
| **Film gate** | varied shot lengths, quiet open, late peak, a stop-down, light that changes | `film_report.py --gate` before any long render |
| **The viewer** | works muted and on a phone speaker, no swipe in 3 s, no cringe | `viewer_check.py`: phone-size sheet in the app's UI + a scorecard (12/16) |
| **Original music** | follows the level line, hits within ±12 ms, survives a phone | `compose.py`'s meter (two library tracks measured as the bar) |
| **Honesty** | real features, invented demo data | built into the workflow, never the user's real data |

---

<a name="install"></a>

## 📦 Install

**Claude Code**: clone, run the installer, start a new session.

```bash
git clone https://github.com/Adhrit-Verma/video-studio.git
cd video-studio
bash install/install.sh                                         # macOS / Linux
powershell -ExecutionPolicy Bypass -File install\install.ps1    # Windows
```

Add `--voice` / `-Voice` for voice-note and lyric tools, `--blender` / `-Blender` for photoreal
product shots, or `--all` / `-All` to also install missing Node, ffmpeg and Python.
Or just tell Claude Code on the new machine: *"install the video-studio skill from
github.com/Adhrit-Verma/video-studio"*; **[INSTALL.md](INSTALL.md)** walks it through every step.

| Part | Needs |
|---|---|
| Core | Node 18+ · ffmpeg · Python 3.10+ with numpy, Pillow, scipy |
| Voice / lyrics *(optional)* | Python 3.10–3.12 · faster-whisper · torch + torchaudio |
| Product shots *(optional)* | Blender 4.2+ |

Check any machine with `python video-studio/scripts/doctor.py`.

**claude.ai / Claude desktop:** download [`dist/video-studio.skill`](dist/video-studio.skill) and add it under
**Settings → Capabilities → Skills**.

> **Laptop-friendly by design.** Iterate with stills and half-scale drafts; render full-res once,
> at Remotion's default concurrency.

---

<a name="whats-inside"></a>

## 🗂️ What's inside

```
video-studio/                 the skill
├── SKILL.md                  the workflow Claude follows (discover → brief → … → deliver)
├── references/               styles, camera, tones, moods, editing footage, personal films, trends,
│                             techniques, sound, sound design, music direction, the creative
│                             director (ideas, safe vs bold, the gate), car films, formats, honesty
├── scripts/
│   ├── discover.py           read a repo or site into a product brief
│   ├── analyze_music.py      measure tempo + phase from the kicks (any pattern)
│   ├── edit_song.py          map a song, score joins, build a smooth edit
│   ├── compose.py            an original score cue written to the film's spotting (+ MIDI, stems, meter)
│   ├── sfx_synth.py          made effects in the film's key: hits, risers, chimes, rooms (align points)
│   ├── sound_plan.py         the film's sound plan: checks every sound's cause, loops, grids; mixes by role
│   ├── gen_beat.py           an original beat when there's no song
│   ├── master_audio.py       master, energy/bass envelopes, strongest cues
│   ├── contact_sheet.py      stills → a labelled sheet + layout warnings
│   ├── clip_moments.py       shortlist usable moments in clips/photos, flag duplicates, contact sheets
│   ├── speed_ramp.py         velocity edits and smooth slow motion as new clips
│   ├── verify_sync.py        measure sync on the rendered file
│   ├── finish.py             final loudness, poster, poster as frame 0
│   ├── film_report.py        measure any film (cuts, light, sound shape); --gate before long renders
│   ├── viewer_check.py       the end-viewer check: phone size, muted, phone speaker, scorecard
│   ├── transcribe.py, align.py, onsets.py, specview.py      voice + lyric timing
│   ├── master_voice.py, edit_voice.py, *_captions.py        voice notes → captions
│   ├── blender_product_shot.py   photoreal device shots (headless Blender)
│   ├── blender_drive.py, blender_kit.py   car films: driving rig, cameras, render setup, asset checks
│   ├── cut_video.py          cut a talking-head video with its voice edit (timemap)
│   └── doctor.py             what this machine has and lacks
├── requirements.txt          core Python packages (+ requirements-voice.txt)
└── assets/
    ├── template/             the Remotion starter: kit.jsx, theme.js, 4 formats
    └── sfx/                  CC0 sound effects, analysed for safe reuse
install/                      install.ps1 (Windows) · install.sh (macOS/Linux)
INSTALL.md                    step-by-step setup, written for Claude Code to follow
dist/video-studio.skill       the packaged skill
examples/jimmy-trailer/       an earlier Jimmy trailer (60 s), as source
docs/                         README art (rendered with the skill's own kit)
```

---

## 🙏 Credits

- Tones, creative laws (hook, reading-time floors, "show the product in use"), the planning rubric,
  strong-cue scoring, the SFX selection method, poster-as-frame-0 and share copy are adapted from
  [latent-spaces/brag](https://github.com/latent-spaces/brag) (MIT, © Shunit Haviv Hakimi),
  re-implemented for this Remotion workflow.
- Sound effects: [Kenney](https://kenney.nl/) (CC0) and Keyboard Soundpack #1 by unicae_games (CC0).
- The sound-design method draws on Randy Thom ("Designing a Movie for Sound"), Walter Murch ("Dense Clarity, Clear
  Density"), Apple's WWDC17 "Designing Sound", and the trailer editors and composers studied for `music-direction.md`.
- Built with [Remotion](https://www.remotion.dev/). Rendering videos commercially may need a
  [Remotion company license](https://www.remotion.dev/license).

<p align="center"><sub>MIT licensed · made with Claude Code</sub></p>
