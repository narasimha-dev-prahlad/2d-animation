"""Prebuilt stickman sets and actions for varied 2D scenes.

  from techcm import stick_scenes as sc
  sc.draw("study_desk", ctx, t, night=True)
  a = sc.act_typing(t); st.person(ctx, 380, FY, 1.12, t, "hero", 1, **a)
  info = sc.info("study_desk")   # ground, anchors, rim, beds

All coordinates derive from the live canvas (st.W, st.H); build Film(preset="shorts") first.
"""
import math
from . import stick as st
from .core import *

S = 1.12
CX = 540


def GY(): return int(st.H * .79)
def FY(): return int(st.H * .82)


# ---------------------------------------------------------------- shared props
def monitor(ctx, x, base_y, t, mode="code", w=300, h=190, c="#9FE3FF"):
    ctx.rectangle(x - 12, base_y - 60, 24, 60); fs(ctx, "#2A2D3A", st.OUT, 3)
    rrect(ctx, x - 60, base_y - 14, 120, 14, 6); fs(ctx, "#2A2D3A", st.OUT, 3)
    sy = base_y - 70 - h
    rrect(ctx, x - w / 2, sy, w, h, 12); fs(ctx, "#20222B", st.OUT, 4)
    rrect(ctx, x - w / 2 + 12, sy + 12, w - 24, h - 24, 6); fill(ctx, "#0E1A2A")
    if mode == "code":
        cols = ("#7CE38B", "#FFD27D", "#7FD6FF", "#FF8FB1")
        for i in range(6):
            ww = (w - 70) * (.35 + .1 * ((i * 37) % 5) / 4); xx = x - w / 2 + 24 + (i % 3) * 14; yy = sy + 30 + i * 22
            rrect(ctx, xx, yy, ww, 9, 4); fill(ctx, cols[i % 4], .85)
        if int(t * 2) % 2 == 0: ctx.rectangle(x - w / 2 + 30, sy + 30 + 6 * 22, 14, 9); fill(ctx, "#FFFFFF", .9)
    elif mode == "chart":
        for i, bh in enumerate((45, 80, 60, 110, 130)):
            rrect(ctx, x - w / 2 + 36 + i * 42, sy + h - 30 - bh, 26, bh, 4); fill(ctx, ("#3FA7A0", "#E0A938", "#E8735A", "#8D6A9F", "#7FD6FF")[i], .9)
        ctx.move_to(x - w / 2 + 30, sy + h - 34); ctx.line_to(x + w / 2 - 30, sy + h - 34); stroke(ctx, "#FFFFFF", 3, .5)
    elif mode == "call":
        ell(ctx, x, sy + 70, 34, 34); fs(ctx, "#F3E3C8", st.OUT, 3)
        ell(ctx, x - 11, sy + 66, 5, 5); fill(ctx, st.OUT); ell(ctx, x + 11, sy + 66, 5, 5); fill(ctx, st.OUT)
        ctx.move_to(x - 12, sy + 84); ctx.curve_to(x - 4, sy + 92, x + 4, sy + 92, x + 12, sy + 84); stroke(ctx, st.OUT, 4)
        rrect(ctx, x - 50, sy + h - 42, 100, 24, 12); fill(ctx, "#3FA7A0", .9)
    else:
        ctx.rectangle(x - w / 2 + 12, sy + 12, w - 24, h - 24); fill(ctx, "#101018")
        ell(ctx, x + w / 2 - 28, sy + h - 28, 5, 5); fill(ctx, "#E8735A", .9)
    st.screen_glow(ctx, x, sy + h / 2, w * .9, c, .25, t)


def keyboard(ctx, x, y, w=220):
    poly(ctx, [(x - w / 2, y), (x - w / 2 + 18, y - 24), (x + w / 2 - 18, y - 24), (x + w / 2, y)]); fs(ctx, "#C9CCD6", st.OUT, 3)
    for i in range(1, 6):
        ctx.move_to(x - w / 2 + i * w / 6, y); ctx.line_to(x - w / 2 + 18 + i * (w - 36) / 6, y - 24); stroke(ctx, st.OUT, 2, .35)


def steam(ctx, x, y, t, n=3):
    for i in range(n):
        pts = [(x + (i - 1) * 14 + 8 * math.sin(t * 2 + k * .9 + i), y - k * 16) for k in range(5)]
        poly(ctx, spline_pts(pts, 4), False); stroke(ctx, "#FFFFFF", 3, .35)


