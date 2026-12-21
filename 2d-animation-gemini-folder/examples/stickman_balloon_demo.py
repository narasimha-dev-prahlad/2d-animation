"""STYLE 3 prebuilt - RED BALLOON. 60 s wordless 9:16 Short, 12 scenes x 5 s.
A kid loses a balloon in a festival park; a stranger chases it down and gives it back.
Run:  python3 stickman_balloon_demo.py storyboard | stills 3,14,24,38,52 | all --out final.mp4
"""
import sys
from pathlib import Path
SKILL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL / "scripts"))
from techcm import *
from techcm import stick as st
import techcm.core as C

film = Film(preset="shorts", finish="vibrant_stick", fade_in=.6, fade_out=.8)
GY = int(C.H * .79); S = 1.12; RIM = "#FF9B42"

def kid(t):
    mood = "happy" if t < 16 else ("shock" if t < 26 else st.mood_at("sad", "happy", seg(t, 44, 48)))
    hands = dict(r="hold_up") if (t < 16 or t >= 45) else None
    return dict(x=300, walk=None, mood=mood, hands=hands)

def hero(t):
    w = st.walk(t, 30, 40, 940, 700, 8)
    reach = dict(r="reach") if 40 < t < 46 else None
    return dict(x=w["x"], walk=w if w["moving"] else None, hands=reach, face=1 if t >= 40 else -1)

def balloon_xy(t):
    kx = kid(t)["x"]
    if t < 16 or t >= 45: return kx + 52, GY - 230          # kid's raised hand
    if t < 40:
        u = seg(t, 16, 24)                  # gust carries it up and right
        return kx + 52 + 380 * u, GY - 230 - 300 * u + 24 * math.sin(t * 2)
    h = hero(t)                              # caught in the stranger's reach
    return h["x"] + 96 * S, GY - 266 * S

def world(ctx, t):
    st.park(ctx, t, "festival")
    st.bench(ctx, 320, GY + 20, 340)
    def people(c):
        k = kid(t)
        st.person(c, 210, GY, S, t, "woman", -1, "happy", rim=RIM, rim_side=-1)
        st.person(c, k["x"], GY, .8, t, "kid", 1, k["mood"], k["hands"], k["walk"], look=(1, -.6) if 16 < t < 45 else (0, -.4), rim=RIM)
        if t > 29:
            h = hero(t)
            st.person(c, h["x"], GY, S, t, "hero", h["face"], "happy" if t > 44 else "neutral", h["hands"], h["walk"], look=(h["face"], -.5), rim=RIM)
    st.reflect(ctx, people, GY + 6, .12, max_h=200); people(ctx)
    bx, by = balloon_xy(t)
    st.balloon(ctx, bx, by, t, "#E84A6F")

def shot(t0, t1, keys, name, trans="cut"):
    cam = Cam([(k[0] - t0,) + tuple(k[1:]) for k in keys], hand=4)
    @film.scene(t0, t1, name=name, trans=trans, td=.5)
    def s(ctx, t, S_):
        cam.apply(ctx, t); world(ctx, S_.T)

CX = 540
shot(0, 5, [(0, CX, 980, 1.0, 0), (5, CX, 1000, 1.1, 0)], "park: festival morning")
shot(5, 10, [(5, 420, 1160, 1.7, 0), (10, 440, 1180, 1.85, 0)], "close: kid and balloon")
shot(10, 15, [(10, 460, 1135, 1.6, 0), (15, 480, 1160, 1.75, 0)], "close: wind rises")
shot(15, 20, [(15, CX, 1100, 1.3, 0), (20, CX, 1120, 1.45, 0)], "wide: balloon escapes", "push")
shot(20, 25, [(20, 380, 1130, 1.5, 0), (25, 400, 1150, 1.65, 0)], "close: kid reaches")
shot(25, 30, [(25, 380, 1130, 1.55, 0), (30, 400, 1150, 1.7, 0)], "close: hope", "fade")
shot(30, 35, [(30, CX, 1080, 1.25, 0), (35, CX, 1110, 1.4, 0)], "wide: stranger runs")
shot(35, 40, [(35, 700, 1130, 1.6, 0), (40, 740, 1155, 1.75, 0)], "close: the chase")
shot(40, 45, [(40, 760, 1160, 1.7, 0), (45, 740, 1180, 1.85, 0)], "close: caught", "push")
shot(45, 50, [(45, 480, 1140, 1.6, 0), (50, 500, 1160, 1.75, 0)], "close: given back")
shot(50, 55, [(50, CX, 1090, 1.35, 0), (55, CX, 1120, 1.5, 0)], "three-shot: smiles")
shot(55, 60, [(55, CX, 1000, 1.1, 0), (60, CX, 1020, 1.25, 0, "io")], "finale: balloon sky", "fade")

for tt, kw in st.step_cues(st.walk(0, 30, 40, 940, 700, 8), "grass", .75, .8): film.cue(tt, "step", **kw)
film.bed("wind", 0, 60, .35).bed("hopeful", 40, 60, .3).bed("warm", 45, 60, .25)
film.cue(16, "riser", dur=2, gain=.4).cue(24, "pop").cue(41, "ding", gain=.6) \
    .cue(47, "chime", gain=.5).cue(56, "bell", gain=.5)
for b in (5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55): film.cue(b - .05, "whoosh", gain=.3)

if __name__ == "__main__":
    film.run()
