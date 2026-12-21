"""STYLE 3 prebuilt - THE LOST WALLET. 60 s wordless 9:16 Short, 12 scenes x 5 s.
Hero drops a wallet on a golden street; an elder finds it and hands it back.
Run:  python3 stickman_wallet_demo.py storyboard | stills 3,14,24,38,52 | all --out final.mp4
"""
import sys
from pathlib import Path
SKILL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL / "scripts"))
from techcm import *
from techcm import stick as st
import techcm.core as C

film = Film(preset="shorts", finish="vibrant_stick", fade_in=.6, fade_out=.8)
GY = int(C.H * .79); FY = int(C.H * .82); S = 1.12; RIM = "#FFD49A"
DROP = 13.0

def hero(t):
    w = st.walk(t, .4, 12, 140, 540, 8)
    mood = "happy" if t < 20 else ("shock" if t < 24 else st.mood_at("worried", "happy", seg(t, 38, 42)))
    hands = dict(r="pocket") if t < DROP else (dict(r="cover") if 24 < t < 38 else (dict(r="down") if t > 45 else None))
    return dict(x=w["x"], walk=w if w["moving"] else None, mood=mood, hands=hands, crouch=seg(t, 24, 27) * (1 - seg(t, 35, 38)))

def elder(t):
    w = st.walk(t, 28, 36, 960, 700, 5)
    offer = dict(r="offer") if 36 < t < 45 else None
    return dict(x=w["x"], walk=w if w["moving"] else None, hands=offer, face=-1)

def wallet_xy(t):
    if t < DROP + .4:                                  # slips from pocket to pavement
        u = ease_out(seg(t, DROP, DROP + .4))
        return 600, lerp(GY - 120, GY + 18, u)
    if t < 36: return 600, GY + 18                     # dropped on the pavement
    return elder(t)["x"] - 99, GY - 271                # held out in the elder's hand

def street_world(ctx, t):
    st.street(ctx, t, "golden", wet=True)
    def people(c):
        h, e = hero(t), elder(t)
        st.person(c, h["x"], GY, S, t, "hero", 1, h["mood"], h["hands"], h["walk"], look=(.7, .5) if t > 20 else (0, 0), crouch=h["crouch"], rim=RIM, hold=(lambda cc, x, y: st.wallet(cc, x, y, open_=True)) if t > 45 else None)
        if t > 16: st.person(c, e["x"], GY, S, t, "elder", -1, "happy" if t > 36 else "neutral", e["hands"], e["walk"], look=(-1, .3), rim=RIM, rim_side=-1)
    st.reflect(ctx, people, GY + 6, .16, max_h=240); people(ctx)
    if DROP <= t <= 45:
        wx, wy = wallet_xy(t); st.wallet(ctx, wx, wy, open_=t > 38)
        if 17 < t < 23: st.bubble(ctx, wx + 170, wy - 260, 170, 120, seg(t, 17, 18), draw=lambda c: st.wallet(c, 85, 60, open_=True))

def room_world(ctx, t):
    st.room(ctx, t, night=False, wall="#8A5A70", window_y=560)
    st.lamp(ctx, 170, FY, True, 420)
    st.chair(ctx, 330, FY); st.chair(ctx, 760, FY, flip=True)
    st.person(ctx, 330, FY, S, t, "hero", 1, "happy", dict(r="table"), sit=True, rim="#FFD9A0", hold=lambda c, x, y: st.wallet(c, x, y, open_=True))
    st.person(ctx, 760, FY, S, t, "elder", -1, "happy", dict(r="table"), sit=True, rim="#FFD9A0", rim_side=-1)
    st.table(ctx, 545, FY, 560, 190); st.cup(ctx, 700, FY - 190, t)

def shot(t0, t1, keys, name, world, trans="cut"):
    cam = Cam([(k[0] - t0,) + tuple(k[1:]) for k in keys], hand=4)
    @film.scene(t0, t1, name=name, trans=trans, td=.5)
    def s(ctx, t, S_):
        cam.apply(ctx, t); world(ctx, S_.T)

CX = 540
shot(0, 5, [(0, CX, 980, 1.0, 0), (5, CX, 1000, 1.12, 0)], "wide: golden street", street_world)
shot(5, 10, [(5, 480, 1150, 1.7, 0), (10, 500, 1175, 1.85, 0)], "close: pocket pat", street_world)
shot(10, 15, [(10, 560, 1135, 1.6, 0), (15, 580, 1160, 1.75, 0)], "close: wallet slips", street_world)
shot(15, 20, [(15, 640, 1100, 1.4, 0), (20, 660, 1120, 1.55, 0)], "wide: elder spots it", street_world, "push")
shot(20, 25, [(20, 560, 1150, 1.7, 0), (25, 580, 1175, 1.85, 0)], "close: panic", street_world)
shot(25, 30, [(25, 580, 1170, 1.75, 0), (30, 600, 1195, 1.9, 0)], "close: searching", street_world)
shot(30, 35, [(30, CX, 1080, 1.3, 0), (35, CX, 1110, 1.45, 0)], "wide: elder approaches", street_world)
shot(35, 40, [(35, 640, 1135, 1.6, 0), (40, 660, 1160, 1.75, 0)], "close: handed back", street_world, "push")
shot(40, 45, [(40, 520, 1150, 1.7, 0), (45, 540, 1175, 1.85, 0)], "close: relief", street_world)
shot(45, 50, [(45, CX, 1140, 1.35, 0), (50, CX, 1180, 1.55, 0)], "room: tea thanks", room_world, "fade")
shot(50, 55, [(50, 520, 1210, 1.75, 0), (55, 540, 1230, 1.9, 0)], "close: wallet safe", room_world)
shot(55, 60, [(55, CX, 1000, 1.1, 0), (60, CX, 1020, 1.25, 0, "io")], "finale: walk together", street_world, "fade")

for tt, kw in st.step_cues(st.walk(0, .4, 12, 140, 540, 8), "concrete", .8, .8): film.cue(tt, "step", **kw)
for tt, kw in st.step_cues(st.walk(0, 28, 36, 960, 700, 5), "concrete", .6, .7, pan=.4): film.cue(tt, "step", **kw)
film.bed("street", 0, 45, .45).bed("room", 45, 55, .7).bed("warm", 38, 60, .3).bed("street", 55, 60, .35)
film.cue(DROP, "pop").cue(18, "ding", gain=.45).cue(24, "riser", dur=1.5, gain=.35) \
    .cue(38, "chime", gain=.55).cue(47, "sfx", file="impactplate-light-001", gain=.4).cue(56, "bell", gain=.45)
for b in (5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55): film.cue(b - .05, "whoosh", gain=.3)

if __name__ == "__main__":
    film.run()
