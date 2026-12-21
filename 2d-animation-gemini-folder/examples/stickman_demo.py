"""STYLE 3 worked example - STICKMAN story. 25 s wordless short in five shots: one world, fixed positions, every shot is
only a camera on that world. Copy for a new video (scripts/new_film.py stickman <folder>).
Run:  python3 stickman_demo.py storyboard | stills 2,7,12 | all --out stickman.mp4
"""
import sys
from pathlib import Path
SKILL = Path(__file__).resolve().parent.parent          # new_film.py rewrites this line with the real skill path
sys.path.insert(0, str(SKILL / "scripts"))
from techcm import *
from techcm import stick as st

film = Film(finish="stick", fade_in=.6, fade_out=.8)
GY = 930                                                 # the ground line every character stands on
RIM = "#FFD49A"

# ---- ONE timeline for the street world. Every shot reads the same functions, so positions always match across cuts.
def hero(t):
    w = st.walk(t, 0.4, 4.6, 260, 1010, 7)
    mood = "sad" if t < 15.2 else ("shock" if t < 16.0 else "happy")
    look = (0, .8) if t < 15.2 else (1, -.2)
    return dict(x=w["x"], walk=w if w["moving"] else None, mood=mood, look=look, hands=dict(r="phone"), hold=st.phone)

def friend(t):
    w = st.walk(t, 9.4, 13.2, 2150, 1400, 6)
    wave = dict(r=(60 + 8 * math.sin(t * 9), -112)) if 13.4 < t < 17 else None
    return dict(x=w["x"], walk=w if w["moving"] else None, mood="happy", hands=wave, face=-1)

def world(ctx, t, rain=1.0):
    st.street(ctx, t, "dusk")
    def people(c):
        h, f = hero(t), friend(t)
        st.person(c, h["x"], GY, 1.0, t, "hero", 1, h["mood"], h["hands"], h["walk"], h["look"], rim=RIM, hold=h["hold"])
        if t > 9.2: st.person(c, f["x"], GY, 1.0, t, "friend", f["face"], f["mood"], f["hands"], f["walk"], rim=RIM, rim_side=-1)
    st.reflect(ctx, people, GY + 6, .2); people(ctx)
    if rain > 0: st.rain(ctx, t, rain)

def shot(t0, t1, keys, name, trans="cut", rain=1.0):
    cam = Cam([(k[0] - t0,) + tuple(k[1:]) for k in keys], hand=4)
    @film.scene(t0, t1, name=name, trans=trans, td=.5)
    def s(ctx, t, S):
        cam.apply(ctx, t); world(ctx, S.T, rain)

shot(0, 5, [(0, 900, 600, 1.0, 0), (5, 960, 620, 1.12, 0)], "wide: he walks in")
shot(5, 9.2, [(5, 1060, 700, 2.1, 0), (9.2, 1080, 690, 2.3, 0)], "close: the phone")
shot(9.2, 13.6, [(9.2, 1400, 640, 1.15, 0), (13.6, 1250, 640, 1.3, 0, "io")], "wide: friend arrives")
shot(13.6, 19.5, [(13.6, 1200, 690, 1.7, 0), (19.5, 1210, 680, 1.95, 0)], "two-shot: he looks up", rain=.4)

# ---- a second world: the room. New set, same rig and palette.
rcam = Cam([(0, 960, 560, 1.05, 0), (5.5, 960, 580, 1.2, 0, "io")], hand=3)
@film.scene(19.5, 25, name="room: together", trans="fade", td=.8)
def roomshot(ctx, t, S):
    rcam.apply(ctx, t); st.room(ctx, t, night=True); st.lamp(ctx, 420, 840, True)
    st.chair(ctx, 700, 900); st.chair(ctx, 1240, 900, flip=True)
    st.person(ctx, 700, 900, 1.0, t, "hero", 1, "happy", dict(r="table"), sit=True, rim="#FFD9A0", hold=lambda c, x, y: st.cup(c, x, y, t))
    st.person(ctx, 1240, 900, 1.0, t, "friend", -1, "happy", dict(r="table"), sit=True, rim="#9FE3FF", rim_side=-1)
    st.table(ctx, 970, 900, 520, 170); st.laptop(ctx, 1080, 730, t, flip=True)

# ---- sound: footsteps come from the walk's own plant times, so they can never drift from the picture.
film.bed("rain", 0, 19.5, .7).bed("street", 0, 19.5, .5).bed("room", 19.5, 25, .9).bed("warm", 14.5, 25, .35)
for i, p in enumerate(st.walk(0, 0.4, 4.6, 260, 1010, 7)["plants"]): film.cue(p - .03, "step", surface="concrete", i=i, gain=.8, pitch=.8)
for i, p in enumerate(st.walk(0, 9.4, 13.2, 2150, 1400, 6)["plants"]): film.cue(p - .03, "step", surface="concrete", i=i + 2, gain=.7, pitch=.85, pan=.4)
film.cue(5.0, "whoosh", gain=.4).cue(6.2, "blip", gain=.5).cue(13.6, "swish").cue(15.2, "pop").cue(19.4, "whoosh", dur=.8, gain=.5).cue(21.5, "sfx", file="impactplate-light-001", gain=.5)

if __name__ == "__main__":
    film.run()
