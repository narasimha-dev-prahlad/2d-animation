# Style 8 — 3D Explainer Shorts (`3d-explainer-shorts`, AI with Shane, local only)

Separate Node + Three.js + headless Chrome engine in `3d-explainer-shorts/`. Not a `techcm` module. Not in Gemini zip. Existing seven styles stay untouched.

## Look

Bright, toy-realistic vertical 9:16 (1080x1920 @ 30 fps) 3D engineering and geography explainers filmed as **one continuous drone shot with no cuts and no fades to black**. Objects grow, sink, break, flash solid highlight colors (`red` = problem/cause, `orange` = fix/key part, `yellow`/`pink` = secondary), and rebuild while the camera glides. Minimal/no on-screen text except an optional red pointer arrow.

Included examples in `3d-explainer-shorts/template/`:
- `story.js` + `audio/voiceover.mp3` — Tacoma Narrows Bridge (water world)
- `examples/pisa_story.js` — Leaning Tower of Pisa (land world)

## Environment & GPU (RTX 4050 preferred)

- Isolated dependencies at `3d-explainer-shorts/template/node_modules/` (`puppeteer` with `PUPPETEER_SKIP_DOWNLOAD=1` reusing `/usr/bin/google-chrome`, plus `ffmpeg-static`).
- `render.js` tries `--use-gl=angle --use-angle=vulkan --enable-gpu` first on Linux (verified RTX 4050 via Vulkan 1.4; do **not** pass `--enable-features=Vulkan`, which breaks WebGL2 on this host), then falls back to default EGL (Intel iGPU) and `--enable-unsafe-swiftshader`. Override browser with `CHROME=/path/to/chrome`.
- For shared `node_modules` without copying per project, run from `3d-explainer-shorts/template/` or symlink/install locally inside the scaffolded folder.

## Pipeline (No ElevenLabs API Key)

Per `AGENTS.md` mandatory voiceover policy: **never ask for or use an ElevenLabs API key**.

1. **Follow the story flow** (`3d-explainer-shorts/SKILL.md` + `references/script-guide.md`, `style-guide.md`, `build-guide.md`, `story-bank.md`):
   - Confirm topic/title (pattern: "Why …", "How …", "The … That …"), target length (20–25 s, 30–40 s, 45–60 s, or custom up to 90 s).
   - Deliver the **clean voiceover script** first and ask the user to verify it and generate the MP3 externally (ElevenLabs or another TTS tool).
   - **Wait for the user's MP3** before authoring final timing or rendering.
2. **Scaffold a project:**
   ```bash
   python3 scripts/new_film.py 3d-explainer work-<slug> [tacoma|pisa]
   ```
   Copies `3d-explainer-shorts/template/` (excluding `node_modules/`, `*.mp4`, `final_audio.m4a`) into `work-<slug>/`. Place the user's audio at `work-<slug>/audio/voiceover.mp3`.
3. **Detect real pauses:**
   ```bash
   node 3d-explainer-shorts/template/pauses.js work-<slug>/audio/voiceover.mp3
   ```
   Map each script sentence to a speech chunk and set `DURATION` = MP3 length + 0.5 s in `T = {...}` inside `story.js`.
4. **Build `story.js`** using `template/story.js` (water) or `examples/pisa_story.js` (land) as patterns and `template/engine.js` helpers. Add synthesized `sfx` cues (`wind`, `groan`, `rumble`, `crack`, `thump`, `splash`, `whoosh`, `ding`, `clank`).
5. **QA & render (inside the project folder with `node_modules` or `NODE_PATH` pointing to `3d-explainer-shorts/template/node_modules`):**
   ```bash
   NODE_PATH=/home/lnp/PROJECTS/2d-animation/3d-explainer-shorts/template/node_modules \
     node render.js --w 540 --h 960 --from 0 --to 2 --out test.mp4
   NODE_PATH=/home/lnp/PROJECTS/2d-animation/3d-explainer-shorts/template/node_modules \
     node render.js --out final.mp4
   ```
   Verify a contact sheet (1 fps) before delivering. Keep credit per `3d-explainer-shorts/SKILL.md` in chat delivery (do not stamp branding inside the video unless asked).

## Limits

- Local Node + Chrome engine only; excluded from `2d-animation-gemini-folder/` zip sync.
- 9:16 portrait default (`1080x1920 @ 30 fps`).
- One continuous shot, no text captions by default; explaining is driven by motion + color flashes.
- Attribution: Skill File Design by AI WITH SHANE (YouTube Creator). Check licence terms before public redistribution (`references/credits.md`).
