# Face-cam videos: webcam in, premium video out

For a person talking to a laptop or phone camera. Approved by the user on 2026-12-31 after a full film and two 5-second tests.
Tools: `scripts/facecam.py` (clean, dslr, track, costume), `scripts/blender_carpet.py` (a story scene). Everything runs locally: faces are never uploaded.

## 1. Find the instructions in the recording
People speak to the editor while filming ("track my hand", "what does this mean, put it here"). Transcribe with word times, list every such line, and answer
each one **on screen at the moment it is said**. A time said out loud ("this is 2:55") is them reading the clock, not a target length.
Cut silence and repeats, never a word that flips the meaning ("Don't play safe" once became "play safe"): re-transcribe the finished mix and compare it with the script.

## 2. The DSLR look: no visible edge
The first version cut the person out and relit the wall behind them. Rejected: dull wall, and an outline around thin hair. What works:
- **Do not cut them out for normal talking.** One grade for the whole picture, so the pixels at their edges stay real.
- Wall bright and close to the original. The change should read as a better camera, not another place.
- Sharpening and noise reduction only inside the person, fading out before the edge.
- Softness only on things well away from them, like a lens. The person is always sharp: "DSLR look" does not mean "blur the video".
- Never darken, smooth or reshape the face. Check skin colour next to the original frame.
```bash
python facecam.py clean in.mp4 work/shot --start 12 --dur 5     # GPU, about 1 s a frame; matte and noise clean-up
python facecam.py dslr work/shot out.mp4                        # --gamma, --falloff
```
Tell them what editing cannot fix: a lamp facing them and a headset mic beat any filter.

## 3. Story scenes: put them inside the topic
When the topic allows it, the person enters it: a folk tale becomes a pagdi, a kurta, a desert and a flying carpet. The user's favourite part.
- **Not every time.** One or two moments, 5 to 10 seconds each. About 1 s of rendering per frame, plus the clean step.
- **Pick the seconds by the body**: sitting back, both arms in frame, hands moving. Then invent a scene that explains the gesture (balancing hands = flying).
- **Time the world to the body**: rise with the raised hand, dip, then jump. Movement follows what they say and do.
- **Hide where the webcam ends.** Something in the scene must cover the waist: a cushion, a desk, a boat side, a wall.
- **Keep the real folds.** Recolour the real shirt and add a tracked collar; painted-on clothes look fake. A hat also hides the hair, the hardest part of a cut-out.
- Clearly playful and animated, never a fake meant to pass as real. Invented places, not real landmarks. No sexual or degrading costumes, and no re-dressing anyone who may be under 18.
```bash
python facecam.py track work/shot            # needs mediapipe
python facecam.py costume work/shot work/cos --hat --cloth 15,99,117 --trim 224,143,43
blender -b -P blender_carpet.py -- work/cos work/shot_track.json work/frames 0 150 45 50     # four quick looks first
blender -b -P blender_carpet.py -- work/cos work/shot_track.json work/frames 0 150 1 100 flight.json
ffmpeg -framerate 30 -i work/frames/%04d.jpg -i sound.wav -c:v libx264 -crf 16 -pix_fmt yuv420p -c:a aac out.mp4
```
For another world keep the person, hat and camera code, and replace the scenery. Set the person's material to `DITHERED`, not `BLENDED`: blended surfaces fall out of focus.

**Known limits:** the shirt must differ in colour from the skin (the tool stops if not). Sleeves stay as long as the real ones. Fingers that pass in front of the hat go
behind it. Very fast fingers keep a light edge. A turned head can show hair at the side. A phone in the hand comes along: ask them to put it down.

## 4. Text styles
Offer a **design board**: the same two real frames (one explaining, one funny face) in 6 to 8 styles, numbered. People choose in seconds from pictures and struggle with descriptions.
Then give each chosen style **one job** and use only what fits: giant words behind them for the 1 to 3 big moments, plus **one lead style per video**, plus at most one guest
for a single joke. Two styles never share the screen. Jobs that worked: detection-box labels = naming things and facts; red pen = correcting and explaining;
pixel game = progress and challenges; die-cut stickers = quick reactions. Same red, black and white across all videos keeps the channel recognisable.
- Real product photos (licence checked, brand hidden) rather than drawn icons. Drawn or 3D only when the object really turns.
- Funny faces are material: pause, one short comment, move on. Once per video.

## 5. Sound and sync
- Music about **20 dB under the voice** while they talk. The first mix had 10 dB and was too loud. Effects soft, whole film about -16 LUFS.
- Set the final level with a fixed gain and a limiter. One-pass `loudnorm` pulls the music up in every pause.
- Laptop mic: voice separation (demucs) removes the room but thins the voice; add a little around 170 Hz. With a headset, try the plain mic first.
- Webcam files start their audio late (0.168 s here) and have a variable frame rate. `clean` prints the offset. Picture time = extracted-wav time + offset.
- Remotion's AAC adds about 43 ms: render the picture, then attach the wav with ffmpeg.
- Check sync by matching both picture and sound of the result against the original. Within one frame (33 ms) is good.

## 6. Working with the person
When they are giving feedback, talk and take notes; don't render. Agree the plan, then render once. Test a new look on 5 seconds, never on the whole film.
