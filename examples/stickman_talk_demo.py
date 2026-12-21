"""STYLE 3 voiced talk template - 15 s lip-synced dialogue in the cafe set.
Provide voice.mp3 (and optionally timing.json) in this folder, then run:
  python3 SKILL/scripts/make_lipsync.py voice.mp3 --out lipsync.json
  python3 stickman_talk_demo.py storyboard | stills 2.5,7.5,12.5 | all --out final.mp4
Without voice.mp3/lipsync.json it renders silently with procedural mouth motion.
"""
import sys
from pathlib import Path
SKILL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL / "scripts"))
from techcm import *
from techcm import stick as st, stick_scenes as sc
from techcm.lipsync import LipSync
import techcm.core as C

HERE = Path(__file__).resolve().parent
film = Film(preset="shorts", finish="vibrant_stick", fade_in=.6, fade_out=.8)
FY = sc.FY(); S = sc.S
LS = LipSync.load(HERE / "lipsync.json") if (HERE / "lipsync.json").exists() else None
if (HERE / "voice.mp3").exists(): film.voice(str(HERE / "voice.mp3"))

def mouth(T):
    if not LS: return None
    return LS.at(T) if T < LS.duration else 0.0

def cafe_world(ctx, T, close=False):
    sc.draw("cafe", ctx, T, night=True)
    m = mouth(T)
    hero = dict(sit=True, **sc.act_talk(T, mouth=m)) if m is not None else dict(sit=True, **sc.act_talk(T))
    st.person(ctx, 300, FY, S, T, "hero", 1, "happy", hero.get("hands"), look=hero.get("look", (0, 0)), sit=True, mouth=m, talk=(LS is None), rim=sc.info("cafe")["rim"])
    st.person(ctx, 700, FY, S, T, "woman", -1, "happy", **sc.act_listen(T), sit=True, rim=sc.info("cafe")["rim"], rim_side=-1)

def shot(t0, t1, keys, name, trans="cut"):
    cam = Cam([(k[0] - t0,) + tuple(k[1:]) for k in keys], hand=3)
    @film.scene(t0, t1, name=name, trans=trans, td=.45)
    def s(ctx, t, S_):
        cam.apply(ctx, t); cafe_world(ctx, S_.T)

shot(0, 5, [(0, 500, 1140, 1.35, 0), (5, 520, 1160, 1.5, 0, "io")], "wide: cafe talk")
shot(5, 10, [(5, 340, 1205, 1.65, 0), (10, 360, 1225, 1.8, 0, "io")], "close: speaker", "push")
shot(10, 15, [(10, 560, 1160, 1.5, 0), (15, 580, 1180, 1.6, 0, "io")], "two-shot: listener", "fade")

film.bed("room", 0, 15, .7).bed("warm", 0, 15, .25)
for b in (5, 10): film.cue(b - .05, "whoosh", gain=.3)
film.cue(5.2, "chime", gain=.35).cue(10.2, "blip", gain=.35)

if __name__ == "__main__":
    film.run()
