---
name: 2d-animation
description: TechCM Creative 2D/3D animation studio for YouTube and Shorts. Generates vibrant, high-contrast 1080p/9:16 (Full HD max, never 4K) animated videos from code in nine styles - 2D water documentary, evidence-board documentary, stickman story, animated-map empire history, Vedic astrology/Rashifal, and four local-only 3D engines (not Gemini): 3D cutout Shorts (three.js), 3D toon Shorts (ModernGL), 3D explainer Shorts (AI with Shane), and Histórias em Código (Blender 5 2D-in-3D) - supporting Bengali, Hinglish, Hindi, and English narration with sound effects, thumbnails, SRT captions, and chapters.
---

# **TECHCM CREATIVE - 2D ANIMATION STUDIO**

One skill, nine video styles, one YouTube-ready pipeline (styles 6–9 are local-only 3D engines in `3d-cutout-shorts/`, `animation-engine/`, `3d-explainer-shorts/`, and `historias-em-codigo/`, never in Gemini): **pick style + color look -> pick viral topic -> pick format, length & language -> get voiceover script -> user generates & uploads voiceover -> get finished video, thumbnail, SRT captions, chapters & sound effects.** Every 2D frame is drawn by code from `scripts/techcm/`, offline and deterministic.

## The nine styles

| # | Style | What it looks like | Engine module | Vibrant preset | Style guide |
|---|---|---|---|---|---|
| 1 | **2D Water Animation** | Flat vector sea creatures in vivid lit water, top-down shots, amber wireframe size comparisons, navy blueprint HUD, journal cards | `techcm.water` | `vibrant_water` (`tropical`, `sunset`, `biolum`, `emerald_river`) | `references/style-water.md` |
| 2 | **Documentary** | One camera gliding over a lit evidence board: pinned photos, documents, maps, red string, marker circles, stamps, vintage film inserts | `techcm.board`, `techcm.vintage` | `vibrant_board` (`cork_warm`, `dossier_navy`, `paper_bright`, `slate_teal`) | `references/style-documentary.md` |
| 3 | **Stickman** | Stick characters that act, in vibrant lit sets (street, room, park + 10 prebuilt scene-kit sets), rim light, lamp bounce, rain, wet-floor reflections, smooth umbrella/prop motion, audio lip sync | `techcm.stick`, `techcm.stick_scenes`, `techcm.lipsync` | `vibrant_stick` (`golden`, `festival`, `neon_night`) | `references/style-stickman.md`, `references/stickman-scene-catalog.md` |
| 4 | **Empire** (animated map history) | Living parchment map with real coastlines, coastal glow, spreading ink territory, campaign arrows, battles, rolling year, plus illustrated scenes | `techcm.empire` | `vibrant_empire` (`em.set_palette("vibrant")`) | `references/style-empire.md` |
| 5 | **Astrology** (Vedic Rashifal & Kundli) | Deep twinkling cosmos, rotating 12-sector Rashi Chakra, custom vector icons for all 12 Rashis, North Indian Kundli, Navagraha orbits, bhagya meters (mixes with styles 1–4) | `techcm.astro` | `vibrant_astro` (`cosmic`, `vedic_gold`, `midnight`) | `references/style-astrology.md` |
| 6 | **3D Cutout Shorts** (local only) | Flat 2D card characters acting in code-built 3D worlds, moving camera, word captions, glTF hero props; pro packs add Business & Finance (dark studio, 3D charts, ProFigure) and Astrology (cosmic wheel, kundli, planets) looks; 1080x1920@30 only, voice mux only (no SFX/thumbnail tooling in kit) | `3d-cutout-shorts/` (three.js) | `lit` look default (`--look flat` alt) | `references/style-3d-cutout.md`, `references/style-3d-business.md`, `references/style-3d-astrology.md` |
| 7 | **3D Toon Shorts** (`animation-engine`, local GPU only) | Stylized 3D toon bean characters (`dew`, `pip`, `ren`, custom rigs), moving spline camera, ink outline, rim light, motion blur, snow/powder particles, synth SFX + music bed, Fredoka word-timed captions, measured checks (`head`/`rim`/`feet`/`camera`); 540p draft, 1080p preview/final; never 4K | `animation-engine/` (Python + ModernGL) | `dawn` / `noon` / `dusk` / `night` / `alpine` | `references/style-animation-engine.md` |
| 8 | **3D Explainer Shorts** (`3d-explainer-shorts`, local only) | Bright toy-realistic 3D engineering/geography "why" explainers, **one continuous drone shot with no cuts**, grow/sink/destroy/rebuild arcs, color-flash reveals (`red`/`orange`/`yellow`/`pink`), synth SFX, optional red arrow; 1080x1920@30 | `3d-explainer-shorts/` (three.js + Chrome) | daylight default (sunset/night per story) | `references/style-3d-explainer.md` |
| 9 | **Histórias em Código** (`historias-em-codigo`, local Blender 5 only) | 2D oval-head brown-outline characters inside **hand-painted 3D Blender worlds**, 37 characters, 20 expressions, continuous moving camera, wipe-object transitions (`EMENDAS`), Archivo Black word captions, synth music/SFX; `otis`/`emus`/`simples` | `historias-em-codigo/` (Python + Blender 5) | painted story world | `references/style-historias.md` |

