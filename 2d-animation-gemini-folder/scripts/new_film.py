#!/usr/bin/env python3
"""Start a new film from a style's worked example.
  python3 scripts/new_film.py <water|documentary|stickman|empire|astrology|3d|3d-business|3d-astrology> <folder> [story]
Style 3d: copies 3d-cutout-shorts example scene files into <folder>; render with Node (see references/style-3d-cutout.md).
3d-business / 3d-astrology: copies the matching pro-pack sample scene.js.
Stickman stories: demo (Umbrella Friend) | balloon (Red Balloon) | wallet (Lost Wallet) | talk (voiced lip-sync template) | gallery (10-set tour) | sampler (20s showcase); default demo.
Creates <folder>/film.py wired to this skill. Edit film.py, then: python3 film.py storyboard"""
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
if len(sys.argv) < 3 or sys.argv[1] not in ("water", "documentary", "stickman", "empire", "astrology", "3d", "3d-business", "3d-astrology"): sys.exit(__doc__)
style, folder = sys.argv[1], Path(sys.argv[2]); folder.mkdir(parents=True, exist_ok=True)
STORIES = dict(demo="stickman_demo.py", balloon="stickman_balloon_demo.py", wallet="stickman_wallet_demo.py",
               talk="stickman_talk_demo.py", gallery="stickman_scene_gallery.py", sampler="stickman_scene_sampler.py")
story = sys.argv[3] if len(sys.argv) > 3 else "demo"
if style == "stickman" and story not in STORIES: sys.exit(__doc__)
if style in ("3d", "3d-business", "3d-astrology"):
    kit = SKILL / "3d-cutout-shorts"
    if style == "3d":
        ex = kit / "videos" / "why-nasa-floods-every-shuttle"
        files = ("scene.js", "props.js", "script.txt", "words.js", "words.json", "storyboard.md")
    elif style == "3d-business":
        ex = kit / "videos" / "sample-business-10s"
        files = ("scene.js",)
    else:
        ex = kit / "videos" / "sample-astro-10s"
        files = ("scene.js",)
    if not ex.exists(): sys.exit(f"style {style} needs the local 3d-cutout-shorts/ kit (not in the Gemini zip).")
    for name in files:
        (folder / name).write_text((ex / name).read_text(encoding="utf-8"), encoding="utf-8")
    print(f"created 3D scaffold in {folder} from {ex.name}. Next: edit scene.js, then (in 3d-cutout-shorts/) node tools/render.mjs <folder> --board")
    sys.exit(0)
src_name = STORIES[story] if style == "stickman" else f"{style}_demo.py"
src = (SKILL / "examples" / src_name).read_text(encoding="utf-8").splitlines()
src = [f'SKILL = Path(r"{SKILL}")' if l.startswith("SKILL = ") else l for l in src]
(folder / "film.py").write_text("\n".join(src) + "\n", encoding="utf-8")
print(f"created {folder / 'film.py'} from {src_name} (style={style}, story={story}). Next: python3 {folder / 'film.py'} storyboard")
