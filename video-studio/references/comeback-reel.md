# Comeback / hype reel from someone's own footage

The formula the user approved on 2026-12-26 ("literally impressed me with the choices and the beat sync").
Use it for a creator's return, a montage, a "what I've been doing" reel. Not for sincere or personal films.
Engine: `scripts/beat_reel.py` (Python + ffmpeg, no Remotion, no GPU). Footage finder: `scripts/yt_scout.py`.

## The shape (27 s at 115 BPM = 52 beats; scale it to the song)
| Beats | What | Why it works |
|---|---|---|
| 0-4 | Him *then*, cold tape look, one lowercase line ("been a while.") | A face and a question in the first second. Never open on black. |
| 4-8 | Him *now*, quiet, then one shot that visibly rewinds or ignites | Tension on the vocal, before any drum |
| 8 | **Drop**: the picture bursts out through his own logo and he moves into frame | The one image people remember |
| 8-12 | `NAME / IS BACK` stays up while the shots change behind it | Type holds, footage moves |
| 12-22 | One hit per cut, a face every 6-8 beats, one three-panel beat | Faces keep it about a person, not a game trailer |
| 22-24 | The old days: live panels, tape look | Low-res footage belongs in small panels |
| 26-28 | One beautiful shot held for 1.5-2 beats | Without a breath the fast part feels slow |
| 28-33 | The new thing he does, one line ("also, i build things now.") | A turn in the story, so it isn't just a montage |
| 34-44 | Fastest run | |
| 44-46 | His face, close, a small grin | |
| 46-end | Footage collapses into the logo and **keeps playing inside it**, handle below | Ends moving, never on a still card |

## Rules
- **Every moment once.** The engine warns when two shots use the same file within 1 s of each other. Same game twice is fine,
  same moment is not. About 45 moments for 27 s.
- **No stills and no frozen frames.** Motion graphics go *over* moving footage. The engine warns when a source ends early.
- **Cut on the drum you hear, not on the grid.** Measure onsets first. In this song the hardest hits sit on the off-beats
  (x.5), so many cuts do too. The engine snaps to a measured onset within 45 ms.
- **Start the shot on the hit** (`pk`), then let the ramp hang and rush into the next cut.
- **Camera stays smooth.** One slow push per shot. Beats drive cuts, wipes and graphics, never a camera punch.
- **One accent per shot.** flash *or* lines *or* edge. Never flash into footage that is already white.
- **Captions: few, lowercase, plain.** No slogans ("SAME HANDS", "NEW HUNGER" were cringe). No date or game labels.
- **Flattering faces only**, checked frame by frame.
- **Crop out private things**: payment numbers, UPI IDs, donor lists, chat, other people's names. Old streams are full of them,
  so give every clip a `rect` and check the 16:9 cut again, because it shows more of the frame.

## Vertical first, 16:9 as its own layout
- Crop 9:16 from 1080p sources and aim with `cx`. Native vertical stories are best.
- 16:9 material that must not be cropped (app UI, titles) goes in three stacked panels: each is 1080x640, almost 16:9.
- Reels: keep text out of the top 220 px, the bottom 420 px, and the right 130 px of the lower half.
- `SHOTS_WIDE` / `TEXTS_WIDE` replace only what needs it: smaller type set beside the face, single shots instead of UI panels.

## Workflow
1. Song: pick the window so the drop lands about 4 s in. Measure kicks and snares into a list of times.
2. Scout: `yt_scout.py sheets <id>` for thumbnails, then `grab` 8-12 s pieces. At most **two downloads at a time in total**:
   five agents grabbing at once got the connection refused (403) for the rest of the session. Agents stop only their own PIDs.
3. Log each moment: file, peak second, `rect`, `cx`, one line on what happens. Look at the peak frame before logging it.
4. Write the cut file, render `--draft`, look at a contact sheet, fix, and use `--only <n>` to re-render single shots.
5. Send one cold viewer over both drafts, fix, then render full size.
6. Audio: encode, then measure the peak **after** encoding. ffmpeg's `aac` overshot to +3.2 dBFS; `aac_mf` at 192k was clean.

## What v2 got wrong (2026-12-26), and the rules that replace it
v2 had 47 clips and 33 cuts in 27 s. The verdict: "no flow, random clips, no buildup, no expressions, text is not good".
- **Story before variety.** One situation a stranger understands on mute. Test it: say the film in one sentence with a cause in it ("the chair is empty, the games call, he sits down, the drop").
- **The impact lands on the drum, not the cut.** Start each clip 0.3-1 beat before its hit so there is a set-up, then the payoff on the drum, then a little aftermath. His own edits work this way: Bilkul has a 10 s stretch without a cut, and the shot is the beat.
- **Leave when the shot is over.** Don't run past the payoff into empty scenery.
- **Use the song's own build**: sparse hits, thicker hits, a near-silence, then the drop. The picture does the same, and goes dark in the silence.
- **Real expressions only**, placed after the thing that caused them.
- **As little text as possible.** Name or handle at the end only, unless he supplies words.
- **Bookend**: the last frame answers the first frame, which also makes it loop.
- Set the story arc and song first, then drop strong clips that break the tempo (Echoes of 2019 team, readtldr.gg). Stage action to fall on the beat naturally (Paul Machliss on Baby Driver, premiumbeat.com).

## Cutting him out without any AI model
A face cam on a black virtual background can be keyed: background = near-black pixels joined to the frame edge, so black hair and the headset stay. Flood-fill at 1/4 size, because PIL's flood fill is pure Python and slow at full size.
