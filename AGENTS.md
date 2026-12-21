# AGENTS.md — 2D Animation Studio (`techcm`)

Project-level operating rules for AI coding agents working in `/home/lnp/PROJECTS/2d-animation`.

## Repository Layout

- `SKILL.md` — Source-of-truth skill instructions for generating videos.
- `scripts/techcm/` — Offline Python rendering engine (`numpy`, `pycairo`, `ffmpeg` via PATH or `imageio_ffmpeg`):
  - `core.py` — Motion maths, vector helpers, text (`text_shaped` for Indic when `gi`/Pango is installed), `Cam`, `set_canvas()`, `color_grade()`, `FINISH` presets.
  - `film.py` — `Film` timeline, canvas presets (`yt1080`, `yt1440`, `shorts`, `square`), transitions, chunked resumable rendering, YouTube encoding profiles (`youtube`, `fast`, `small`), two-pass `-14 LUFS` `loudnorm`, `thumb`, `srt`, `chapters`.
  - `audio.py` — Synthesized SFX, ambience/music beds, CC0 foley (`assets/sfx.json`), ducking, mix report.
  - `timing.py` — Sentence timing alignment (`weight()` supports Roman, Devanagari `\u0900-\u097f`, and Bengali `\u0980-\u09ff`) and `export_srt()`.
  - `water.py`, `board.py`, `vintage.py`, `stick.py`, `empire.py`, `astro.py`, `geo.py` — The five visual styles (water, documentary, stickman, empire, astrology) and offline Natural Earth maps (India official outline).
- `examples/` — Worked reference films (`water_demo.py`, `documentary_demo.py`, `stickman_demo.py`, `empire_demo.py`, `astrology_demo.py`).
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
- Bengali fonts (`Noto Sans Bengali`, `Noto Serif Bengali`) are installed on the host. Complex Bengali/Devanagari glyph shaping directly on video frames requires `python3-gi` + `gir1.2-pango-1.0` (`doctor.py` reports `gi yes/no`). Keep on-screen text in short Roman-script labels when `gi` is absent. Devanagari shaping is legacy engine capability only; never author Devanagari text for a new film (see `## Languages, Channels & Voice`).

## Video Defaults & Consistency

- **Visual Look**: Default new YouTube films to vibrant presets (`vibrant_water`, `vibrant_board`, `vibrant_stick`, `vibrant_empire`, `vibrant_astro`, or `golden_hour`). Preserve classic presets (`water`, `board`, `stick`, `empire`, `astro`) for muted/archival requests.
- **Aspect Ratios**: Default every new film to YouTube Shorts `9:16` — `Film(preset="shorts")`, `1080x1920`. Use another preset (`yt1080`/`yt1440`/`square`) only when user explicitly asks for that film. Always use `Film(preset=...)` (or `core.set_canvas(w, h)`). Never monkey-patch module globals like `_C.W, _C.H`.
- **Empire Palette**: Call `em.set_palette("vibrant")` (or `"classic"`) before building scenes.
- **Board Surfaces**: Use `cork_warm`, `dossier_navy`, `paper_bright`, or `slate_teal` for brighter YouTube contrast, and `grade="warm"` or `"color"` on cards where full color helps retention.
- **Water Palettes**: `tropical`, `sunset`, `biolum`, and `emerald_river` are available alongside `ocean`, `deep`, `polar`, `dusk`, `night`, and `river`.
- **Stickman Skies**: `golden`, `festival`, and `neon_night` are available alongside `dusk`, `day`, `night`, `dawn`, and `storm`.
- **Narration Languages**: Follow `## Languages, Channels & Voice` below. Always align narration with `scripts/align.py` (Roman branch covers Hinglish and English; Bengali akshara weights remain supported; Devanagari weights remain legacy engine capability only).
- **YouTube Export**: Default `--profile youtube` (H.264 High Level 4.2, BT.709 tags, `crf 19`, `maxrate 12M`, two-pass `-14 LUFS` / `-1.0 dBTP` AAC 48 kHz, `+faststart`).

## Languages, Channels & Voice

### Mandatory language gate

- Before scripting any film, establish two things: the **video language** (script, on-screen text, thumbnail, SRT) and the **audio language** (voiceover language and pronunciation). If the request does not state them, ask both questions and wait for the answer. If a channel is named, state that channel's default pair and proceed unless the user objects. An explicit instruction for one film overrides the channel default for that film only and does not rewrite this registry.
- **Default rule:** the audio language equals the video language. There is exactly one exception: Hinglish, where the voice is fully Hindi.
- **Precedence:** the rules in this section override `SKILL.md` and `references/` wherever they conflict on language, including any instruction to write Hindi narration in Devanagari or to offer a Devanagari copy for TTS.

### Language definitions

