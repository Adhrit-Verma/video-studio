# Vox Editorial Documentary Reel — Style Bible

Inspired by **Vox** & **Netflix Explained** (Part 2 of Goretska AI's Antigravity workflow), re-engineered for crisp vertical **9:16 Reels / Shorts**.

## 1. Signature Color System
Strict high-contrast editorial journalism palette:
- **Archival Cream (Primary Paper):** `#F4EFE6`
- **Aged Card Stock:** `#EAE2D3` / `#FFFFFF` with crisp `#1A1A1A` 2px ink borders
- **Newsroom Charcoal (Dark Acts):** `#141416`
- **Vox Highlighter Yellow (Hero Accent):** `#FFF200` (use sparingly behind key numbers, dates, and hook words!)
- **Investigative Red (Alert / Evidence / Stamp):** `#D93829`
- **Editorial Ink:** `#141416` (body/headlines) & `#5A554C` (metadata/captions)
- **Cartographic Grid / Water:** `#E4DCCD` land border, `#D3E0E8` muted sea, `#C9C0AF` subtle lat/long gridlines

## 2. Typography Pairing (Safe Cross-Platform Stacks)
- **Editorial Headline Serif:** `'Georgia', 'Times New Roman', serif` — bold, tight tracking (`-0.025em`), authoritative newsroom feel.
- **Display / Callout Sans:** `'Impact', 'Arial Black', 'Segoe UI', sans-serif` — uppercase, tight leading (`0.95`), strong visual punch on stat badges & stamps.
- **Archival Case Metadata / Captions:** `'Consolas', 'Courier New', monospace` — uppercase with wide letter-spacing (`0.12em`), dates, file IDs, coordinates.
- **Body / Subtitle Sans:** `'Segoe UI', 'Helvetica Neue', Arial, sans-serif` — semi-bold `36–40px`, high contrast.

## 3. Core Vox Motion Grammar
Every transition must feel **physical and editorial** — like paper, ink, microfilm, and marker on a newsroom desk:
1. **Yellow Highlighter Sweep:** Semi-translucent angled bar (`#FFF200`, `skewX(-8deg)`, `mix-blend-mode: multiply` on light bg) animated smoothly left-to-right behind a key phrase using `easeOutCubic`.
2. **Tactile Paper Grain & Halftone:** Offscreen procedural Canvas noise layer composited subtly (`opacity: 0.055–0.08`) with slow frame-stepped jitter (6–8 fps) so the whole frame feels like printed newsprint in motion.
3. **Hard-Edge Drop Shadows:** Flat offset shadows (`6px 6px 0 rgba(20,20,22,0.18)` or solid `#141416`), never soft glowing SaaS blurs.
4. **Animated SVG Cartography:** Minimalist accurate geographic outline with dashed empire/border shading, smooth camera pan/zoom (`transform: scale(...) translate(...)`), and pulsing concentric `#D93829` target rings.
5. **Red-String Dossier Boards:** Index cards rotated subtly (`-2°` to `+2°`) landing with snappy spring overshoot (`easeOutBack`), linked sequentially by SVG `stroke-dashoffset` dashed `#D93829` connector lines.
6. **Timeline Scrubber Header:** Persistent top horizontal timeline (`PAST ─────── PIVOT ─── NOW`) whose indicator pill actively scrubs across centuries right on the twist cue.
7. **Rubber Stamp Slam:** Tilted crimson rectangle border (`-10°`), double inner frame, heavy uppercase stencil type scaling `2.2 → 1.0` with quick ease-in slam and 2-frame camera micro-shake.

## 4. 9:16 Reel Safe Zones (`1080 × 1920`)
- **Top Safe Margin:** `130px` (clear of platform search/status bar). Keep persistent archival header neatly at `y: 110..210`.
- **Main Visual Stage:** `y: 230..1360` (primary cards, maps, headlines, dossiers).
- **Subtitle Strip:** `y: 1410..1580` (bold high-contrast caption pill, never overlapping main cards!).
- **Bottom Safe Margin:** `260px` (`y: 1660..1920` reserved for platform caption/audio ticker).
- **Horizontal Padding:** `>= 60px` left and right (keep right-side Reel buttons unobstructed on cards).

## 5. Audio Design (The "Vox Sound")
- **Narration:** Brisk, intelligent, journalistic tone (`rate +7%` to `+9%`). Concise sentences — zero fluff.
- **Music Bed:** Muted marimba / wooden pluck ostinato in D minor or C minor (`~112 BPM` 8th/16th-note pulse) with soft low sub-bass anchor and faint ticking percussion during investigation beats.
- **Sidechain Ducking:** `-11 dB` duck while VO is active, blooming slightly during pauses and act transitions.
- **Signature Foley Cues:**
  - `marker_sweep` on every yellow highlight animation
  - `paper_rustle` on archival card entrances & act wipes
  - `pop` (soft muted pitch) on sequential dossier tiles
  - `whoosh` on timeline scrub jump
  - `stamp_thud` on the truth/fiction rubber stamp slam
