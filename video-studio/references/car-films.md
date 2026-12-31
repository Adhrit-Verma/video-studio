# Realistic 3D worlds and car films (Blender Cycles)

For a trailer or film set in a believable 3D place: a car in a city, a forest road, a product in
a real street. Method learned from Mr omi's "Ultra-Realistic 3D Environment Using Claude"
(youtube.com/watch?v=Udahf4a0UwQ), then tested here with Blender 5.2 on an RTX 4050 laptop.

## The rule that decides realism
**Claude is good at code and cameras, poor at hero 3D models.** In that video the cabins Claude
modelled were dropped ("flat walls, no detail"), and a plain tower block made here looked just as
dull. So split the work:

| Job | Who / what |
|---|---|
| Car, buildings, trees, street sets, anything the eye rests on | real assets made by artists |
| Light | a photographed HDRI (Poly Haven, CC0) plus practical lights |
| Ground | scanned PBR textures (Poly Haven, ambientCG) |
| Simple hard-surface filler: bollards, barriers, lamp posts, kerbs, signs, gantries | **Sculta** (below) |
| Assembly, scatter, car rig, cameras, render, edit | Claude's own scripts |

## Workflow
1. **Study a target, not a prompt.** Get a long tutorial or a finished clip to match. Read the
   whole transcript, sample the target frames, find the cuts, and write `brief/PLAN.md`: every
   shot with its length, camera height, lens, move and speed. No reference? Ask for one.
   `python <skill>/scripts/film_report.py ref.mp4` measures cuts, light and sound of a clip you have on disk.
   **Then find the idea and lay the sound bed first** (`creative-director.md`, `music-direction.md`). A route or a place is not an idea.
2. **Find assets and show them.** Sketchfab's public search lists licence and face count without a login
   (`https://api.sketchfab.com/v3/search?type=models&downloadable=true&q=...`). Tile the thumbnails
   and choose by eye. Downloading needs the user's sign-in and their OK.
3. **Vet each download.** One folder per archive; list it for `.exe .bat .ps1 .py .dll` before
   unpacking; then
   `blender -b --factory-startup --disable-autoexec -P scripts/blender_drive.py -- --inspect model.blend`
   (scripts, drivers and linked libraries should be 0; also prints real size, missing textures and
   part names for the rig). Never install someone's add-on or run their script unread. Write name, author, licence
   and link to `brief/assets.md`: CC-BY needs a credit, NC rules out commercial use.
4. **Block it first, with sound.** `toy_car()` plus boxes, the real cameras, `clay()` render of the whole film over the real
   track and engine: minutes, and it settles timing and framing before any expensive frame. **It must pass the gate** in `creative-director.md`.
5. **Build in stages**, saving the .blend after each: ground → light → set → car → cameras. After every stage
   render a small still (960 px, 32-64 samples) and put it **beside the target frame**. Fix it before moving on.
6. **Realism pass** (below), then full-size stills, then a low-quality pass of the whole film, then the final.
7. **Finish the sound.** Renders are silent, and a silent car looks fake: engine in layers, pass-by, tyres, room tone (`music-direction.md` §5).

Render-and-compare loops eat tokens. If the user agrees to subagents, hand them to a cheaper model
with a tight brief and read only its report.

## Car rig: `scripts/blender_drive.py`
`rig_car` + `drive` do what a rig add-on does: follow the path, spin wheels by distance,
steer the fronts into the curve, lean, squat and float the body. Run `--selftest` after changing it.
- Prepare the model first: real scale in metres, nose +X, tyres on z = 0, each wheel's parts separate, calipers apart.
- **Wheels that don't blur** are the classic giveaway. Keyframe one ever-growing angle (the script does);
  don't set it from a frame handler or wrap it at 360°.
- `bounce`: tarmac 0.004 m, gravel 0.02 m. Speed can be a function of time, for launches and braking.

