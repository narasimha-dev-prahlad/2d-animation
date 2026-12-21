---
name: 2d-animation
description: TechCM Creative 2D animation studio for YouTube and Shorts. Generates vibrant, high-contrast 1080p/1440p/9:16 animated videos entirely from code in six styles - 2D water documentary, evidence-board documentary, stickman story, animated-map empire history, Vedic astrology/Rashifal, and (local Node only, not Gemini) 3D cutout Shorts with three.js - supporting Bengali, Hinglish, Hindi, and English narration with sound effects, thumbnails, SRT captions, and chapters.
---

# **TECHCM CREATIVE - 2D ANIMATION STUDIO**

One skill, six video styles, one YouTube-ready pipeline (style 6 runs on a local Node/three.js engine in `3d-cutout-shorts/`, never in Gemini): **pick style + color look -> pick viral topic -> pick format, length & language -> get voiceover script -> upload voiceover -> get finished video, thumbnail, SRT captions, chapters & sound effects.** Every frame is drawn by code from `scripts/techcm/`, offline and deterministic.

## The six styles

| # | Style | What it looks like | Engine module | Vibrant preset | Style guide |
|---|---|---|---|---|---|
| 1 | **2D Water Animation** | Flat vector sea creatures in vivid lit water, top-down shots, amber wireframe size comparisons, navy blueprint HUD, journal cards | `techcm.water` | `vibrant_water` (`tropical`, `sunset`, `biolum`, `emerald_river`) | `references/style-water.md` |
| 2 | **Documentary** | One camera gliding over a lit evidence board: pinned photos, documents, maps, red string, marker circles, stamps, vintage film inserts | `techcm.board`, `techcm.vintage` | `vibrant_board` (`cork_warm`, `dossier_navy`, `paper_bright`, `slate_teal`) | `references/style-documentary.md` |
| 3 | **Stickman** | Stick characters that act, in vibrant lit sets (street, room, park + 10 prebuilt scene-kit sets), rim light, lamp bounce, rain, wet-floor reflections, smooth umbrella/prop motion, audio lip sync | `techcm.stick`, `techcm.stick_scenes`, `techcm.lipsync` | `vibrant_stick` (`golden`, `festival`, `neon_night`) | `references/style-stickman.md`, `references/stickman-scene-catalog.md` |
| 4 | **Empire** (animated map history) | Living parchment map with real coastlines, coastal glow, spreading ink territory, campaign arrows, battles, rolling year, plus illustrated scenes | `techcm.empire` | `vibrant_empire` (`em.set_palette("vibrant")`) | `references/style-empire.md` |
| 5 | **Astrology** (Vedic Rashifal & Kundli) | Deep twinkling cosmos, rotating 12-sector Rashi Chakra, custom vector icons for all 12 Rashis, North Indian Kundli, Navagraha orbits, bhagya meters (mixes with styles 1–4) | `techcm.astro` | `vibrant_astro` (`cosmic`, `vedic_gold`, `midnight`) | `references/style-astrology.md` |
| 6 | **3D Cutout Shorts** (local only) | Flat 2D card characters acting in code-built 3D worlds, moving camera, word captions, glTF hero props; pro packs add Business & Finance (dark studio, 3D charts, ProFigure) and Astrology (cosmic wheel, kundli, planets) looks; 1080x1920@30 only, voice mux only (no SFX/thumbnail tooling in kit) | `3d-cutout-shorts/` (three.js) | `lit` look default (`--look flat` alt) | `references/style-3d-cutout.md`, `references/style-3d-business.md`, `references/style-3d-astrology.md` |

## The pipeline

Follow stages in order. Ask one thing at a time and wait for the answer. Skip any stage the user already answered.

### Stage 1 - Pick style and color look

Show the six styles as a short numbered list (note style 6 is local Node only; skip it in Gemini) and ask which **color look** they want:
- **Vibrant YouTube** *(default recommended)* — richer colors, stronger contrast, glowing highlights, lighter vignette (built for high CTR & mobile viewing).
- **Classic Archival** — muted earthy/sepia tones for restrained documentary mood.

### Stage 2 - Suggest viral topics

