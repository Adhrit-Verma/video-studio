# Sound design: how a film sound team works, done here step by step

`music-direction.md` is the music (spotting, choosing, cutting, composing). `sound.md` is the tools. This file is the
craft of everything else you hear, and the order a real sound team works in. One person plays every role, **in order**,
and the creative director signs it off at the end. Nothing is final before that sign-off.

**Why this exists.** The R8 "Wake" mix (Dec 2026) was called "random sound effects running in a loop", and it was:
the engine was 10 chops of one 9 s recording, restarted on every cut; five hits 0.5 s apart reused one 0.5 s chop; clicks
sat on a fixed 0.27 s and 0.11 s grid; whooshes played on cuts where nothing passed the lens; only 15 s of real engine
existed for a 30 s film. Every rule below answers one of those.

## 1. The roles, in the order they work
| Role | Owns | Output here |
|---|---|---|
| **Director** (the creative director persona) | what the film must feel; the final yes | the sound brief, the sign-off |
| **Supervising sound editor** | the plan; whose ears we hear through; what is silent | `brief/sound-map.md`, `brief/sound.json` |
| **Sound designer** | the hero and signature sounds | the hero layer, one signature sound |
| **Foley / effects editor** | touches, steps, moves, contacts | detail and movement layers |
| **Music editor / composer** | the music's shape against the picture | `music-direction.md` |
| **Re-recording mixer** | balance, perspective, space, loudness | `sound_plan.py mix`, the final master |

## 2. The order of work
1. **Spotting session** (director + supervisor). Watch the cut with no sound. Per scene write: what is the *point of view*
   (whose ears: the car's, the driver's, a street corner's, the user's at their desk), what the world sounds like, what the
   hero does, and **where it is silent**. Sound is designed into the film from the plan, not added at the end [1].
2. **Sound map** (`brief/sound-map.md`), one row per scene:
   `time · POV · world · hero · movement · detail · drama · music · silence · the one sound we remember`.
   Pick **one signature sound** for the film (a relay click, the dot's chime, the V10's first catch). Introduce it alone, early;
   bring it back 2-3 times; end on it.