## The pipeline

Follow stages in order. Ask one thing at a time and wait for the answer. Skip any stage the user already answered.

### Stage 1 - Pick style and color look

Show the nine styles as a short numbered list (note styles 6–9 are local-only 3D engines; skip them in Gemini) and ask which **color look** they want:

**If the user asks for "3D" without naming a specific 3D style, always show all four 3D style options WITH their sample preview images (`references/samples-3d/`) and ask which one (or mix of multiple styles) they want before scripting/building:**
- **Style 6 — 3D Cutout Shorts (`3d` / `3d-business` / `3d-astrology`):** flat 2D card characters in 3D sets (plus pro Business & Finance and Astrology packs). Samples: `style-6-cutout.jpg`, `style-6-business.jpg`, `style-6-astro.jpg`.
- **Style 7 — 3D Toon Shorts (`animation-engine`):** stylized 3D toon bean characters, spline camera, ink outline, rim light, motion blur, measured checks. Samples: `style-7-toon-demo.jpg`, `style-7-toon-cast.jpg`.
- **Style 8 — 3D Explainer Shorts (`3d-explainer`):** AI with Shane one-shot drone engineering/geography explainers, no cuts, color-flash reveals. Sample: `style-8-explainer.jpg`.
- **Style 9 — Histórias em Código (`historias`):** 2D oval-head brown-outline characters in hand-painted 3D Blender 5 worlds (37 chars, 20 expressions, wipe-object transitions). Samples: `style-9-historias-otis.jpg`, `style-9-historias-emus.jpg`, `style-9-historias-elenco.jpg`. *(Note: requires Blender 5 install on host.)*
- **Vibrant YouTube** *(default recommended)* — richer colors, stronger contrast, glowing highlights, lighter vignette (built for high CTR & mobile viewing).
- **Classic Archival** — muted earthy/sepia tones for restrained documentary mood.

### Stage 2 - Suggest viral topics