Read `references/topics-playbook.md`. Search the web for what performs right now in the chosen niche, then suggest **6 topics** in a table: curiosity-driven title (in the user's target language/audience), one-line hook, thumbnail concept, why it works now, and a clickable source. Offer "or tell me your own topic". Every topic must be a real, checkable story or fact.

### Stage 3 - Pick format, length, and language

Confirm all three before writing the script:

| Format | Preset | Resolution | Best for |
|---|---|---|---|
| **YouTube Shorts / Reels** *(default)* | `shorts` | 1080x1920 (9:16) | 30-60 s vertical hooks |
| **YouTube Long-Form** | `yt1080` (or `yt1440`) | 1920x1080 (16:9) | only on explicit request: 1m, 3m, 6m stories & explainers |

| Length | Approximate words | Scenes | Rough render time |
|---|---|---|---|
| **1 minute** | 130-145 | 8-12 | a few minutes |
| **3 minutes** | 390-430 | 22-32 | 10-25 minutes |
| **6 minutes** | 790-860 | 45-60 | 25-60 minutes |

Supported narration languages: **Bengali**, **Hinglish**, **Hindi**, **English** (ask which; remember on-screen labels stay short Roman-script unless `doctor.py` confirms `gi` / Pango shaping is installed).

### Stage 4 - Write the script and voiceover text

Read `references/script-playbook.md` and the chosen style guide. Verify every date, name, number, and comparison via web search. Deliver in this order:
1. **Voiceover text** — only the spoken words in one copy block ready for ElevenLabs or any TTS tool. No timestamps, labels, sound notes, or bracketed cues inside it. Numbers written as spoken.
2. Offer script-native text (**Bengali script** for Bengali voices, **Devanagari** for Hindi voices) if helpful for TTS pronunciation.
3. **Shot plan** — table with one row per sentence/beat: visual, engine function, palette/mode, camera move, and sound cue.
4. **Thumbnail hook** — one short 2-4 word visual title + frame idea.
5. **Verified sources**.
6. Next step: generate the voiceover (MP3/WAV) and provide it here (or request a `storyboard` first).

### Stage 5 - Voiceover in, video out

Read `references/engine.md` and `references/voiceover-and-sound.md`:

**Style 6 (3D Cutout) exception:** skip Python `Film()` steps below and Stage 6's Python `thumb`/`srt`/`chapters` tools. Follow `references/style-3d-cutout.md` for Node rendering, voice-only mux, and its limits (no SFX, thumbnail, SRT, or chapters tooling in the kit). For professional Business & Finance or Astrology looks use `references/style-3d-business.md` or `references/style-3d-astrology.md` (ProFigure and pro sets/props in `3d-cutout-shorts/kit/pro/`).

1. **Check the machine:** `python3 SKILL/scripts/doctor.py` (use `.venv/bin/python` when present). Report missing dependencies clearly, plus Bengali font / `gi` shaping status.
2. **Start the project:** `python3 SKILL/scripts/new_film.py <water|documentary|stickman|empire|astrology|3d|3d-business|3d-astrology> work`. Stickman prebuilt templates: `new_film.py stickman work demo|balloon|wallet|talk|gallery|sampler` (60 s stories, lip-sync talk template, 10-set gallery, 20 s showcase). Scene/action catalog: `references/stickman-scene-catalog.md`; lip sync: `scripts/make_lipsync.py`. Style 6 (`3d`) copies the bundled NASA example scene files; `3d-business` and `3d-astrology` copy their 10 s pro sample scene. Follow `references/style-3d-cutout.md` (and the pro guide) and render with Node in `3d-cutout-shorts/`.
3. **Align the voiceover:** save exact spoken text as `work/script.txt`, then run `python3 SKILL/scripts/align.py voice.mp3 work/script.txt --out work/timing.json`. Bengali (`\u0980-\u09ff`) and Devanagari (`\u0900-\u097f`) akshara weighting are built in. Show the user a concise timing table.
4. **Build `work/film.py`:**
   - Use `Film(preset="shorts"|"yt1080"|"yt1440", finish="vibrant_<style>")` (never monkey-patch `_C.W, _C.H`).
   - For Empire films, call `em.set_palette("vibrant")` (or `"classic"`).
   - For Board films, prefer `cork_warm` / `dossier_navy` / `paper_bright` / `slate_teal` and `grade="warm"` or `"color"` when color helps storytelling.
   - Pin every scene and mark to `timing.json` (`T[i].start`, `T.at("phrase")`). Add `film.voice("voice.mp3")`, beds, and cues.
   - Never edit engine files inside a film file; compose helpers cleanly.
5. **Visual QA before full render:** run `python3 film.py stills t1,t2,...` at every busy beat, open `sheet.png`, and fix:
   - Clipped stamps, cards, or labels outside safe margins.
   - Overlapping cards or text colliding with faces/elements.
   - Sparse/empty flat frames lacking depth, light source, or motion.
   - Text overflow or unreadable font size (<34 px on 1080p).
   Repeat until clean (two rounds is normal).
6. **Render (YouTube-ready):** `python3 film.py all --out final.mp4` (defaults to `--profile youtube`: H.264 High Level 4.2, BT.709 color tags, `crf 19`, `maxrate 12M`, two-pass `-14 LUFS` / `-1.0 dBTP`, `+faststart`). Chunked and resumable: re-run the same command after a timeout. Use `--redo a-b` after targeted fixes, or `--profile small` for compact previews.

### Stage 6 - Check and YouTube Delivery Pack

1. Inspect `qc_sheet.jpg` (frames from the encoded MP4) against the style checklist.
2. Generate YouTube publishing assets:
   - `python3 film.py thumb --at <best-sec> --title "<2-4 WORD HOOK>" --out thumbnail.jpg`
   - `python3 film.py srt --out captions.srt` (ready for YouTube Studio CC upload)
   - `python3 film.py chapters --out chapters.txt` (paste into YouTube description)
3. Deliver:
   - `final.mp4` note: length, resolution, profile, sound summary, and measured loudness from mix report. State plainly that audio was **measured, not heard**.
   - **3 high-CTR YouTube title options** + **description template with chapters & sources**.
   - `thumbnail.jpg` and `captions.srt` paths.
   - Optional: offer burned-in styled captions only if the user explicitly asks (SRT upload is preferred for long-form YouTube).

## Rules that hold in every style

- **Consistency & polish.** Use one palette, bundled font roles, and one finish preset per video. Default to **Vibrant YouTube** presets unless classic/archival is requested.
- **Motion quality.** Read `references/motion-craft.md`. Every move eases, nothing freezes, every reveal has a sound cue placed 1-2 frames early, marks land on spoken words.
- **Language & shaping.** Support Bengali, Hinglish, Hindi, and English narration. On-screen labels stay short (2-4 words) Roman-script unless `doctor.py` confirms `gi` / PangoCairo is installed for Indic shaping (`core.text_shaped`).
- **Facts.** Verify real stories via search with clickable sources. Mark approximations on screen (`BORDERS APPROXIMATE`, `~`). Keep casualty counts sober and sourced.
- **People.** Never fetch photos of real people. Use silhouettes, illustrated figures, or user-supplied/generated images.
- **Care.** Respectful handling of religion, communities, and tragedies. Never draw prophets, deities, or holy figures as characters; show places, objects, books, ships, and maps. Violence stays non-graphic.
- **Maps of India.** Always come from bundled `assets/geo.json` (official outline). Never redraw India's border by hand.
- **Originality.** Reference videos inform pacing and structure only. Never copy lines, shots, or looks.
- **Sound.** SFX on by default (style 6 is voice-only; no SFX or beds in the kit). Music beds: off for water/stickman unless asked, `drone` for documentary, `epic` low for empire. No downloaded copyrighted music.
- **Branding.** No watermark or channel logo unless requested.

## What to read, and when

| File | Read it |
|---|---|
| `references/topics-playbook.md` | Stage 2 |
| `references/script-playbook.md` | Stage 4 |
| `references/style-<name>.md` | Stage 4, chosen style |
| `references/stickman-scene-catalog.md` | Stickman Stage 4-5: prebuilt sets, actions, lip sync, camera rules |
| `references/style-3d-business.md` / `style-3d-astrology.md` | Stage 4, style 6 pro Business or Astrology look |
| `references/motion-craft.md` | Before writing scenes |
| `references/engine.md` | Stage 5: presets, commands, encoding, gotchas |
| `references/voiceover-and-sound.md` | Stage 5: timing, Bengali weights, sound design, mix |
| `examples/<style>_demo.py` | Worked example to copy structure from |
| `references/credits.md` | Attribution & licences |

Tool names vary across assistants ("search the web", "run code", "view image"). Use whichever tools the current environment provides.
