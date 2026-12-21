# Style 6 — 3D Cutout Shorts (three.js, local only)

Separate Node engine in `3d-cutout-shorts/`. Not a `techcm` Python module. Not in Gemini zip (Gemini cannot run Node/Chrome/three.js). Existing five styles unchanged.

## Look

Flat 2D card characters (1.75 m, code-drawn faces/poses, props in hands) act in code-built 3D sets under a moving camera. Hard-locked 1080x1920 @ 30 fps. Kit looks: `lit` (default) and `flat` (`--look`).

Characters are cards, not rigged 3D meshes. Stick-flavour cards (ink body, no hat/hair) read chunky, not true stickman. True 3D stickman needs a cylinder/sphere rig in `scene.js` (plain three.js, reuse card hand targets). Orbit/profile shots need that rig; front shots do not.

## Pro packs (Business & Finance, Astrology)

Professional motion-graphics looks live in `3d-cutout-shorts/kit/pro/` and are re-exported from `cutout`. They add adult-proportion `ProFigure` (no chibi cards, calm sway), dark studio/boardroom/city sets with 3D charts for Business & Finance, and cosmic/temple-night/jyotish sets with 3D zodiac wheel, kundli, planets, orbit system and yantra for Astrology. Guides: `references/style-3d-business.md`, `references/style-3d-astrology.md`. Samples: `videos/sample-business-10s/`, `videos/sample-astro-10s/`. Existing cartoon kit code and samples stay unchanged.

## Pipeline

Language gate from `AGENTS.md` applies first: video language + audio language, default pair equal. Single text source `script.txt`; zero Devanagari in authored text. American English rules apply for English films.

Author per kit `3d-cutout-shorts/SKILL.md` (four STOPs: story, script, storyboard, board) and `3d-cutout-shorts/guide/scene.md`. Kit script formula: 55–70 s, ~150–180 words, hook/mockery/stakes/taunt/test/payoff. Two independent sources per fact in `sources.md`.

Voice: ElevenLabs/Google AI Studio export saved as `vo.mp3`/`vo.wav`/`vo.m4a` in the video folder. Timing two ways:

- Kit native (Roman script: English, Hinglish, Roman Hindi): `node tools/words.mjs videos/<slug> --align`
- Repo bridge (Bengali, or whenever `timing.json` already exists; also Roman English/Hinglish/Hindi): `python3 scripts/align.py voice.mp3 script.txt --out timing.json` then `python3 scripts/timing_to_words.py timing.json videos/<slug>/` → `words.json` + `words.js`

Kit `--align` syllable counter strips non-Latin letters, so Bengali words weigh 1. Use bridge for Bengali. Authored Hindi stays Roman script per `AGENTS.md` language gate.

## Commands (run in `3d-cutout-shorts/`)

```bash
npm install && npm run setup        # once: Chrome headless shell + GPU check
node tools/render.mjs videos/<slug> --board            # one frame per shot → out/board.jpg + framing audit
node tools/render.mjs videos/<slug> --stills 1,7,14    # QA stills
node tools/render.mjs videos/<slug> --video            # full mp4, voice muxed AAC
node tools/render.mjs videos/<slug> --video --from 0 --to 15.2   # partial/sample
```

Scaffold: `python3 scripts/new_film.py 3d work-<slug>` copies bundled NASA example scene files; rename/rewrite `scene.js` + `props.js` per storyboard.

Linux: README targets macOS/Windows, but code paths exist (`--use-angle=vulkan` on Linux). Renderer aborts on software GL (SwiftShader/llvmpipe). Verified on this host: RTX 4050 + Vulkan ICD draws on GPU; system Chrome 158.0.8127.107 matches pinned headless-shell build. Fallbacks: `CHROME=/usr/bin/google-chrome`, `FFMPEG=<path>`.

## Limits / v1 gaps

- No SFX, music beds, ducking, loudnorm — voice-only mux. Mix beds later via ffmpeg + `techcm.audio` renders.
- No thumbnail/SRT/chapters tools. Use `techcm.film` assets from a still, or export SRT from `words.json`.
- No 16:9. Shorts only.
- Hybrid 2D+3D: splice rendered clips at word boundaries (re-encode on join, single voice track), or put 2D card art inside 3D world. No compositing engine.

## Models and licences

Downloadable glTF only (CC BY/CC0, <~100k triangles). Add every model to `3d-cutout-shorts/models/LICENSES.md` with credit line; CC BY credit goes in video description too. Bundled: Montserrat 900 (OFL 1.1, keep `fonts/OFL-Montserrat.txt` with woff2), Space Shuttle by Zoe XR [CC BY 3.0]. Deps installed locally, never vendored: three MIT, @puppeteer/browsers Apache-2.0, ffmpeg-static GPL (prefer system ffmpeg; do not redistribute binary). Kit code licence unstated in zip — ask author before public redistribution. Details: `references/credits.md`.
