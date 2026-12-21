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
CX = 540  # portrait center x (1080 wide)

# ---------- shared card helper (portrait) ----------
def card(ctx, t, t0, x, y, w, h, title, sub, accent="#FFB84D"):
    u = seg(t, t0, t0 + .45)
    if u <= 0:
        return
    k = max(.05, back_out(u))
    cw, ch = w * k, h * k
    rrect(ctx, x - cw / 2, y - ch / 2, cw, ch, 24)
    fill(ctx, "#232946", .94)
    stroke(ctx, accent, 5)
    if k > .55:
        text(ctx, title, x, y + 14, 62, "#FFFFFF", "display", align="center", max_w=w - 40)
        text(ctx, sub, x, y + 64, 36, accent, "sans", align="center", max_w=w - 40)

# ---------- documentary board: one world, absolute-time cards ----------
B = bd.Board("cork_warm")
c1 = B.card("news", 2500, 800, 760, rot=-3, t0=.4, date="U.S. ECONOMY", headline="Jobs Fall. Prices Rise.", lines=["Payrolls slipped in November."], h=560)
c2 = B.card("doc", 2500, 1500, 760, rot=2, t0=1.8, title="THE FED MOVES", date="9 DEC 2026", lines=["Rates rise by a quarter point.", "Target range: 4.00-4.25%."], size=36)
B.string(c1, c2, 3.0, ub=(0, .46))
B.stamp(c1, "BACKWARDS?", 4.3, angle=-12, size=92, u=(.15, .28))
B.tag(c1, "THE CONTRADICTION", 1.2, (90, -40))
c3 = B.card("doc", 2500, 3450, 760, rot=-2, t0=24.2, title="FOOD + ENERGY REMOVED", date="CORE CPI VIEW", lines=["Even without them,", "prices kept climbing."], size=38)
B.underline(c3, 1, t0=26.0, phrase="prices kept climbing")
B.stamp(c3, "STILL RISING", 26.8, angle=-10, size=104, u=(.12, .18))
c4 = B.card("doc", 2500, 2100, 660, rot=-3, t0=37.4, title="JOBS SOFTEN", date="NOVEMBER", lines=["Payrolls fall 6,000.", "Hiring slows down."], size=36)
c5 = B.card("doc", 2500, 2750, 660, rot=3, t0=38.2, title="INFLATION STAYS HOT", date="12 MONTHS TO OCT", lines=["Core inflation: 3.3%.", "Still above the 2% target."], size=36)
B.string(c4, c5, 39.8, ua=(0, .46), ub=(0, -.46))
B.circle(c5, 0, t0=40.4, phrase="3.3%")
B.stamp(c5, "BIGGER FIRE", 41.6, angle=-11, size=104, u=(.08, .22))
c6 = B.card("news", 2500, 1500, 820, rot=0, t0=54.6, date="THE BOTTOM LINE", headline="The Squeeze", lines=["Fewer jobs.", "Hotter prices.", "Higher rates."], h=560)
B.stamp(c6, "PAY ATTENTION", 56.8, angle=-10, size=64, u=(0, .38))
bcam = B.cam([
    (0, 2500, 1150, 1.28, 0), (5.2, 2500, 1250, 1.25, 0),
    (23.8, 2500, 2000, 1.2, 0), (24.6, 2500, 3450, 1.28, 0, "io"), (27.2, 2500, 3450, 1.3, 0),
    (37.0, 2500, 2500, 1.3, 0), (37.8, 2500, 2425, 1.5, 0, "io"), (42.8, 2500, 2425, 1.5, 0),
    (54.2, 2500, 1800, 1.2, 0), (55.0, 2500, 1500, 1.15, 0, "io"), (END, 2500, 1500, 1.18, 0),
])

def board_scene(t0, t1, name, trans="cut"):
    @film.scene(t0, t1, name=name, trans=trans, td=.5)
    def s(ctx, t, S):
        B.draw(ctx, S.T, bcam)

# ---------- stickman world (room set, portrait cameras) ----------
def hero_mood(t):
    if t < T[4].start:
        return "shock"
    if t < T[11].start:
        return "worried"
    if t < T[16].start:
        return "think"
    return "neutral"

