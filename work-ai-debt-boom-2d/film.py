import sys
from pathlib import Path
SKILL = Path(r"/home/lnp/PROJECTS/2d-animation")
sys.path.insert(0, str(SKILL / "scripts"))
from techcm import *
from techcm import board as bd, empire as em, water as wt

em.set_palette("vibrant")
T = Timing.load("timing.json")
film = Film(preset="shorts", finish="golden_hour", fade_in=.4, fade_out=.8)
END = T[-1].end + 1.4
CX = 540

# ====================================================================== DOCUMENTARY BOARDS
# ---- Board A: hook + 87% vs 50% (0.00 - 15.98)
BA = bd.Board("cork_warm")
a1 = BA.card("news", 2500, 1000, 780, rot=-3, t0=.3, date="U.S. MARKETS", headline="Wall Street Loves AI.", lines=["The Fed just flagged the risk."], h=580)
a2 = BA.card("doc", 2500, 1800, 780, rot=2, t0=2.4, title="FED STABILITY REPORT", date="13 NOV 2026", lines=["AI is the top financial risk."], size=38)
BA.string(a1, a2, 3.2, ub=(0, .46))
BA.stamp(a2, "TOP RISK", 5.2, angle=-10, size=96, u=(.12, .2))
BA.tag(a1, "THE WARNING", 1.2, (80, -40))
a3 = BA.card("doc", 2500, 2680, 780, rot=-2, t0=6.9, title="87% vs 50%", date="MAY → NOV 2026", lines=["87% flag AI as a top risk.", "In May, it was 50%."], size=40)
BA.circle(a3, 0, t0=8.4, phrase="87%")
BA.underline(a3, 1, t0=13.6, phrase="50%")
BA.stamp((2500, 3000), "DOUBLED", 14.7, angle=-10, size=92)
camA = BA.cam([(0, 2500, 1250, 1.25, 0), (6.2, 2500, 1320, 1.25, 0),
               (6.9, 2500, 2650, 1.25, 0, "io"), (10.5, 2500, 2600, 1.32, 0), (15.7, 2500, 2700, 1.36, 0)])

@film.scene(0, T[2].start, name="board: the warning", trans="cut", td=.5)
def s1(ctx, t, S):
    BA.draw(ctx, S.T, camA)

@film.scene(T[2].start, T[4].start, name="board: 87 percent vs 50", trans="zoom", td=.5)
def s2(ctx, t, S):
    BA.draw(ctx, S.T, camA)

# ---- Board B: banks all in / $1T (31.47 - 40.21)
BB = bd.Board("dossier_navy")
b1 = BB.card("news", 2500, 1150, 820, rot=-2, t0=31.7, date="BANK EXPOSURE", headline="The Banks Are All In", lines=["Largest US bank holding companies", "now hold nearly $1 trillion", "of exposure to AI infrastructure."], h=660)
b2 = BB.card("doc", 2500, 2000, 760, rot=2, t0=34.6, title="NEARLY $1 TRILLION", date="FED REPORT", lines=["$1T exposure to AI", "infrastructure firms."], size=40)
BB.string(b1, b2, 35.2, ub=(0, .46))
BB.stamp(b1, "ALL IN", 32.2, angle=-10, size=96, u=(.1, .2))
BB.stamp((2500, 2300), "NEARLY $1T", 38.2, angle=-9, size=84)
BB.circle(b2, 0, t0=37.2, phrase="$1T")
camB = BB.cam([(31.3, 2500, 1250, 1.22, 0), (35.2, 2500, 1300, 1.25, 0),
               (36.4, 2500, 2050, 1.25, 0, "io"), (40.2, 2500, 2150, 1.3, 0)])

@film.scene(T[8].start, T[10].start, name="board: banks all in", trans="wipe", td=.5)
def s5(ctx, t, S):
    BB.draw(ctx, S.T, camB)

