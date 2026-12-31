# 2D-in-3D Storytelling Short — Style Bible

Inspired by **Rick's Clips** (Part 1 of Goretska AI's Antigravity workflow & Reverse Engineer prompt): clean, expressive 2D ink-drawn stickman characters living inside tactile, painterly 3D worlds with real cinematic lighting and camera work.

## 1. Visual Contrast Law
The magic of this style comes from **contrast**, not realism:
- **Characters:** Flat, stark, crisp 2D ink-and-paper hand-drawn look (bold rounded outlines `#18181B`, clean white/cream head fill `#FFFDF8`, subtle warm cheek/accent dot).
- **World:** Volumetric, painted, tactile 3D rooms with visible brushstroke textures, warm/cool light pools, dust motes, soft shadows, and depth perspective.

## 2. 2D Stickman Canvas Rig Specs
- **Offscreen Canvas:** `512 × 768` pixels mapped onto a `THREE.PlaneGeometry(1.45, 2.18)` whose bottom edge sits **exactly at `y = 0`** (translate geometry up by `+1.09` so `mesh.position.y = 0` plants feet on the floor!).
- **Material:** `MeshBasicMaterial({ map: tex, transparent: true, alphaTest: 0.4, side: THREE.DoubleSide })` (keeps ink sharp and un-muddy regardless of light angle) + matching `MeshDepthMaterial` with `alphaTest: 0.4` so the stickman casts a real cutout silhouette shadow onto the 3D floor!
- **8 FPS Line-Boil Wobble:** Quantize wobble time as `boilTick = Math.floor(t * 8)` and apply deterministic seeded jitter (`±1.5–2.5 px`) to stroke endpoints/control points. Feels authentically hand-animated without flickering wildly.
- **Line Style:** `lineCap = 'round'`, `lineJoin = 'round'`, body/limb ink width `16–20px`, head outline `16px`.
- **Expressive Pose Library:**
  - `idle`: subtle breathing bounce, blinking eyes every 2.8–3.5s, relaxed arms.
  - `walk`: swinging opposite arm/leg sinusoid with slight hip bob and forward torso lean.
  - `point` / `explain`: gesturing arm upward toward a floating thought prop.
  - `shocked` / `blank`: wide hollow eyes, flat/tiny O mouth, hands dropped, floating `?` icons popping overhead with spring bounce.
  - `scratch`: one arm bent up behind/beside head, angled eyebrows, slight tilt.
  - `aha` / `triumph`: beaming smile, raised hand, sparkling golden thought orb restored.

## 3. Procedural Painterly 3D Texture Recipes
Never use raw solid-color Three.js materials on big surfaces. Generate `512×512` `CanvasTexture`s with seeded painterly brushstrokes:
- **Wood Floorboards:** Layered warm sienna/walnut planks, darker seams, sweeping curved grain strokes, subtle knots & warm specular variation.
- **Plaster Walls:** Multi-layered soft oval gouache/sponge dabs around a base cream/terracotta/sage tone with subtle edge darkening.
- **Checkered Painted Tiles:** Slightly hand-wobbled grout lines + painterly mottling inside alternating cool slate and cream tiles.
- **Woven Rug / Fabric:** Crosshatched horizontal/vertical fiber strokes with geometric border stripe.
- **Book Spines & Props:** Varied saturated muted accents (ochre, dusty teal, burgundy, olive) so rooms feel lived-in and handcrafted.

## 4. Lighting & Atmosphere
- **Warm vs. Cool Storytelling Split:** Use distinct color temperatures to express story states (e.g., Warm Amber Study `#FFAA55` / `#FFDFB0` vs. Cool Slate-Blue Kitchen `#79A8D8` / `#CFE4FF`).
- **Soft Shadows:** `renderer.shadowMap.enabled = true`, `THREE.PCFSoftShadowMap`, `shadow.mapSize = 2048×2048` on key directional light.
- **Volumetric Light Cone:** Translucent additive cone mesh (`depthWrite: false`, low opacity `0.08–0.14`) under desk lamps or pendant fixtures.
- **Floating Dust Motes:** 80–120 tiny drifting glowing specks gently swirling in the light beams to give the 3D volume life.
- **Tone Mapping:** `THREE.ACESFilmicToneMapping`, `toneMappingExposure = 1.08`.

## 5. Camera Language
Keep camera movement smooth, purposeful, and story-motivated (ease-in-out cubic):
- **Establishing Push-In:** Gentle dolly forward in the opening room, framing the stickman at lower-middle third so overhead props and captions have breathing room.
- **Lateral Tracking Shot:** Smooth side-3/4 follow as the stickman walks toward an event/obstacle.
- **Threshold / Hero Cut:** Close-medium frame right at the dramatic pivot moment (e.g., crossing the doorway as the shimmering boundary ripples).
- **Comedic Orbit:** Slow arc around the frozen confused character so the 3D room parallax exaggerates the stillness.
- **Pullback Resolution:** Smooth zoom out revealing both rooms / full world as the punchline lands.

## 6. Narration, SFX & Captions
- **Voice:** Warm, conversational male/female neural voice (`en-US-AndrewNeural`, rate `+5%`).
- **Music Bed:** Soft mellow lo-fi chord progression (Fmaj7 – Em7 – Dm7 – Cmaj7 or Am7 – Dm7 – G7 – Cmaj7), gently ducked `-10 dB` under speech.
- **Foley Sync:** Footstep taps matched precisely to walk-cycle phase peaks (`sin(phase) === ±1`), sci-fi shimmer + glass pop on visual shatter, woodblock/boing on `?` pop, warm harmonic chime on the final realization.
- **Captions:** Bottom-center rounded pill (`rgba(16, 18, 26, 0.80)` with subtle crisp border, bold white sans-serif `40–44px`, max 2 short lines, key phrase highlighted in `#FFD43B`) positioned safely above platform UI (`bottom: 240px`).