def pot(ctx, x, y, t):
    rrect(ctx, x - 62, y - 70, 124, 70, 12); fs(ctx, "#8A8A9A", st.OUT, 4)
    ctx.rectangle(x - 72, y - 78, 144, 12); fill(ctx, "#B0B0C0")
    ctx.move_to(x - 62, y - 58); ctx.line_to(x - 100, y - 58); stroke(ctx, st.OUT, 6)
    ctx.move_to(x + 62, y - 58); ctx.line_to(x + 100, y - 58); stroke(ctx, st.OUT, 6)
    for i in range(2): ell(ctx, x - 22 + i * 44, y - 82 - 4 * math.sin(t * 4 + i), 7, 7); fill(ctx, "#FFD98A", .9)


def pendant(ctx, x, top, drop, t=0.0, c="#FFD9A0", on=True):
    ctx.move_to(x, top); ctx.line_to(x, top + drop); stroke(ctx, st.OUT, 5)
    yy = top + drop
    poly(ctx, [(x - 44, yy), (x + 44, yy), (x + 70, yy + 70), (x - 70, yy + 70)]); fs(ctx, "#F2D9A0" if on else "#6B6470", st.OUT, 4)
    if on:
        ell(ctx, x, yy + 70, 68, 10); fill(ctx, "#FFF4CC", .75)
        glow(ctx, x, yy + 80, 300, c, .4 + .05 * math.sin(t * 5 + x * .01))


def shelf(ctx, x, y, w, t=0):
    ctx.rectangle(x - w / 2, y, w, 14); fill(ctx, "#5A4636")
    cols = ("#E8735A", "#3FA7A0", "#E0A938", "#8D6A9F", "#35607E")
    for i in range(5):
        bw = 24 + (i * 11) % 18; bh = 70 + (i * 23) % 45
        rrect(ctx, x - w / 2 + 16 + i * 48, y - bh, bw, bh, 4); fs(ctx, cols[i % 5], st.OUT, 3)


def plant(ctx, x, y, s=1.0, c="#4E8A4E"):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    poly(ctx, [(-34, 0), (34, 0), (24, -58), (-24, -58)]); fs(ctx, "#B8643A", st.OUT, 4)
    for ang in (0, -.6, .6, -.28, .28):
        ctx.save(); ctx.translate(0, -58); ctx.rotate(ang)
        ctx.move_to(0, 0); ctx.line_to(0, -95); stroke(ctx, st.OUT, 12); ctx.move_to(0, 0); ctx.line_to(0, -95); stroke(ctx, c, 7)
        ell(ctx, 0, -105, 24, 40); fs(ctx, shade(c, .08), st.OUT, 4)
        ctx.restore()
    ctx.restore()


def sofa(ctx, x, y, c="#8A4A5A"):
    rrect(ctx, x - 200, y - 120, 400, 120, 16); fs(ctx, c, st.OUT, 5)
    rrect(ctx, x - 210, y - 270, 420, 170, 24); fs(ctx, shade(c, .08), st.OUT, 5)
    for sx in (x - 200, x + 200): rrect(ctx, sx - 28, y - 200, 56, 190, 18); fs(ctx, shade(c, -.12), st.OUT, 5)
    for i in range(2): rrect(ctx, x - 160 + i * 165, y - 125, 155, 55, 14); fs(ctx, shade(c, .18), st.OUT, 4)


def fridge(ctx, x, y, c="#C9D4E0"):
    rrect(ctx, x - 95, y - 560, 190, 560, 14); fs(ctx, c, st.OUT, 5)
    ctx.move_to(x - 95, y - 360); ctx.line_to(x + 95, y - 360); stroke(ctx, st.OUT, 4)
    for dy in (-420, -300): rrect(ctx, x + 55, y + dy, 12, 70, 6); fill(ctx, "#8A94A0")
    rrect(ctx, x - 55, y - 520, 44, 40, 6); fill(ctx, "#E8735A", .9)
    rrect(ctx, x - 10, y - 500, 40, 34, 6); fill(ctx, "#E0A938", .9)


def clock(ctx, x, y, r, t):
    ell(ctx, x, y, r, r); fs(ctx, "#F4F1E8", st.OUT, 4)
    ctx.move_to(x, y); ctx.line_to(x, y - r * .6); stroke(ctx, st.OUT, 4)
    ang = t * .5; ctx.move_to(x, y); ctx.line_to(x + math.cos(ang) * r * .45, y + math.sin(ang) * r * .45); stroke(ctx, "#C93B2B", 3)