# ---- Board C: not just a bubble (49.47 - 54.36)
BC = bd.Board("paper_bright")
c1 = BC.card("doc", 2500, 1350, 800, rot=-2, t0=49.6, title="THE FED'S WORRY", date="OCTOBER MINUTES", lines=["Not just a bubble.", "It is worried about prices."], size=40)
BC.circle(c1, 0, t0=50.4, phrase="bubble")
BC.underline(c1, 1, t0=52.4, phrase="prices")
BC.stamp((2500, 1660), "PRICES", 53.2, angle=-10, size=100)
camC = BC.cam([(49.4, 2500, 1320, 1.3, 0), (51.6, 2500, 1360, 1.33, 0), (54.4, 2500, 1400, 1.4, 0)])

@film.scene(T[12].start, T[14].start, name="board: worried about prices", trans="push", td=.5)
def s8(ctx, t, S):
    BC.draw(ctx, S.T, camC)

# ---- Board D: October minutes (73.31 - 79.00)
BD = bd.Board("slate_teal")
d1 = BD.card("doc", 2500, 1320, 800, rot=2, t0=73.5, title="OCTOBER MINUTES", date="FOMC", lines=["The AI buildout is a", "material source of", "inflation risk."], size=40)
BD.underline(d1, 1, t0=75.0, phrase="material source of")
BD.underline(d1, 2, t0=76.6, phrase="inflation risk")
BD.stamp((2500, 1690), "INFLATION RISK", 77.6, angle=-9, size=74)
camD = BD.cam([(73.3, 2500, 1320, 1.3, 0), (76.0, 2500, 1360, 1.36, 0), (79.0, 2500, 1420, 1.44, 0)])

@film.scene(T[18].start, T[19].start, name="board: october minutes", trans="wipe", td=.5)
def s12(ctx, t, S):
    BD.draw(ctx, S.T, camD)

# ---- Board E: 48% and 43% (92.99 - 100.14)
BE = bd.Board("cork_warm")
e1 = BE.card("doc", 2500, 1050, 760, rot=-2, t0=93.2, title="WHAT CONTACTS WORRY ABOUT", date="FED SURVEY", lines=["48% higher long-term rates."], size=42)
e2 = BE.card("doc", 2500, 1750, 760, rot=2, t0=97.1, title="AND FISCAL DEBT", date="FED SURVEY", lines=["43% cite fiscal debt."], size=42)
BE.string(e1, e2, 96.6, ub=(0, .46))
BE.circle(e1, 0, t0=93.8, phrase="48%")
BE.underline(e1, 0, t0=94.8, phrase="higher long-term rates")
BE.stamp((2500, 1300), "48%", 95.0, angle=-10, size=92)
BE.circle(e2, 0, t0=97.6, phrase="43%")
BE.underline(e2, 0, t0=98.2, phrase="fiscal debt")
BE.stamp((2500, 2000), "43%", 98.0, angle=-10, size=92)
camE = BE.cam([(92.9, 2500, 1020, 1.3, 0), (96.0, 2500, 1060, 1.34, 0),
               (97.1, 2500, 1740, 1.3, 0, "io"), (100.1, 2500, 1800, 1.38, 0)])

@film.scene(T[22].start, T[24].start, name="board: 48 and 43 percent", trans="fade", td=.5)
def s16(ctx, t, S):
    BE.draw(ctx, S.T, camE)

# ---- Board F: finale (109.32 - END)
BF = bd.Board("dossier_navy")
f1 = BF.card("news", 2500, 1250, 820, rot=0, t0=109.5, date="THE BOTTOM LINE", headline="The Price Tag", lines=["Wall Street loves AI.", "The Fed put a price on the risk."], h=620)
BF.stamp((2500, 1700), "PRICE TAG ON RISK", 112.4, angle=-9, size=78)
BF.tag(f1, "AI DEBT BOOM", 109.8, (80, -40))
camF = BF.cam([(109.2, 2500, 1250, 1.25, 0), (111.2, 2500, 1300, 1.32, 0), (END, 2500, 1250, 1.18, 0)])

