"""STYLE 3 worked example - STICKMAN story: THE UMBRELLA FRIEND. 60 s wordless 9:16 Short,
12 scenes x 5 s. One street world, then one room world; every shot is only a camera.
Copy for a new video: python3 scripts/new_film.py stickman <folder> [demo|balloon|wallet]
Run:  python3 stickman_demo.py storyboard | stills 3,9,18,32,44,56 | all --out final.mp4
"""
import sys
from pathlib import Path
SKILL = Path(__file__).resolve().parent.parent          # new_film.py rewrites this line with the real skill path
sys.path.insert(0, str(SKILL / "scripts"))
from techcm import *
from techcm import stick as st
import techcm.core as C

film = Film(preset="shorts", finish="vibrant_stick", fade_in=.6, fade_out=.8)
GY = int(C.H * .79)          # pavement line in the portrait world (street ground + 60)
FY = int(C.H * .82)          # room floor line
RIM = "#FFD49A"
S = 1.15                     # person scale: reads big on a phone screen

# ---- street world timeline (film time t) ----
def hero(t):
    w = st.walk(t, .4, 6, 130, 460, 7)
    mood = st.mood_at("sad", "neutral", seg(t, 17, 19)) if t < 20 else st.mood_at("shock", "happy", seg(t, 20, 22))
    hold = st.phone if t < 28 else None
    hands = dict(r="phone") if t < 28 else None
    return dict(x=w["x"], walk=w if w["moving"] else None, mood=mood, hands=hands, hold=hold, look=(0, .6) if t < 17 else (.6, -.3))

def friend(t):
    w = st.walk(t, 12, 19, 950, 670, 6)
    hands = dict(r="hold_up") if t > 28 else (dict(r="wave_low") if 19 < t < 27 else None)
    hold = (lambda c, x, y: st.umbrella(c, x, y, t)) if t > 28 else None
    return dict(x=w["x"], walk=w if w["moving"] else None, hands=hands, hold=hold, face=-1)

def street_world(ctx, t):
    st.street(ctx, t, "golden")
    def people(c):
        h, f = hero(t), friend(t)
        st.person(c, h["x"], GY, S, t, "hero", 1, h["mood"], h["hands"], h["walk"], h["look"], rim=RIM, hold=h["hold"])
        if t > 11.8: st.person(c, f["x"], GY, S, t, "friend", f["face"], "happy", f["hands"], f["walk"], rim=RIM, rim_side=-1, hold=f["hold"])
    st.reflect(ctx, people, GY + 6, .18, max_h=260); people(ctx)
    if t < 34: st.rain(ctx, t, max(.25, 1 - seg(t, 26, 34)))

def shot(t0, t1, keys, name, world, trans="cut"):
    cam = Cam([(k[0] - t0,) + tuple(k[1:]) for k in keys], hand=4)
    @film.scene(t0, t1, name=name, trans=trans, td=.5)
    def s(ctx, t, S_):
        cam.apply(ctx, t); world(ctx, S_.T)

CX = 540
shot(0, 5, [(0, CX, 980, 1.0, 0), (5, CX, 1000, 1.12, 0)], "wide: alone in rain", street_world)
shot(5, 10, [(5, 480, 1150, 1.7, 0), (10, 500, 1175, 1.85, 0)], "close: bad news on phone", street_world)
shot(10, 15, [(10, CX, 1000, 1.05, 0), (15, CX, 1020, 1.18, 0, "io")], "wide: friend arrives", street_world)
shot(15, 20, [(15, 620, 1135, 1.6, 0), (20, 640, 1160, 1.75, 0)], "close: he looks up", street_world)
shot(20, 25, [(20, CX, 1100, 1.35, 0), (25, CX, 1130, 1.5, 0)], "two-shot: wave", street_world, "push")
shot(25, 30, [(25, CX, 1110, 1.45, 0), (30, CX, 1140, 1.6, 0)], "two-shot: shared umbrella", street_world)
shot(30, 35, [(30, CX, 1150, 1.7, 0), (35, CX, 1170, 1.85, 0)], "close: rain softens", street_world, "fade")

# ---- room world ----
def room_world(ctx, t):
    st.room(ctx, t, night=True, wall="#4A3560", window_y=560)
    st.lamp(ctx, 170, FY, True, 420)
    st.chair(ctx, 330, FY); st.chair(ctx, 760, FY, flip=True)
    st.person(ctx, 330, FY, S, t, "hero", 1, "happy", dict(r="table"), sit=True, rim="#FFD9A0", hold=lambda c, x, y: st.cup(c, x, y, t))
    st.person(ctx, 760, FY, S, t, "friend", -1, "laugh", dict(r="table"), sit=True, talk=True, rim="#9FE3FF", rim_side=-1)
    st.table(ctx, 545, FY, 560, 190); st.laptop(ctx, 620, FY - 190, t, flip=True)

shot(35, 40, [(35, CX, 1120, 1.25, 0), (40, CX, 1160, 1.45, 0)], "room: warm tea", room_world, "fade")
shot(40, 45, [(40, 680, 1210, 1.8, 0), (45, 700, 1230, 1.95, 0)], "close: laughing", room_world)
shot(45, 50, [(45, 620, 1200, 1.7, 0), (50, 640, 1220, 1.85, 0)], "close: laptop glow", room_world)
shot(50, 55, [(50, CX, 1130, 1.35, 0), (55, CX, 1170, 1.55, 0)], "room: together", room_world)

def dawn_world(ctx, t):
    st.street(ctx, t, "golden", wet=False)
    def people(c):
        st.person(c, 360, GY, S, t, "hero", 1, "happy", dict(r="wave_low") if t > 56 else None, rim=RIM)
        st.person(c, 720, GY, S, t, "friend", -1, "happy", rim=RIM, rim_side=-1)
    st.reflect(ctx, people, GY + 6, .14, max_h=220); people(ctx)

shot(55, 60, [(55, CX, 1000, 1.05, 0), (60, CX, 1020, 1.2, 0, "io")], "finale: morning friends", dawn_world, "fade")

# ---- sound: footsteps come from each walk's own plant times ----
for tt, kw in st.step_cues(st.walk(0, .4, 6, 130, 460, 7), "concrete", .8, .8): film.cue(tt, "step", **kw)
for tt, kw in st.step_cues(st.walk(0, 12, 19, 950, 670, 6), "concrete", .7, .85, pan=.4): film.cue(tt, "step", **kw)
film.bed("rain", 0, 30, .65).bed("street", 0, 35, .45).bed("room", 35, 55, .8) \
    .bed("warm", 20, 60, .3).bed("street", 55, 60, .4)
film.cue(6.2, "blip", gain=.5).cue(15.2, "pop").cue(19.5, "ding", gain=.5) \
    .cue(28.5, "sfx", file="dooropen-1", gain=.4).cue(35.2, "chime", gain=.5) \
    .cue(44, "sfx", file="impactplate-light-001", gain=.45).cue(56, "bell", gain=.45)
for b in (5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55): film.cue(b - .05, "whoosh", gain=.3)

if __name__ == "__main__":
    film.run()