def rug(ctx, x, y, w, h, c="#C9962B"):
    ell(ctx, x, y, w / 2, h / 2); fill(ctx, c, .32)


def tv(ctx, x, y, t):
    rrect(ctx, x - 150, y - 150, 300, 150, 10); fs(ctx, "#4A3A5A", st.OUT, 4)
    rrect(ctx, x - 120, y - 430, 240, 170, 14); fs(ctx, "#1D1A2B", st.OUT, 5)
    rrect(ctx, x - 108, y - 418, 216, 146, 8); fill(ctx, "#9FE3FF", .85)
    for i in range(3): rrect(ctx, x - 90, y - 390 + i * 34, 140 - i * 24, 12, 5); fill(ctx, "#2B4A6A", .65)
    st.screen_glow(ctx, x, y - 345, 260, "#9FE3FF", .22, t)


# ---------------------------------------------------------------- 10 prebuilt sets
def bedroom(ctx, t, night=False):
    fy = FY(); st.room(ctx, t, night=night, wall="#3D3158" if night else "#C08A8A", floor_y=fy, window_y=420)
    rug(ctx, 540, fy + 36, 660, 110, "#7A4A8A")
    st.bed(ctx, 300, fy, 560)
    rrect(ctx, 620, fy - 120, 150, 120, 8); fs(ctx, "#5A4030", st.OUT, 4)
    st.lamp(ctx, 695, fy - 120, True, 190)
    rrect(ctx, 840, fy - 520, 210, 520, 10); fs(ctx, "#6B4A3A", st.OUT, 4)
    ctx.move_to(945, fy - 500); ctx.line_to(945, fy - 20); stroke(ctx, st.OUT, 4)
    ell(ctx, 930, fy - 260, 6, 6); fill(ctx, "#E0A938"); ell(ctx, 960, fy - 260, 6, 6); fill(ctx, "#E0A938")


def study_desk(ctx, t, night=True):
    fy = FY(); st.room(ctx, t, night=night, wall="#4A3560" if night else "#8A6A8A", floor_y=fy, window_y=560)
    shelf(ctx, 180, fy - 640, 260, t)
    st.table(ctx, 560, fy, 760, 180)
    monitor(ctx, 600, fy - 180, t, mode="code")
    keyboard(ctx, 520, fy - 180, 230)
    ell(ctx, 690, fy - 190, 18, 12); fs(ctx, "#D9D4E8", st.OUT, 3)
    st.chair(ctx, 380, fy)
    st.lamp(ctx, 900, fy, True, 300)
    plant(ctx, 120, fy, .9)


def kitchen(ctx, t, night=False):
    fy = FY(); st.room(ctx, t, night=night, wall="#8A6A4A" if not night else "#3A3350", floor_y=fy, window_y=480)
    rrect(ctx, 40, fy - 190, 700, 190, 6); fs(ctx, "#5A4636", st.OUT, 4)
    ctx.rectangle(40, fy - 200, 700, 18); fs(ctx, "#C9962B", st.OUT, 4)
    for dx in (210, 380, 550): ctx.move_to(dx, fy - 180); ctx.line_to(dx, fy - 10); stroke(ctx, st.OUT, 3, .5)
    pot(ctx, 430, fy - 200, t); steam(ctx, 430, fy - 300, t)
    rrect(ctx, 560, fy - 212, 150, 16, 6); fill(ctx, "#9FB0C0")
    ctx.rectangle(100, fy - 700, 380, 14); fill(ctx, "#5A4636")
    for i, c in enumerate(("#E8735A", "#3FA7A0", "#E0A938", "#8D6A9F")):
        rrect(ctx, 120 + i * 80, fy - 760, 52, 60, 8); fs(ctx, c, st.OUT, 3)
    fridge(ctx, 870, fy)
    pendant(ctx, 430, 0, fy - 980, t)


def living_room(ctx, t, night=False):
    fy = FY(); st.room(ctx, t, night=night, wall="#7A4A5A" if not night else "#342A50", floor_y=fy, window_y=480)
    rug(ctx, 540, fy + 36, 720, 120, "#C9962B")
    sofa(ctx, 360, fy)
    tv(ctx, 860, fy, t)
    st.table(ctx, 600, fy, 300, 110)
    st.cup(ctx, 600, fy - 118, t)
    st.lamp(ctx, 80, fy, True, 320)
    plant(ctx, 980, fy, .8)


