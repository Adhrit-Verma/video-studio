# Music direction: spotting, choosing, cutting and designing the sound

For trailers, car films, launch films and any film led by sound. `sound.md` has the tools (tempo, mastering, sync);
this file is the taste and the order of work.

**The rule that changes the process: sound first.** Trailer editors lay the music, hits and key sounds before the
picture, because the rhythm lives there [1]. *Close your eyes and play the bed: it must already feel like a finished
trailer.* If it doesn't, no render will save it. So the sound bed is built in the **animatic**, before any long render.

**House rule on source: the user chooses** between (a) a royalty-free library track, 2-3 picks shown first, downloaded only
on their OK, and (b) an **original score** written to this film's spotting with `compose.py` (section 9). Offer both when the
film has exact hit points or a stop-down a library track can't give; offer the library first when the brief needs a real
band, a voice or a famous-sounding genre. The old `gen_beat.py` beats (phonk, minimal) only when asked for: they were rejected as cheap.

## 1. Spot the film (one page, before looking for music)
Watch the board or animatic and write one row per section in `brief/spotting.md`:

| Time | What changes in the story | Level 0-10 | Music | Engine / world | In front |
|---|---|---|---|---|---|
| 0-3 | empty street, something is coming | 1 | none | room tone, far engine | world |
| … | | | | | |

- Put a mark only where the **story** changes: new information, new emotion, new energy. Expect 3-5 in 30 s. Fewer is better [2].
- Sort the marks. A **hit point** must land to the frame (1-3 in the film). A **waypoint** is where the music changes
  direction, without a bang [3]. Hitting every cut turns into a cartoon.
- Write the level numbers as one line: `1 2 4 6 8 0 10 3 1`. **If it never drops, it cannot rise:** the fall before the top is as
  important as the top [3].
- Say who leads in each row: music, engine, world or silence. Only one thing in front at a time.
- Write down where there is **no** music. For a car film the engine is the lead singer: give it at least one solo.

## 2. The shape of a trailer, as percentages
| Part | Share of the film | Job | Sound |
|---|---|---|---|
| **Cold open** | 0-10% | a question, understood with no context | one odd, recognisable sound; little or no music |
| **Act 1** | 10-35% | the world and the rule | sparse: drone, pulse, space between hits |
| **Act 2** | 35-65% | it grows, something is at stake | rhythm enters, a layer added every 4-8 bars |
| **Stop-down** | 0.5-2 s at 55-75% | hold your breath | almost everything out; one small sound or one word |
| **Act 3** | up to 90% | pay-off | the biggest sound *and* the biggest picture, together |
| **Button** | last 5-10% | title, then one last small thing | ring-out, silence, the opening sound again |

- A film under 60 s needs one cue with its own build. Only longer pieces need 2-3 cues [1].
- Never use the track's biggest section in the middle: nothing is left for the end [1].
- **Signature sound:** one sound that belongs to this film only (an engine note, a relay click, a window switch). Introduce it alone, repeat it
  3-4 times, end on it [4][5]. Trick: play it once *before* we see its source [6].
- **Rug pull:** let one sound run (crickets, hum, a song), then cut it. The absence is the event [5].
- A title card is approached with a suck-back and lands on a hit, or lands in silence. Never halfway.

## 3. Choosing the track
Write the brief in plain words first: level line, length, where the gap must be, tempo range, 3 mood words, 3 words it must **not** be, instruments
wanted and banned. Then:

1. Search 8-14 different phrases (mood, instrument, use), not one. Collect 100+ and cut by shape.
2. **Read the waveform before listening.** Wanted: thin start, steady growth, at least one real gap, the fattest part after 60%, a clean end. A solid
   sausage has no story. Pixabay draws the waveform on each row.
3. Listen to the 10 that pass. Keep a track if: you can name its hook after one play; it leaves room for the engine or voice; it has usable
   pauses to cut on; it does not sound like a hundred others ("epic" + braam on every bar does).
4. **Play each finalist against the animatic**, starting at three different points. The track that makes you see the cut differently wins.
5. Show the user 2-3 truly different directions: name, artist, length, link, licence, why, and the risk. Download the one they OK.

**Claude cannot hear.** It can measure loudness, tempo, gaps and spectrum, and read tags. Say so, and let the user's ear decide.

Tempo: slow heavy pulse 70-90 · driving 100-125 · frantic 130-150. Half-time drums over a fast pulse give weight *and* speed. At 120 BPM a bar is
2 s (48 frames at 24 fps): shots of 1, 2 and 4 beats fall on whole frames.

**Licence, checked per track.** Pixabay: free for commercial use, no credit needed; not to be resold alone. Some tracks carry a **"Content ID
Registered"** badge: YouTube may claim the video even though the use is allowed, and the claim must be disputed with the track page as proof [7]. Prefer
unbadged tracks, and write name, artist, link, date and badge into `brief/assets.md`. Brand names and logos are a separate right.