## Shots that work for cars
The first reference clip is four shots in 13 s; only one shows the whole car clearly. It teases, then reveals.
**Plan twice as many, shorter shots:** one set gives 3-4 set-ups (wide, side, wheel, reflection) for little extra work. A single 4 s take per set gives the editor nothing.
| Shot | Build |
|---|---|
| **Hidden pass** (hook): wide and static, the car flickers behind trees, columns or traffic | plain `camera()`, locked, long hold, sound arrives first |
| **Bolted rear three-quarter:** wheel and flank large in frame, the world streaming past | `mounted_cam(car, (-3.2, 1.6, 0.7), (1.5, 0.6, 0.6), lens=18-22)` |
| **Top-down reveal:** the drone slides past a roof or canopy, the car enters below | camera keyed over the path |
| **Long-lens fly-by:** low, the car grows out of the heat and lights | `tracking_cam(car["root"], loc, lens=85-135)` |
| **Detail inserts** (0.5-1 s): badge, headlight waking, exhaust, wheel settling | DOF f/2, small slow move |
| **Hero stop:** car still, lights on, slow push, title | end card |

Mix scale: never two similar angles in a row. The camera stays smooth (`camera.md`); speed comes from
low height, near objects passing the lens, and motion blur, not shake.

## What real car films do (measured Dec 2026)
Stepped through at 8 frames a second on YouTube; cut counts are automatic (dark-to-dark cuts are missed, so treat them as minimums), sizes and light judged by eye.
| Film | Length · shots · median | Light | What carries it |
|---|---|---|---|
| Audi R8 "Commander" `d5XOLSE_ujg` | 90 s · 58 · 1.1 s | very dark, amber house → blue night; white flashes of the launch | An old astronaut. The start button is cross-cut with a rocket launch. No car until 38 s. Sound sinks to about -36 dB for 5 s before the drive, then peaks at 57 s (63%) |
| Audi R8 cinema ad `XflP9D53slY` | 62 s · one 50 s orbit | bright grey studio, long strip lights | The body is off: wheel → flank → engine → whole car. Engine sound, then four quiet cards |
| Audi "Birth" `nHJw0VP4gk4` | 110 s · 45+ · 1.25 s | black → red → blue → white | Parts only for 80 s, black at 81 s with sound down ~20 dB, whole car at 83 s on the hit |
| Audi R8 "Desolation" `F8Cb4p2vUsM` | 90 s · 60 · 1.25 s | white desert, low sun | A joke with a turn; a small car in a huge frame, dust as its signature. Sound drops ~12 dB for a second at 70 s, right before the punchline |
| Audi "The Last Lap" `3wiuFnTdq8Y` | 225 s · 99 · 1.25 s | black hangar → desert sun → city night → hangar | Audi's own farewell to the R8, chosen by fans: text on black, one car per world, ends with the generations side by side. Don't repeat it |
| Porsche "The Promise" `wSnZ5F83gro` | 94 s · 109 · 0.6 s | colour changes every shot | People and cars alternate; speed comes from cutting, calm from faces |
| Porsche "The Heist" `537EwXTdipM` | 157 s · 59+ · 1.9 s | dark for most of its length, bright at the end (measured, not viewed shot by shot) | A heist and a chase: the car has a job |
| "Between Places" (one-man spec) `VlTSdevWZeQ` | 100 s · 50 · 1.6 s | always backlit, dusk | Mood; mostly static frames layered with foreground |
| Blender Corvette `dzqYxMuG7W0` | 32 s · 7 (by eye) · 3 s | black, rim strips only | Edges → front → headlight → wheel → tail → top → side: one part, one clean line of light per shot |
| Blender AMG GT R `ppZahlsGiYI` | 70 s · 16 (by eye) · 3.5 s | black studio, then dusk road | 40 s of tease, then the colour world opens |
| **Our R8 v1** | 32 s · 11 · 3 s | four murky city nights | nothing but the car; no stop-down, no music |

