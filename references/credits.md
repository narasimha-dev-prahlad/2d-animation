# Credits and licences

TechCM Creative - 2D Animation is released under the MIT licence (`LICENSE.txt`). It is written from scratch in Python so that it runs offline. The parts below are bundled or were studied, and keep their own licences.

## Bundled

| What | Where | Licence |
|---|---|---|
| Sound effects by Kenney (kenney.nl), "RPG Audio" and "Impact Sounds" packs | `assets/sfx.json` | Creative Commons Zero (CC0). Credit optional |
| Map data from Natural Earth (naturalearthdata.com): 1:50m land, lakes, rivers; country shapes from the India point-of-view edition; Indian states | `assets/geo.json` (simplified) | Public domain |
| Poppins (c) 2020 The Poppins Project Authors | `assets/fonts.json` | SIL Open Font License 1.1 |
| Anton (c) 2020 The Anton Project Authors | `assets/fonts.json` | SIL OFL 1.1 |
| Barlow Condensed (c) 2017 The Barlow Project Authors | `assets/fonts.json` | SIL OFL 1.1 |
| IM Fell English and IM Fell English SC (c) 2010 Igino Marini | `assets/fonts.json` | SIL OFL 1.1 |
| Cinzel Decorative (c) 2012 Natanael Gama, Reserved Font Name 'Cinzel' | `assets/fonts.json` | SIL OFL 1.1 |
| Share Tech Mono (c) 2012 Carrois Type Design, Reserved Font Name 'Share' | `assets/fonts.json` | SIL OFL 1.1 |
| Kalam (c) 2014 Indian Type Foundry | `assets/fonts.json` | SIL OFL 1.1 |
| Special Elite (c) 2010 Brian J. Bonislawsky DBA Astigmatic | `assets/fonts.json` | Apache License 2.0 |

Licence texts: `licenses/OFL-1.1.txt`, `licenses/Apache-2.0.txt`.

## 3D Cutout Shorts kit (`3d-cutout-shorts/`, local only, not in Gemini zip)

