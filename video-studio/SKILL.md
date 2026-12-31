---
name: video-studio
description: Make videos in code with Remotion (React), Three.js/HTML-Canvas (no Blender), or Blender in any style, tone and mood - launch videos and short "brag" clips, teasers, trailers, car films, promos and ads, feature explainers, viral 3D/2D shorts (8-bit pixel 3D explainers, 2D-in-3D stickman stories, Vox documentary reels), demos, changelogs, pitch videos, brand films, animated infographics, social clips for Reels, TikTok, Shorts, YouTube and LinkedIn, and personal films cut from the user's own photos and clips (birthday, anniversary, love and apology films, couple and friendship edits, memory montages, photo dumps, lyric edits, velocity edits and other trend formats), and face-cam videos (raw webcam or phone talking footage given a DSLR look, or the person put in costume inside a story scene). Can also reverse-engineer a reference video's style into a reusable skill pack and generate free neural voiceovers (`tts_vo.py`). Analyzes the subject (codebase, repo, live website, docs, or footage plus the story behind it), asks for purpose, focus, style or mood, camera, tone and sound (or decides in quick mode), then builds scenes with measured beat-sync or voiceover timing, CC0 sound effects and a finished mix, and delivers 16:9, 9:16, 1:1 and 4:5 exports with a poster frame and share caption. Use whenever the user wants any video, animation, motion graphic or edit about an app, product, project, website, feature, company, event, idea or person, says "brag about this", "make a launch video" or "make a video for my girlfriend/friend/mom", wants a video synced to a song or voiceover, wants a viral 8-bit/2D-in-3D/Vox-style reel, or wants a video re-cut, restyled, re-timed or made vertical - even if they never mention Remotion.
---

# Video studio

Make the video the user asks for, not a house style. This skill is a process and a
toolkit: **understand the subject → ask what the user wants → lock the look with style
frames → storyboard → build with the kit → finish the sound → review stills → render →
verify → deliver.** The catalogues in `references/` are vocabulary to offer the user,
not a template to copy. **Personal films** (gifts, love, apologies, birthdays, friends) follow
the same flow, but discovery is a story interview and a footage log, and the look comes from
the recipient's taste and a mood, not a product brand (`references/personal-films.md`).

## Principles (general, earned the hard way)
- **The user chooses style, camera, tone, focus and feel.** Offer concrete options with a
  recommendation; don't default silently to any one aesthetic. If they'd rather not
  choose, decide from the product and say what you chose (quick mode).
- **Know who it is for.** An audience card (who, where it plays, their moment, what they must feel
  and do, what they'd cringe at) comes before any idea; where it plays sets frame 0, sound, text size
  and length. → `references/brief.md`
- **Bring a safe and a bold direction.** Read the stakes; when being ignored costs most, go bold.
  Bold breaks one rule of the form for the idea and must fit the mood; in sincere or high-clarity
  films it is bold honesty, never bold effects. → `references/creative-director.md`
- **The hook is everything.** The first 2 seconds decide whether anyone keeps watching;
  plan the hook first. After one viewing a stranger knows what it is, who it's for and
  how to get it.
- **Be about the real thing.** Use the product's actual features, words and brand (from
  discovery); show the product *in use* (entry → key action → result) where the story
  lives. No abstract filler, no generic SaaS language.
- **Every scene earns a different technique.** Repeating one pattern (headline, then a
  panel, then a headline…) reads as a slideshow in any style.
- **Readable, not rushed.** Pace comes from motion and cuts; every line people read holds
  ~0.3 s per word (a label ~0.8 s) once settled. Fast in, then hold.
- **Camera smooth, elements on the beat.** The camera (pans, pushes, tracking) is always one
  continuous eased move: never kick-punched, stepped or shaken. The music drives element
  entrances (snapped to measured kicks) and scene transitions only. → `references/camera.md`
- **Emotion first, effects last.** A cut serves the feeling before the beat (Murch: emotion
  51%, rhythm 10%). Every effect must answer "what feeling does this add?". Energy devices
  (glitch, flash frames, whips, a cut on every beat) never go in tender or sincere moments.
  → `references/editing.md`, `references/moods.md`