def cafe(ctx, t, night=False):
    fy = FY(); st.room(ctx, t, night=night, wall="#5A3F5A" if not night else "#332848", floor_y=fy, window=False)
    rrect(ctx, 0, fy - 180, 220, 180, 0); fs(ctx, "#4A3524", st.OUT, 4)
    ctx.rectangle(0, fy - 195, 230, 20); fs(ctx, "#C9962B", st.OUT, 4)
    rrect(ctx, 50, fy - 300, 120, 110, 8); fs(ctx, "#8A8A9A", st.OUT, 4)
    st.cup(ctx, 150, fy - 250, t)
    for x, fx in ((420, 300), (820, 700)):
        st.table(ctx, x, fy, 260, 130); st.chair(ctx, fx, fy); st.chair(ctx, x + 130, fy, flip=True); st.cup(ctx, x, fy - 138, t)
    pendant(ctx, 420, 0, fy - 1020, t); pendant(ctx, 820, 0, fy - 1020, t)
    rrect(ctx, 250, fy - 1050, 330, 150, 10); fs(ctx, "#2B2438", st.OUT, 4)
    text(ctx, "CAFE", 415, fy - 962, 60, "#FBD49B", "display", align="center", track=.1)


def office_cubicle(ctx, t, night=False):
    fy = FY(); st.room(ctx, t, night=night, wall="#3F4A6A" if night else "#8A94B0", floor_y=fy, window_y=560)
    for px in (60, 900): rrect(ctx, px, fy - 760, 120, 760, 8); fs(ctx, "#4A5A7A", st.OUT, 4)
    st.table(ctx, 540, fy, 700, 180)
    monitor(ctx, 560, fy - 180, t, mode="chart")
    keyboard(ctx, 480, fy - 180, 220)
    st.chair(ctx, 430, fy)
    plant(ctx, 830, fy - 180, .45)
    st.cup(ctx, 740, fy - 190, t)
    clock(ctx, 540, fy - 900, 55, t)


def classroom(ctx, t, night=False):
    fy = FY(); st.room(ctx, t, night=night, wall="#C8B890" if not night else "#3A3550", floor_y=fy, window_y=430)
    rrect(ctx, 70, 480, 620, 380, 10); fs(ctx, "#2F4A3A", st.OUT, 6)
    ctx.rectangle(84, 494, 592, 352); fill(ctx, "#2F4A3A")
    text(ctx, "A + B = C", 140, 640, 64, "#F4F1E8", "hand")
    ctx.move_to(140, 700); ctx.line_to(560, 700); stroke(ctx, "#F4F1E8", 5, .8)
    text(ctx, "1 2 3", 140, 790, 56, "#F4F1E8", "hand", a=.8)
    st.table(ctx, 840, fy, 300, 160)
    for sx in (300, 620):
        st.table(ctx, sx, fy, 240, 120); st.chair(ctx, sx, fy)
    clock(ctx, 860, 380, 46, t)


def bus_stop(ctx, t, time="golden"):
    gy = GY(); st.street(ctx, t, time, wet=False)
    for px in (200, 800):
        ctx.move_to(px, gy); ctx.line_to(px, gy - 430); stroke(ctx, st.OUT, 12)
        ctx.move_to(px, gy); ctx.line_to(px, gy - 430); stroke(ctx, "#5A6A8A", 7)
    rrect(ctx, 150, gy - 470, 700, 50, 8); fs(ctx, "#3FA7A0", st.OUT, 5)
    rrect(ctx, 190, gy - 410, 620, 24, 6); fill(ctx, "#2B3448", .9)
    ctx.move_to(900, gy); ctx.line_to(900, gy - 360); stroke(ctx, st.OUT, 10)
    rrect(ctx, 840, gy - 420, 120, 90, 12); fs(ctx, "#E0A938", st.OUT, 4)
    text(ctx, "BUS", 900, gy - 365, 38, "#1A1622", "cond", align="center", track=.08)
    st.bench(ctx, 330, gy + 20, 320)


