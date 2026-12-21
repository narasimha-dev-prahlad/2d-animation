# AGENTS.md — 2D Animation Studio (`techcm`)

Project-level operating rules for AI coding agents working in `/home/lnp/PROJECTS/2d-animation`.

## Repository Layout

- `SKILL.md` — Source-of-truth skill instructions for generating videos.
- `scripts/techcm/` — Offline Python rendering engine (`numpy`, `pycairo`, `ffmpeg` via PATH or `imageio_ffmpeg`):
  - `core.py` — Motion maths, vector helpers, text (`text_shaped` for Indic when `gi`/Pango is installed), `Cam`, `set_canvas()`, `color_grade()`, `FINISH` presets.
  - `film.py` — `Film` timeline, canvas presets (`yt1080`, `yt1440`, `shorts`, `square`), transitions, chunked resumable rendering, YouTube encoding profiles (`youtube`, `fast`, `small`), two-pass `-14 LUFS` `loudnorm`, `thumb`, `srt`, `chapters`.
  - `audio.py` — Synthesized SFX, ambience/music beds, CC0 foley (`assets/sfx.json`), ducking, mix report.
  - `timing.py` — Sentence timing alignment (`weight()` supports Roman, Devanagari `\u0900-\u097f`, and Bengali `\u0980-\u09ff`) and `export_srt()`.
  - `water.py`, `board.py`, `vintage.py`, `stick.py`, `empire.py`, `geo.py` — The four visual styles and offline Natural Earth maps (India official outline).
- `examples/` — Worked reference films (`water_demo.py`, `documentary_demo.py`, `stickman_demo.py`, `empire_demo.py`).
- `references/` — Topic, script, motion, engine, audio, and per-style guides.
- `assets/` — Base64-bundled fonts (`fonts.json`), maps (`geo.json`), and CC0 SFX (`sfx.json`).
- `scripts/doctor.py` — Environment and Bengali font readiness check.
- `scripts/new_film.py` — Scaffold a new `work-*/film.py` from a style demo.
- `scripts/sync_bundle.py` — Mirror root files into `2d-animation-gemini-folder/` so duplicates never drift.
- `scripts/self_check.py` — Lightweight unit self-checks for core, timing, canvas, color grade, and `board.load_image`.
- `work-*/` — Individual film projects (keep scripts/timing tracked if desired; media outputs are gitignored).

## Runtime Environment

- Use `/home/lnp/PROJECTS/2d-animation/.venv/bin/python` (has `numpy`, `cairo`, `PIL`, `imageio_ffmpeg`).
- Run `ffmpeg` through `techcm.film.ffmpeg()` so `imageio_ffmpeg` fallback works when system `ffmpeg` is absent.
- Bengali fonts (`Noto Sans Bengali`, `Noto Serif Bengali`) are installed on the host. Complex Bengali/Devanagari glyph shaping directly on video frames requires `python3-gi` + `gir1.2-pango-1.0` (`doctor.py` reports `gi yes/no`). Keep on-screen text in short Roman-script labels when `gi` is absent.

## Video Defaults & Consistency

- **Visual Look**: Default new YouTube films to vibrant presets (`vibrant_water`, `vibrant_board`, `vibrant_stick`, `vibrant_empire`, or `golden_hour`). Preserve classic presets (`water`, `board`, `stick`, `empire`) for muted/archival requests.
- **Aspect Ratios**: Always use `Film(preset="yt1080" | "yt1440" | "shorts" | "square")` (or `core.set_canvas(w, h)`). Never monkey-patch module globals like `_C.W, _C.H`.
- **Empire Palette**: Call `em.set_palette("vibrant")` (or `"classic"`) before building scenes.
- **Board Surfaces**: Use `cork_warm`, `dossier_navy`, `paper_bright`, or `slate_teal` for brighter YouTube contrast, and `grade="warm"` or `"color"` on cards where full color helps retention.
- **Water Palettes**: `tropical`, `sunset`, `biolum`, and `emerald_river` are available alongside `ocean`, `deep`, `polar`, `dusk`, `night`, and `river`.
- **Stickman Skies**: `golden`, `festival`, and `neon_night` are available alongside `dusk`, `day`, `night`, `dawn`, and `storm`.
- **Narration Languages**: Support Bengali, Hinglish, Hindi, and English seamlessly. Always align narration with `scripts/align.py` (uses Bengali/Devanagari akshara weights).
- **YouTube Export**: Default `--profile youtube` (H.264 High Level 4.2, BT.709 tags, `crf 19`, `maxrate 12M`, two-pass `-14 LUFS` / `-1.0 dBTP` AAC 48 kHz, `+faststart`).

## Mandatory QA Workflow

Before declaring any video complete:
1. Run `.venv/bin/python film.py storyboard` or `.venv/bin/python film.py stills t1,t2,...`.
2. Visually inspect `sheet.png` — check for clipped stamps/labels, overlapping cards, empty frames, text overflow, and ground-line contact.
3. Render with `.venv/bin/python film.py all --out final.mp4`.
4. Visually inspect `qc_sheet.jpg` (frames from the encoded MP4).
5. Generate YouTube delivery assets when publishing:
   - `python3 film.py thumb --at <sec> --title "<HOOK>" --out thumbnail.jpg`
   - `python3 film.py srt --out captions.srt` (when `timing.json` exists)
   - `python3 film.py chapters --out chapters.txt`
6. Report measured loudness numbers honestly and note that audio was measured, not heard.

## Safety, Factuality & Care

- Never fetch photos of real people; use silhouettes, illustrated figures, or user-supplied/generated images.
- Never draw prophets, deities, or holy figures as characters; show places, books, symbols, ships, and maps.
- Maps of India always come from bundled `assets/geo.json` (official outline). Always label approximate historical borders (`BORDERS APPROXIMATE`, `~`).
- Never commit generated media (`*.mp4`, `*.mp3`, `*.wav`, `parts/`, `stills/`, `storyboard/`, `thumbnail.jpg`, `doctor_fonts.png`).

## Verification & Sync Commands

```bash
.venv/bin/python scripts/doctor.py
.venv/bin/python scripts/self_check.py
.venv/bin/python scripts/sync_bundle.py        # mirror root -> 2d-animation-gemini-folder/
```

When editing `SKILL.md`, `references/`, `scripts/`, or `examples/`, root is the single source of truth; run `scripts/sync_bundle.py` afterward to keep `2d-animation-gemini-folder/` aligned.