- **The mood fits the purpose.** Cute, romantic, sincere, nostalgic, hype… each sets pace,
  motion, type, grade and sound. If a request fights the purpose ("high energy" on an
  apology), say so and propose a fit; don't just comply. An apology cut like a hype reel was
  dismissed by its recipient as "faltu" (rubbish).
- **Personal films are about two people.** The recipient's taste (reels they love) sets the
  look; the sender's own words and specific memories are the message. Never ship a message
  film made only of someone else's lyrics or generic lines. → `references/personal-films.md`
- **Footage is chosen by eye.** `clip_moments.py` shortlists, a shot log decides, and every
  shot has a reason. Never assign clips by rotating through them on the beat grid.
- **Timing is on a grid.** Entrances start on beats/8ths (or voiceover words), never
  on arbitrary fractions; with music, the grid is *measured*, the biggest moments sit on
  the strongest cues, and sync is verified on the rendered file.
- **Sound by default, mixed like an audio artist.** A music bed plus well-timed effects in one
  room, low end in mono, checked on a phone speaker; silence only when chosen. The user picks the
  music: a royalty-free library track (2-3 picks) or an original score written to the film's
  spotting (`compose.py`, 3 seeds, meter green). Whooshes, hits, risers, foley and rooms can be
  made in the film's key (`sfx_synth.py`). Old generated beats only when asked for.
- **Idea first, sound second, picture third.** Trailers, car films and story films get one
  "because X, Y changes" sentence, then an animatic cut to the real track. It must play as a
  finished film with the eyes closed. → `references/creative-director.md`, `references/music-direction.md`
- **No long render before the gate.** Anything over ~30 minutes of rendering needs an animatic
  with sound that passes `film_report.py --gate` and the scorecard, and the user's yes.
- **Look before rendering.** Style frames before building, contact sheets before every
  full render; stills cost seconds, renders minutes. Every frame should be postable.
- **Sound is designed, not decorated.** A spotting session and a sound map first; real recordings for anything real;
  the hero sound is one continuous performance across the cuts (perspective changes, never restarts); effects follow the
  action, never a grid; two-and-a-half sounds of a kind at most; one signature sound; the creative director signs off the
  sound (`references/sound-design.md`, `sound_plan.py check|mix`). A mix of chopped, looping effects was rejected outright.
- **Watch it as the viewer before calling it done.** Phone size, muted and with sound, as the
  person on the audience card: `viewer_check.py` + its scorecard. Every "I'd swipe" and every
  cringe gets fixed or answered, then check again.
- **Honest and private.** Only real features and true numbers; never the user's real
  data or any secret on screen; the user's own music rights.

**For trailers, car, story, mood or character films, work as the creative director** in `references/creative-director.md`:
idea → treatment → beats → the one image → sound-first animatic → **the gate** → stills → render.

## Workflow

### 1. Discover the subject
A project folder, a repo URL (clone it shallow into the scratchpad), a live website, or
other material. `python <skill>/scripts/discover.py <folder-or-url> --out brief`, then
read the README, the main UI files and the user flow it points to (or the rendered site
in a browser). Secret files are never read. Answer the planning rubric and write a short
product brief (pitch, audience, flow worth showing, ranked features, proof points, brand
tokens, assets, suggested tone, draft caption, gaps).
→ `references/discovery.md`

**Personal footage** (photos and clips of people, a song that means something): run the
story interview first (`personal-films.md` §1): the one feeling, the recipient's taste and
reference reels, 3-6 specific memories, inside jokes, the sender's own words, boundaries.
Then `python <skill>/scripts/clip_moments.py <media folder> --out out/moments`, **look at the
contact sheets**, and write a shot log (`brief/shots.md`) with the money moments marked.
Don't build a message film without the memories and the sender's words.
→ `references/personal-films.md`, `references/editing.md`

### 2. Brief: ask the user (or quick mode)
Two short rounds with options (use the structured question tool if available; up to 4
questions each, recommended option first):
- **Round 1:** purpose · focus (the flow and discovered features) + the one takeaway ·
  formats · length.
- **Round 2:** style direction · camera language · tone (sets copy voice, pacing,
  transitions, motion preset, SFX density) · sound (library track / original score / own track /
  voiceover / silent; effects on) · end-card text and CTA.
