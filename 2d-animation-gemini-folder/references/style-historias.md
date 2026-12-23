# Style 9 — Histórias em Código (`historias-em-codigo`, Blender 5 + Python, local only)

Separate Python + **Blender 5** engine vendored from `https://github.com/paullabs/historias-em-codigo` (Copyright © 2026 LABS). Not a `techcm` module. Not in Gemini zip. All existing styles (1–8) stay untouched.

## Look

2D oval-head characters with brown ink outlines acting inside **hand-painted 3D Blender worlds** ("Ricks Clips" inspired storytelling aesthetic), 1080x1920 @ 30 fps:
- 37 ready-made 2D characters (`elenco.jpg`) & 20 crisp exaggerated expressions (`expressoes.jpg`).
- Painted `.webp` 3D world textures, continuous moving camera (checked by `historia.py medir`).
- Wipe-object scene transitions (`EMENDAS` — barrels, crates, beams passing close to the lens, no hard cuts).
- Word-by-word Archivo Black captions (SIL OFL 1.1).
- Built-in music & SFX synthesis (`motor/som/`).
- Two full worked stories (`otis`, `emus`) plus minimal commented template (`simples`).

## Sample Previews

- `references/samples-3d/style-9-historias-otis.jpg`
- `references/samples-3d/style-9-historias-emus.jpg`
- `references/samples-3d/style-9-historias-elenco.jpg`

## Requirements & Setup

**Host status (2026-12-23):** **Blender 5+ is NOT yet installed** on this machine (`which blender` returned empty). Also requires an isolated Python venv (`historias-em-codigo/.venv/`) with `historias-em-codigo/skills/historias-em-codigo/motor/requirements.txt`:
- `skia-python>=138`, `numpy>=2.0`, `scipy>=1.13`, `opencv-python>=4.10`, `soundfile>=0.12`, `pillow>=11`, `faster-whisper>=1.1`.
- System `ffmpeg` (or PATH wrapper) + Blender 5.0+ (set `BLENDER=/path/to/blender` if outside PATH).
- Heavy render: ~5 GB disk per 40 s film while rendering; clean `_prova`, `_rascunho`, `_final` after approval.
- Linux note: upstream author tested on macOS and wrote Linux/Windows support without full Linux test runs yet — run `prova` first before full render.

## Pipeline (No ElevenLabs API Key)

Per `AGENTS.md` mandatory voiceover policy: **never ask for or expect `ELEVENLABS_API_KEY`**.

1. **Story & script:** verify real historical facts + sources; write `roteiro.tsv` (one sentence per line, ~90 words for 35–40 s). Deliver clean voiceover text and wait for the user's MP3/WAV/M4A.
2. **Scaffold:**
   ```bash
   python3 scripts/new_film.py historias work-<slug> [simples|otis|emus]
   ```
   Defaults to `simples`.
3. **Check machine / voice timing / proof / draft / final:**
   ```bash
   PY=historias-em-codigo/.venv/bin/python
   $PY historias-em-codigo/skills/historias-em-codigo/historia.py verificar
   $PY historias-em-codigo/skills/historias-em-codigo/historia.py voz work-<slug> voice.mp3
   $PY historias-em-codigo/skills/historias-em-codigo/historia.py prova work-<slug> A:20,60 B:150
   $PY historias-em-codigo/skills/historias-em-codigo/historia.py medir work-<slug>
   $PY historias-em-codigo/skills/historias-em-codigo/historia.py som work-<slug>
   $PY historias-em-codigo/skills/historias-em-codigo/historia.py rascunho work-<slug>
   $PY historias-em-codigo/skills/historias-em-codigo/historia.py final work-<slug> [--so B]
   ```
4. **Always inspect `prova.jpg`** before `rascunho` / `final`. Use `--so <SCENE>` to re-render only one fixed scene.

## Licence Note

Free to use for videos (including monetized channels and client work), study, modify, and share free **with credit to `github.com/paullabs`**. **Cannot be sold** (in whole or in part) as a product, course, skill, plugin, or template. Keep `historias-em-codigo/LICENSE`. Font `ArchivoBlack-Regular.ttf` is SIL OFL 1.1.