Read `references/topics-playbook.md`. Search the web for what performs right now in the chosen niche, then suggest **6 topics** in a table: curiosity-driven title (in the user's target language/audience), one-line hook, thumbnail concept, why it works now, and a clickable source. Offer "or tell me your own topic". Every topic must be a real, checkable story or fact.

### Stage 3 - Pick format, length, and language

Confirm all three before writing the script:

| Format | Preset | Resolution | Best for |
|---|---|---|---|
| **YouTube Shorts / Reels** *(default)* | `shorts` | 1080x1920 (9:16) | 30-60 s vertical hooks |
| **YouTube Long-Form** | `yt1080` (Full HD max, never `yt1440`/4K) | 1920x1080 (16:9) | only on explicit request: 1m, 3m, 6m stories & explainers |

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

**Style 7 (`animation-engine`) exception:** skip Python `Film()` steps below. Use the isolated `animation-engine/.venv/bin/python` inside `animation-engine/` and follow `references/style-animation-engine.md` for `doctor`, `still`, `render` (`draft`/`preview`/`final`), `sheet`, and `check` (`head`/`rim`/`feet`/`camera`). Prefer RTX 4050 (`__NV_PRIME_RENDER_OFFLOAD=1 __GLX_VENDOR_LIBRARY_NAME=nvidia` or EGL backend).

**Style 8 (`3d-explainer`) exception:** skip Python `Film()` steps below. Follow `references/style-3d-explainer.md` (`pauses.js`, `story.js`, `render.js` with Node + Chrome/Vulkan).

**Style 9 (`historias`) exception:** skip Python `Film()` steps below. Follow `references/style-historias.md` (requires Blender 5+ and isolated venv running `historia.py verificar/voz/prova/medir/som/rascunho/final`).

**Voiceover rule (all styles 1–9):** Never ask for or expect an ElevenLabs API key. Always deliver the verified clean voiceover script first, wait for the user to generate and upload the MP3/WAV externally (ElevenLabs or another TTS tool), then align/time and render.

1. **Check the machine:** `python3 SKILL/scripts/doctor.py` (use `.venv/bin/python` when present). Report missing dependencies clearly, plus Bengali font / `gi` shaping status.
2. **Start the project:** `python3 SKILL/scripts/new_film.py <water|documentary|stickman|empire|astrology|3d|3d-business|3d-astrology|animation-engine|3d-explainer|historias> work`. Stickman prebuilt templates: `new_film.py stickman work demo|balloon|wallet|talk|gallery|sampler`. Style 6 (`3d`) copies NASA example; `3d-business`/`3d-astrology` copy 10 s pro sample scenes. Style 7 (`animation-engine`) copies `quick-test`/`character-swap`/`avalanche`. Style 8 (`3d-explainer`) copies `tacoma`/`pisa`. Style 9 (`historias`) copies `simples`/`otis`/`emus`.
3. **Align the voiceover:** save exact spoken text as `work/script.txt`, then run `python3 SKILL/scripts/align.py voice.mp3 work/script.txt --out work/timing.json`. Bengali (`\u0980-\u09ff`) and Devanagari (`\u0900-\u097f`) akshara weighting are built in. Show the user a concise timing table.
4. **Build `work/film.py`:**
   - Use `Film(preset="shorts"|"yt1080", finish="vibrant_<style>")` only — Full HD max, never `yt1440`/4K (never monkey-patch `_C.W, _C.H`).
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
6. **Render (YouTube-ready):** `python3 film.py all --out final.mp4` (defaults to `--profile youtube`: H.264 High Level 4.2, BT.709 color tags, `crf 19`, `maxrate 12M`, two-pass `-14 LUFS` / `-1.0 dBTP`, `+faststart`). Full HD max; never 4K/`yt1440`; `+faststart` mandatory. Chunked and resumable: re-run the same command after a timeout. Use `--redo a-b` after targeted fixes, or `--profile small` for compact previews.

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
4. **Optional compression (only on explicit request):** keep `final.mp4` untouched and compress a copy with `/home/lnp/.local/bin/HandBrakeCLI` via the global `handbrake` skill: MP4, H.264 x264, PFR same fps, RF 24, preset medium, tune none, Decomb only, Web Optimized, audio/subs/chapters unchanged. Resolution cap: Full HD max only (9:16 1080x1920, 16:9 1920x1080) via `--maxWidth 1080 --maxHeight 1920` (or `1920x1080`); downscale 4K sources; never 4K/1440p. Profile/level 1080p30 Main 4.0 (High 4.2 only from High 4.2 masters). Web Optimized mandatory. Output `final-fhd-web.mp4`; QA streams, decoded PCM match (raw packet MD5 may differ from rewrap/padding), SSIM/PSNR and faststart before delivery.

## User-supplied video captioning & illustration

When the user hands over an **existing video** (not a script) and asks for burned captions and/or explanatory visuals — with or without a supplied caption text — do not build a `Film()`. Follow the dedicated project skill `skills/caption-illustrated-video/SKILL.md` and run `scripts/caption_video.py`:

- `--caption-file` supplied → align exact wording (diacritics kept) to faster-whisper word timings; report any unspoken trailing sentence dropped.
- no caption file → auto-transcribe audio with faster-whisper and caption from ASR words.
- `--spec` JSON → add steady photo cutaways, PyCairo 2D scene animations (`armbands`, `free_swim`, `heart_lotus`, `no_tubes` + new recipes in the skill), and lower-chest key-point/equation cards.
- Output is always a new 1080x1920 30 fps `SAR 1:1` file with loudnorm −16 LUFS audio; captions are black text in a soft translucent white pill and always composited on top.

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
| `references/style-animation-engine.md` | Stage 4-5, style 7 ModernGL 3D toon Shorts (`animation-engine/`) |
| `references/style-3d-explainer.md` | Stage 4-5, style 8 AI with Shane 3D explainer Shorts (`3d-explainer-shorts/`) |
| `references/style-historias.md` | Stage 4-5, style 9 Histórias em Código Blender 5 2D-in-3D (`historias-em-codigo/`) |
| `references/motion-craft.md` | Before writing scenes |
| `references/engine.md` | Stage 5: presets, commands, encoding, gotchas |
| `references/voiceover-and-sound.md` | Stage 5: timing, Bengali weights, sound design, mix |
| `examples/<style>_demo.py` | Worked example to copy structure from |
| `references/credits.md` | Attribution & licences |
| `skills/caption-illustrated-video/SKILL.md` | User-supplied video → captioned/illustrated 9:16 Short (ASR/alignment, caption pill, steady photos, PyCairo 2D animations, key-point cards, licences, QA) |

Tool names vary across assistants ("search the web", "run code", "view image"). Use whichever tools the current environment provides.