**Rules taken from them**
- **Median shot 1.1-1.9 s** in 9 of the 11 filmed montage spots measured (the other two are faster, 0.6-0.8 s), with 1-3 long holds of 4-12 s. Studio portraits may run 3-4 s a shot, and one-takes need a transformation inside the shot.
- **Parts first, whole car late:** at 40-75% of the film, on the biggest sound.
- **Dark is fine, murky is not.** The dark films have black *and* a true highlight in the same frame (a rim strip, a lamp, the sky). Judge it at phone size.
- **The light goes somewhere:** dark to bright, or one colour world to another. Four versions of the same night read as one scene.
- **Something besides the car:** a person, a rival, a rocket, a place that reacts. No people footage here? Let the *world* react.
- **Sound falls 10-20 dB just before the reveal or the turn,** in all three Audi montage films whose sound was measured.
- **Cards:** 1-4 words, on black or white or a still frame, after the pay-off.

## What makes it look real
- **Backlight first.** Key from behind or the side, camera on the shadow side; front light flattens paint [2][3]. One large soft source above, then black cards (negative fill) to
  cut the flank, and one thin strip to draw the shoulder line [4].
- **Paint darker than you think:** keep the colour saturated but its value around 0.25-0.3, or it glows like plastic. Yellow-orange emitters inside red tail lamps, detail inside headlamps [5].
- **Contact check, every shot:** crop each tyre at 400%. No light line between rubber and its reflection. Seat each wheel on the road separately and sink it 5-10 mm (flat spot). In R8 v1
  the far front wheel of the closing shot hovers, in the "finished" frames.
- **Noise check:** haze lit by headlamps in front of the hero gave mottled, oil-paint patches after denoising (R8 v1, front shot). Add mist in the edit, or render it as its own pass.
- **Puddles need a reason:** long patches along kerbs and ruts, not cloud shapes over the whole road. From above they look like a map.
- **Light the car with reflections.** Paint shows its surroundings, so the set, HDRI and long soft
  light strips matter more than lamps pointed at the car. One sun angle per shot.
- **Night city:** damp asphalt (roughness varied 0.15-0.5 by a noise or puddle mask, never a flat mirror), lit windows
  of mixed warmth with some dark, practicals in frame, a little haze. Go for dusk blue rather
  than black: an unlit street rendered nearly black in testing.
- Clear-coat paint with fine flake, dirt on sills and tyres, brake glow, headlights that light the road.
- Depth in three layers: something soft in front, the car, something bright behind. Push past the foreground to make the move read.
- DOF, 180° shutter (`shutter=0.5`), slight grain and a restrained grade in the edit. Match the reference's
  contrast and surface finish before adding gloss.
- Nothing repeats: vary instance rotation, scale and window lights.

## Render
- `cycles()` sets GPU (OptiX), 128 samples + OpenImageDenoise and **persistent data**, so the world is not rebuilt on the
  CPU for each frame. In the video, 128 samples matched 256 and cut 51 s to 28 s a frame at 1440p.
- `render_seq` writes PNGs and skips finished ones. Split long jobs by shot.
- **Time 3 real frames per shot and tell the user the total before starting.** Expect hours (the video: 390 frames, ~3 h).
- Laptop limits: 6 GB VRAM / 15 GB RAM. Instance objects, keep textures at 1-2K away from the hero, one
  .blend per set, one Blender at a time, no stress tests.
- Blender renders clean plates; titles, grade, letterbox and sound go on in Remotion or ffmpeg.

## Sculta: fast hard-surface pieces
A small open-source (GPL-3.0) solid-modelling CLI: `npm i -g sculta-3d@0.4.7 --ignore-scripts`. The official repo is
`github.com/wrong-nebula/sculta`; similarly named websites are third-party. Tested here: a lamp post or a
100-window facade took under 1 s including startup and loads through `blender_drive.load("x.glb")` at the right scale and axis.
```
sculta eval --strict --critique --scene --out lamp.glb --render lamp.png lamp.sculta
```
- Use `--scene`, or only the last part is exported. `sculta spec` prints the language. Comprehensions take one `for`: use
  `(i%10, floor(i/10)) for i in range(100)` for grids. Overlap warnings between parts of a prop are harmless.