@film.scene(T[27].start, END, name="board: the price tag", trans="zoom", td=.5)
def s19(ctx, t, S):
    BF.draw(ctx, S.T, camF)

# ====================================================================== EMPIRE MAP SCENES
US_BLOB = [[(-97, 32), (-93, 43), (-85, 45), (-76, 42), (-74, 36), (-79, 31), (-90, 30)]]

@film.scene(T[4].start, T[6].start, name="empire: $680B by October", trans="wipe", td=.6)
def e1(ctx, t, S):
    dur = T[6].start - T[4].start
    P = em.MapCam([(0, -87, 38, 32), (dur, -86, 38, 26, "io")]).proj(t)
    em.parchment(ctx); em.basemap(ctx, P, t)
    em.territory(ctx, P, US_BLOB, em.RED, seg(t, .8, 4.2), (-98, 39), t)
    em.city(ctx, P, -98, 39, "DATA CENTERS", seg(t, .5, 1.2), "capital", "r", 40)
    em.city(ctx, P, -74, 40.7, "WALL STREET", seg(t, 1.8, 2.5), "fort", "l", 40)
    em.city(ctx, P, -77, 38.9, "FED", seg(t, 2.7, 3.4), "dot", "l", 40)
    em.route(ctx, P, [(-98, 39), (-88, 41), (-74, 40.7)], em.INK, seg(t, 2.6, 4.2), width=10)
    em.year_plate(ctx, 2026, x=70, y=80, label="DEBT ISSUANCE", u=seg(t, .4, 1.0), w=360)
    em.title_card(ctx, "$680B BY OCTOBER", "ADVANCED COMPUTING DEBT", seg(t, .3, 1.2) * (1 - seg(t, dur - .8, dur)), y=1580)
    em.compass(ctx, 930, 250, 70, t); em.frame(ctx, .9, 30)
    text(ctx, "SCHEMATIC MAP — NOT TO SCALE", CX, 1845, 32, "#4D3520", "sans", align="center", max_w=920)

@film.scene(T[6].start, T[8].start, name="empire: 5x in three years", trans="wipe", td=.6)
def e2(ctx, t, S):
    dur = T[8].start - T[6].start
    P = em.MapCam([(0, -87, 38, 26), (dur, -85, 38, 20, "io")]).proj(t)
    em.parchment(ctx); em.basemap(ctx, P, t)
    em.territory(ctx, P, US_BLOB, em.BLUE, seg(t, .3, 1.4), (-98, 39), t, a=.55)
    em.territory(ctx, P, US_BLOB, em.RED, seg(t, 1.6, 4.6), (-98, 39), t, a=.62)
    em.city(ctx, P, -98, 39, "2023: $130B", seg(t, .4, 1.0), "dot", "r", 38)
    em.city(ctx, P, -88, 35, "OCT 2026: $680B", seg(t, 2.2, 2.9), "capital", "b", 38)
    em.year_plate(ctx, 2026, x=70, y=80, label="DEBT ISSUANCE", u=seg(t, .4, 1.0), w=360)
    em.title_card(ctx, "5× IN THREE YEARS", "NEARLY 1/3 OF IG CORPORATE DEBT", seg(t, .3, 1.2) * (1 - seg(t, dur - .8, dur)), y=1580)
    em.compass(ctx, 930, 250, 70, t); em.frame(ctx, .9, 30)
    text(ctx, "SCHEMATIC MAP — NOT TO SCALE", CX, 1845, 32, "#4D3520", "sans", align="center", max_w=920)

