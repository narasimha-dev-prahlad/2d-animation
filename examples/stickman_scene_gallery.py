"""STYLE 3 scene kit gallery - 30 s tour of all 10 prebuilt sets, 3 s each.
Run:  python3 stickman_scene_gallery.py storyboard | stills 1.5,4.5,7.5 | all --out gallery.mp4
"""
import sys
from pathlib import Path
SKILL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL / "scripts"))
from techcm import *
from techcm import stick as st, stick_scenes as sc
import techcm.core as C

film = Film(preset="shorts", finish="vibrant_stick", fade_in=.5, fade_out=.8)
GY = sc.GY(); FY = sc.FY(); S = sc.S

def actors(name, t):
    if name == "bedroom": return [(540, FY, "hero", 1, "happy", dict(r="wave_low"), False)]
    if name == "study_desk": return [(380, FY, "hero", 1, "happy", sc.act_typing(t), True)]
    if name == "kitchen": return [(330, FY, "friend", 1, "happy", sc.act_cook(t), False)]
    if name == "living_room": return [(360, FY, "woman", 1, "happy", sc.act_read(t), True), (820, FY, "hero", -1, "happy", dict(r="offer"), False)]
    if name == "cafe": return [(300, FY, "hero", 1, "happy", sc.act_listen(t), True), (700, FY, "woman", -1, "happy", sc.act_talk(t, .3), True)]
    if name == "office_cubicle": return [(430, FY, "stranger", 1, "happy", sc.act_typing(t), True)]
    if name == "classroom": return [(840, FY, "woman", -1, "happy", dict(r="reach"), False), (300, FY, "kid", 1, "happy", sc.act_listen(t), True), (620, FY, "kid", 1, "happy", sc.act_listen(t), True)]
    if name == "bus_stop": return [(540, GY, "hero", 1, "neutral", sc.act_look_around(t), False)]
    if name == "rooftop": return [(540, GY, "hero", 1, "neutral", sc.act_look_around(t), False)]
    if name == "market_stall": return [(420, GY, "stranger", 1, "happy", dict(r="offer"), False), (760, GY, "woman", -1, "happy", dict(r="wave_low"), False)]
    return []

PLAN = [
    ("bedroom", dict(night=True)), ("study_desk", dict(night=True)), ("kitchen", dict(night=False)),
    ("living_room", dict(night=False)), ("cafe", dict(night=True)), ("office_cubicle", dict(night=False)),
    ("classroom", dict(night=False)), ("bus_stop", dict(time="golden")), ("rooftop", dict(time="dusk")),
    ("market_stall", dict(time="festival")),
]

def shot(i, name, kw):
    t0, t1 = i * 3.0, (i + 1) * 3.0
    interior = sc.info(name)["kind"] == "interior"
    cam = Cam([(0, 540, 1120 if interior else 1080, 1.15 if interior else 1.05, 0),
               (3, 540, 1160 if interior else 1110, 1.32 if interior else 1.22, 0, "io")], hand=3)
    @film.scene(t0, t1, name=f"{i + 1}: {name}", trans="cut" if i == 0 else "push", td=.45)
    def s(ctx, t, S_):
        cam.apply(ctx, t); sc.draw(name, ctx, S_.T, **kw)
        for x, y, ch, face, mood, act, sit in actors(name, S_.T):
            is_kw = isinstance(act, dict) and any(k in act for k in ("hands", "look", "mood", "sit", "mouth", "crouch"))
            kwp = dict(act) if is_kw else (dict(hands=act) if act else {})
            hands = kwp.pop("hands", None); moodv = kwp.pop("mood", mood); walkv = kwp.pop("walk", None)
            lookv = kwp.pop("look", (0, 0)); sitv = kwp.pop("sit", sit); mouthv = kwp.pop("mouth", None); kwp.pop("x", None)
            st.person(ctx, x, y, S, S_.T, ch, face, moodv, hands, walkv, lookv, sit=sitv, rim=sc.info(name)["rim"], mouth=mouthv, **kwp)

for i, (name, kw) in enumerate(PLAN):
    shot(i, name, kw)

film.bed("room", 0, 30, .5).bed("warm", 0, 30, .25).bed("wind", 21, 27, .25)
for i in range(1, 10): film.cue(i * 3.0 - .05, "whoosh", gain=.3)
film.cue(21.2, "chime", gain=.35).cue(24.2, "blip", gain=.35).cue(27.2, "ding", gain=.35)

if __name__ == "__main__":
    film.run()
