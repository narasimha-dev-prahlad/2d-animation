# TechCM Creative - 2D Animation (skill)

One skill that makes nine kinds of animated video from code: 2D water animation, documentary evidence-board videos, stickman stories, Ottoman-Empire-style map history videos, Vedic astrology/Rashifal videos, and four local-only 3D engines (not in the Gemini zip below): 3D cutout Shorts (`3d-cutout-shorts/`), 3D toon Shorts (`animation-engine/`), 3D explainer Shorts (`3d-explainer-shorts/`), and Histórias em Código (`historias-em-codigo/`, Blender 5).

## Download

### [⬇️ Download 2d-animation.zip](https://github.com/krishnagoswami52/2d-animation/raw/main/2d-animation.zip)

Click the link above and the zip saves straight to your computer.

> Do not use the green **Code → Download ZIP** button. That zip puts everything inside an extra folder, so the upload in Gemini will not find `SKILL.md`.

## Add it to Gemini

1. Open gemini.google.com on a computer and go to Skills.
2. Choose Create, then Upload, and select the `2d-animation.zip` you just downloaded (do not unzip it).
3. In a chat, type `@` or `/`, pick **2d-animation**, and say what you want, or just say "start".

## How a video gets made

Pick a style, pick one of the suggested topics, pick 1, 3 or 6 minutes, copy the voiceover text into ElevenLabs or any voice tool, upload the MP3, and the skill renders the finished video with sound effects. New films default to vertical Shorts (1080x1920); stickman also ships three ready 60-second wordless stories (Umbrella Friend, Red Balloon, Lost Wallet), 10 prebuilt scene sets, action helpers, and audio lip sync.

## What is inside

- `SKILL.md` - the instructions the assistant follows.
- `references/` - script, topics, motion and per-style guides.
- `scripts/techcm/` - the rendering engine (Python, numpy, pycairo, ffmpeg; works offline).
- `3d-cutout-shorts/` - style 6 engine (Node + three.js + headless Chrome; local install, not bundled for Gemini).
- `animation-engine/` - style 7 engine (Python + ModernGL OpenGL 3.3; isolated `.venv`, local GPU only, not bundled for Gemini).
- `3d-explainer-shorts/` - style 8 engine (Node + three.js + headless Chrome; AI with Shane one-shot drone explainers, local only, not bundled for Gemini).
- `historias-em-codigo/` - style 9 engine (Python + Blender 5; 2D characters in painted 3D worlds, local only, not bundled for Gemini).
- `examples/` - one worked film per style, plus stickman prebuilt stories, scene gallery, talk template and 20 s showcase sampler. Run `python3 examples/stickman_scene_gallery.py storyboard` to preview all 10 sets; scene/action catalog in `references/stickman-scene-catalog.md`.
- `assets/` - fonts, sound effects and map data, stored as text so the skill can be uploaded.

Licence: MIT. Third-party material is listed in `references/credits.md`.
