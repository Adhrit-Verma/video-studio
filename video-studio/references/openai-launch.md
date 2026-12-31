# OpenAI launch / research preview style

A restrained, calm-confidence product and research announcement language inspired by modern AI model launches and research previews (editorial Swiss restraint paired with organic living color). Use this family for developer tools, research prototypes, scientific/engineering breakthroughs, and previews where **clarity, honesty, and quiet precision** outperform hype.

Never copy another company's logo, wordmark, or trade dress. Adopt only the *design physics*: extreme whitespace, colorless chrome, living content color, geometric type, and calm tactile audio.

## 1. Philosophy & Honesty
- **Calm confidence beats loudness.** No exclamation marks, no hype words ("revolutionary", "game-changer", "unlock", "next-level"), no glitch slices, no flash frames, no phonk.
- **Color lives strictly inside content.** The stage, UI chrome, borders, and typography stay nearly colorless (`#FFFFFF`, `#F8F8F7`, `#0A0A0A`, `#6E6E73`). Color enters *only* through the subject itself or a softly diffused organic watercolor/mesh-gradient bloom behind the hero reveal.
- **Label early work honestly.** For projects without a public distributable, call it a **Research Preview**, state what is verified (e.g., simulation vs. real hardware), and state what comes next.

## 2. Palette Tokens (`src/theme.js`)

| Role | Light canvas (default) | Contrast chapter (use sparingly, max 1) |
|---|---|---|
| Stage `bg` | `#F8F8F7` (warm alabaster) or `#FFFFFF` | `#0A0A0A` (obsidian void) |
| Primary `ink` | `#0A0A0A` | `#F5F5F7` |
| Muted `muted` | `#6E6E73` | `#9CA3AF` |
| Hairline border | `#E5E5E0` | `rgba(255,255,255,0.12)` |
| Surface card | `#FFFFFF`, radius `18–22`, shadow `0 24px 64px -28px rgba(0,0,0,0.12)` | `rgba(20,20,24,0.92)` |
| Content bloom stops | `#38BDF8` (sky) · `#A78BFA` (lavender) · `#FB7185` (coral-peach) · `#FBBF24` (apricot) | subtle opacity `0.18–0.32` |
| Semantic accents | emerald `#059669` (verified / recovered) · amber `#D97706` (profile / highlight) | same, lightened 1 step |

## 3. Typography
- **Display & UI sans:** Clean geometric/humanist grotesk (`PlusJakartaSans`, `Inter`, or `DMSans` via `@remotion/google-fonts`), weights `400 / 500 / 600 / 700`.
  - Headlines: weight `600` (or `500` on monumental figures), tight tracking `-0.035em` to `-0.045em`, line-height `1.04–1.12`, **sentence case** (never ALL CAPS hype banners).
- **Technical / numeric mono:** `JetBrainsMono` (`400 / 500 / 600`) with `fontVariantNumeric: "tabular-nums"` for byte counts, benchmarks, code snippets, and version labels.
- **No dark hacker terminals on light films.** Show CLI and SDK code inside warm **alabaster editorial cards** (`#FFFFFF` card, hairline border `#E5E5E0`, subtle syntax ink tones).

## 4. Signature Visual Motifs
- **"The Point" (`●`):** Begin or anchor with a single crisp `#0A0A0A` circular dot that morphs smoothly into the subject's core unit (a module, a cursor, a prompt, a node).
- **Generous whitespace:** Keep **45%+** of the frame empty. One thought, one proof, or one hero visual per card.
- **Locked outer frame:** Instead of scaling an object bigger and louder to prove power, lock its outer border at 1:1 and let the richness unfold *inside* (depth, density, light, or color).
- **Soft organic mesh/watercolor bloom:** A diffused pastel-spectral halo (generated image or soft layered radial blurs) behind the key reveal or finale — never harsh neon glows or lens flares.
- **Monumental typographic stillness:** Give the hero metric one quiet, uncluttered frame on pure `#FFFFFF` (e.g., giant `0.0%` + tiny subtitle + hairline spec row).

## 5. Motion & Camera Language
- **Easing:** Critically damped deceleration (`expo`: `cubic-bezier(0.22, 1, 0.36, 1)`). Zero bounce, zero overshoot, zero camera shake, zero kick-punching.
- **Camera:** Locked orthographic 2D by default. Tilt into **15°–36° isometric CSS-3D** *only* when the Z-axis explains the real mechanism (extruded relief, paper curl, optical layer stack).
- **Pacing & holds:** Let ideas breathe. Hold settled text `1.5–2.2 s` (`≥ 0.35–0.45 s/word` for technical claims). Transitions are clean dips, gentle lifts, or architectural wipes — never dizzy whips or flashes.

## 6. Audio Language
- **Music (88–104 BPM):** Warm felt piano, airy pads, and a delicate plucked arpeggio (compose with `compose.py` blending `tender` + soft `launch` arp stem, or pick minimal electronic ambient piano from Pixabay/YouTube Audio Library). **Never phonk, trap, or EDM braams.**
- **Foley & micro-acoustics:** Tactile, physical, sparse — soft wood/glass detent clicks for discrete steps, dry paper thwump for physical contact, gentle fountain-pen key ticks for code, low filtered room tone underneath everything (never digital silence).
- **Signature sound:** One pure harmonic chime in the film's key introduced quietly, revisited on key proofs, and resolved on the close.
- **Stop-down:** One deliberate `0.7–1.0 s` dip right before the monumental hero metric or reveal.
- **Mix targets:** `−14 LUFS`, `≤ −1 dBTP`, mono low end, verified via `sound_plan.py check`, `verify_sync.py`, and `viewer_check.py`.

## 7. Quick `theme.js` Starting Point
```js
import { loadFont } from "@remotion/google-fonts/PlusJakartaSans";
const { fontFamily } = loadFont("normal", { weights: ["400", "500", "600", "700"], subsets: ["latin"] });

export const theme = {
  font: fontFamily,
  bg: "#f8f8f7",
  ink: "#0a0a0a",
  muted: "#6e6e73",
  accent: ["#0a0a0a"],
  surface: {
    background: "#ffffff",
    border: "#e5e5e0",
    shadow: "0 24px 64px -28px rgba(0,0,0,0.12)",
    radius: 20,
    blur: 0,
  },
  headline: { weight: 600, tracking: "-0.04em", lineHeight: 1.06, transform: "none" },
  motion: "expo",
  grain: 0,
};
```