def rooftop(ctx, t, time="dusk"):
    gy = GY(); st.sky(ctx, t, time, horizon=gy - 100)
    r = rng(41); x = -40
    while x < st.W + 80:
        bw = r.uniform(110, 190); bh = r.uniform(180, 460)
        ctx.rectangle(x, gy - 220 - bh, bw, bh); fill(ctx, mix(st.SKY[time][1], "#14111F", .72))
        for wy in range(int(gy - 220 - bh + 30), int(gy - 240), 52):
            for wx in range(int(x + 18), int(x + bw - 20), 42):
                if r.random() < .35: ctx.rectangle(wx, wy, 18, 22); fill(ctx, "#FFD08A", .85)
                else: r.random()
        x += bw + r.uniform(10, 40)
    ctx.rectangle(0, gy - 220, st.W, 220); fill(ctx, "#4A4560")
    ctx.rectangle(0, gy - 220, st.W, 16); fill(ctx, "#6A6580")
    ctx.rectangle(0, gy, st.W, st.H - gy); fill(ctx, "#3A3550")
    rrect(ctx, 60, gy - 520, 180, 520, 8); fs(ctx, "#3A2F48", st.OUT, 5)          # stair door
    ell(ctx, 200, gy - 260, 9, 9); fill(ctx, "#E0A938")
    for lx in (800, 900): ctx.move_to(lx, gy); ctx.line_to(lx, gy - 210); stroke(ctx, st.OUT, 14)
    rrect(ctx, 770, gy - 430, 190, 220, 26); fs(ctx, "#5A6A8A", st.OUT, 5)       # water tank
    ctx.move_to(770, gy - 360); ctx.line_to(960, gy - 360); stroke(ctx, st.OUT, 3, .6)
    ctx.move_to(540, gy - 220); ctx.line_to(540, gy - 600); stroke(ctx, st.OUT, 5)
    ctx.move_to(500, gy - 560); ctx.line_to(580, gy - 560); stroke(ctx, st.OUT, 4)


def market_stall(ctx, t, time="festival"):
    gy = GY(); st.street(ctx, t, time, wet=False)
    for px in (140, 760):
        ctx.move_to(px, gy); ctx.line_to(px, gy - 620); stroke(ctx, st.OUT, 14)
        ctx.move_to(px, gy); ctx.line_to(px, gy - 620); stroke(ctx, "#6B4A3A", 8)
    for i in range(8):
        x0 = 110 + i * 88; c = "#E8735A" if i % 2 == 0 else "#F4EBD0"
        poly(ctx, [(x0, gy - 620), (x0 + 88, gy - 620), (x0 + 74, gy - 520), (x0 - 14, gy - 520)]); fs(ctx, c, st.OUT, 4)
    rrect(ctx, 110, gy - 240, 640, 240, 8); fs(ctx, "#6B4A2E", st.OUT, 4)
    ctx.rectangle(100, gy - 256, 660, 20); fs(ctx, "#C9962B", st.OUT, 4)
    for i, c in enumerate(("#E8735A", "#E0A938", "#7FB069", "#8D6A9F", "#3FA7A0")):
        ell(ctx, 180 + i * 100, gy - 286, 38, 24); fs(ctx, c, st.OUT, 3)
    for i in range(3): rrect(ctx, 160 + i * 190, gy - 90, 150, 90, 8); fs(ctx, "#7D5836", st.OUT, 4)
    for lx in (260, 540, 820):
        ctx.move_to(lx, gy - 620); ctx.line_to(lx, gy - 560); stroke(ctx, st.OUT, 3)
        ell(ctx, lx, gy - 548, 16, 16); fs(ctx, "#FFD98A", st.OUT, 3); glow(ctx, lx, gy - 548, 110, "#FFD98A", .4 + .08 * math.sin(t * 4 + lx))


# ---------------------------------------------------------------- actions (state helpers for person())
def act_typing(t, seed=0.0):
    return dict(sit=True, hands=dict(r=(96 + 7 * math.sin(t * 13 + seed), 18 + 5 * math.sin(t * 17 + seed)),
                                     l=(88 + 6 * math.sin(t * 15 + seed + 1), 20 + 5 * math.sin(t * 19 + seed))), look=(0, .35))


def act_cook(t, seed=0.0):
    return dict(hands=dict(r=(96 + 8 * math.sin(t * 5 + seed), 72 + 10 * math.cos(t * 6 + seed)), l=(80, 84)), look=(0, .25))


def act_read(t, seed=0.0):
    return dict(sit=True, hands=dict(r=(86, 12), l=(80, 14)), look=(0, .5))


def act_talk(t, mouth=None, seed=0.0):
    return dict(hands=dict(r=st.hand_pose("down", "offer", .5 + .3 * math.sin(t * 2.4 + seed)), l=(72, 70)),
                look=(0, 0), mouth=mouth)


def act_listen(t, seed=0.0):
    return dict(look=(.3, .1 + .15 * math.sin(t * 1.2 + seed)), hands=dict(r=(30, 70)))


