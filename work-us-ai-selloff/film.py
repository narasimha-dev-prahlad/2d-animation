import math
import sys
from pathlib import Path

SKILL = Path(r"/home/lnp/PROJECTS/2d-animation")
sys.path.insert(0, str(SKILL / "scripts"))
from techcm import *
from techcm import stick as st, board as bd, empire as em, water as wt

em.set_palette("vibrant")
T = Timing.load("timing.json")
film = Film(preset="shorts", finish="golden_hour", fade_in=.4, fade_out=.8)
END = T[-1].end + 1.4
RIM = "#FFD9A0"
CX = 540
AMBER, CORAL, SKY, MINT, PURPLE = "#FFB84D", "#FF7A59", "#7ED3FF", "#7ED3A0", "#B58CFF"


# ---------- screen-space overlay card (portrait) ----------
def ov_card(ctx, t, t0, y, title, sub, accent=AMBER, w=920, h=200):
    u = seg(t, t0, t0 + .42)
    if u <= 0:
        return
    k = max(.05, back_out(u))
    cw, ch = w * k, h * k
    x = CX - cw / 2
    drop_shadow(ctx, x, y - ch / 2, cw, ch, 24, 18, .45 * u, 12)
    rrect(ctx, x, y - ch / 2, cw, ch, 24)
    fill(ctx, "#131A2E", .93)
    stroke(ctx, accent, 6)
    if k > .58:
        rrect(ctx, x + 20, y - ch / 2 + 22, 12, ch - 44, 6)
        fill(ctx, accent)
        text(ctx, title, CX + 16, y + 8, 62, "#FFFFFF", "display", align="center", max_w=w - 96)
        text(ctx, sub, CX + 16, y + 66, 33, accent, "sans", True, align="center", max_w=w - 96, track=.05)


# ---------- custom card art ----------
def draw_drop_chart(ctx, w, h):
    src(ctx, "#0D1B2E")
    ctx.rectangle(0, 0, w, h)
    ctx.fill()
    for i in range(1, 6):
        y = h * i / 6
        ctx.move_to(24, y)
        ctx.line_to(w - 24, y)
        stroke(ctx, SKY, 1.5, .16)
    sp = [(30, h * .24), (w * .28, h * .38), (w * .52, h * .55), (w * .76, h * .72), (w - 30, h * .84)]
    nq = [(30, h * .16), (w * .28, h * .44), (w * .52, h * .66), (w * .76, h * .86), (w - 30, h * .94)]
    poly(ctx, sp + [(w - 30, h - 8), (30, h - 8)], True)
    fill(ctx, AMBER, .16)
    poly(ctx, spline_pts(sp, 8), False)
    stroke(ctx, "#FFD166", 9)
    poly(ctx, spline_pts(nq, 8), False)
    stroke(ctx, CORAL, 9)
    for p in sp:
        ell(ctx, p[0], p[1], 12, 12)
        fill(ctx, "#FFD166")
    for p in nq:
        ell(ctx, p[0], p[1], 12, 12)
        fill(ctx, CORAL)
    text(ctx, "S&P 500", 34, 62, 44, "#FFD166", "display")
    text(ctx, "-11.6%", 34, 118, 56, "#FFD166", "mono")
    text(ctx, "NASDAQ", w - 34, 62, 44, CORAL, "display", align="right")
    text(ctx, "-18.1%", w - 34, 118, 56, CORAL, "mono", align="right")


def draw_earnings_bars(ctx, w, h):
    src(ctx, "#0D1B2E")
    ctx.rectangle(0, 0, w, h)
    ctx.fill()
    text(ctx, "Q3 2026  •  EPS GROWTH", 30, 58, 34, SKY, "mono")
    base, top = h - 112, 170
    bars = [("OTHER 493", 32.6, AMBER), ("MAG 7", 27.0, CORAL)]
    for i, (lab, val, col) in enumerate(bars):
        bx = 78 + i * (w * .47)
        bw = w * .29
        bh = (val / 36.0) * (base - top)
        rrect(ctx, bx, base - bh, bw, bh, 16)
        fill(ctx, col, .96)
        text(ctx, f"{val:.1f}%", bx + bw / 2, base - bh - 18, 56, "#FFFFFF", "display", align="center")
        text(ctx, lab, bx + bw / 2, base + 54, 36, col, "sans", True, align="center")
    ctx.move_to(40, base)
    ctx.line_to(w - 40, base)
    stroke(ctx, "#FFFFFF", 3, .5)