- **Hinglish:** Roman-script Hindi written with English letters, in the way an Indian YouTube storyteller talks (`references/script-playbook.md:19`). Connecting words and feeling stay in Hindi; technical terms stay in English (for example `orbit`, `planet`, `evidence`, `business`). The Hindi voice speaks the whole script, English technical terms included, with Hindi pronunciation. Never write Hinglish in Devanagari.
- **Hindi:** Roman-script Hindi with fewer English loanwords than Hinglish, spoken by a Hindi voice. Never write authored Hindi in Devanagari.
- **English:** always American English — spelling, vocabulary and conventions (`organization`, `behavior`, `center`, `labor`, `program`, `check`). English-language films use US dates (`December 9, 2026` on screen, "December ninth" in voice), US money scale (`$`, billion, trillion, basis points), digits on screen and spoken words in voiceover. American spelling also applies to English words used inside a Hinglish script.
- **Bengali:** remains supported on request with its existing script rules unchanged. This section does not change Bengali handling.
- **Single text source:** one authored text feeds the voiceover, `script.txt` for `scripts/align.py`, on-screen labels, thumbnail and SRT. Never produce a second script-native copy in another script for TTS pronunciation.
- **Never Devanagari in authored film text:** for every new film, voiceover copy, `script.txt`, on-screen labels, thumbnail text, SRT and chapters must contain zero Devanagari characters (`\u0900-\u097f`). This is a rule about authored film text only. Engine capability is not permission: Devanagari support in `scripts/techcm/timing.py` and Devanagari strings in engine dictionaries (for example `scripts/techcm/astro.py`) stay as they are, existing `work-*/` films and `examples/` are exempt and must not be rewritten to comply.
- Roman Hinglish and English need no engine change: `weight()` in `scripts/techcm/timing.py` already handles Roman text.

### Channels

| Channel | Video language | Audio language | Visual default |
|---|---|---|---|
| Astrology | Hinglish (Roman script) | Hindi, fully | `astro` style, `finish="vibrant_astro"`; palette per film, default `cosmic` |
| US Business & Finance | English (American) | English (American) | Per film; mixing styles in one film is allowed (see `work-usa-payrolls-inflation/film.py`) |

No channel is assumed when the request names none. Ask the gate questions instead.

### US Business & Finance reference film recipe (mandatory starting point)

- Reference film: `work-usa-payrolls-inflation/` — the first US Business & Finance film (YouTube id `5YftugOFvf4`, scheduled 2026-12-21 22:30 IST). Every future film for this channel starts from this recipe and improves it; never regress to a single-slide film or to `16:9` unless the user explicitly asks for that film.
- Format: `Film(preset="shorts", finish="golden_hour")`, `1080x1920`, about 60 seconds, 12 scenes with a style or slide change every 4–7 seconds. Rotation: documentary board hook → stickman close-up → empire parchment schematic → 2D water metaphor → board evidence card → stickman authority figure → stickman hero reaction → board dilemma → empire warning → stickman personal impact → board finale recap.
- Portrait lessons from the reference film: board world is `5000x4100`, so portrait zooms stay near `1.15–1.5` and the visible width (`1080/zoom`) must exceed card width; stickman cameras need `bounds=(0,0,1920,1080)`, overlays are drawn in screen space after `ctx.identity_matrix()`, and the room set only paints to the `1080` canvas edge, so prefill wall and floor wide before `st.room(...)`. Expect two stills QA rounds; clipped cards and off-frame overlays are normal first-pass faults in portrait.
- Empire beats use parchment, real-land basemap (eastern US lon/lat), spreading ink `territory`, `route` arrows and city labels, always labeled `SCHEMATIC MAP — NOT TO SCALE`. Never draw a real person's likeness; the Fed is a generic stick figure.
- Script and voice: American English, 130–145 spoken words for 1 minute, digits on screen and words in voice (`December 9, 2026` on screen, "December ninth" spoken). Default voice is Mike (`cBTYF7NiJbR8Bvmdeuse`): the ElevenLabs MCP API on the free tier rejects library voices (`402`) and some voices need Creator tier (`400`), so generate Mike audio through the ElevenLabs web export, keep the original exported filename in the work folder, and use a copy as `voice.mp3`. Only substitute a premade MCP voice (fallback: Roger `CwhRBWXzGAHq8TQ4Fs17`) when the user accepts a substitute.
- Upload: YouTube MCP server (`server_name: "youtube"`), account `default` = channel Business and Finance (`UC6zyOeESkdonUj2J8PRQXFw`). Copy `final.mp4` into the server base path (`data/youtube/`) first and upload the copy. Settings: `privacy: "private"` with `publish_at` in UTC `Z` form when scheduling (22:30 IST = 17:00Z same day), `category_id: "27"` (Education; Studio subcategory `Concept overview` for explainers, `Real-life application` only when the film is mostly practical), `default_language: "en"`, `made_for_kids: false`, `notify_subscribers: true`.
- Title, description and thumbnail: titles use a contradiction hook within 100 characters (reference: `Jobs Fell, Prices Rose — Why the Fed Hiked Anyway`). Descriptions follow the reference structure — hook line, bullet breakdown, chapters from `chapters.txt`, dated "educational, not financial advice" disclaimer, verified sources, hashtags. Generate the local thumbnail with `film.py thumb` and write an image-generation prompt in chat when asked; set the custom thumbnail on YouTube only when the user asks.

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
7. Language check for every new film: `grep -rnP --include='*.txt' --include='*.srt' --include='film.py' '[\x{0900}-\x{097F}]' work-<new>/` must return no hits. For English-language films also check `grep -rniE 'colour|organise|organisation|centre|behaviour|favourite|labour|programme' work-<new>/` and fix American spelling on every hit that is not a quoted proper noun. Confirm the recorded voice matches the audio language from the gate before rendering.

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