## 4. Cutting the track to the film
- Mark every downbeat; colour every 4th bar. Cut on downbeats, between sections, with a 10-30 ms crossfade a hair before the hit.
- **Start from the pay-off.** Put the track's top on the film's best picture, then work backwards. Fill the gap by looping a quiet bar or by starting
  later in the film, not by stretching [8].
- **Make a stop-down** when the track has none: cut on the last beat, put a 2-4 s hall reverb on that beat, leave 0.5-1.5 s, return on a downbeat.
- **Ring-out ending:** same trick on the last hit. Never a long fade on a trailer.
- **Way in:** reverse the first hit's tail as a suck-back, or a riser in the same key.
- A low-pass (~1.5-2 kHz) pushes music into another room; opening it again is a free lift [9].
- The user's own song is not cut unless they say so.

## 5. Sound design in passes (one pass, one job)
The full method (roles, order of work, the rules per pass, the director's sign-off) is `sound-design.md`; this is the summary.
1. **World:** room tone per place, never digital silence. Real silence is a quiet room [10].
2. **Hero:** the engine or product. Build from separate recordings: start, idle, exhaust on load, intake, off-throttle crackle, pass-by, interior. Change the
   perspective at every cut (outside / on the bodywork / inside); the same loop under every shot is what makes it fake. Gear changes and tyre sounds
   fill the holes. Real recordings beat synthesis: film crews hunt for the right car and put microphones on exhaust, intake and cabin [11][12].
3. **Movement:** a whoosh only when something passes the lens; its loudest point sits on the frame where the object is closest [13].
4. **Detail:** relay, switch, drip, stone. Three small true sounds do more than ten impacts.
5. **Drama:** riser, hit, sub, drone. One riser per act change, 1-3 big hits in 30 s. Layer a hit: low body + mid crack + tail, all in the key of the track.
6. **Subtract.** Mute each layer once. If nothing is lost, delete it.

Pitch rule: sub drops, drones and risers share the root of the track. A sub hit a semitone off sounds like a mistake.

## 6. Harmony words, for briefing and choosing
- **One note held low (pedal)** = waiting. **Half step against it** = danger. **Notes a fourth or fifth apart, no third** = open, undecided.
- **Rising line that doesn't arrive** = tension; hold it a bar longer than expected [14].
- **Minor to a surprising major** = awe. **Repeating short notes (ostinato)** = engine, pursuit.
- **Same motif, smaller** at the end (one piano, one sample) = loss, memory. Tie motif to an *idea*, not to every appearance of the car.
- A trailer needs a hook sound or a chord loop more than a melody; melodies fight titles and voices.

## 7. Mix targets
- -14 LUFS integrated, -1 dBTP for social (`finish.py`). Quiet opening 8-20 dB under the peak. **In a feed, the first second still
  needs one audible event** (a soft hit, a struck note) 8-20 dB under the peak, over a quiet bed: on the first test clip a loud
  opening hit fixed the feed check but flattened the film (3 dB under the peak); a soft hit at 0.12 over a quiet bed passed both. Phones lose below ~120 Hz: give every sub some mid.
- Music under an engine solo: down 6-10 dB, and scoop 200-800 Hz (or wherever the engine sits) rather than only turning down.
- Keep 2-4 dB of headroom for act 3 until the end: if act 2 is already at the limit, act 3 can only get shorter, not bigger.
- Check three ways: headphones, phone speaker, muted with the picture.

## 8. Go / no-go for the bed (before any long render)
Build the animatic (grey boxes or stills at true shot lengths), lay the bed, then run
`python <skill>/scripts/film_report.py animatic.mp4 --gate --clay`. It fails a film with no music build. Then by ear, all must be yes:
- [ ] Eyes closed, it plays as a finished trailer.
- [ ] I can point to the three hit points and say why each is there.
- [ ] Something is removed just before the biggest moment.
- [ ] The signature sound is heard at the start, in the middle and at the end.
- [ ] The engine (or product) has a moment alone.
- [ ] The user has heard it and said yes to the track.

## 9. Writing an original score (`compose.py`)
The cue is written *to the spotting*, so it does what a library track rarely does: the hit lands on the frame, the stop-down is
where the picture needs it, the level line is the film's, and the motif comes back smaller on the button.
1. Turn `brief/spotting.md` into `cue.json`: the level line, stop-downs, hit points, the button (`compose.py --example trailer`).
   Pick the style by mood, not genre habit: **trailer** (dark, weight, pursuit) · **tender** (personal films, sincere, nostalgic:
   felt piano, no drums) · **drive** (night, cars, cool tension) · **launch** (bright, confident product).
2. Render **three seeds** (`"seed"`): each is a different motif, rhythm and voicing. Run them against the animatic.
3. Read `score-meter.txt`. Every line must PASS: loudness and brightness follow the level line, the hit is within ±12 ms, the
   stop-down is 12 dB or deeper, it opens 8 dB under its peak, it survives a phone speaker (loses ≤ 7.5 dB; two library tracks
   measured 5.5-6.7), 500 Hz-6 kHz holds ≥ 8 % of the energy, the low end is mono.
4. **The user listens and picks** (or picks the library track instead). Claude cannot hear: the meter catches a flat or muddy cue,
   not a boring one. Say this plainly when offering it.
5. `score-sync.json` drops in as `out/sync.json` (bpm, kicks, hits); `master_audio.py` and the kit work as with any track. `--stems`
   writes each part (balance kept) for the final mix; `score.mid` opens in any DAW to re-voice it.
**Taste rules built in, keep them when editing the script:** one shared room reverb (one space, not a reverb per part) · under
150 Hz in mono and owned by one part at a time · the level line drives the layers *and* a low-pass that opens with the story
(the free lift) · every part plays softer when the story is quiet · voice-led chords (closest inversion) · a pedal drone for
waiting, an ostinato for pursuit, the motif tied to the idea · sub hits decay, they never hold flat · a riser stops dead into a stop-down.
**Lessons from the first cues (Dec 2026):** the first trailer cue measured 84 % of its energy under 120 Hz (library tracks: 65 %)
and would have vanished on a phone: the drone sine, a 58 Hz taiko and a one-octave-too-low ostinato. Fixes now in the script:
quieter drone, taiko skin up, ostinato and motif an octave higher, a beater click on the kick, small hits for the synth styles.
A reversed reverb kept its pre-delay and left a 20 ms hole before the hit; it is trimmed now.

## Other ways to compose (studied, not installed)
Studied Dec 2026: Ableton, FL Studio and Reaper through MCP, Strudel live-coding, and note-by-note skills. Honest state:
- **Good:** chord loops, bass lines, arranging into sections, risers, stems, naming and tidying sessions, finding samples.
- **Weak:** drum feel, dynamics, judging a mix. One tester dropped the drums and kept only the piano-roll work [15]; another's orchestral cue came out flat
  until expression curves were drawn [16]. Every maker says the same: a human must listen and choose.
- `compose.py` is synthesis only: no sampled orchestra, so it suits dark-synth, hybrid-trailer, ambient and felt-piano cues, and
  falls short of a real string section or a band. For sampled instruments: the open-source `music-skill` (MIT, renders sampled
  instruments, gives stems) [17], or `score.mid` through FluidSynth with a free General MIDI soundfont. Installing any of these,
  or downloading a soundfont over 50 MB, needs the user's OK. Useful even with library music: **one custom layer in the track's
  key** (`sfx_synth.py riser|braam --key`, or a `compose.py` drone stem).
- Splice offers a Claude connector that searches its sample library by words, images or video (account needed) [18].

## Sources
[1] Film Editing Pro, audio before picture: youtube.com/watch?v=ZitHOntXnvA · [2] Tabletop Composer, spotting: H8ta-LIRGQI · [3] Guy Michelmore, the dark art of
spotting: aanmGbqd6j4 · [4] Alex Pfeffer, trailer structure: ZYfCpr0uZgw, WUIafecj0yQ · [5] Vox with Bill Neil (Buddha Jones): r01fv4IXZ68 · [6] Jonny Elwyn,
inside professional trailer editing (jonnyelwyn.co.uk) · [7] pixabay.com/service/faq · [8] Standard Story Company, cutting music: ZbVmyH9NVnk · [9] Niklas Christl: CpE8Xdv9GF0 ·
[10] StudioBinder, silence: an07U4DWXDo · [11] Vanity Fair, Ford v Ferrari sound: 1GyqrRu492Q · [12] Avid, F1 effects mix: Rj29LTa7xB4 · [13] Elliott Sauvage, Škoda spec ad:
1SzotB2c7m8 · [14] Tommy Arnold, tension: FWDq-dHwoPk; Michael Whittaker: aL6YX6bkxLk · [15] W4ddles, FL Studio: sIlYWCRxGlI · [16] JulianNox: JYZHXAnkjlk ·
[17] github.com/owoevan-dev/music-skill · [18] Splice: YrtnviwCJ2Q. Also: Audio Imperia M7caiYq29SA, Derek Lieu MhfyvQihMa8 / ucwxZGMnSDc, Cinematic Composing (scoring a scene) C_k08WO1EZc, Anne-Kathrin Dern 52zNy0iwKxw,
Thomas Flight on Dune P50VrsM_xlU. Percentages, dB and count targets are working rules drawn from these and from our own measurements, not published standards.
