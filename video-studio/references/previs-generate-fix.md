# Previs → generate → fix

For shots this machine can't make convincingly (acting people, crowds, storms, fur, photoreal cars in motion). The generation
step is a **paid cloud service**: only when the user asks for it or agrees to the cost, with their own account and key. Steps 1 and 3 are
free and local, and useful on their own.

## 1. Previs: lock the film before paying for a frame
- Block every shot in grey boxes with the real cut lengths, camera moves and music. Blender clay (`film.py mode=clay` style) when the models
  exist; a small C++ ray marcher when they don't (no scene files, one .cpp, CPU only).
- It must pass the animatic gate (`creative-director.md`). Change colours, timing and framing here, where a change is free.
- Make one clean still per shot for the look: from Blender, or an image model if the user has one. Same car or face in every still.

## 2. Generate: the previs directs, the stills dress
- Check what the chosen model accepts **today**: first/last frame, reference images, reference video. They differ, and change monthly.
  A model that takes a reference video can follow the previs; with first-frame-only models, send each shot's still and describe the move.
- Draft at low resolution, pick, then pay for the final resolution once.
- **Estimate before spending, and show it:** `distinct shots × seconds each (clips have a 3-4 s minimum) × takes × price per second`.
  Never quote only `film length × price`: a 27 s film with 1 s cuts needs about 60 s of distinct footage and 2-3 takes of it.
- Generated audio is made per clip, so it restarts at every cut. Treat it as raw effects; the film still gets one designed mix
  (`sound-design.md`).
- Expect wrong logos, text and wheel counts. Real brands: a fan film or the brand's permission, not an advert.

Seen 18 Dec 2026, dollars per second at 1080p, sound included unless noted (read the live page again before quoting):
| Model | Price | Notes |
|---|---|---|
| Kling 4.5 Preview | 0.177 kie.ai, 0.197 fal.ai | 480p draft 0.044-0.049; 3-45 s; text or first/last frame, no reference video |
| Kling 3.0 | 0.151 kie.ai (0.101 silent) | 3-15 s; up to 3 reference elements |
| HappyHorse 1.1 | 0.145 kie.ai | 3-15 s; up to 9 reference images; check whether sound is included |

## 3. Fix in post: change the pixels, not the take
When one thing is wrong (a colour, a misspelt word, a missing glow), don't regenerate. Decode to raw frames, change only that part in every
frame, encode: `ffmpeg … -f rawvideo - | ./fix W H | ffmpeg -f rawvideo …`. C++ did 4 s of 1080p in 4 s; numpy is fine for short clips.
- **Recolour:** a strict mask (strongly red) finds the object, then a loose mask applies only near it, so pale reflections change too and the sky doesn't.
  Scale the change by how coloured the pixel is, and keep its brightness.
- **Text or logo:** track the four corners, draw the right artwork in perspective, copy the local light, blur and grain onto it.
- **Add an effect:** track the anchor, draw it in light (add or screen), and light the things around it as well.
- Look at the first, middle and last frame, and at what else shares that colour. The first mask always catches something wrong.
- Wrong movement, or a wrong shape? Go back to the previs; a pixel fix won't save it.

Source: RoboNuggets, "Astra GPT-6.3 & C++ …", youtube.com/watch?v=UYVDOcW9WvE. Tried here on the R8: a C++ previs (4 s at 960x402 in 44 s) and a
red-to-blue repaint of a finished shot, three mask passes.
