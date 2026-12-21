"""STYLE 1 worked example - 2D WATER. A 26 s sample that uses all five visual modes once.
Copy this file for a new video (scripts/new_film.py water <folder>), replace the scenes, keep the structure.
Run:  python3 water_demo.py storyboard | stills 2,7,11 | all --out water.mp4
"""
import sys
from pathlib import Path
SKILL = Path(__file__).resolve().parent.parent          # new_film.py rewrites this line with the real skill path
sys.path.insert(0, str(SKILL / "scripts"))
from techcm import *
from techcm import water as wt

film = Film(finish="water", fade_in=.6, fade_out=.8)
SURF = 190

# ---- Mode 1: cross-section. One world, one slow camera, everything breathing.
cam1 = Cam([(0, 960, 500, 1.0, 0), (5.5, 1010, 560, 1.16, 0, "io")], hand=7)
@film.scene(0, 5.5, name="cross-section")
def s1(ctx, t, S):
    cam1.apply(ctx, t, .25); wt.ocean(ctx, t, SURF, "polar", cam_x=t * 20, sun=(1500, 70)); ctx.identity_matrix()
    cam1.apply(ctx, t, .6); wt.ice(ctx, t, SURF, cam_x=t * 12); wt.particles(ctx, t, 60, cam_x=t * 30, top=SURF); ctx.identity_matrix()
    cam1.apply(ctx, t)
    sx = kf(t, [(0, 2250), (4.2, 1330, "out"), (5.5, 1290)])                      # the seal glides in and slows: ease OUT
    wt.creature(ctx, "seal", sx, 640 + 14 * math.sin(t * 1.1), 1.1, t, flip=True, jaw=.5 * smooth(seg(t, 3.6, 4.6)), speed=3.2 - 1.4 * seg(t, 3, 5))
    mx, my = wt.diver(ctx, 620, kf(t, [(0, 430), (5.5, 560)]), t, 1.0)
    wt.bubbles(ctx, mx, my, t, .4, seed=1); wt.bubbles(ctx, mx, my, t, 2.6, seed=2); wt.bubbles(ctx, mx, my, t, 4.4, seed=3)
    ctx.identity_matrix(); wt.caustics(ctx, t, SURF, SURF + 260, .07)

# ---- Mode 2: top-down. The shadow is drawn soft (deep) and passes under the swimmer.
@film.scene(5.5, 9.5, name="top-down", trans="fade", td=.6)
def s2(ctx, t, S):
    wt.ocean_top(ctx, t)
    px = kf(t, [(0, -500), (4, 2300, "io")])
    soft(ctx, lambda c: wt.creature(c, "seal", px, 620 + 40 * math.sin(t * .8), 1.5, t, angle=180 + 4 * math.sin(t), mode="top", a=.75), blur=2)
    wt.swimmer_top(ctx, 960, 520, t, 1.0, heading=-8)

# ---- Mode 3: size comparison. Familiar object in amber wireframe, live dimension bar.
@film.scene(9.5, 14.5, name="size compare", trans="whip", td=.45)
def s3(ctx, t, S):
    wt.ocean(ctx, t, -1, "deep"); wt.particles(ctx, t, 50)
    wt.creature(ctx, "seal", 960, 400 + 8 * math.sin(t * 1.3), 1.9, t, speed=2.2, amp=.5)
    L = 3.85 / 3.8 * 950                                                          # car length in px at the seal's scale
    wt.wireframe(ctx, "car", 960 - L / 2, 850, L, seg(t, .6, 2.4), t)
    wt.dim_bar(ctx, 485, 1435, 900, "~3.8 M LONG  *  UP TO 500 KG", seg(t, 2.2, 3.6))
    text(ctx, typed("MARUTI SWIFT JITNA LAMBA", seg(t, 2.6, 3.8)), 960, 120, 62, "#ffffff", "cond", True, align="center", track=.06, shadow=("#000", 0, 4, .5))

# ---- Mode 4: blueprint HUD. Line-art subject, callouts, counter, stamp.
@film.scene(14.5, 20.5, name="blueprint HUD", trans="dip", td=.5)
def s4(ctx, t, S):
    wt.hud_bg(ctx, t, "BITE ANATOMY", "SPECIMEN 01 / LEOPARD SEAL", seg(t, .2, 1.4))
    P = wt.creature(ctx, "seal", 860, 560, 1.7, t, jaw=.75, speed=1.2, amp=.25, mode="blueprint")
    def W_(xn, yf):
        x, y = P(xn, yf); return 860 + x * 1.7, 560 + y * 1.7
    wt.callout(ctx, W_(.46, .5), (1330, 330), "CANINE TEETH", "UP TO 2.5 CM", seg(t, 1.2, 2.4))
    wt.callout(ctx, W_(.16, .9), (430, 850), "FRONT FLIPPER", "STEERING + POWER", seg(t, 2.0, 3.2), side=-1)
    wt.reticle(ctx, *W_(.42, .34), 60, t, seg(t, 2.6, 3.6), label="TARGET LOCK")
    wt.counter(ctx, 1330, 620, 420, 250, "TOP SPEED", 0, 37, seg(t, 3.0, 4.6), unit="KM / H", fmt="{:.0f}")
    wt.stamp(ctx, 520, 360, "SACH", t, 4.7, c=wt.AMBER)

# ---- Mode 5: journal card. Text writes on; one phrase gets the crimson underline.
@film.scene(20.5, 26, name="journal", trans="fade", td=.7)
def s5(ctx, t, S):
    wt.journal(ctx, t, ["Usne mujh par hamla nahi kiya.", "Woh baar baar ek penguin laati rahi...", "jaise mujhe khilana chahti ho."],
               seg(t, .6, 3.8), date="Antarctica, 2006", title="Field Notes", underline=(2, "khilana chahti ho"), ink_u=seg(t, 3.9, 4.6))

# ---- sound: every visible event gets a cue on the same clock. No music in this style by default.
film.bed("underwater", 0, 14.5, .9).bed("surface", 5.5, 9.5, .5).bed("room", 20.5, 26, .8)
film.cue(.4, "bubbles").cue(2.6, "bubbles").cue(4.4, "bubbles").cue(3.4, "whoosh", dur=1.2, lo=120, hi=900, gain=.7)
film.cue(5.4, "whoosh").cue(7.0, "boom", weight=.5).cue(9.4, "whoosh")
film.cue(10.1, "data", dur=1.6).cue(11.8, "blip").cue(12.1, "keys", n=22)
film.cue(14.5, "impact", weight=.6).cue(14.8, "keys", n=12).cue(15.7, "blip").cue(16.5, "blip").cue(17.1, "lock").cue(17.6, "data", dur=1.4).cue(19.2, "stamp")
film.cue(20.5, "paper").cue(21.2, "scratch", dur=3.0, gain=.25).cue(24.4, "scratch", dur=.6, gain=.5)

if __name__ == "__main__":
    film.run()