# ---------- 1. board hook: record high ----------
B1 = bd.Board("cork_warm", seed=3)
h1 = B1.card("news", 2500, 1900, 800, rot=-2, t0=.12, date="OCT 6, 2026  •  U.S. STOCKS",
             headline="Record High", lines=["S&P 500: 7,818.93", "Nasdaq: 27,599.79"], h=740, size=42)
B1.stamp(h1, "RECORD", 2.55, angle=-9, size=92, c="#1E8F5A", u=(.05, .34))
cam1 = B1.cam([(0, 2500, 1900, 1.02, -3), (1.0, 2500, 1900, 1.16, -1), (4.16, 2500, 1880, 1.26, 0)])


@film.scene(0, T[1].start, name="board: record high", trans="cut")
def s1(ctx, t, S):
    B1.draw(ctx, t, cam1)


# ---------- 2. stickman: AI trade cracks ----------
def room_world(ctx, t, mood, hands=None, hold=st.phone, look=(0, .35)):
    ctx.rectangle(-600, -600, 3200, 1440)
    fill(ctx, "#3F3A5C")
    ctx.rectangle(-600, 840, 3200, 1400)
    fill(ctx, "#2A2540")
    st.room(ctx, t, night=True)
    st.lamp(ctx, 420, 840, True)
    st.chair(ctx, 700, 900)
    st.table(ctx, 970, 900, 520, 170)
    st.laptop(ctx, 1120, 730, t)
    st.person(ctx, 700, 900, 1.0, t, "hero", 1, mood, hands or dict(r="phone"), None, look, sit=True, rim=RIM, hold=hold)


cam2 = Cam([(0, 740, 640, 2.45, 0), (3.14, 760, 650, 2.7, 0)], hand=3, bounds=(0, 0, 1920, 1080)).shake(.1, 10, .35)


@film.scene(T[1].start, T[2].start, name="stickman: trade cracks", trans="whip", td=.45)
def s2(ctx, t, S):
    cam2.apply(ctx, t)
    room_world(ctx, S.T, "shock", look=(0, .45))
    ctx.identity_matrix()
    ov_card(ctx, t, .12, 300, "AI TRADE CRACKED", "SIX WEEKS LATER", CORAL)


# ---------- 3. board: the sell-off chart ----------
B3 = bd.Board("slate_teal", seed=5)
ch3 = B3.card("photo", 2500, 1700, 760, rot=-1.5, t0=.1, draw=draw_drop_chart, grade="color")
dc3 = B3.card("doc", 2500, 2620, 740, rot=1.5, t0=.7, title="OCT 6 → NOV 20", date="2026",
              lines=["S&P 500:  -11.6%", "Nasdaq:  -18.1%"], h=380, size=42)
B3.circle(dc3, 0, t0=1.55, phrase="11.6%")
B3.circle(dc3, 1, t0=2.75, phrase="18.1%")
B3.tag(dc3, "AI SELL-OFF", 3.4, offset=(60, -110), hold=3.4)
cam3 = B3.cam([(0, 2500, 2100, 1.08, -1), (1.2, 2500, 2140, 1.13, 0), (3.1, 2500, 2140, 1.17, 0),
               (3.5, 2500, 2610, 1.26, 0, "io"), (5.72, 2500, 2600, 1.3, 0)])


@film.scene(T[2].start, T[4].start, name="board: the sell-off", trans="wipe", td=.5)
def s3(ctx, t, S):
    B3.draw(ctx, t, cam3)


# ---------- 4. empire map: worst November since 2008 ----------
BLOB = [[(-125, 32), (-123, 48), (-104, 49), (-84, 47), (-67, 45), (-67, 29), (-83, 25), (-104, 29), (-118, 31)]]


def empire_scene(t0, t1, name, title, sub, keys, cities, blob_c, year, year_label, route=None, trans="wipe"):
    dur = t1 - t0
    cam = em.MapCam(keys)

    @film.scene(t0, t1, name=name, trans=trans, td=.6)
    def s(ctx, t, S):
        P = cam.proj(t)
        em.parchment(ctx)
        em.basemap(ctx, P, t)
        em.territory(ctx, P, BLOB, blob_c, seg(t, .6, 2.8), (-122, 38), t, a=.34)
        for (lon, lat, label, side, kind, u0, u1) in cities:
            em.city(ctx, P, lon, lat, label, seg(t, u0, u1), kind, side, 38)
        if route:
            em.route(ctx, P, route, em.INK, seg(t, 2.0, 3.4), width=11)
        em.year_plate(ctx, year, x=80, y=90, label=year_label, u=seg(t, .3, .9), w=430)
        em.title_card(ctx, title, sub, seg(t, .3, 1.1), y=1590)
        em.compass(ctx, 920, 270, 78, t)
        em.frame(ctx, .9, 30)
        text(ctx, "SCHEMATIC MAP — NOT TO SCALE", CX, 1840, 32, "#4D3520", "sans", align="center", max_w=900)


