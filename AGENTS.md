# AGENTS.md — 2D Animation Studio (`techcm`)

Project-level operating rules for AI coding agents working in `/home/lnp/PROJECTS/2d-animation`.

## Repository Layout

- `SKILL.md` — Source-of-truth skill instructions for generating videos.
- `scripts/techcm/` — Offline Python rendering engine (`numpy`, `pycairo`, `ffmpeg` via PATH or `imageio_ffmpeg`):
  - `core.py` — Motion maths, vector helpers, text (`text_shaped` for Indic when `gi`/Pango is installed), `Cam`, `set_canvas()`, `color_grade()`, `FINISH` presets.
  - `film.py` — `Film` timeline, canvas presets (`yt1080`, `yt1440`, `shorts`, `square`), transitions, chunked resumable rendering, YouTube encoding profiles (`youtube`, `fast`, `small`), two-pass `-14 LUFS` `loudnorm`, `thumb`, `srt`, `chapters`.
  - `audio.py` — Synthesized SFX, ambience/music beds, CC0 foley (`assets/sfx.json`), ducking, mix report.
  - `timing.py` — Sentence timing alignment (`weight()` supports Roman, Devanagari `\u0900-\u097f`, and Bengali `\u0980-\u09ff`) and `export_srt()`.
  - `water.py`, `board.py`, `vintage.py`, `stick.py`, `empire.py`, `astro.py`, `geo.py` — The five visual styles (water, documentary, stickman, empire, astrology) and offline Natural Earth maps (India official outline). Stickman scene/action kit: `stick_scenes.py`; audio lip sync: `lipsync.py` (+ `scripts/make_lipsync.py`). Reusable astrology prop kits: `astro_2d.py` (pure flat 2D editorial vectors + crisp card/pill/month helpers + `register_palettes()` adding `aqua_jade`, `amber_bronze`, `crimson_slate`, `jade_champagne`), `astro_3d.py` (cached ray-shaded Navagraha spheres + perspective 3D props), `astro_elements.py` (27 Nakshatras, Vimshottari/Parashari/BPHS registries, 4 more palettes, 22+ animated flat-2D Vedic diagrams/props, 36 total icons, traversal-safe `assets/astro_custom/` alpha-preserving image slots with vector fallback), and `astro_slides.py` (32 config-driven mobile-readable animated 2D slide templates). Guides: `references/astro-asset-kits.md`, `references/astrology-element-prompts.md`.