def world(ctx, t):
    ctx.rectangle(-600, -600, 3200, 1440); fill(ctx, "#3F3A5C")
    ctx.rectangle(-600, 840, 3200, 1400); fill(ctx, "#2A2540")
    st.room(ctx, t, night=True)
    st.lamp(ctx, 420, 840, True)
    st.chair(ctx, 700, 900)
    st.chair(ctx, 1240, 900, flip=True)
    st.table(ctx, 970, 900, 520, 170)
    st.laptop(ctx, 1120, 730, t)
    look = (1, -.2) if t >= T[11].start else (0, .4)
    st.person(ctx, 700, 900, 1.0, t, "hero", 1, hero_mood(t), dict(r="phone"), None, look, sit=True, rim=RIM, hold=st.phone)
    if t >= T[11].start - .1:
        st.person(ctx, 1520, 900, 1.0, t, "boss", -1, "neutral", dict(r="point"), None, (-1, 0), rim="#FFD49A")

def stick_scene(t0, t1, keys, name, overlay=None, trans="cut"):
    cam = Cam([(k[0] - t0,) + tuple(k[1:]) for k in keys], hand=3, bounds=(0, 0, 1920, 1080))
    @film.scene(t0, t1, name=name, trans=trans, td=.5)
    def s(ctx, t, S):
        cam.apply(ctx, t)
        world(ctx, S.T)
        ctx.identity_matrix()
        if overlay:
            overlay(ctx, S.T)

def ov_payrolls(ctx, t):
    card(ctx, t, T[4].start + .2, CX, 300, 880, 200, "-6,000", "NOVEMBER PAYROLLS", "#FF7A59")

def ov_fed(ctx, t):
    card(ctx, t, T[11].start + .2, CX, 300, 880, 200, "FED HIKED", "A QUARTER POINT — AGAIN", "#7ED3FF")

def ov_rate(ctx, t):
    card(ctx, t, T[12].start + .2, CX, 1620, 880, 200, "4.00–4.25%", "NEW TARGET RANGE", "#7ED3FF")

def ov_desk(ctx, t):
    if t < T[17].start:
        card(ctx, t, T[16].start + .15, CX, 1620, 880, 200, "BORROWING COSTS MORE", "LOANS, CARDS, MORTGAGES", "#FFB84D")
    elif t < T[18].start:
        card(ctx, t, T[17].start + .1, CX, 1620, 880, 200, "SAVINGS EARN MORE", "CASH CAN WORK HARDER", "#7ED3A0")
    else:
        card(ctx, t, T[18].start + .1, CX, 1620, 880, 200, "STAY CAUTIOUS", "NO GUESSING WITH MONEY", "#FFB84D")

# ---------- empire schematic-map scenes (real land, schematic labels) ----------
BLOB = [[(-97, 32), (-93, 43), (-85, 45), (-76, 42), (-74, 36), (-79, 31), (-90, 30)]]

def empire_scene(t0, t1, name, title, sub, year=None):
    dur = t1 - t0
    cam = em.MapCam([(0, -86, 38, 24), (dur, -84, 38, 19, "io")])
    @film.scene(t0, t1, name=name, trans="wipe", td=.6)
    def s(ctx, t, S):
        P = cam.proj(t)
        em.parchment(ctx)
        em.basemap(ctx, P, t)
        em.territory(ctx, P, BLOB, em.RED, seg(t, 1.0, 3.2), (-93, 38), t)
        em.city(ctx, P, -93, 40, "JOBS", seg(t, .6, 1.3), "capital", "r", 44)
        em.city(ctx, P, -79.5, 39, "PRICES", seg(t, 1.9, 2.6), "fort", "l", 44)
        em.city(ctx, P, -85, 33, "FED", seg(t, 2.7, 3.4), "fort", "t", 44)
        em.route(ctx, P, [(-93, 40), (-85, 41), (-79.5, 39)], em.INK, seg(t, 2.2, 3.6), width=12)
        if year:
            em.year_plate(ctx, year, x=80, y=90, label="FED WATCH", u=seg(t, .4, 1.0), w=380)
        em.title_card(ctx, title, sub, seg(t, .3, 1.3) * (1 - seg(t, dur - .9, dur)), y=1600)
        em.compass(ctx, 920, 270, 78, t)
        em.frame(ctx, .9, 30)
        text(ctx, "SCHEMATIC MAP — NOT TO SCALE", CX, 1840, 34, "#4D3520", "sans", align="center", max_w=900)