**Quick mode:** when the user says "just make it", "/brag", gives only flags
(`--tone --format --duration --no-music --no-sfx --voice --title`), infer everything from
the rubric and state the choices in one message. If the user gives references ("like
X"), extract the traits and confirm them. Write the agreed creative brief to
`brief/brief.md`.
**Personal films:** Round 1 is the story interview; Round 2 picks the **mood** (or a mood
arc, e.g. cute → romantic → sincere), format, length (30-90 s lands best) and sound. For a
trend format, check what's current and extract traits from the recipient's reference
reels rather than a fixed list.
→ `references/brief.md`, `references/styles.md`, `references/camera.md`, `references/tones.md`,
`references/moods.md`, `references/trends.md`

### 3. Scaffold
```bash
cp -r <skill>/assets/template <where-the-user-wants>/video && cd <that>/video && npm install
```
Set `src/theme.js` from the chosen style + brand (font, colours, surface, headline,
motion preset from the tone, grain). Timing lives in `video.json` (with music: its BPM;
voiceover or none: `bpm: 60` so units are seconds). Needs Node 18+, ffmpeg, Python with
numpy and Pillow: on a new machine run `python <skill>/scripts/doctor.py` first (it lists
what's missing and how to fix it; the repo's INSTALL.md and `install/` do the setup).
Keep the folder out of the product's git unless asked.

### 4. Style frames
Build 2-3 representative moments (a type scene, a UI scene, the end card) with the
theme, render them with `contact_sheet.py`, and show them. Adjust the theme until the
user likes the look. Cheap now, expensive later.

### 5. Sound and timing
- Trailers, car and launch films: spot the film and choose the track first (`references/music-direction.md`).
- Music: own/library track → `analyze_music.py` (after looking at the track's
  structure). Original score → `compose.py brief/cue.json --stems` written from the spotting (level line,
  stop-downs, hit points, button), 3 seeds, every meter line PASS, the user listens and picks; its
  `score-sync.json` is the sync file (it also lists every note, so picture can land on notes).
  Phonk/minimal beats, only on request → `gen_beat.py`. Track shorter than the story, or its calm and
  full parts in the wrong places? → `arrange_music.py` re-orders whole sections on the
  measured grid (video.json `arrangement`), but **never on the user's own song** unless
  they ask: a user rejected a re-arranged favourite ("don't do cuts on the songs, just
  match the story with the beat"). Fit the story to the song's own structure instead.
  Song longer than the film and the user OK'd an edit? → `edit_song.py`: `--map` (bars,
  sections, real drops), `--join OUT:IN` (seamlessness, want ≥ 0.93), then `--segments`
  with 1-2 joins builds the mastered edit + props (kicks measured on the edit itself).
  Otherwise `master_audio.py`: the master, per-frame `energy`/`bass` for audio-reactive
  visuals, and `out/cues.md` (the strongest beats).
- Voice-led films: `mix_voice.py` lays the voice lines over the uncut song, ducks the
  music under each one, adds a reverb tail after the last note and masters to -14 LUFS.
- Sound design: spot it, write `brief/sound-map.md` and `brief/sound.json` (every sound with its cause), gather real
  sources first, `sound_plan.py check` (no FAIL), `sound_plan.py mix`, then the director's sound review. → `references/sound-design.md`
- Effects: UI sounds from `<skill>/assets/sfx/` with `sfx-analysis.md` (low high-frequency
  risk for anything repeated); whooshes, hits, risers, suck-backs, foley, room tone and beds from
  `sfx_synth.py kit --key <key>`, placed by each file's align point; density by tone; mixed in one room.
- Voiceover (only when asked): write for the ear, generate it first, fit scenes to it,
  duck the music.
→ `references/sound.md` (every sync failure mode and its fix, SFX mixing, cues)

### 6. Storyboard (show it as a table, get a yes)
One row per scene: time (beats or seconds) · what's on screen / said · technique ·
camera move · sound (cue lock, effects). The hook first; the flow as the centerpiece;
reveals on the strongest cues, drops or key words; pauses on gaps; the end card on the
calm part. A different technique per scene. Spell out what arrives one by one and what
interaction is simulated, and check every line's reading time against its hold.
Footage films: each row names its shot-log ids, the mood of the section, and why the cut
falls where it does (on the action, the look, the completed smile, the beat). Shot
lengths vary with the emotion; the money moments get the strongest musical cues and the
longest holds.
→ `references/techniques.md`, `references/editing.md`
**Before a Blender film or any long render:** cut an animatic with the real track, then
`python <skill>/scripts/film_report.py animatic.mp4 --gate` (`--clay` for grey boxes) and the
scorecard in `creative-director.md`. A fail goes back to this step, not to the render queue.

### 7. Build
Scenes in `src/Video.jsx` using `src/kit.jsx` (all visuals read `theme.js`). Reuse the
product's real components where they render without a backend; otherwise mock UI as
components using the product's real labels; real screenshots only on invented data.
Place `<Sfx>` next to the visual it belongs to; `<Stream keys>` for typing. Branch layouts
per format as you go.
→ `references/css-3d.md` (kit API + rules that silently break 3D),
`references/formats.md`, `references/assets-and-honesty.md`

### 8. Review stills and self-check
`python <skill>/scripts/contact_sheet.py --comp Film --beats <one per scene, just after entrances, plus a few mid-transition>`
(and `--comp FilmTall --safe reels|tiktok|shorts` for tall). **Look at them at phone size (390 px wide) first**: on the
first test clip the full-size stills looked fine, while at phone size the core idea (notes lighting as they sound) was thin
lines nobody would read. Check: cropped or
overlapping elements, contrast (AA), text in unsafe zones, two scenes that look alike,
muddy crossfades, anything off-brief. Then the checklist:
- the hook works in 2 s; the real product (ideally in use) is on screen;
- every read line holds long enough (no `[readability]` warnings in the render log);
- no `[layout]` warnings (text off the frame, a headline leaving one word on its last
  line): `contact_sheet.py` prints them, and the kit's `LayoutCheck` logs them in renders;
- 1-3 big moments sit on strong cues; sequential accents on the grid;
- effects are present, sparse and soft (unless the brief says otherwise); something
  breathes with the music when it fits the tone;
- the length matches the brief; the caption is drafted.
Personal films, also the **recipient test** (`editing.md` §11):
- a smile in the first 3 s, and something only the sender would know;
- every frame flattering, with no blur, legs-only or mid-blink shots;
- the mood holds per section, and no effect looks like a template;
- the message is in the sender's words.
Fix, re-sheet the changed scenes.

### 9. Render, verify, finish
```bash
npx remotion render src/index.js Film out/film.mp4 [--props=out/props.json]
npx remotion render src/index.js FilmTall out/film-tall.mp4 [--props=out/props.json]
python <skill>/scripts/verify_sync.py out/film.mp4                   # with music
python <skill>/scripts/finish.py out/film.mp4 --beat <strongest settled moment>
```
Targets: net render offset within ±20 ms and no tempo drift (the script says IN SYNC or
prints the fix); -14 LUFS, ≤ -1 dBTP (`finish.py` re-normalizes the final mix if the
effects pushed it off); the poster is a settled, postable frame, baked in as frame 0.
Don't overwrite a render the user already has: version the names (`film-v2.mp4`).
**Then the viewer check:** `python <skill>/scripts/viewer_check.py out/film.mp4 --where reels|x|youtube|site|gift`.
Look at `phone-sheet.jpg` (the film at real phone size inside the app's UI) and fill the scorecard in
`viewer-check.md` *as the person on the audience card*: where they'd swipe, what they'd cringe at,
whether they'd send it. Go at 12/16, no zero, nothing to swipe at before 3 s; otherwise fix and re-run.
Offer `phone-preview.mp4` for the user's own phone: their thumb is the real test.

### 10. Deliver and iterate
Write `out/share-copy.txt` (1-3 sentences in the tone, postable as-is; variants go in
`out/share-copy-variants.md`). Send the file(s) and the poster. Report in plain words:
scene list, what the sound does where, measured sync/loudness, file locations, how to
re-render, posting notes for social (upload the poster as the custom thumbnail).
Offer to re-roll a scene or try another tone.
On feedback: restate the problem in the user's terms, change only the named scenes,
re-sheet, re-render. When the user rejects a direction (e.g. a style or a 3D treatment),
record why in `brief/brief.md` so it isn't repeated.

## Optional: photoreal product shots
Blender, headless, for devices/objects (not UI, rarely type). Needs the user's OK to
install. → `references/blender.md`, `scripts/blender_product_shot.py`

## Optional: realistic 3D worlds and car films
A car trailer, or any film set in a believable 3D place. Claude writes the code, cameras and rig;
**hero models, buildings, light and ground come from real assets**, never modelled from scratch.
Find the idea → study target clips shot by shot → pick and vet assets → block in clay **over the real track** →
pass the gate → build in stages, each compared with the target frame → time real frames → render → finish the sound.
`scripts/blender_drive.py` has the car rig, cameras, GPU render settings and an asset inspector;
the Sculta CLI makes quick hard-surface filler. → `references/car-films.md`

## Optional: viral 3D & editorial shorts (Three.js / HTML-Canvas, no Blender)
Stylized short-form formats built purely in code via `../viral-video-skills/` (headless Chromium + FFmpeg) with zero Blender overhead and three reusable Antigravity style skills auto-registered in `../.agents/skills.json`:
- **`8bit-pixel-explainer`** — low-res 5× integer-scaled Three.js cutaways with Bayer dithering, voxel particles, retro HUD, and 128 BPM chiptune.
- **`2d-in-3d-story`** — 8 FPS line-boil 2D ink stickman characters inside painterly CanvasTexture 3D rooms with warm/cool lighting contrast and real shadows.
- **`vox-doc-reel`** — archival cream newsprint, animated paper grain, yellow highlighter sweeps, custom SVG maps, red-string dossiers, and rubber-stamp slams.
Generate free neural narration + exact `timeline.json` with `scripts/tts_vo.py` (`edge-tts` + Windows SAPI fallback), then bridge finished MP4s back through `scripts/film_report.py`, `scripts/finish.py`, and `scripts/viewer_check.py --where reels`. → `references/viral-shorts.md`

## Optional: previs, paid AI shots, and fixes in post
For shots this machine can't make (acting people, storms, crowds): block the film in grey 3D, let a paid video model follow it, then fix single
faults in code instead of regenerating. Paid generation only with the user's OK on a written cost estimate; previs and fixes are free
and local. → `references/previs-generate-fix.md`

## Optional: comeback / hype reels from a creator's own footage
Gaming montages, "I'm back" reels, stream highlights: a user-approved formula with its own fast engine.
`scripts/yt_scout.py` finds the moments, `scripts/beat_reel.py` cuts them on measured drums. → `references/comeback-reel.md`

## Optional: face-cam videos (webcam or phone talking footage)
Turn a raw recording into a premium video: spoken instructions answered on screen, a DSLR look with no cut-out edge, and short story
scenes with the person in costume inside a 3D world. User-approved. `scripts/facecam.py`, `scripts/blender_carpet.py` → `references/face-cam.md`

## Practical traps
- Shell heredocs mangle code with quotes, `$` and backslashes: write files with the
  file tool, then run them.
- Background jobs may stop around 10 minutes: render long jobs (Blender, long films) in
  chunks and resume.
- On Windows, call `npx`/`node` through a shell from Python (`shell=True`).
- A still of an element that fades in exactly on beat n shows nothing at frame n:
  sample a little after.
- An `<Sfx>` inside a scene stops at the scene's end: give ringing tails room.
- Don't push render settings on laptops: `--concurrency` well above the default plus
  `--gl=angle` crashed a 16-thread / 15 GB machine outright. Keep the default concurrency,
  no GPU flags, and ask before any benchmark. Iterate with contact sheets,
  `--frames=a-b` scene renders and `--scale=0.5` drafts; render full-res once at the end.
- `CameraMotionBlur` renders its subtree once per sample (6 samples = 6× the cost of
  that scene): keep it to short, fast moves.
- Remotion can't remap time inside a clip: build speed ramps and smooth slow motion as new
  clip files with `scripts/speed_ramp.py`, then place them like any clip.
- Long footage films: render in `--frames` chunks with `--muted`, concat, and mux the song
  once (`ffmpeg -f concat … -i song -c:v copy -c:a aac`). Per-chunk audio leaves AAC gaps at
  the joins. Re-render only the chunks a fix touches.

## Files
- `assets/template/`: Remotion project (`video.json`, `src/theme.js`, `src/kit.jsx`,
  placeholder `src/Video.jsx`, `src/Root.jsx` with 16:9 / 9:16 / 1:1 / 4:5,
  `tools/stills.mjs`).
- `assets/sfx/`: CC0 sound effects (impact, interface, ui, casino, keyboard) with
  `sfx-analysis.md/json` (brightness, high-frequency risk, suggested uses).
- `scripts/`: `discover.py`, `analyze_music.py`, `edit_song.py`, `arrange_music.py`, `gen_beat.py`, `master_audio.py`,
  `mix_voice.py`, `verify_sync.py`, `contact_sheet.py`, `finish.py`, `clip_moments.py` (footage
  shortlist, duplicate photos, contact sheets), `speed_ramp.py` (velocity / slow motion),
  `blender_product_shot.py`, `blender_drive.py` (driving car rig, mounted / tracking cameras, Cycles
  setup, `--inspect` for downloaded models), `film_report.py` (measures cuts, light and loudness of any film;
  `--gate` is the go/no-go before a long render), `compose.py` (original score cues written to the spotting,
  with MIDI, stems and a meter), `sfx_synth.py` (made effects in the film's key, with align points),
  `sound_plan.py` (the film's sound plan: checks causes, loops, grids, continuity, density; mixes by role with perspective),
  `viewer_check.py` (the end-viewer check: phone-size sheet, phone-speaker audio, hook, frames, ending),
  `tts_vo.py` (free neural narration via `edge-tts` + Windows SAPI fallback → 48 kHz WAVs + `timeline.json`),
  `beat_reel.py` (beat-cut footage reel engine: split panels, logo windows, motion graphics, 9:16 and 16:9, no Remotion),
  `eyes_ears.py` (reads any video's picture and sound on one timeline: study the user's own edits with it, and check yours; a creator's own style notes, when there are any, are in `references/*-style.md`),
  `facecam.py` (webcam clean-up, DSLR look, head tracking, T-shirt to kurta), `blender_carpet.py` (story scene: flying carpet, desert, 3D pagdi on the tracked head),
  `yt_scout.py` (thumbnail sheets of a long YouTube video or stream, then grab just the seconds you need),
  `doctor.py` (what this machine has / lacks).
  Voice and lyrics (Python 3.10-3.12 + `requirements-voice.txt`): `transcribe.py`
  (faster-whisper word timestamps), `align.py` (forced-align known lyrics to a vocal, far
  tighter than Whisper on singing), `onsets.py` (vocal syllable starts), `specview.py`
  (spectrogram + word marks to check sync by eye), `master_voice.py` / `edit_voice.py`
  (clean, level and tighten a voice note; writes a timemap), `build_captions.py` /
  `retime_captions.py` (captions through that timemap / snapped to the real speech).
  Usage in each docstring.
- `references/`: `discovery.md`, `brief.md`, `styles.md`, `camera.md`, `tones.md`,
  `moods.md` (cute, romantic, sincere, nostalgic, hype… as concrete levers), `editing.md`
  (cutting real footage), `personal-films.md` (gifts, love, apologies), `trends.md`
  (social formats and how to check what's current), `techniques.md`, `sound.md` (tools: tempo, sync, mastering),
  `music-direction.md` (spotting, choosing, cutting and composing music), `sound-design.md` (how a sound team works,
  the rules per pass, the director's sound sign-off), `css-3d.md`,
  `formats.md`, `blender.md`, `car-films.md` (realistic 3D worlds, car trailers, Sculta),
  `creative-director.md` (a detailed director persona: finding the idea, treatment, character performance, the gate),
  `viral-shorts.md` (Three.js/HTML-Canvas viral shorts engine, 3 style packs, REAS workflow, neural VO & QA bridge),
  `face-cam.md` (webcam to premium video: DSLR look, costume scenes, design board, voice and music levels),
  `comeback-reel.md` (hype / comeback reel from a creator's own footage: beat map, rules, 9:16 + 16:9),
  `assets-and-honesty.md`.
- `../viral-video-skills/`: companion code-only viral shorts engine (`engine/render.mjs`, `engine/preview.mjs`, `engine/audio_utils.py`, `engine/contact_sheet.py`), 3 reusable style skills (`skills/8bit-pixel-explainer/`, `skills/2d-in-3d-story/`, `skills/vox-doc-reel/`), and 3 rendered 1080×1920 reference examples.