| What | Where | Licence |
|---|---|---|
| Montserrat 900 (c) 2011 The Montserrat Project Authors | `3d-cutout-shorts/fonts/` (+ `OFL-Montserrat.txt` kept alongside) | SIL OFL 1.1 |
| Space Shuttle by Zoe XR via Poly Pizza (https://poly.pizza/m/6YCLC70Z14h) | `3d-cutout-shorts/models/space-shuttle.glb`, credit log `models/LICENSES.md` | CC BY 3.0 — credit line required in each video description using it |
| three.js / `@puppeteer/browsers` / `ffmpeg-static` | installed by `npm install`, never vendored | MIT / Apache-2.0 / GPL-3.0-or-later (binary local only; prefer system ffmpeg) |

Kit code (`kit/`, `tools/`, `SKILL.md`, `guide/`) shipped in zip with no licence field (`package.json` `"private": true`). Ask kit author before public redistribution; do not add own LICENSE over kit files.

## Animation Engine (`animation-engine/`, Style 7, local GPU only, not in Gemini zip)

| What | Where | Licence |
|---|---|---|
| NoCodeHack Animation Engine (Python + ModernGL) | `animation-engine/` | Apache License 2.0 (`animation-engine/LICENSE`, keep `animation-engine/NOTICE` on redistribution) |
| Fredoka caption font (c) The Fredoka Project Authors | `animation-engine/engine/fonts/Fredoka.ttf` | SIL OFL 1.1 (`animation-engine/engine/fonts/OFL.txt`) |
| `moderngl`, `numpy`, `scipy`, `opencv-python`, `pillow`, `imageio-ffmpeg`, `python-dotenv` | installed in isolated `animation-engine/.venv/`, never vendored | upstream licences |

## 3D Explainer Shorts (`3d-explainer-shorts/`, Style 8, local only, not in Gemini zip)

| What | Where | Licence |
|---|---|---|
| AI WITH SHANE 3D Explainer Shorts skill & template (Skill File Design by AI WITH SHANE, YouTube Creator) | `3d-explainer-shorts/` | Unstated in zip (`package.json` `"private": true`); credit creator in delivery; ask before public redistribution |
| Bundled `three.module.js` / `Reflector.js` | `3d-explainer-shorts/template/vendor/` | MIT (Three.js) |
| `puppeteer` / `ffmpeg-static` | installed in isolated `3d-explainer-shorts/template/node_modules/`, never vendored | Apache-2.0 / GPL-3.0-or-later (reuses system `/usr/bin/google-chrome` via `PUPPETEER_SKIP_DOWNLOAD=1`) |

## Histórias em Código (`historias-em-codigo/`, Style 9, local Blender 5 only, not in Gemini zip)

| What | Where | Licence |
|---|---|---|
| Histórias em Código (© 2026 LABS, `https://github.com/paullabs/historias-em-codigo`) | `historias-em-codigo/` | Free for videos (including monetized/client work), study, modify, and free sharing with credit to `github.com/paullabs`. **Cannot be sold** as product/course/skill/plugin/template; keep `historias-em-codigo/LICENSE` |
| Archivo Black font | `historias-em-codigo/skills/historias-em-codigo/motor/fontes/ArchivoBlack-Regular.ttf` | SIL OFL 1.1 (`OFL-ArchivoBlack.txt`) |

## Caption-illustrated reference photos (`examples/caption-illustrated/assets/`)

Used by the reference build of `examples/caption-illustrated/spec.json`; all from Wikimedia Commons under commercial-safe licences. Credit author + licence + source link in any public video description.

| Local file | Commons title | Author | Licence |
|---|---|---|---|
| `c_mala.jpg` | Japa mala (prayer beads) of Tulasi wood with 108 beads - 20040101-01.jpg | GourangaUK | CC BY-SA 2.5 |
| `c_pool_water.jpg` | Swimming Pool in a hotel in Tamil Nadu 03.jpg | Kritzolina | CC BY-SA 4.0 |
| `c_sunrise.jpg` | Dülmen, Umland, Sonnenaufgang -- 2012 -- 8069.jpg | Dietmar Rabich | CC BY-SA 4.0 |
| `c_lotus_cc0.jpg` | Lotus flower (978659).jpg | Hong Zhang (jennyzhh2008) | CC0 |
| `c_book_open.jpg` | Aufgeschlagenes Buch -- 2020 -- 4204.jpg | Dietmar Rabich | CC BY-SA 4.0 |
| `c_notes_cc0.jpg` | Pen-writing-notes-studying.jpg | Tookapic | CC0 |
| `c_mayapur_dome.jpg` | Dome of Sri Krishna Temple, ISKCON, Mayapur.jpg | Joydeep | CC BY-SA 3.0 |
| `c_lotus_sacred.jpg` | Nelumbo nucifera (sacred lotus), flowers (SaatPilot).jpg | Steffen Bauer SaatPilot | CC BY 4.0 |

Full source URLs are in `examples/caption-illustrated/credits.md`. The 2D animations are original PyCairo vector art in `scripts/caption_illustrated/render.py`.

## Adapted

- Stickman look, motion rules, one-world method and the fable script structure are adapted from the `/stickman` skill, MIT licence, (c) 2026 michxlai (`licenses/stickman-MIT.txt`). The stick-figure renderer here is a new Python implementation; the original's browser engine, 3D mode and built-in voice are not included because this skill must run without a browser or downloads.
- The evidence-board grammar, beat names and vintage-insert recipe come from the TechCM Documentary skill.
- The five water modes, palette and Hinglish rules come from the Documentary 2D Animation (Depth Theory style) skill.

## Techniques studied (ideas re-implemented, no code copied)

| Project | Licence | What this skill learned from it |
|---|---|---|
| Manim (3Blue1Brown; Manim Community) | MIT | Rate functions (`smooth`, there-and-back), lagged starts, draw-on "Create/Write" reveals |
| rough.js (Preet Shihn) | MIT | Hand-drawn wobble: jittered double strokes for marker circles and lines |
| perfect-freehand (Steve Ruiz) | MIT | Pressure-style variable-width ink strokes for underlines, arrows and brush marks |
| motion-skills (iart.ai) | MIT | Motion-design fundamentals for agents: timing, typography, map animation habits |
| Robert Penner's easing equations | BSD | The standard ease-in, ease-out, back, elastic and bounce curves |
| The twelve principles of animation (Thomas and Johnston) | - | Anticipation, overshoot, follow-through, secondary action, arcs |