@film.scene(T[11].start, T[12].start, name="empire: $3 trillion", trans="wipe", td=.6)
def e3(ctx, t, S):
    dur = T[12].start - T[11].start
    P = em.MapCam([(0, -86, 38, 30), (dur, -85, 38, 25, "io")]).proj(t)
    em.parchment(ctx); em.basemap(ctx, P, t)
    em.territory(ctx, P, US_BLOB, em.RED, seg(t, .3, 2.0), (-98, 39), t, a=.62)
    em.city(ctx, P, -94, 39, "LEASES", seg(t, .5, 1.1), "dot", "r", 40)
    em.city(ctx, P, -85, 35, "GUARANTEES", seg(t, 1.1, 1.7), "dot", "b", 40)
    em.city(ctx, P, -78, 40.5, "DEBT", seg(t, 1.7, 2.3), "fort", "l", 40)
    em.route(ctx, P, [(-94, 39), (-89, 37), (-85, 35)], em.INK, seg(t, 1.2, 2.6), width=10)
    em.title_card(ctx, "$3 TRILLION+", "WITH LEASES AND GUARANTEES", seg(t, .3, 1.1) * (1 - seg(t, dur - .7, dur)), y=1580)
    em.compass(ctx, 930, 250, 70, t); em.frame(ctx, .9, 30)
    text(ctx, "SCHEMATIC MAP — NOT TO SCALE", CX, 1845, 32, "#4D3520", "sans", align="center", max_w=920)

@film.scene(T[19].start, T[20].start, name="empire: circular financing", trans="wipe", td=.6)
def e4(ctx, t, S):
    dur = T[20].start - T[19].start
    P = em.MapCam([(0, -86, 38, 32), (dur, -85, 38, 27, "io")]).proj(t)
    em.parchment(ctx); em.basemap(ctx, P, t)
    em.territory(ctx, P, US_BLOB, em.RED, seg(t, .3, 1.6), (-98, 39), t, a=.35)
    em.city(ctx, P, -76, 40.5, "WALL STREET", seg(t, .4, 1.0), "fort", "l", 36)
    em.city(ctx, P, -94, 39, "DATA HUB", seg(t, .8, 1.4), "dot", "r", 36)
    em.city(ctx, P, -97, 33, "CHIP HUB", seg(t, 1.2, 1.8), "dot", "r", 36)
    em.city(ctx, P, -83, 33, "LENDERS", seg(t, 1.6, 2.2), "dot", "b", 36)
    em.route(ctx, P, [(-76, 40.5), (-86, 42), (-94, 39)], em.RED, seg(t, .6, 1.6), width=10)
    em.route(ctx, P, [(-94, 39), (-96, 36), (-97, 33)], em.RED, seg(t, 1.2, 2.2), width=10)
    em.route(ctx, P, [(-97, 33), (-90, 31), (-83, 33)], em.RED, seg(t, 1.8, 2.8), width=10)
    em.route(ctx, P, [(-83, 33), (-77, 37), (-76, 40.5)], em.RED, seg(t, 2.4, 3.4), width=10)
    em.territory(ctx, P, [[(-88, 36), (-83, 36), (-83, 40), (-88, 40)]], em.BLUE, seg(t, 4.0, 4.8), (-85, 38), t, a=.65)
    em.title_card(ctx, "CIRCULAR FINANCING", "A FEW FIRMS FUND EACH OTHER", seg(t, .3, 1.1) * (1 - seg(t, 3.4, 4.0)), y=1580)
    em.title_card(ctx, "CONCENTRATION", "AMONG A SMALL NUMBER OF FIRMS", seg(t, 4.2, 5.0) * (1 - seg(t, dur - .8, dur)), y=1580)
    em.compass(ctx, 930, 250, 70, t); em.frame(ctx, .9, 30)
    text(ctx, "SCHEMATIC MAP — NOT TO SCALE", CX, 1845, 32, "#4D3520", "sans", align="center", max_w=920)