empire_scene(T[4].start, T[5].start, "empire: worst november",
             "WORST NOVEMBER SINCE 2008", "AI SELL-OFF SPREADS COAST TO COAST",
             [(0, -97, 38, 60), (4.1, -97, 38, 56, "io")],
             [(-122.1, 37.4, "SILICON VALLEY", "r", "dot", .5, 1.1),
              (-74, 40.7, "WALL STREET", "l", "fort", 1.2, 1.8)],
             em.RED, 2008, "LAST TIME", route=[(-122.1, 37.4), (-98, 41), (-74, 40.7)])


# ---------- 5. stickman: Nvidia beats ----------
cam5 = Cam([(0, 780, 640, 2.4, 0), (2.72, 800, 650, 2.62, 0)], hand=3, bounds=(0, 0, 1920, 1080))


@film.scene(T[5].start, T[7].start, name="stickman: nvidia beats", trans="push", td=.45)
def s5(ctx, t, S):
    cam5.apply(ctx, t)
    room_world(ctx, S.T, "happy", hands=dict(r="table", l="table"), hold=None, look=(.2, .35))
    ctx.identity_matrix()
    ov_card(ctx, t, .1, 290, "NVIDIA BEATS", "Q3 2026 RESULTS", MINT)
    ov_card(ctx, t, 1.25, 1610, "REVENUE DOUBLED", "+103% YEAR OVER YEAR", SKY)


# ---------- 6. stickman: stock falls 14% ----------
cam6 = Cam([(0, 760, 630, 2.6, 0), (3.9, 800, 650, 2.35, 0)], hand=3, bounds=(0, 0, 1920, 1080)).shake(.05, 12, .4)


@film.scene(T[7].start, T[8].start, name="stickman: 14% drop", trans="whip", td=.45)
def s6(ctx, t, S):
    cam6.apply(ctx, t)
    room_world(ctx, S.T, "shock", look=(0, .45))
    ctx.identity_matrix()
    ov_card(ctx, t, .1, 290, "STOCK -14%", "IN ONE SESSION", CORAL)
    ov_card(ctx, t, 1.7, 1610, "EVEN AFTER A BEAT", "AI CHIPS SOLD OFF", AMBER)


# ---------- 7-8. stickman boardroom: CEO out, back at $1 ----------
def boardroom(ctx, t, hero_mood, boss_hands="hip", boss_look=(-1, 0)):
    ctx.rectangle(-600, -600, 3200, 1440)
    fill(ctx, "#2B2745")
    ctx.rectangle(-600, 840, 3200, 1400)
    fill(ctx, "#1E1B33")
    st.room(ctx, t, night=True, wall="#2B2745")
    st.lamp(ctx, 360, 840, True)
    st.table(ctx, 980, 900, 480, 170)
    st.person(ctx, 820, 900, 1.0, t, "hero", 1, hero_mood, dict(r="down"), None, (1, -.1), rim=RIM)
    st.person(ctx, 1140, 900, 1.0, t, "boss", -1, "neutral", dict(r=boss_hands), None, boss_look, rim="#FFD49A")


cam7 = Cam([(0, 950, 680, 1.78, 0), (2.0, 985, 690, 1.88, 0)], hand=3, bounds=(0, 0, 1920, 1080))


@film.scene(T[8].start, T[9].start, name="stickman: resignation", trans="whip", td=.4)
def s7(ctx, t, S):
    cam7.apply(ctx, t)
    boardroom(ctx, S.T, "worried", boss_hands="back", boss_look=(-1, .2))
    ctx.identity_matrix()
    ov_card(ctx, t, .08, 300, "CEO RESIGNS", "NOV 12, 2026", CORAL)


cam8 = Cam([(0, 950, 680, 1.76, 0), (3.0, 990, 690, 1.88, 0), (6.48, 960, 680, 1.80, 0)], hand=3, bounds=(0, 0, 1920, 1080))


