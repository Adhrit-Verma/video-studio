# 8-Bit Pixel 3D Explainer — Style Bible

Inspired by **Engineered Within** (Part 3 of Goretska AI's Antigravity workflow): crisp, kinetic, arcade-inspired 3D engineering cutaways locked to an upbeat 128 BPM chiptune pulse.

## 1. Resolution & Pixel Pipeline
- **Final Output:** `1080 × 1920` (9:16 vertical), `30 fps`, H.264 `yuv420p`, CRF 18.
- **Low-Res Render Target:** `216 × 384` (`1080 / 5 = 216`, `1920 / 5 = 384`) — exact **5× integer pixel scale**.
- **Texture Filtering:** `THREE.NearestFilter` for both `minFilter` and `magFilter`, `generateMipmaps = false`.
- **Renderer Settings:** `antialias: false`, `toneMapping: THREE.NoToneMapping` (keep raw quantized color crispness).
- **Post-Process Fullscreen Quad Shader:**
  - Sample low-res `tDiffuse` with nearest-neighbor coordinates.
  - Apply **4×4 Bayer ordered dithering** scaled subtly (`strength ~ 0.045`) before quantizing RGB to ~12–16 levels per channel.
  - Overlay faint horizontal CRT scanlines (`~5%` darkening on odd pixel rows).
  - Subtle radial vignette (`12–18%` edge darkening) so bright cutaway metals and explosions pop.

## 2. Color Palette & Material Grammar
Use high-contrast industrial steel + vibrant phase-coded emissives over a deep blueprint-navy void:
- **Background Void:** `#0B1021` with faint drifting isometric blueprint grid lines (`#162244`).
- **Engine Block / Housing (Cutaway):** Matte gunmetal `#2A3142` and brushed steel `#7C889C` (`flatShading: true`).
- **Cutaway Cross-Section Edge:** Distinct warning amber/crimson lip `#FF5E3A` or machined bright silver `#DCE3EE` so the cut plane reads instantly.
- **Hero Moving Parts:**
  - Crankshaft & Counterweights: `#5E6B7E` / `#9BA8BC`
  - Connecting Rod: `#E09F3E` (brass/bronze accent for instant readability against steel)
  - Piston Crown & Rings: `#CBD5E1` with glowing cyan/gold ring strips
  - Intake Valve: `#2EC4B6` (cyan-teal)
  - Exhaust Valve: `#FF6B35` (burnt orange)
- **Phase-Coded Particles (3D Voxels / Boxes):**
  - **Intake:** `#22D3EE` (cool cyan fuel-air mist)
  - **Compression:** `#3B82F6` → `#A5F3FC` (intensifying electric blue)
  - **Power / Ignition:** `#FFF7AD` (spark flash) → `#FF9F1C` → `#E71D36` (fiery explosion)
  - **Exhaust:** `#64748B` / `#94A3B8` (expanding voxel smoke puffs)

## 3. Lighting Setup
- **Key Light:** Crisp warm-white directional light `(5, 7, 6)`, intensity `2.2`.
- **Fill / Hemisphere:** Sky `#6C8CFF`, ground `#1E2433`, intensity `0.9`.
- **Rim Light:** Electric cyan or amber backlight `(-6, 3, -5)`, intensity `1.8` to separate fins and cylinder silhouettes from the navy void.
- **Dynamic Combustion Point Light:** Placed inside the combustion chamber, spiking intensity `0 → 10` on spark ignition with rapid decay.

## 4. Cutaway Kinematics (No Faking!)
- Always compute exact slider-crank geometry from crank angle `θ`:
  - `crankPinX = r * sin(θ)`, `crankPinY = r * cos(θ)`
  - `pistonY = crankPinY + sqrt(L² - crankPinX²)` (where `L` is connecting rod length, `L > 2.2 * r`)
  - `rodAngle = asin(-crankPinX / L)`
- In a **4-stroke cycle (`0 → 4π` radians = 720° = 2 full crank revolutions)**:
  - `0 → π`: **Intake** (piston TDC→BDC, intake valve lifts open)
  - `π → 2π`: **Compression** (piston BDC→TDC, both valves shut, charge tightens)
  - `2π → 3π`: **Power** (spark fires at `2π - 0.08`, piston slammed TDC→BDC, impact shake + white flash frame)
  - `3π → 4π`: **Exhaust** (piston BDC→TDC, exhaust valve opens, smoke pushed out)
- Add a 2–3 frame micro camera shake + 1-frame warm flash right on TDC ignition.

## 5. Retro HUD & Safe Zones (9:16)
Render HUD text cleanly in an HTML/CSS overlay using crisp monospace / pixel-inspired styling (`Courier New`, `Consolas`, or blocky uppercase sans) so captions stay hyper-legible on phones while the 3D viewport stays authentically pixelated:
- **Safe Area:** Keep all critical text inside `top: 130px .. bottom: 260px` (`y: 130..1660`), `left/right >= 64px`.
- **Top Strip:** Step counter (`[1/4]`), bold stage title, and 4 chunky pixel progress pips with `2–3px` hard borders and zero soft blur (`box-shadow: 4px 4px 0 #000`).
- **Mid-Right Telemetry:** Compact RPM counter + pressure/phase bar that visually animates every frame.
- **Bottom Caption Box:** Dark navy translucent box (`#0B1021E6`) with `3px` hard border in active phase color, 1–2 short punchy lines (`<= 9` words per line).

## 6. Audio & Beat Sync Rules
- **Tempo:** `128 BPM` (0.46875 s per beat, sharp energetic explainer momentum).
- **Chiptune Voices:**
  - Pulse 25% lead (catchy pentatonic/minor arpeggiated riff)
  - Pulse 12.5% octave stabs / chord arp
  - Triangle bass (punchy driving 8th notes)
  - Retro noise percussion (kick on beats, crisp snare on 2 & 4, tight hi-hats)
- **Mechanical SFX Layer:** Synchronized to exact animation frames — hiss on intake, rising filtered pitch on compression, spark crack + sub boom on power stroke, puff on exhaust, revving single-cylinder exhaust train during the redline finale.
