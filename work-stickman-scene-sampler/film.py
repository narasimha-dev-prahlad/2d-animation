"""STYLE 3 20 s showcase sampler - 4 beats x 5 s: desk typing, living-room walk-by,
smooth umbrella open in the rain, close-up lip-synced talk.
Optional voice.mp3 + lipsync.json in this folder drive the last beat's mouth.
Run:  python3 stickman_scene_sampler.py storyboard | stills 2.5,7.5,12.5,17.5 | all --out final.mp4
"""
import sys
from pathlib import Path
SKILL = Path(r"/home/lnp/PROJECTS/2d-animation")
sys.path.insert(0, str(SKILL / "scripts"))
from techcm import *
from techcm import stick as st, stick_scenes as sc
from techcm.lipsync import LipSync
import techcm.core as C

HERE = Path(__file__).resolve().parent
film = Film(preset="shorts", finish="vibrant_stick", fade_in=.5, fade_out=.6)
GY = sc.GY(); FY = sc.FY(); S = sc.S; CX = 540
LS = LipSync.load(HERE / "lipsync.json") if (HERE / "lipsync.json").exists() else None
if (HERE / "voice.mp3").exists(): film.voice(str(HERE / "voice.mp3"), at=15.0)

# ---- beat 1: study desk, typing on monitor ----
def desk_world(ctx, T):
    sc.draw("study_desk", ctx, T, night=True)
    st.person(ctx, 380, FY, S, T, "hero", 1, "happy", **sc.act_typing(T), rim=sc.info("study_desk")["rim"])

# ---- beat 2: living room, friend reads while hero walks past ----
def living_world(ctx, T):
    sc.draw("living_room", ctx, T, night=False)
    w = st.walk(T, 5.1, 9.8, 940, 220, 8)
    def people(c):
        st.person(c, 360, FY, S, T, "woman", 1, "happy", **sc.act_read(T), rim=sc.info("living_room")["rim"])
        st.person(c, w["x"], FY + 40, 1.2, T, "hero", -1, "happy", None, w if w["moving"] else None, (0, 0), rim=sc.info("living_room")["rim"])
    people(ctx)

# ---- beat 3: golden rain street, umbrella raises and opens smoothly ----
def street_world(ctx, T):
    st.street(ctx, T, "golden")
    raise_u = ease_io(seg(T, 10.7, 12.0))
    open_u = ease_io(seg(T, 11.3, 12.7))
    def people(c):
        st.person(c, 460, GY, S, T, "hero", 1, st.mood_at("sad", "happy", seg(T, 12.4, 13.2)), None, look=(.6, -.2), rim="#FFD49A")
        st.person(c, 670, GY, S, T, "friend", -1, "happy", dict(r=st.hand_pose((70, 60), "hold_up", raise_u)),
                  rim="#FFD49A", rim_side=-1, hold=lambda cc, x, y: st.umbrella(cc, x, y, T, c="#2FA7A0", tilt=-.12 + .03 * math.sin(T * 2.2), open_u=open_u))
    st.reflect(ctx, people, GY + 6, .16, max_h=240); people(ctx)
    st.rain(ctx, T, max(.25, .9 * seg(T, 10.2, 11.2)))

# ---- beat 4: study desk two-shot, close-up lip-synced talk ----
def talk_world(ctx, T):
    sc.draw("study_desk", ctx, T, night=True)
    m = LS.at(T - 15.0) if (LS and T - 15.0 < LS.duration) else (0.0 if LS else None)
    st.person(ctx, 380, FY, S, T, "hero", 1, "happy", **sc.act_talk(T, mouth=m), sit=True, talk=(LS is None), rim=sc.info("study_desk")["rim"])
    st.person(ctx, 760, FY, S, T, "friend", -1, "happy", **sc.act_listen(T), rim=sc.info("study_desk")["rim"], rim_side=-1)

def shot(t0, t1, keys, name, world, trans="cut"):
    cam = Cam([(k[0] - t0,) + tuple(k[1:]) for k in keys], hand=3)
    @film.scene(t0, t1, name=name, trans=trans, td=.45)
    def s(ctx, t, S_):
        cam.apply(ctx, t); world(ctx, S_.T)

shot(0, 5, [(0, 480, 1160, 1.4, 0), (5, 500, 1180, 1.55, 0, "io")], "desk: typing", desk_world)
shot(5, 10, [(5, CX, 1120, 1.25, 0), (10, CX, 1160, 1.45, 0, "io")], "living: walk-by", living_world, "push")
shot(10, 15, [(10, CX, 1120, 1.45, 0), (15, CX, 1160, 1.65, 0, "io")], "street: umbrella opens", street_world, "fade")
shot(15, 20, [(15, 500, 1190, 1.55, 0), (20, 520, 1210, 1.7, 0, "io")], "close: lip sync", talk_world, "fade")

film.bed("room", 0, 10, .55).bed("warm", 0, 20, .25).bed("street", 10, 15, .45).bed("rain", 10, 15, .6).bed("room", 15, 20, .6)
film.cue(.8, "keys", n=10, gain=.4).cue(1.8, "keys", n=8, gain=.35).cue(3.0, "keys", n=12, gain=.4)
for tt, kw in st.step_cues(st.walk(0, 5.1, 9.8, 940, 220, 8), "wood", .7, .85): film.cue(tt, "step", **kw)
film.cue(10.7, "whoosh", gain=.35).cue(12.7, "pop", gain=.4).cue(15.2, "chime", gain=.45)
for b in (4.95, 9.95, 14.95): film.cue(b, "whoosh", gain=.3)

if __name__ == "__main__":
    film.run()