@film.scene(T[24].start, T[26].start, name="empire: credit story", trans="wipe", td=.6)
def e5(ctx, t, S):
    dur = T[26].start - T[24].start
    P = em.MapCam([(0, -86, 38, 34), (dur, -85, 38, 28, "io")]).proj(t)
    em.parchment(ctx); em.basemap(ctx, P, t)
    em.territory(ctx, P, US_BLOB, em.RED, seg(t, .3, 1.8), (-93, 39), t, a=.45)
    em.city(ctx, P, -93, 37, "AI CREDIT", seg(t, .4, 1.0), "capital", "r", 38)
    em.city(ctx, P, -77, 41.5, "YOUR BANK", seg(t, .9, 1.5), "fort", "l", 38)
    em.city(ctx, P, -88, 34, "RETIREMENT", seg(t, 1.4, 2.0), "dot", "b", 38)
    em.city(ctx, P, -98, 42, "BORROWING", seg(t, 1.9, 2.5), "dot", "r", 38)
    em.route(ctx, P, [(-93, 37), (-85, 40), (-77, 41.5)], em.INK, seg(t, 1.0, 2.0), width=9)
    em.route(ctx, P, [(-93, 37), (-90, 35), (-88, 34)], em.INK, seg(t, 1.5, 2.4), width=9)
    em.route(ctx, P, [(-93, 37), (-95, 40), (-98, 42)], em.INK, seg(t, 2.0, 2.9), width=9)
    em.title_card(ctx, "IT'S A CREDIT STORY", "NOT JUST A TECH STORY", seg(t, .3, 1.1) * (1 - seg(t, dur - .8, dur)), y=1580)
    em.compass(ctx, 930, 250, 70, t); em.frame(ctx, .9, 30)
    text(ctx, "SCHEMATIC MAP — NOT TO SCALE", CX, 1845, 32, "#4D3520", "sans", align="center", max_w=920)

# ====================================================================== 2D WATER SCENES
@film.scene(T[10].start, T[11].start, name="water: $800B on balance sheet", trans="fade", td=.6)
def w1(ctx, t, S):
    wt.ocean(ctx, t, 500, "tropical", cam_x=t * 12)
    wt.particles(ctx, t, 50, cam_x=t * 16, top=500)
    wt.seabed(ctx, t, 1760)
    wt.school(ctx, 760, 1500 - 160 * seg(t, 0, 5), t, 14, 5, .7)
    wt.bubbles(ctx, 540, 1400, t, .8, seed=3, rise=200)
    wt.counter(ctx, 90, 150, 900, 240, "AI DEBT ON BALANCE SHEETS", 0, 800, seg(t, .6, 3.4), fmt="${:,.0f}", unit="$ BILLION BY YEAR-END 2026", c="#FFD27A")
    text(ctx, "$800B", CX, 840, 150, "#FFFFFF", "display", align="center", a=seg(t, .8, 1.6), shadow=("#000", 0, 5, .6))
    text(ctx, "PROJECTED BY YEAR-END 2026", CX, 910, 42, "#FFE2B0", "sans", align="center", a=seg(t, 1.1, 1.9), track=.06)

@film.scene(T[14].start, T[15].start, name="water: journal Jefferson", trans="fade", td=.6)
def w2(ctx, t, S):
    wt.journal(ctx, t, ["The AI build-out is pushing up", "demand and inflation right now.", "— Fed Vice Chair, Nov 2026"],
               seg(t, .4, 4.2), date="FED STABILITY REPORT", title="Field Notes",
               underline=(1, "demand and inflation"), ink_u=seg(t, 3.6, 4.6))

