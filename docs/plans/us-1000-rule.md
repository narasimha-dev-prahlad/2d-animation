# The $1,000 Rule Implementation Plan

> **For agentic workers:** execute task-by-task in this session, then run a fresh review wave. Steps use checkbox syntax.

**Goal:** Produce a 1080x1920 Business & Finance Short with voice, music beds, SFX, captions, chapters, thumbnail, and delivery metadata.

**Architecture:** One `work-us-1000-rule/film.py` composes existing `techcm` helpers across 12 scenes rotating documentary board, stickman, empire schematic map, and 2D water. All timing comes from `timing.json` aligned to `voice.mp3`.

**Tech Stack:** Python 3, `.venv` (`numpy`, `pycairo`, `imageio_ffmpeg`), ffmpeg, ElevenLabs MCP or local `edge-tts`.

**Spec:** `docs/plans/us-1000-rule-prd.md`

## Global Constraints

- 1080x1920, `Film(preset="shorts", finish="golden_hour", fade_in=.4, fade_out=.8)`.
- American English only; zero Devanagari; zero British spellings; no real-person likeness.
- Script locked at 144 words.
- No engine edits; no new dependencies.
- Empire scene shows `SCHEMATIC MAP — NOT TO SCALE`.
- Bottom Shorts UI zone clear above ~y=1620.

## Review Focus

- Text clipping at 1080 width in board cards and overlays.
- Stickman feet/faces clear of overlays and below-UI zone.
- Board zoom never wider than card width.
- Audio voice clarity under beds; measured loudness reported.
- Source dates and top-rate wording not overstated.

## Tasks

### Task 1: Lock script and sources
**Files:** `work-us-1000-rule/script.txt`, `sources.md`, `description.txt`
- [x] Write 144-word script; run `wc -w` and Devanagari/British greps.
- [x] Write sources and description with dated disclaimer.

### Task 2: Audio and timing
**Files:** `work-us-1000-rule/voice.mp3`, `timing.json`
- [ ] Generate voice (Mike via ElevenLabs MCP; fallback `edge-tts`).
- [ ] Run `.venv/bin/python scripts/align.py voice.mp3 script.txt --out timing.json`.
- [ ] Check duration and sentence starts.

### Task 3: Build film
**Files:** `work-us-1000-rule/film.py`
- [ ] Write 12 scenes pinned to `T[i].start` / `T.at(...)`.
- [ ] Add voice, beds, cues.

### Task 4: QA and render
- [ ] `.venv/bin/python film.py storyboard`; inspect `sheet.png`; fix.
- [ ] `.venv/bin/python film.py all --out final.mp4`; inspect `qc_sheet.jpg`.

### Task 5: Delivery assets
- [ ] `film.py srt`, `chapters`, `thumb`; check `audio.wav`, `final.mp4`, `description.txt`.
- [ ] Run language greps and ffprobe.
- [ ] Post-build review wave.

## Revision 2 — Shadow-free colorful 3D rebuild (2026-12-27)

- Work folder: `work-us-1000-rule-v2/`; voice: supplied ElevenLabs Mike mp3 copied to `voice.mp3`; timing: `align.py` -> 58.04 s, 17 sentences; video END = 59.44 s.
- Look: `Film(preset="shorts", finish="crisp_astro", fade_in=.2, fade_out=.5)`, saturated cobalt/violet/coral/teal palette, zero drop shadows/text shadows/bloom, custom 3D vector objects (card, coin stack, vault, phone, shield, staircase/cubes), smooth ease/spring motion.
- Audio: `make_music.py` -> `business_bed.wav` (120 BPM C major business bed) via `film.music_file`; voice + SFX cues; no downloaded music.
- Scenes: 12, boundaries pinned to timing.json; no charts, chat bubbles, real-person likeness, or faded colors.
- Deliverables: `final.mp4`, `audio.wav`, `thumbnail.jpg`, `captions.srt`, `chapters.txt`, `description.txt`, `sources.md`.

## Verification Receipt (v2)

- Work: `work-us-1000-rule-v2/`; voice: supplied ElevenLabs Mike mp3 (58.04 s, 17 sentences); video 59.43 s, 1080x1920, 30 fps, H.264 High, BT.709, AAC 48 kHz.
- Look: `finish="crisp_astro"` (bloom 0), saturated cobalt/violet/coral/teal palette, 3D vector card/coin/vault/phone/shield/cubes, zero drop/text shadows, no charts/chat bubbles, smooth ease/spring animation.
- Audio: `business_bed.wav` synthesized by `make_music.py` (120 BPM C major, pad/pluck/bass/drums), `film.music_file` gain 1.25 + 33 SFX cues + supplied Mike voice; measured -13.92 LUFS, true peak -1.05 dBTP (not heard).
- QA: 12-scene `qc_sheet.jpg` inspected; thumbnail at 56.4 s inspected; forbidden-term grep exit 1; Devanagari/British greps exit 1; 144-word script; chapters 00:00/00:13/00:26/00:41.
- Deliverables: `final.mp4`, `audio.wav`, `business_bed.wav`, `voice.mp3`, `timing.json`, `script.txt`, `captions.srt`, `chapters.txt`, `thumbnail.jpg`, `description.txt`, `sources.md`, `qc_sheet.jpg`.

## Verification Receipt (v1)

- Script: 144 words (`wc -w`); Devanagari grep exit 1; British spelling grep exit 1.
- Voice: edge-tts `en-US-RogerNeural` (ElevenLabs MCP free tier rejected library voice Mike with HTTP 402); 61.51 s; `timing.json` 17 sentences.
- Render: `film.py all --fresh --jobs 10 --out final.mp4`; 1887 frames; 62.90 s; 1080x1920, 30 fps, H.264 High, BT.709, AAC 48 kHz stereo 191 kb/s.
- Loudness (measured with bundled ffmpeg loudnorm, not heard): -14.62 LUFS, true peak -1.27 dBTP, LRA 3.50 (final remux with alimiter cap after film mux).
- QA: storyboard/stills and final `qc_sheet.jpg` inspected; thumbnail inspected; post-build review wave fixes applied (map labels, ribbon subtitles, scene 10 arm pose, scene 9 claim wording).
- Deliverables: `final.mp4`, `audio.wav`, `voice.mp3`, `timing.json`, `script.txt`, `captions.srt`, `chapters.txt`, `thumbnail.jpg`, `description.txt`, `sources.md` in `work-us-1000-rule/`.