- Use it for: precise parts, holes, bevels, threads, STEP/STL, quick previews, many variants.
- Use **Blender** for: textures, lights, animation, scatter, organic shapes, all final renders. Sculta does not speed up rendering.
- Materials arrive as flat colours: replace them in Blender, and keep Sculta pieces in the mid-ground.

## Lessons from the first two films (R8 trailer, wolf short, Dec 2026)
- `examples/audi-r8-trailer/tools/` has a reusable night city (`city.py`: facades, stocked shops, Korean / Chinese / English neon, puddled
  asphalt, photographed skies), the R8 material setup (`r8.py`) and the grade + title edit (`edit.py`, in that folder's `tools/`). Examples stay local (git-ignored).
- **Glb normals:** weld vertices, drop custom normals and shade by angle, or car paint shows facets.
- **`bound_box` is stale right after a mesh edit.** Wheels orbited their hubs until centres came from the vertices.
- **Light linking** for every fill light: lamps that touch only the hero don't spill on walls, show in puddles or speckle the haze.
- **Animals:** measure walk speed from the planted paws and the lowest paw vertex from the evaluated mesh, blend clips on NLA tracks, and layer
  small acting (eyes, ears, head) with a COMBINE strip. Keep added ear turns under about 12 degrees or the skin pinches.
- Measured on the RTX 4050 laptop at 1920x804: 15-35 s a frame, and extra test stills slow the main render. Preview every fourth frame at 30% first: minutes, and it catches timing faults.
- The app's built-in browser saved a 5 MB model but dropped every file over 50 MB. Ask the user to download large models in their own browser.
- **What went wrong in R8 v1** (the user: "not good"): a route instead of an idea; 3 s of near-black as a hook; 11 single takes; four similar city nights; sound made last and synthetic;
  the overnight render started before any gate. The fix is in the order of work above, not in more samples.
- **Cheap change that tells a story:** window light is one number in `facade(lit=...)`. Drive it by position and time and a street wakes up behind the car.
  Built for v2 as `city.wake(front, frames)`: every emissive city material switches on once the front passes it, with a random delay per window.
- **R8 v2 "Wake"** (Dec 2026): 6 new shots, about 2 h of rendering, plus reused v1 shots in a 27-cut edit; the gate went from 4 failed checks to 1.
  - **Blotches that more samples don't fix are not noise.** 4x samples left the same pattern on the bonnet; haze (a volume) in front of glossy paint caused it.
    Test by turning one thing off on one frame.
  - **A frame sequence must keep one pixel format.** One RGB black frame among RGBA renders froze ffmpeg's filter chain at that frame. Use `-nostdin` for background encodes.
  - **Don't restart one engine recording on every cut.** It reads as a loop. Play one continuous performance and change only distance and muffling at the cuts
    (`references/sound-design.md`).
  - **The hero aerial needed light, not darkness.** A street seen from above reads only if something in it is bright; wet puddles turn into black blobs from high up.

## Sources
[1] Mr omi: Udahf4a0UwQ · [2] Jacob Nordin, spec ad breakdown: 3tVwEcc6WEE · [3] Tenfold, Cadillac: DKcgvKn1CBA; Jarryd Sinclair, Genesis (previs, foreground, combining focal lengths): pcr5lDW63rA ·
[4] Still Moving, lighting cars on a miniature: Yf4Jx-_znAc · [5] Daniel Vesterbaek, car animation in Blender (real paths, clay previs, paint value): g8xyaCdsqP4 · also Jacques Crafford tpsNxk5Nzu0, StudioBinder car scenes qNbTBI_hmSk,
wolfcrow lighting ratios p7X4PTImbZ4, Casual & Woodstock night scenes p9pt4xBoCq0.
