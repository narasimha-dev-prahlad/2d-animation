# Style 7 — 3D Toon Shorts (`animation-engine`, ModernGL, local only)

Separate Python + ModernGL (OpenGL 3.3) engine in `animation-engine/` (vendored from NoCodeHack `animation-engine`, Apache 2.0). Not a `techcm` module. Not in Gemini zip (Gemini cannot run OpenGL/ModernGL GPU rendering). Existing six styles (`water`, `documentary`, `stickman`, `empire`, `astrology`, `3d-cutout-shorts`) stay untouched.

## Look

Stylized 3D toon bean characters (`dew`, `pip`, `ren`, `skier`, `guest`, `fur`, `gunner`, `mayor`, `owner`, `waiter`, `baker`, `driver`, `flat`, `bowler`, `brim`, plus custom `CharacterSpec`) acting in code-built 3D winter/terrain environments with moving spline camera, ink outline, rim light, motion blur, snow/powder/breath particles, synthesized SFX + music bed, and word-timed captions (Fredoka Bold, OFL 1.1).

Native 9:16 portrait:
- `draft`: 540x960
- `preview`: 1080x1920
- `final`: maps to 1080x1920 (Full HD; 4K 2160x3840 removed, never render)

## Environment

Isolated venv at `animation-engine/.venv/` (never mixed with root `.venv/`):
- Python 3.10+, `moderngl`, `numpy`, `scipy`, `opencv-python`, `pillow`, `imageio-ffmpeg`, `python-dotenv`.
- Requires OpenGL 3.3 GPU (or EGL/Mesa on headless Linux).
- Run all commands with `cwd = animation-engine/` using `.venv/bin/python`.
- Never install into `~/.claude/skills` or `~/.agents/skills` from inside this repo; use the skill docs directly from `animation-engine/.claude/skills/animation-engine/SKILL.md` and `animation-engine/engine/SCENE_API.md`.

## Pipeline

Language gate from `AGENTS.md` applies first (video language + audio language; single text source; zero Devanagari in authored text; American English for English films).

1. **Scaffold a story folder:**
   ```bash
   python3 scripts/new_film.py animation-engine work-<slug> [quick-test|character-swap|avalanche]
   ```
   Defaults to `quick-test`. Keeps existing `story.md`, `brief.md`, `voice.mp3`, and `words.json`.
2. **Voice & word timings:**
   - Option A (ElevenLabs API): put `ELEVENLABS_API_KEY` in `animation-engine/.env` (never print or commit it), then run:
     ```bash
     .venv/bin/python -m engine voice ../work-<slug> --text ../work-<slug>/script.txt
     ```
   - Option B (existing recording): place `voice.mp3` and `words.json` in `work-<slug>/`.
   - **Schema note:** `animation-engine` expects `[{"w": "Hello", "s": 0.0, "e": 0.4}]` (ordered, non-overlapping seconds) — different from `3d-cutout-shorts` (`start`/`end` keys in `scripts/timing_to_words.py`). Convert keys (`s`/`e`) when bridging from `timing.json`.
3. **Stills, draft, sheet, and measured checks (run inside `animation-engine/`):**
   ```bash
   .venv/bin/python -m engine doctor
   .venv/bin/python -m engine still ../work-<slug> --at 1 4 5.6
   .venv/bin/python -m engine render ../work-<slug> --quality draft [--shot <name>]
   .venv/bin/python -m engine sheet ../work-<slug>/out/draft.mp4
   .venv/bin/python -m engine check ../work-<slug> --video ../work-<slug>/out/draft.mp4
   ```
4. **Full render:**
   ```bash
   .venv/bin/python -m engine render ../work-<slug> --quality preview
   ```
   (`--quality final` maps to Full HD 1080x1920; 4K 2160x3840 is banned.)

## Measured QA (`python -m engine check`)

- **head**: bare skull width/height ratio inside `CharacterSpec.band`.
- **rim**: rim-light edge at least 20% brighter than adjacent cheek.
- **feet**: planted foot slip under 2 px while camera moves.
- **camera**: no isolated jerk spikes or sudden rotation steps.

## Scene API Highlights (`animation-engine/engine/SCENE_API.md`)

- Lighting presets: `dawn`, `noon`, `dusk`, `night`, `alpine`.
- Custom character styles: `plain`, `curl`, `knit`, `swept`; expressions: `neutral`, `smile`, `surprised`, `squint`, `determined`, `blink`, `sad`.
- Built-in SFX cues: `step`, `chime`, `pass`, `ski`, `wind`, `click`, `thump`, `crack`, `rumble`.
- World builders: `terrain`, `pine`, `bank`, `house`, `tower`, `bridge`, `frost`, `lantern`, `bell`.
- Effects: `Air` (breath, snow), `chunks`, `slab`.
- One render at a time (renders are GPU/RAM-heavy).

## Limits

- Local GPU/OpenGL 3.3 only; not bundled in the Gemini zip (`scripts/sync_bundle.py` leaves `animation-engine/` excluded).
- Default captions use Fredoka Bold (Latin script); keep on-screen captions in Roman script (English / Hinglish / Roman Hindi).
- No built-in thumbnail or chapters exporter — reuse `techcm` or ffmpeg for YouTube thumbnails and chapters when publishing.
- Output Shorts are owned by their maker; republishing the engine itself must keep `animation-engine/LICENSE` and `animation-engine/NOTICE` (Apache 2.0). Fredoka font is SIL OFL 1.1 (`animation-engine/engine/fonts/OFL.txt`).