@film.scene(T[9].start, T[10].start, name="stickman: the comeback", trans="push", td=.5)
def s8(ctx, t, S):
    cam8.apply(ctx, t)
    boardroom(ctx, S.T, "shock", boss_hands="point", boss_look=(-1, 0))
    ctx.identity_matrix()
    ov_card(ctx, t, .12, 290, "REINSTATED — $1 A YEAR", "11 DAYS LATER", AMBER)
    ov_card(ctx, t, 3.35, 1610, "CITED: SENIOR GOVERNMENT INPUT", "NOV 23, 2026", SKY)


# ---------- 9. board: 493 beat the Magnificent 7 ----------
B9 = bd.Board("dossier_navy", seed=7)
n9 = B9.card("news", 2500, 1580, 780, rot=-2, t0=.12, date="Q3 2026  •  EARNINGS",
             headline="493 Beat the Mag 7", lines=["Other 493: +32.6%", "Magnificent 7: +27.0%", "First time since 2022"],
             h=720, size=40)
B9.circle(n9, 0, t0=1.35, phrase="493")
B9.circle(n9, 0, t0=3.6, phrase="32.6%")
B9.underline(n9, 1, t0=4.8, phrase="27.0%", kind="hi")
ch9 = B9.card("photo", 2500, 2660, 760, rot=1.5, t0=2.4, draw=draw_earnings_bars, grade="color")
B9.stamp(ch9, "FIRST SINCE 2022", 5.5, angle=-8, size=58, c="#C93028", u=(.0, .43))
cam9 = B9.cam([(0, 2500, 1620, 1.06, -2), (1.0, 2500, 1580, 1.2, 0), (2.4, 2500, 1580, 1.24, 0),
               (3.0, 2500, 2560, 1.14, 1, "io"), (4.4, 2500, 2640, 1.22, 0), (7.28, 2500, 2640, 1.3, 0)])


@film.scene(T[10].start, T[11].start, name="board: the other 493", trans="whip", td=.5)
def s9(ctx, t, S):
    B9.draw(ctx, t, cam9)


# ---------- 10. empire map: AI capex ----------
empire_scene(T[11].start, T[12].start, "empire: capex map",
             "AI CAPEX: ~$740B", "BIG FOUR SPENDING IN 2026",
             [(0, -97, 39, 60), (6.2, -97, 38, 56, "io")],
             [(-122.3, 47.6, "SEATTLE", "r", "dot", .5, 1.1),
              (-122.1, 37.4, "BAY AREA", "r", "capital", 1.0, 1.6),
              (-74, 40.7, "WALL STREET", "l", "fort", 1.5, 2.1)],
             em.GOLD, 2026, "CAPITAL SPENDING", route=[(-74, 40.7), (-98, 43), (-122.1, 37.4)])


# ---------- 11. water: not a pop, a reprice ----------
@film.scene(T[12].start, T[14].start, name="water: repriced", trans="fade", td=.5)
def s11(ctx, t, S):
    wt.ocean(ctx, t, 360, "tropical", cam_x=t * 12)
    wt.particles(ctx, t, 50, cam_x=t * 16, top=360)
    wt.seabed(ctx, t, 1790)
    wt.school(ctx, 720, 1480 - 220 * seg(t, 0, 3), t, 14, 5, .7)
    for bx, t0, sd in [(540, .15, 3), (330, .45, 5), (740, .75, 7), (450, 1.3, 9), (640, 1.75, 11)]:
        wt.bubbles(ctx, bx, 1640, t, t0, n=10, seed=sd, rise=640, spread=72)
    text(ctx, "NOT A POP.", CX, 740, 94, "#FFFFFF", "display", align="center", a=seg(t, .12, .7), shadow=("#04202C", 0, 5, .65))
    text(ctx, "REPRICED.", CX, 980, 124, "#FFD166", "display", align="center", a=seg(t, 1.45, 2.05), shadow=("#04202C", 0, 6, .7))


# ---------- 12. board recap: earnings or faith? ----------
B12 = bd.Board("cork_warm", seed=11)
q12 = B12.card("news", 2500, 1950, 820, rot=-2, t0=.1, date="2027  •  THE AI TRADE",
               headline="Earnings or Faith?", lines=["What is AI really worth?"], h=760, size=42)