def act_pace(t, t0=0.0, t1=4.0, x0=100.0, x1=300.0, steps=6):
    """Back-and-forth walk; returns x and walk (pass x separately: st.person(ctx, a['x'], ..., walk=a['walk']))."""
    mid = (t0 + t1) / 2
    w = st.walk_multi(t, [(t0, mid, x0, x1, steps), (mid, t1, x1, x0, steps)])
    return dict(x=w["x"], walk=w if w["moving"] else None)


def act_look_around(t, amp=.8, speed=1.3):
    return dict(look=(amp * math.sin(t * speed), .3 * math.sin(t * speed * .7)))


def act_wave(t):
    return dict(hands=dict(r=(72 + 10 * math.sin(t * 9), -88 + 4 * math.sin(t * 7))))


def act_sit(t=None): return dict(sit=True)
def act_stand(t=None): return dict(sit=False)


def act_pickup(t, u=1.0):
    k = math.sin(clamp(u) * math.pi)
    return dict(crouch=k, hands=dict(r=st.hand_pose("down", "reach", k)), look=(0, .7))


def act_phone_call(t):
    return dict(hands=dict(r="phone"), hold=st.phone, look=(0, 0))


ACTIONS = dict(typing=act_typing, cook=act_cook, read=act_read, talk=act_talk, listen=act_listen, pace=act_pace,
               look_around=act_look_around, wave=act_wave, sit=act_sit, stand=act_stand, pickup=act_pickup, phone_call=act_phone_call)


# ---------------------------------------------------------------- scene catalog metadata
def _interior_anchors(fy):
    return dict(center=(540, fy), left=(260, fy), right=(780, fy))


SCENES = dict(
    bedroom=dict(draw=bedroom, kind="interior", rim="#FFD9A0", beds=["room", "warm", "night"],
                 anchors=lambda: dict(_interior_anchors(FY()), seat=(540, FY()), bed=(300, FY()))),
    study_desk=dict(draw=study_desk, kind="interior", rim="#FFD9A0", beds=["room", "warm"],
                    anchors=lambda: dict(seat=(380, FY()), desk=(560, FY() - 180), screen=(600, FY() - 370), exit=(900, FY()))),
    kitchen=dict(draw=kitchen, kind="interior", rim="#FFD9A0", beds=["room", "warm"],
                 anchors=lambda: dict(cook=(330, FY()), counter=(430, FY() - 200), fridge=(870, FY()), center=(600, FY()))),
    living_room=dict(draw=living_room, kind="interior", rim="#FFD9A0", beds=["room", "warm"],
                     anchors=lambda: dict(seat=(360, FY()), tv=(860, FY()), table=(600, FY()), exit=(820, FY()))),
    cafe=dict(draw=cafe, kind="interior", rim="#FFD9A0", beds=["room", "warm"],
              anchors=lambda: dict(sit1=(300, FY()), sit2=(700, FY()), table1=(420, FY()), table2=(820, FY()), counter=(160, FY()))),
    office_cubicle=dict(draw=office_cubicle, kind="interior", rim="#9FE3FF", beds=["room", "warm"],
                        anchors=lambda: dict(seat=(430, FY()), desk=(540, FY() - 180), screen=(560, FY() - 370), exit=(800, FY()))),
    classroom=dict(draw=classroom, kind="interior", rim="#FFE2B0", beds=["room", "warm"],
                   anchors=lambda: dict(teach=(840, FY()), sit1=(300, FY()), sit2=(620, FY()), board=(380, 680))),
    bus_stop=dict(draw=bus_stop, kind="exterior", rim="#FFD49A", beds=["street", "wind"],
                  anchors=lambda: dict(stand=(540, GY()), bench=(330, GY() + 20), sign=(900, GY()), exit=(760, GY()))),
    rooftop=dict(draw=rooftop, kind="exterior", rim="#FFD49A", beds=["wind", "night"],
                 anchors=lambda: dict(stand=(540, GY()), tank=(860, GY()), door=(140, GY()), edge=(540, GY() - 220))),
    market_stall=dict(draw=market_stall, kind="exterior", rim="#FF9B42", beds=["street", "warm"],
                      anchors=lambda: dict(vendor=(420, GY()), buyer=(760, GY()), stall=(420, GY() - 230))),
)


def scene_names():
    return list(SCENES)


def info(name):
    s = SCENES[name]
    return dict(name=name, kind=s["kind"], rim=s["rim"], beds=list(s["beds"]), anchors=s["anchors"]())


def draw(name, ctx, t, **kw):
    SCENES[name]["draw"](ctx, t, **kw)