3. **Gather sources before editing.** Real recordings first: sound teams record the real car on the exhaust, intake and cabin [2];
   Apple's own sound designer builds UI sounds from recordings of real objects [3]. Here:
   - **Real**: Pixabay sound effects (show the picks, download on the user's OK, log name/link/licence), the CC0 kit in
     `assets/sfx/` (UI, clicks, impacts, keys), the user's own recordings.
   - **Synthesised** (`sfx_synth.py`, `compose.py`): tones, chimes, subs, risers, drones, designed UI sounds. Noise whooshes
     and the synth engine are *temp only*: they sound like a computer.
   - **Enough material:** a continuous source must be at least as long as it plays. A 9 s rev cannot become a 30 s engine.
     If it is short, change the plan (fewer engine moments, more world) instead of chopping it.
4. **Edit in passes**, one layer at a time, each with its rules (section 3).
5. **Pre-mix** by role, then the **final mix** in Murch's order: the most important layer first, then each next one while
   listening to the ones already in [4]. Write it as `brief/sound.json`; `sound_plan.py check` then `mix`.
6. **The director's review** (section 5). Fix, check, mix again. Then `viewer_check.py` on the finished film.
7. **Picture unchanged? Don't render.** Mux the new mix onto the existing video: `ffmpeg -i film.mp4 -i mix.wav -map 0:v -map 1:a
   -c:v copy -af adelay=26:all=1 -c:a aac -b:a 256k out.mp4`. ffmpeg's AAC adds none of Remotion's ~42 ms delay, so a master
   pre-shifted by `nudge` needs the same 26 ms back (verify_sync.py measured -26 ms without it, -1 ms with it).

## 3. Rules per pass
**World** (rooms, rain, city, wind): never digital silence under picture. One bed per place; it changes at a scene change,
not at every cut. It is what the stop-down leaves behind.

**Hero** (engine, product, voice):
- **A performance, not samples.** One continuous take carried across the cuts. At each cut change the *perspective*
  (level, low-pass, room: close = louder, brighter, drier; wide = quieter, darker, more room), never restart it.
- It changes only when the thing on screen changes: a gear change where the car would change gear, a rev where the foot goes down.
- **Anchor it once** [1]: show the source close and loud once; after that its sound can live low under everything else.

**Movement**: a whoosh or a pass-by only when something passes the lens; its loudest moment on the closest frame. Real
pass-bys (tyres on wet road, air) beat noise sweeps. Most cuts need *no* movement sound.

**Typing** is a texture, not a beat: real keypresses on about 2 of 3 letters, uneven timing (±25 ms), each key a slightly
different rate (±4 %), spaces heavier; only where the music leaves room (an intro, a breakdown). In a full section, skip it.

**Detail** (relays, drips, switches, keys): one small true sound per action that matters. Sync the transient to the
contact frame, or 1 frame early (sound slightly before picture feels tight; 10 ms changes the feel [3]).

**Drama** (risers, hits, subs, braams): one riser per act change; 1-3 hits in 30 s; layer a hit (low body + mid crack +
tail) in the key of the music; a hit's sub decays, never holds flat.

**For every layer:**
- **Never on a grid.** The music owns the beat; effects follow the action. Four or more effects evenly spaced = a loop.
- **Vary.** No identical file twice in a row; rotate takes; ±2 dB, ±3 % rate on anything repeated.
- **Two and a half** [4]: the ear follows two sounds of one kind; the third blurs them into one mush. At most 2 per role
  at once, about 5 layers in total at any moment.
- **Density:** 1-6 effect events per 10 s, clustered where the action is, none where the feeling is.
- **Starve the eye** [1]: a dark or still frame opens the ear. Put the signature sound or the hero's solo there.

## 4. Music and effects take turns
**The user's song stays uncut, but the mix can still shape it.** A level ride (intro several dB down, each drop louder than the
last, the final drop the loudest) and one-beat dips before drops (the song ducked 30+ dB with room tone under it, never cut)
turned "Launched" v7.2's flat wall (peak at 17 %, no stop-down) into a build (peak at 87 %, two stop-downs) with every note kept.

The music owns the beat grid; effects own the action. In the stop-down and in the hero's solo the music steps out. At the
peak, the music's hit and the hero's hit land together, or one waits a beat; never two big sounds fighting. Under a hero
moment, dip the music 3-6 dB or scoop the hero's band (`music-direction.md` §7). Effects that should feel "there" share the
music's room.

## 5. The director's sound review (sign-off)
Noor listens four ways: **eyes closed · picture muted · phone speaker · headphones**. Then scores 0-2:
| | 0 | 2 |
|---|---|---|
| **Cause** | sounds with no source on screen or in the story | every sound answers "what makes this?" |
| **Continuity** | the hero restarts or stops at cuts | one performance across the cuts |
| **Variation** | something repeats, ticks or loops | nothing I could tap my foot to except the music |
| **Point of view** | I can't tell whose ears I am in | every scene has a clear listener |
| **Space and silence** | wall-to-wall | a real silence before the biggest moment, and it is mixed (room tone) |
| **Signature** | no sound I'll remember | one sound I could hum or describe tomorrow |
| **Balance** | music and effects fight | they take turns; each big moment has one owner |
| **Phone** | it vanishes on a phone | the story survives the phone speaker |
**Go: 13 of 16 or more, no zero; `sound_plan.py check` with no FAIL; no loop warning from `mix`.** Below that: name the worst
row, fix that pass, mix again. The director's notes are short and concrete: "the engine restarts at 9.2 s", not "make it better".

## Sources
[1] Randy Thom, "Designing a Movie for Sound" (filmsound.org, 1999): sound from the script, point of view, anchoring,
"starving the eye", the "100 % theory" logjam. [2] Vanity Fair on Ford v Ferrari's sound (youtube.com/watch?v=1GyqrRu492Q);
Avid on F1's effects mix (Rj29LTa7xB4). [3] Hugo Verweij, Apple, WWDC17 "Designing Sound" (developer.apple.com/videos/play/wwdc2017/803):
record real objects, take away what you dislike, transitions shaped like an object passing, 10 ms timing, use UI sound
sparingly, high-pass what a phone can't play, test on the device. [4] Walter Murch, "Dense Clarity, Clear Density"
(transom.org, 2005): the law of two-and-a-half, building a mix in order of importance. Also: Krotos (Ryan Hobler) on serving
the visuals and mono effects for free panning; StudioBinder on silence (an07U4DWXDo). The numbers in section 3 are our working rules.