# ---------- water scene (rising price tide) ----------
@film.scene(T[8].start, T[10].start, name="water: price tide rises", trans="fade", td=.6)
def water_scene(ctx, t, S):
    wt.ocean(ctx, t, 520, "sunset", cam_x=t * 14)
    wt.particles(ctx, t, 50, cam_x=t * 20, top=520)
    wt.seabed(ctx, t, 1780)
    wt.school(ctx, 720, 1620 - 620 * seg(t, 0, 7), t, 14, 5, .7)
    u = seg(t, .4, 3.6)
    # thermometer tube of rising prices
    rrect(ctx, 470, 780, 140, 800, 60); fill(ctx, "#0B2B40", .55); stroke(ctx, "#FFFFFF", 6)
    if u > 0:
        rrect(ctx, 486, 1564 - 768 * u, 108, max(10, 768 * u), 48); fill(ctx, "#F04A3A", .95)
    wt.bubbles(ctx, 540, 1580 - 768 * u, t, 1.0, seed=7, rise=170)
    text(ctx, "3.3%", CX, 710, 120, "#FFFFFF", "display", align="center", a=seg(t, .8, 1.6), shadow=("#000", 0, 4, .6))
    text(ctx, "CORE INFLATION", CX, 766, 44, "#FFD9A0", "sans", align="center", a=seg(t, 1.1, 1.9), track=.08)
    wt.counter(ctx, 90, 150, 900, 230, "INFLATION", 0, 3.3, seg(t, 1.2, 3.4), fmt="{:.1f}", unit="%")

# ---------- timeline: 12 slides, styles rotate ----------
board_scene(0, T[4].start, "board: the contradiction", "cut")
stick_scene(T[4].start, T[6].start, [(T[4].start, 730, 640, 2.6, 0), (T[6].start, 760, 660, 2.4, 0)], "stickman: payroll shock", ov_payrolls, "whip")
stick_scene(T[6].start, T[7].start, [(T[6].start, 760, 660, 2.4, 0), (T[7].start, 800, 680, 2.2, 0)], "stickman: small step down", None, "push")
empire_scene(T[7].start, T[8].start, "empire: price tide turns", "PRICE TIDE TURNS", "ONE PROBLEM SPREADS")
# water scene is registered above at T[8]-T[10]; it must sit between empire and next board scene
board_scene(T[10].start, T[11].start, "board: even without food and energy", "zoom")
stick_scene(T[11].start, T[12].start, [(T[11].start, 1480, 700, 2.4, 0), (T[12].start, 1460, 720, 2.2, 0)], "stickman: the Fed hikes", ov_fed, "whip")
stick_scene(T[12].start, T[13].start, [(T[12].start, 730, 640, 2.6, 0), (T[13].start, 780, 660, 2.4, 0)], "stickman: new rate range", ov_rate, "push")
board_scene(T[13].start, T[15].start, "board: jobs versus inflation", "wipe")
empire_scene(T[15].start, T[16].start, "empire: 2027 warning", "MORE HIKES MAY COME", "FED WATCH 2027", year=2027)
stick_scene(T[16].start, T[19].start, [(T[16].start, 760, 600, 2.8, 0), (T[19].start, 780, 620, 2.6, 0)], "stickman: what it means for you", ov_desk, "fade")
board_scene(T[19].start, END, "board: the squeeze", "zoom")

# ---------- sound ----------
film.voice("voice.mp3")
film.bed("drone", 0, T[4].start, .5)
film.bed("room", T[4].start, T[8].start, .8)
film.bed("epic", T[7].start, T[8].start, .35)
film.bed("underwater", T[8].start, T[10].start, .7)
film.bed("drone", T[10].start, T[11].start, .5)
film.bed("room", T[11].start, T[13].start, .8)
film.bed("drone", T[13].start, T[15].start, .5)
film.bed("epic", T[15].start, T[16].start, .35)
film.bed("room", T[16].start, T[19].start, .8)
film.bed("drone", T[19].start, END, .55)
film.cue(.5, "paper", gain=.5).cue(T.at("six thousand") - .03, "pop", gain=.6)
film.cue(T[7].start - .03, "whoosh", gain=.5).cue(T.at("price tags") - .03, "ink", dur=1.2, gain=.5)
film.cue(T.at("three point three") - .03, "bubbles", gain=.5)
film.cue(T[10].start - .03, "whoosh", gain=.5)
film.cue(T.at("December ninth") - .03, "impact", weight=.7)
film.cue(T.at("four point two five") - .03, "ding", gain=.45)
film.cue(T.at("bigger fire") - .03, "stamp", gain=.6)
film.cue(T.at("squeeze") - .03, "pop", gain=.6)

if __name__ == "__main__":
    film.run()