- `examples/` — Worked reference films (`water_demo.py`, `documentary_demo.py`, `stickman_demo.py`, `empire_demo.py`, `astrology_demo.py`) plus stickman prebuilts (`stickman_balloon_demo.py`, `stickman_wallet_demo.py`, `stickman_talk_demo.py`, `stickman_scene_gallery.py`, `stickman_scene_sampler.py`).
- `references/` — Topic, script, motion, engine, audio, and per-style guides.
- `assets/` — Base64-bundled fonts (`fonts.json`), maps (`geo.json`), and CC0 SFX (`sfx.json`).
- `3d-cutout-shorts/` — Style 6 (3D Cutout Shorts): separate Node + three.js engine vendored from zip (flat card characters in 3D sets, 1080x1920@30, glTF props). Local only; excluded from Gemini zip sync (`scripts/sync_bundle.py` COPY_DIRS unchanged). Guide: `references/style-3d-cutout.md`; timing bridge: `scripts/timing_to_words.py`. Install/render outputs gitignored; kit code licence unstated — see `references/credits.md`.
- `3d-cutout-shorts/kit/pro/` — Professional 3D asset packs for the Business & Finance and Astrology channels (`themes.js`, `figures.js`, `business.js`, `astro.js`), re-exported from `kit/index.js`. Guides: `references/style-3d-business.md`, `references/style-3d-astrology.md`. Samples: `videos/sample-business-10s/`, `videos/sample-astro-10s/`.
- `animation-engine/` — Style 7 (3D Toon Shorts, NoCodeHack `animation-engine`): separate Python + ModernGL (OpenGL 3.3) engine vendored from zip with its own isolated `animation-engine/.venv/` (stylized toon bean characters, moving spline camera, ink outline, rim light, motion blur, snow/powder particles, Fredoka captions, measured `head`/`rim`/`feet`/`camera` checks). Local GPU only; RTX 4050 verified via `backend='egl'` and `__NV_PRIME_RENDER_OFFLOAD=1 __GLX_VENDOR_LIBRARY_NAME=nvidia`. Excluded from Gemini zip sync (`scripts/sync_bundle.py` COPY_DIRS unchanged). Guide: `references/style-animation-engine.md`; scaffold: `python3 scripts/new_film.py animation-engine <folder> [quick-test|character-swap|avalanche]`. Apache 2.0 (`animation-engine/LICENSE` + `NOTICE`). Note: `words.json` uses `{"w","s","e"}` (different from `3d-cutout-shorts`'s `start`/`end`).
- `3d-explainer-shorts/` — Style 8 (3D Explainer Shorts, AI with Shane): separate Node + Three.js + headless Chrome engine vendored from zip (`template/render.js`, `engine.js`, `story.js`, `examples/pisa_story.js`, `pauses.js`). Bright toy-realistic engineering/geography "why" explainers, one continuous drone shot with no cuts, color-flash reveals, synthesized SFX, 1080x1920@30. Isolated `node_modules/` with `PUPPETEER_SKIP_DOWNLOAD=1` reusing `/usr/bin/google-chrome`; Vulkan/ANGLE flags prefer RTX 4050 (without `--enable-features=Vulkan`) with EGL/SwiftShader fallback. Local only; excluded from Gemini zip sync. Guide: `references/style-3d-explainer.md`; scaffold: `python3 scripts/new_film.py 3d-explainer <folder> [tacoma|pisa]`.
- `historias-em-codigo/` — Style 9 (Histórias em Código, © 2026 LABS, `paullabs/historias-em-codigo`): separate Python + **Blender 5** engine (2D oval-head brown-outline characters in hand-painted 3D Blender worlds, 37 characters, 20 expressions, wipe-object transitions `EMENDAS`, Archivo Black captions, `otis`/`emus`/`simples`). Local only; excluded from Gemini zip sync. Guide: `references/style-historias.md`; scaffold: `python3 scripts/new_film.py historias <folder> [simples|otis|emus]`. Host note: Blender 5 is not yet installed. Licence: free for videos (monetized/client OK), **cannot be sold** (see `historias-em-codigo/LICENSE`).
- `references/samples-3d/` — Saved preview images for all four 3D styles (Styles 6–9) used by the mandatory 3D Style Picker.
- `scripts/doctor.py` — Environment and Bengali font readiness check.
- `scripts/new_film.py` — Scaffold a new `work-*/film.py` from a style demo.
- `scripts/sync_bundle.py` — Mirror root files into `2d-animation-gemini-folder/` so duplicates never drift.
- `scripts/self_check.py` — Lightweight unit self-checks for core, timing, canvas, color grade, and `board.load_image`.
- `work-*/` — Individual film projects (keep scripts/timing tracked if desired; media outputs are gitignored).

## 3D Pro Packs (Business & Finance, Astrology)

- Use `ProFigure` (adult proportions, calm sway, no hopping) instead of cartoon `Card` in professional looks. Cartoon `Card` and all existing styles stay unchanged.
- Business & Finance: `buildStudio` / `buildBoardroom` / `buildCityFinance`, 3D data props (`makeCandleChart`, `makeBarChart`, `makeLineChart3D`, `makeTickerTape`, `makeGlobe`, `makeCoinStack`, `makeVault`), `BIZ` palette. American English labels, no real-person likeness or bank/company logos, no financial-advice claims.
- Astrology: `buildCosmos` / `buildTempleNight` / `buildJyotishDesk`, `makeZodiacWheel3D`, `makeKundli3D`, `makePlanet`, `makeOrbitSystem`, `makeYantra`, `makeDiya`, `makeScroll`, `makeConstellation`; palettes `ASTRO.cosmic`, `ASTRO.vedic_gold`, `ASTRO.midnight`. Roman Hinglish labels only, zero Devanagari; no deity/prophet figures; finale line `PARAMPARIK MARGDARSHAN — MANORANJAN KE LIYE`.
- These packs produce clean motion-graphics 3D, not photoreal. 1080x1920@30 local Node only; 16:9 3D and Blender/HDRI pipelines stay out of scope.
- Scaffold: `python3 scripts/new_film.py 3d-business <folder>` or `3d-astrology <folder>`. Hybrid use: render 10 s 3D pro clips and splice into 2D `techcm` films at word boundaries (same 1080x1920@30; re-encode on join).

## Runtime Environment

- **3D Style Picker (mandatory, WITH sample images & mix option):** Whenever the user asks for a "3D" video without specifying which 3D style, **show the sample preview images from `references/samples-3d/`** for all four 3D options and wait for their choice (they may pick one or mix multiple styles at word boundaries) before scripting/building:
  1. **Style 6 (`3d` / `3d-business` / `3d-astrology`)** — `3d-cutout-shorts/` (flat 2D card characters in 3D sets, plus Business & Finance and Astrology pro packs). Samples: `references/samples-3d/style-6-cutout.jpg`, `style-6-business.jpg`, `style-6-astro.jpg`.
  2. **Style 7 (`animation-engine`)** — `animation-engine/` (stylized 3D toon bean characters, ModernGL, spline camera, ink outline, rim light, motion blur, measured `head`/`rim`/`feet`/`camera` checks). Samples: `references/samples-3d/style-7-toon-demo.jpg`, `style-7-toon-cast.jpg`.
  3. **Style 8 (`3d-explainer`)** — `3d-explainer-shorts/` (AI with Shane one-shot drone 3D engineering/geography explainers, no cuts, color-flash reveals). Sample: `references/samples-3d/style-8-explainer.jpg`.
  4. **Style 9 (`historias`)** — `historias-em-codigo/` (2D oval-head brown-outline characters in hand-painted 3D Blender 5 worlds; 37 chars, 20 expressions, wipe-object transitions). Samples: `references/samples-3d/style-9-historias-otis.jpg`, `style-9-historias-emus.jpg`, `style-9-historias-elenco.jpg`. *(Requires Blender 5 install on host.)*
- **Voiceover Policy (mandatory, no API key):** The user will **never** provide an ElevenLabs API key. Do not ask for, require, or reference `ELEVENLABS_API_KEY` to generate audio. For every voiced video (styles 1–9): write and verify the clean voiceover script first, ask the user to generate the audio externally (ElevenLabs or another TTS tool) and send back the MP3/WAV, wait for the audio file, then align/time (`scripts/align.py`, `pauses.js`, or `historia.py voz`) and render.
- **GPU preference:** Prefer **NVIDIA RTX 4050** for 3D rendering when available, with graceful fallback to iGPU/CPU:
  - Style 7 (`animation-engine`): `__NV_PRIME_RENDER_OFFLOAD=1 __GLX_VENDOR_LIBRARY_NAME=nvidia` or `backend='egl'` (verified `NVIDIA GeForce RTX 4050 Laptop GPU`).
  - Style 8 (`3d-explainer-shorts`): `render.js` tries `--use-gl=angle --use-angle=vulkan --enable-gpu` first (verified RTX 4050 via Vulkan 1.4; do **not** pass `--enable-features=Vulkan`), then EGL Intel iGPU, then SwiftShader.
  - Style 6 (`3d-cutout-shorts`): Linux Vulkan/ANGLE flags (`--use-gl=angle --use-angle=vulkan`).
  - Style 9 (`historias-em-codigo`): Blender 5 (not yet installed on host).
- Use `/home/lnp/PROJECTS/2d-animation/.venv/bin/python` (has `numpy`, `cairo`, `PIL`, `imageio_ffmpeg`).
- Run `ffmpeg` through `techcm.film.ffmpeg()` so `imageio_ffmpeg` fallback works when system `ffmpeg` is absent.
- Bengali fonts (`Noto Sans Bengali`, `Noto Serif Bengali`) are installed on the host. Complex Bengali/Devanagari glyph shaping directly on video frames requires `python3-gi` + `gir1.2-pango-1.0` (`doctor.py` reports `gi yes/no`). Keep on-screen text in short Roman-script labels when `gi` is absent. Devanagari shaping is legacy engine capability only; never author Devanagari text for a new film (see `## Languages, Channels & Voice`).

## Video Defaults & Consistency

- **Visual Look**: Default new YouTube films to vibrant presets (`vibrant_water`, `vibrant_board`, `vibrant_stick`, `vibrant_empire`, `vibrant_astro`, or `golden_hour`). Preserve classic presets (`water`, `board`, `stick`, `empire`, `astro`) for muted/archival requests. Use `finish="crisp_astro"` (`bloom=0.0`) whenever pure flat-2D or razor-sharp halo-free text is wanted (`vibrant_astro` sets `bloom=0.30` and blurs bright text).
- **Aspect Ratios**: Binding user decision 2026-12-22: every new film is `9:16` Full HD — `Film(preset="shorts")`, `1080x1920`. Use another preset (`yt1080`/`yt1440`/`square`) only when the user explicitly asks for that film. Always use `Film(preset=...)` (or `core.set_canvas(w, h)`). Never monkey-patch module globals like `_C.W, _C.H`.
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

### Astrology reference film recipe (mandatory starting point)

- Reference films: `work-mesha-2027-vertical/` (9:16, `Film(preset="shorts")`, 24 slides), `work-vrishabh-2027-vertical/` (9:16, `Film(preset="shorts")`, 40 slides, 1:55.9), `work-mithun-2027-vertical/` (9:16, 36 slides, 2D + ray-shaded 3D hybrid, custom Mithun palettes), and `work-mithun-2027-2d/` (9:16, 36 slides, pure flat-2D zero-bloom `crisp_astro`, razor-sharp text & borders). The landscape `work-mesha-2027/` is archival only; never default to 16:9. Every future Astrology film is native portrait 9:16 1080x1920 Full HD, a full portrait re-layout, never a crop or letterbox. First uploaded film: Mesha 2027 Rashifal on VedaAstro (YouTube id `RfUaJwa1AU8`, scheduled 2026-12-21 17:30 IST). Every future Astrology film starts from the vertical recipe and improves it; never regress to a single-slide film.
- Format: default `Film(preset="shorts", finish="vibrant_astro")`, `1080x1920` (see Aspect Ratios rule); use `yt1080` 16:9 only when the user explicitly asks for that film. About 60–120 seconds, 24–40 scenes, slide change every 2.5–3 seconds. Build scenes data-driven in `film.py`: boundaries from `timing.json` sentence starts/subdivisions, one slide-config entry per scene (kind, palette, banner, accent), one shared draw function — do not hand-write near-duplicate scenes.
- Portrait lessons from the vertical reference: `transit_banner` auto-sizes in portrait; center wheel/orbit/kundli with the planet badge below, keeping hero text and badges above the Shorts UI zone (roughly the bottom 300 px); benefit tiles become a 2x2 grid; the month strip becomes 2 rows of 6 gold-highlighted pills; meters stack vertically at canvas width minus margins; cap every text `max_w` to the canvas width. When floating planet orbs above `kundli`, pass `title=""` and draw `"<RASHI> LAGNA KUNDLI"` between orb and diamond top to prevent overlap. `techcm.core.fill()` defaults to `keep=False` (consumes the path), so pass `keep=True` before `stroke()` or use `astro_2d.crisp_card` / `astro_2d.pill`. Generate hero thumbnails cleanly without lower-third pills fading behind headline text. Expect two stills QA rounds, and check settled end-of-scene stills as well as storyboard frames (storyboard samples at 45%, mid-animation).
- Reusable assets & rendering: Import `from techcm import astro_2d as a2` (pure flat 2D editorial vectors, `register_palettes()`) or `from techcm import astro_3d as a3` (cached ray-shaded Navagraha spheres + perspective 3D props); see `references/astro-asset-kits.md`. Always use `finish="crisp_astro"` (`bloom=0.0`) when zero halo behind text is requested. Before assuming GPU encoding works, test `h264_nvenc` (bundled `imageio_ffmpeg` 9.0.2 requires NVENC API `13.1` / driver `610.00+`, while host driver exposes `13.0`); render in parallel on CPU with `.venv/bin/python film.py all --jobs 10 --profile youtube --out final.mp4` (~258–272 s for 3008 frames on 12 cores).
- Audio trimming override: when a user explicitly removes a trailing line (for example the Mithun disclaimer sentence), locate the exact dead-silence RMS gap before trimming `voice.mp3` with a short fade-out, then re-align `timing.json` and update `script.txt`, `captions.srt`, and the finale slide to match (note the override and suggest keeping a brief disclaimer in the YouTube description).
- Visuals: `techcm.astro` only, never edit engine files. Rotate palettes per beat — `cosmic` (indigo/violet/cyan), `vedic_gold` (maroon-saffron-gold, temple feel), `midnight` (navy/silver for Shani/eclipse beats) — by calling `az.set_palette(...)` at each scene start; `finish="vibrant_astro"`. Reuse helpers: `zodiac_wheel`, `rashi_card`, `rashi_icon`, `kundli` (lagna Mesha with the beat's house highlighted), `orbit_system` + `planet_badge`, `constellation`, `bhagya_meter`, `transit_banner`, `yantra_bg`, `cosmos`. Indian motifs (diya lamp, eclipse disc, month strip, gold benefit tiles, date timeline, rising pillar) are local helpers in `film.py` only. Never draw deities or prophets as characters; yantras, planets, lamps, books and zodiac emblems only.
- Script and voice: the user supplies the spoken text (reference: the 7-sentence Mesha 2027 Hindi script supplied in chat, 2026-12-21). Author `script.txt` as the word-for-word Roman Hinglish transliteration — the single text source for voiceover, labels, thumbnail, SRT and chapters, with zero Devanagari in authored text. Copy the supplied ElevenLabs audio (reference voice: Maahir, `Clear & Deep Mythology Guide`) into the work folder as `voice.mp3`, then run `scripts/align.py voice.mp3 script.txt --out timing.json`. Note: an ellipsis in the transliteration splits a sentence, so 7 written sentences produced 10 aligned units — pin scenes to `T[i].start` and verify starts against the silence ends in `timing.json`.
- Sound: `film.voice("voice.mp3")` at 0.0 s/0 dB; beds `cosmic` .40 + `tanpura` .22 for the full film, `pulse` low on the eclipse beat and `fire` low on remedy beats; one `whoosh` per slide boundary and `chime` on reveals (low/dark pitch for Shani and eclipse beats, bright for Guru and finale). No downloaded music.
- Upload: YouTube MCP server (`server_name: "youtube"`), account alias `VedaAstro` = channel VedaAstro (`UC5CyY_ByavE_Rg0JHMSI3ZQ`). Copy `final.mp4` into the server base path (`data/youtube/`) first and upload the copy. Settings: `privacy: "private"` with `publish_at` in UTC `Z` form when scheduling (17:30 IST = 12:00Z same day — confirm current IST against the target slot before uploading), `category_id: "22"` (People & Blogs, the rashifal standard; Education `27` only for lecture-style explainers), `default_language: "hi"`, `made_for_kids: false`, `notify_subscribers: true`. Always verify by reading back with `youtube_get_video` on account `VedaAstro` (title, `publishAt`, duration, definition `hd`); processing metadata can lag a few minutes after upload.
- Custom thumbnail: `film.py thumb` writes a local thumbnail (1080x1920 for Shorts) beside `film.py`. Setting it on YouTube can fail with HTTP 403 until the channel is phone-verified for custom thumbnails in YouTube Studio; if rejected, keep the local file, tell the user, and set it after verification rather than retrying blindly. When the user wants to generate their own, give one copy-paste 9:16 image prompt in chat (golden zodiac wheel, Mesha ram emblem, Shani planet, big date-hook text in the lower third, no deity figures, no faces).
- Title, description and thumbnail: titles are Hinglish date/event hooks within 100 characters (reference: `Mesha Rashifal 2027 | 3 June Ko Bada Turn, Shani Entry!`). Descriptions follow the reference structure — hook line, bullet breakdown by graha, key chapters from `chapters.txt`, entertainment disclaimer that the video is traditional-jyotish guidance for information/entertainment and not guaranteed prediction or financial/medical advice, hashtags. The finale slide also carries the same disclaimer as one short Roman line.

### Stickman reference film recipe (mandatory starting point)

- Reference films: `examples/stickman_demo.py` (Umbrella Friend), `examples/stickman_balloon_demo.py` (Red Balloon), `examples/stickman_wallet_demo.py` (Lost Wallet) — 60 s wordless 9:16 Shorts, 12 scenes × 5 s each; plus `stickman_talk_demo.py`, `stickman_scene_gallery.py`, `stickman_scene_sampler.py`. Every future stickman film starts from one of these and improves it; never regress to the old 25 s landscape demo or to muted `finish="stick"` unless the user explicitly asks for classic/archival.
- Scene kit: `references/stickman-scene-catalog.md` lists 10 prebuilt sets (`bedroom study_desk kitchen living_room cafe office_cubicle classroom bus_stop rooftop market_stall`), 12 actions (`sc.act_typing`, `act_cook`, `act_talk`, `act_listen`, `act_pace`, ...), `sc.info(name)` anchors/rim/beds, and portrait camera rules. Use these before inventing a new set.
- Lip sync: run `scripts/make_lipsync.py voice.mp3 --out lipsync.json`; pass `mouth=LS.at(T - t0)` to `person()` (and `talk=True` fallback when no audio). Animate `umbrella(..., open_u=...)` with `hand_pose`/`ease_io`; never pop a prop open instantly.
- Format: `Film(preset="shorts", finish="vibrant_stick", fade_in=.6, fade_out=.8)`, constructed **before** any `Cam`; sizes read from `techcm.core` (`C.H`) afterwards. Native portrait layout, never a crop or letterbox of a landscape film. Characters `s=1.1-1.15`; street feet line `GY=int(H*.79)`, room floor `FY=int(H*.82)`; wide zoom 1.0, push 1.1-1.5, close-up 1.7-2.0; feet above ~0.85H on screen.
- One world per set, one timeline function per character (`S.T` film time), every scene only a camera (`bounds` default canvas). Set defaults derive ground/floor from `H`; pass `max_h=` to `st.reflect` in portrait.
- Acting: planted-foot `st.walk` only; footsteps from `walk["plants"]` via `st.step_cues(...)`. Face-clear hand keys only (`wave`, `up`, `wave_low`, `hold_up`, `reach`, `offer`); `mood_at(a, b, u)` for emotional turns. Props driven from the hand: `hold=` with `phone`, `cup`, `umbrella`, `wallet`; `balloon` anchored at a hand point.
- Palettes: `golden` (street sunset), `festival` (park), `dawn`/`golden` finale; night room with lamp rim. Sound: valid beds only (`rain`, `street`, `room`, `wind`, `warm`, `hopeful`, `night` — no `park` bed; park = `wind` + grass steps).
- Prebuilt scaffold: `python3 scripts/new_film.py stickman <folder> [demo|balloon|wallet|talk|gallery|sampler]`. QA: storyboard **plus** settled stills (storyboard samples 45%, mid-animation) — faces, raised hands, ground contact, portrait feet zone, umbrella/prop motion, lip-sync frames.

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