B12.stamp(q12, "EARNINGS?", 2.5, angle=-9, size=86, c="#1E8F5A", u=(-.02, .26))
B12.stamp(q12, "OR FAITH?", 4.15, angle=7, size=86, c="#C93028", u=(.04, .46))
cam12 = B12.cam([(0, 2500, 1950, 1.02, -2), (1.0, 2500, 1950, 1.14, 0), (6.55, 2500, 1950, 1.22, 0)])


@film.scene(T[14].start, END, name="board: earnings or faith", trans="zoom", td=.6)
def s12(ctx, t, S):
    B12.draw(ctx, t, cam12)


# ---------- sound ----------
film.voice("voice.mp3")
film.bed("drone", 0, T[1].start, .45)
film.bed("room", T[1].start, T[2].start, .75)
film.bed("drone", T[2].start, T[4].start, .45)
film.bed("epic", T[4].start, T[5].start, .32)
film.bed("room", T[5].start, T[8].start, .7)
film.bed("pulse", T[8].start, T[10].start, .26)
film.bed("drone", T[10].start, T[11].start, .45)
film.bed("epic", T[11].start, T[12].start, .32)
film.bed("underwater", T[12].start, T[14].start, .7)
film.bed("drone", T[14].start, END, .5)

film.cue(.15, "paper").cue(.55, "keys", n=14, gain=.45).cue(2.5, "stamp", gain=.6)
film.cue(T[1].start - .05, "whoosh", gain=.5).cue(T[1].start + .1, "pop", gain=.5).cue(T.at("cracked") - .05, "glitch", gain=.3)
film.cue(T[2].start - .05, "whoosh", gain=.5).cue(T[2].start + .15, "paper", gain=.5)
film.cue(T.at("eleven point six") - .25, "scratch", dur=.45, gain=.45).cue(T.at("eighteen") - .25, "scratch", dur=.4, gain=.45)
film.cue(T[2].start + 3.5, "keys", n=11, gain=.35)
film.cue(T[4].start - .05, "whoosh", gain=.5).cue(T[4].start + .35, "ink", dur=1.4, gain=.5)
film.cue(T.at("two thousand eight") - .1, "stamp", gain=.6)
film.cue(T[5].start - .05, "whoosh", gain=.45).cue(T[5].start + .1, "pop", gain=.45)
film.cue(T.at("Revenue") - .05, "ding", gain=.4).cue(T.at("Revenue") + .15, "keys", n=12, gain=.35)
film.cue(T[6].start - .05, "whoosh", gain=.35).cue(T[7].start - .85, "riser", dur=.85, gain=.32)
film.cue(T[7].start - .05, "impact", weight=.8).cue(T[7].start + .1, "pop", gain=.45)
film.cue(T.at("fourteen percent") - .2, "stamp", weight=.8)
film.cue(T[8].start - .05, "whoosh", gain=.5).cue(T[8].start + .12, "stamp", gain=.6).cue(T[8].start + .3, "paper", gain=.45)
film.cue(T[9].start - .05, "whoosh", gain=.5).cue(T[9].start + .12, "ding", gain=.45)
film.cue(T.at("one dollar") - .05, "scratch", dur=.4, gain=.45).cue(T.at("citing") - .05, "keys", n=16, gain=.4)
film.cue(T.at("citing") + .35, "pop", gain=.35)
film.cue(T[10].start - .05, "whoosh", gain=.5).cue(T[10].start + .15, "paper", gain=.5)
film.cue(T.at("four hundred ninety-three") - .2, "scratch", dur=.45, gain=.45)
film.cue(T.at("twenty twenty-two") - .15, "stamp", gain=.6)
film.cue(T[11].start - .05, "whoosh", gain=.5).cue(T[11].start + .35, "ink", dur=1.7, gain=.5)
film.cue(T[11].start + .8, "pop", gain=.35).cue(T.at("seven hundred forty") - .2, "stamp", weight=.7)
film.cue(T[12].start - .05, "whoosh", gain=.5).cue(T[12].start + .15, "bubbles", gain=.5)
film.cue(T[13].start - .05, "pop", gain=.45).cue(T[13].start + .15, "splash", weight=.5)
film.cue(T[14].start - .05, "whoosh", gain=.5).cue(T[14].start + .15, "paper", gain=.5)
film.cue(T.at("earnings") - .05, "stamp", gain=.6).cue(T.at("faith") - .05, "stamp", gain=.6)
film.cue(END - .7, "boom", weight=.5)

if __name__ == "__main__":
    film.run()
