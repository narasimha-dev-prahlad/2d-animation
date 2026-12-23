#!/usr/bin/env python3
"""Start a new film from a style's worked example.
  python3 scripts/new_film.py <water|documentary|stickman|empire|astrology|3d|3d-business|3d-astrology|animation-engine|3d-explainer|historias> <folder> [story]
Style 3d: copies 3d-cutout-shorts example scene files into <folder>; render with Node (see references/style-3d-cutout.md).
3d-business / 3d-astrology: copies the matching pro-pack sample scene.js.
animation-engine: copies a Style 7 ModernGL template (quick-test | character-swap | avalanche; default quick-test) into <folder>; render inside animation-engine/ (see references/style-animation-engine.md).
3d-explainer: copies Style 8 AI with Shane 3D Explainer template (tacoma | pisa; default tacoma) into <folder>; render with Node + Chrome (see references/style-3d-explainer.md).
historias: copies Style 9 Histórias em Código template (simples | otis | emus; default simples) into <folder>; requires Blender 5 + venv (see references/style-historias.md).
Stickman stories: demo (Umbrella Friend) | balloon (Red Balloon) | wallet (Lost Wallet) | talk (voiced lip-sync template) | gallery (10-set tour) | sampler (20s showcase); default demo.
Creates <folder>/film.py wired to this skill. Edit film.py, then: python3 film.py storyboard"""
import shutil, sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
STYLES = ("water", "documentary", "stickman", "empire", "astrology", "3d", "3d-business", "3d-astrology", "animation-engine", "3d-explainer", "historias")
if len(sys.argv) < 3 or sys.argv[1] not in STYLES: sys.exit(__doc__)
style, folder = sys.argv[1], Path(sys.argv[2]); folder.mkdir(parents=True, exist_ok=True)
STORIES = dict(demo="stickman_demo.py", balloon="stickman_balloon_demo.py", wallet="stickman_wallet_demo.py",
               talk="stickman_talk_demo.py", gallery="stickman_scene_gallery.py", sampler="stickman_scene_sampler.py")
AE_TEMPLATES = ("quick-test", "character-swap", "avalanche")
EX_TEMPLATES = ("tacoma", "pisa")
HE_TEMPLATES = ("simples", "otis", "emus")
story = sys.argv[3] if len(sys.argv) > 3 else ("quick-test" if style == "animation-engine" else "tacoma" if style == "3d-explainer" else "simples" if style == "historias" else "demo")
if style == "stickman" and story not in STORIES: sys.exit(__doc__)
if style == "historias":
    if story not in HE_TEMPLATES: sys.exit(__doc__)
    tpl = SKILL / "historias-em-codigo" / "skills" / "historias-em-codigo" / "modelos" / story
    if not tpl.exists(): sys.exit("style historias needs the local historias-em-codigo/ kit (not in the Gemini zip).")
    shutil.copytree(tpl, folder, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__", "_*"))
    print(f"created historias scaffold in {folder} (template={story}). Next: ensure Blender 5 + venv, then historia.py verificar / voz / prova")
    sys.exit(0)
if style == "3d-explainer":
    if story not in EX_TEMPLATES: sys.exit(__doc__)
    tpl = SKILL / "3d-explainer-shorts" / "template"
    if not tpl.exists(): sys.exit("style 3d-explainer needs the local 3d-explainer-shorts/ kit (not in the Gemini zip).")
    shutil.copytree(tpl, folder, dirs_exist_ok=True, ignore=shutil.ignore_patterns("node_modules", "*.mp4", "final_audio.m4a"))
    if story == "pisa":
        shutil.copy2(tpl / "examples" / "pisa_story.js", folder / "story.js")
    nm = tpl / "node_modules"
    print(f"created 3d-explainer scaffold in {folder} (template={story}). Next: put voiceover at {folder}/audio/voiceover.mp3, run node pauses.js, then NODE_PATH={nm} node render.js")
    sys.exit(0)
if style == "animation-engine":
    if story not in AE_TEMPLATES: sys.exit(__doc__)
    ex = SKILL / "animation-engine" / "examples" / story
    if not ex.exists(): sys.exit("style animation-engine needs the local animation-engine/ kit (not in the Gemini zip).")
    has_voice = any((folder / f).exists() for f in ("voice.mp3", "words.json"))
    for item in sorted(ex.iterdir()):
        if not item.is_file(): continue
        keep = item.name in ("scene.py", "story.md", "brief.md") or item.suffix == ".glsl" or (not has_voice and item.name in ("voice.mp3", "words.json"))
        if keep and not (folder / item.name).exists():
            (folder / item.name).write_bytes(item.read_bytes())
    print(f"created animation-engine scaffold in {folder} from {story}. Next: (in animation-engine/) .venv/bin/python -m engine still {folder.resolve()} --at 1 4 5.6")
    sys.exit(0)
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