@film.scene(T[15].start, T[17].start, name="water: pig through the python", trans="wipe", td=.6)
def w3(ctx, t, S):
    wt.ocean(ctx, t, 430, "emerald_river", cam_x=t * 14)
    wt.particles(ctx, t, 55, cam_x=t * 22, top=430)
    wt.seabed(ctx, t, 1780, kind="kelp")
    x = lerp(120, 1180, seg(t, .3, 7.8))
    wt.creature(ctx, "croc", x, 1120 + 18 * math.sin(t * 1.2), 1.0, t, flip=False, jaw=.55 * smooth(seg(t, 2.6, 4.4)), speed=2.6)
    wt.school(ctx, x + 330, 1050 + 20 * math.sin(t * 1.5), t, 12, 4, .5)
    wt.bubbles(ctx, 540, 1380, t, 1.2, seed=5, rise=190)
    rrect(ctx, 60, 196, 960, 232, 26); fill(ctx, "#072B22", .62)
    text(ctx, "PIG THROUGH THE PYTHON", CX, 300, 78, "#FFFFFF", "display", align="center", max_w=900, shadow=("#000", 0, 5, .6))
    text(ctx, "THE ECONOMY CAN'T DIGEST IT THAT FAST", CX, 382, 36, "#FFE2B0", "sans", align="center", max_w=880, shadow=("#000", 0, 3, .5))

@film.scene(T[17].start, T[18].start, name="water: PPI +32%", trans="fade", td=.6)
def w4(ctx, t, S):
    wt.hud_bg(ctx, t, "PRICE SHOCK", "PRODUCER PRICES / ELECTRICAL COMPONENTS", seg(t, .2, 1.2))
    wt.donut(ctx, CX, 760, 210, .32, "ELECTRICAL COMPONENTS", seg(t, .8, 3.2), c=wt.AMBER, sub="YEAR OVER YEAR")
    wt.counter(ctx, 120, 1180, 840, 250, "PRODUCER PRICE JUMP", 0, 32, seg(t, 1.0, 3.4), fmt="{:.0f}", unit="PERCENT IN A YEAR", c=wt.AMBER)
    wt.stamp(ctx, 820, 520, "+32%", t, 3.6, c=wt.AMBER, angle=-10, size=96)

@film.scene(T[20].start, T[21].start, name="water: what if AI disappoints", trans="wipe", td=.5)
def w5(ctx, t, S):
    wt.ocean(ctx, t, 560, "dusk", cam_x=t * 10)
    wt.particles(ctx, t, 50, cam_x=t * 14, top=560)
    wt.seabed(ctx, t, 1780)
    x = lerp(-220, 1300, seg(t, .2, 3.0))
    wt.creature(ctx, "shark", x, 1150 + 14 * math.sin(t * 1.3), 0.95, t, flip=False, mode="sil")
    wt.bubbles(ctx, 540, 1420, t, .4, seed=6, rise=180)
    text(ctx, "WHAT IF AI RETURNS", CX, 280, 86, "#FFFFFF", "display", align="center", max_w=940, shadow=("#000", 0, 5, .6))
    text(ctx, "DISAPPOINT?", CX, 390, 110, "#FFD27A", "display", align="center", max_w=940, shadow=("#000", 0, 5, .6))

@film.scene(T[21].start, T[22].start, name="water: correction", trans="fade", td=.5)
def w6(ctx, t, S):
    wt.ocean(ctx, t, -1, "night")
    wt.particles(ctx, t, 50, top=0)
    u = seg(t, .2, 2.2)
    pts = [(150, 620), (300, 760), (420, 700), (560, 980), (680, 900), (820, 1280), (930, 1450)]
    q = part(spline_pts(pts, 10), u)
    if len(q) > 1:
        poly(ctx, q, False); stroke(ctx, "#FF5C4D", 16, .18, keep=True); stroke(ctx, "#FF5C4D", 6)
    for txt, yy, tt in (("MARKET CORRECTION", 1480, .3), ("TIGHTER CREDIT", 1560, 1.0), ("SLOWER GROWTH", 1640, 1.7)):
        text(ctx, txt, CX, yy, 56, "#FFFFFF", "cond", True, align="center", a=seg(t, tt, tt + .5), track=.06, shadow=("#000", 0, 4, .5))
    text(ctx, "IF AI RETURNS DISAPPOINT", CX, 260, 46, "#FFD27A", "sans", align="center", a=.95, track=.08)

