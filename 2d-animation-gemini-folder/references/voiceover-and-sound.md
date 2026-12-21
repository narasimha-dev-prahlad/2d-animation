# Voiceover timing and sound

The voiceover is the clock. The user generates it from the script (ElevenLabs or any text-to-speech site, or their own recording) and uploads an MP3 or WAV. Everything on screen is then pinned to it.

## 1. Time the voiceover

```
python3 SKILL/scripts/align.py voice.mp3 work/script.txt --out work/timing.json
```

`script.txt` must be the exact text that was spoken. The tool measures the file, finds the pauses, spreads the sentences across the spoken stretches by their length, and snaps each sentence start to a real pause. It prints one row per sentence: start, end, the pause after it, and the text.

- **Check it.** If you can listen to the audio yourself, do, and compare a few sentence starts (first, middle, last, and any after a long pause). Fix a wrong start by editing `timing.json`.
- Hinglish delivery has short pauses. If too few pauses are found, the tool already retries with tighter settings; you can also pass `--d 0.15` or, for a noisy recording, `--noise -30`.
- If the spoken audio differs from the script (the user changed lines), ask for the final text or transcribe the audio, then align again.
- The film's length is the voiceover's length plus a tail of 1-2 seconds for the last image.

## 2. Use the timings

```python
T = Timing.load("timing.json")
T[3].start, T[3].end, T[3].dur        # sentence 3
T.at("Constantinople")                # when that word is spoken (estimated inside its sentence)
```

- Scene boundaries sit on sentence starts, or 0.1-0.2 s before them so the picture leads the word.
- A mark (circle, underline, stamp, pop, counter landing) starts so that it **finishes** on the word: `t0 = T.at("midnight") - 0.3`.
- Long pause after a sentence (`pause_after` > 0.6 s) = a natural place for a transition, a title beat or a held image.
- Never time from the word-count estimate once the audio exists.

## 2b. Lip sync for speaking characters

```bash
python3 scripts/make_lipsync.py voice.mp3 --out lipsync.json   # or SKILL/scripts/... inside a bundle
```

This measures the voice track's RMS envelope (16 kHz mono, 30 fps, noise-gated, 3-frame smoothed) and writes `lipsync.json` (`fps`, `duration`, `frame_count`, `mouth[]` 0..1). In the film:

```python
from techcm.lipsync import LipSync
LS = LipSync.load("lipsync.json")
m = LS.at(T - t0) if 0 <= T - t0 < LS.duration else 0.0   # voice placed with film.voice("voice.mp3", at=t0)
st.person(ctx, x, FY, 1.12, T, "hero", 1, "happy", mouth=m)
```

- `mouth=` keeps the mood's smile curve when closed and overrides `talk=True` when set.
- Multi-speaker: `LS.at(T, window=[(a, b)])` or `LS.at(T) * speaker_curve(T, windows)` limits the curve to one speaker's line windows.
- Without a voice file, keep `talk=True` as the procedural fallback.
- Amplitude lipsync is not phoneme-accurate; it follows loudness, not syllables.

## 3. Sound design

Every visible event gets a sound on the same clock, placed 1-2 frames before the visual contact.

| Event | Sound |
|---|---|
| Camera move, card slide, scene whip | `whoosh` (longer and lower = heavier), `swish` for small moves |
| Text typing on, HUD labels | `keys` (n = characters), `tick`, `blip`, `data` for rolling numbers |
| Marker circle, underline, ink on a map | `scratch`, `ink` |
| Stamp, slam, cut to a big image | `stamp`, `impact`, `boom` |
| Reveal coming | `riser` ending exactly on the reveal |
| Water | `bubbles`, `splash`, `sonar`, bed `underwater` or `surface` |
| Reticle lock, counters | `lock`, `data`, `blip` |
| Map pops, pins, icons | `pop`, `ding` (light scenes only) |
| Battle and march | `swords`, `hooves`, `cannon`, `drums`, `horn`, `crowd`, bed `battle` |
| Paper and documents | `paper`, `shutter` |
| Footsteps, doors, objects | `step`, `sfx(file=...)` real recordings |
| Vintage insert | bed `projector`, everything else at half gain |
| Glitch title | `glitch` + `boom` |

Mood rules:
- Tense or dark scenes: pitch real sounds down (`pitch=.6`-`.8`), no bells or bright chimes, add `wet=.2` for space.
- Silence is a tool: end a bed half a second before a big moment.
- Do not carpet the film with effects. One clear sound per event; three or four a sentence at most.

Music and beds by style (the user's wishes override these):

| Style | Ambience | Music bed |
|---|---|---|
| Water | `underwater`, `surface`, `room` under journal cards | none by default |
| Documentary | none or `room` | `drone` throughout, `pulse` as tension rises, `projector` in vintage inserts |
| Stickman | the set's own: `street`, `rain`, `room`, `night`, `wind` (no `park` bed) | none by default; `warm` / `sad` / `hopeful` if asked |
| Empire | `wind`, `battle`, `fire` in scenes | `epic` at low gain |

If the user uploads their own music track, add `film.music_file("track.mp3", gain=.25)`. Never download music.

## 4. The mix

`film.audio()` (part of `all`) builds `audio.wav`: effects, beds and voice, with effects and beds ducked under speech automatically. The final mux step runs **two-pass `loudnorm`** targeting `-14 LUFS` / `-1.0 dBTP` (with single-pass fallback) so YouTube loudness stays consistent without pumping on short clips.

Bengali (`\u0980-\u09ff`) and Devanagari (`\u0900-\u097f`) narration are both weighted by akshara in `scripts/align.py`. Run `python3 film.py srt --out captions.srt` to export YouTube-ready subtitles from `timing.json`.

It prints a report: number of effects and beds, whether a voice is present, RMS levels, peak and spectral centroid. Put the key numbers in the delivery note and say plainly: **these were measured, not heard**. Ask the user to listen once and tell you if the effects or the bed should come up or down; then change the `gain=` values and run `python3 film.py mux` (no re-render needed).

Typical fixes: voice hard to hear -> lower bed gains to .3-.5; effects too loud -> multiply cue gains by .6; mix feels empty -> add a quiet ambience bed for the scene's place.