@film.scene(T[26].start, T[27].start, name="water: journal your bank", trans="fade", td=.6)
def w7(ctx, t, S):
    wt.journal(ctx, t, ["Your bank. Your retirement.", "Your borrowing costs.", "All tied to AI credit."],
               seg(t, .4, 3.6), date="THE BOTTOM LINE", title="For You",
               underline=(2, "tied to AI credit"), ink_u=seg(t, 3.2, 4.2))

# ====================================================================== SOUND
film.voice("voice.mp3")
film.bed("drone", 0, T[4].start, .5)
film.bed("epic", T[4].start, T[8].start, .35).bed("wind", T[4].start, T[8].start, .35)
film.bed("drone", T[8].start, T[10].start, .5)
film.bed("underwater", T[10].start, T[11].start, .7)
film.bed("epic", T[11].start, T[12].start, .35).bed("wind", T[11].start, T[12].start, .35)
film.bed("drone", T[12].start, T[14].start, .5)
film.bed("room", T[14].start, T[15].start, .75)
film.bed("underwater", T[15].start, T[17].start, .7)
film.bed("room", T[17].start, T[18].start, .75)
film.bed("drone", T[18].start, T[19].start, .5)
film.bed("epic", T[19].start, T[20].start, .35).bed("wind", T[19].start, T[20].start, .35)
film.bed("underwater", T[20].start, T[22].start, .7)
film.bed("drone", T[22].start, T[24].start, .5)
film.bed("epic", T[24].start, T[26].start, .35).bed("wind", T[24].start, T[26].start, .35)
film.bed("room", T[26].start, T[27].start, .75)
film.bed("drone", T[27].start, END, .55)
film.cue(.5, "paper", gain=.5).cue(1.2, "keys", n=13, gain=.5)
film.cue(T.at("top threat") - .03, "scratch", dur=.5, gain=.6)
film.cue(T.at("fifty percent") - .03, "stamp", gain=.6)
film.cue(T[4].start - .03, "whoosh", gain=.5).cue(T.at("six hundred eighty") - .03, "ink", dur=1.4, gain=.6)
film.cue(T[6].start - .03, "whoosh", gain=.5).cue(T.at("twenty twenty-three") - .03, "ink", dur=1.2, gain=.5)
film.cue(T.at("one trillion") - .03, "stamp", gain=.6)
film.cue(T.at("eight hundred billion") - .03, "bubbles", gain=.5)
film.cue(T[11].start - .03, "whoosh", gain=.5).cue(T.at("three trillion") - .03, "ink", dur=1.0, gain=.5)
film.cue(T.at("prices.") - .03, "stamp", gain=.6)
film.cue(T[14].start, "paper", gain=.6).cue(T.at("demand and inflation") - .03, "scratch", dur=.6, gain=.5)
film.cue(T[15].start - .03, "whoosh", gain=.5).cue(T.at("python") - .03, "bubbles", gain=.5)
film.cue(T.at("thirty-two") - .03, "data", dur=1.6, gain=.5).cue(T.at("thirty-two") + 1.4, "stamp", gain=.5)
film.cue(T[18].start - .03, "whoosh", gain=.5).cue(T.at("inflation risk") - .03, "stamp", gain=.6)
film.cue(T[19].start - .03, "whoosh", gain=.5).cue(T.at("circular financing") - .03, "ink", dur=1.2, gain=.5)
film.cue(T[20].start - .03, "whoosh", gain=.5).cue(T[21].start - .03, "impact", weight=.6)
film.cue(T[22].start - .03, "pop", gain=.5).cue(T.at("forty-three") - .03, "pop", gain=.5)
film.cue(T[24].start - .03, "whoosh", gain=.5)
film.cue(T[26].start, "paper", gain=.6).cue(T.at("tied to it") - .03, "scratch", dur=.6, gain=.5)
film.cue(T[27].start - .03, "whoosh", gain=.5).cue(T.at("price tag") - .03, "stamp", gain=.6)

if __name__ == "__main__":
    film.run()
