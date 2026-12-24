import sys
from pathlib import Path
SKILL = Path(r"/home/lnp/PROJECTS/2d-animation")
sys.path.insert(0, str(SKILL / "scripts"))
from techcm import *
from techcm import stick as st, board as bd, empire as em, water as wt, stick_scenes as sc

em.set_palette("vibrant")
T = Timing.load("timing.json")
film = Film(preset="shorts", finish="golden_hour", fade_in=.4, fade_out=.8)
END = T[len(T) - 1].end + 1.4
CX = 540
SPLIT = T[13].start  # 47.21 — story 2 begins
S1C = "#FFB84D"      # warm accent for story 1
S2C = "#7ED3FF"      # cool accent for story 2

# ---------- shared helpers (portrait, screen space) ----------
def card(ctx, t, t0, x, y, w, h, title, sub, accent="#FFB84D"):
    u = seg(t, t0, t0 + .45)
    if u <= 0:
        return
    k = max(.05, back_out(u))
    cw, ch = w * k, h * k
    rrect(ctx, x - cw / 2, y - ch / 2, cw, ch, 24)
    fill(ctx, "#141826", .92)
    stroke(ctx, accent, 5)
    if k > .55:
        text(ctx, title, x, y + 14, 62, "#FFFFFF", "display", align="center", max_w=w - 40)
        text(ctx, sub, x, y + 64, 34, accent, "sans", True, align="center", max_w=w - 40)

def story_pill(ctx, label, accent):
    w = 34 + len(label) * 16.5
    x1, y, h = 1040, 48, 56
    rrect(ctx, x1 - w, y, w, h, 28); fill(ctx, "#0E1220", .84); stroke(ctx, accent, 3)
    text(ctx, label, x1 - w / 2, y + 37, 26, accent, "sans", True, align="center", track=.04)

def part_banner(ctx, t, t0, num, name, accent):
    u_in = seg(t, t0, t0 + .3)
    u_out = seg(t, t0 + .85, t0 + 1.2)
    a = u_in * (1 - u_out)
    if a <= 0:
        return
    dx = (1 - ease_io(u_in)) * 900
    ctx.rectangle(0, 720, 1080, 360); fill(ctx, "#0B0E1A", .84 * a)
    ctx.rectangle(0, 720, 1080, 10); fill(ctx, accent, a)
    ctx.rectangle(0, 1070, 1080, 10); fill(ctx, accent, a)
    text(ctx, "STORY " + num, CX + dx, 830, 46, accent, "sans", True, align="center", track=.24, a=a)
    text(ctx, name, CX - dx * .4, 960, 100, "#FFFFFF", "display", align="center", max_w=960, a=a)

# ====================================================================== PART 1 — HOUSING
# ---- Board A: hook + sales collapse (0.00 - 4.98, 10.51 - 15.46)
BA = bd.Board("cork_warm")
a1 = BA.card("news", 2500, 820, 760, rot=-3, t0=.3, date="STORY 1 · U.S. HOUSING", headline="Strong Economy. Broken Housing.", lines=["Existing-home sales hit a 16-year low."], h=660)
a2 = BA.card("doc", 2500, 1700, 760, rot=2, t0=10.7, title="SALES DOWN 14.7%", date="NOV 2026", lines=["3.49 million annual rate.", "Lowest since July 2010."], size=38)
BA.string(a1, a2, 11.6, ub=(0, .46))
BA.stamp(a1, "16-YEAR LOW", T.at("sixteen-year low") - .05, angle=-11, size=88, u=(.12, .24))
BA.stamp((2500, 1950), "LOWEST SINCE 2010", T[4].start + .1, angle=-9, size=64)
bcamA = BA.cam([
    (0, 2500, 960, 1.30, 0), (4.6, 2500, 1000, 1.28, 0),
    (10.5, 2500, 1680, 1.28, 0), (13.4, 2500, 1700, 1.30, 0), (15.4, 2500, 1730, 1.34, 0),
])

@film.scene(0, T[2].start, name="story 1: strong economy broken housing", trans="cut", td=.5)
def board_a1(ctx, t, S):
    BA.draw(ctx, S.T, bcamA)
    story_pill(ctx, "STORY 1 · HOUSING", S1C)
    part_banner(ctx, S.T, 0.0, "1", "HOUSING", S1C)

@film.scene(T[3].start, T[5].start, name="story 1: sales down 14.7 percent", trans="zoom", td=.5)
def board_a2(ctx, t, S):
    BA.draw(ctx, S.T, bcamA)
    story_pill(ctx, "STORY 1 · HOUSING", S1C)

# ---- Stickman: sales drop -6.2% (4.98 - 10.51)
@film.scene(T[2].start, T[3].start, name="story 1: sales drop 6.2 percent", trans="whip", td=.5)
def stick_sales(ctx, t, S):
    dur = T[3].start - T[2].start
    cam = Cam([(0, 540, 1120, 1.28, 0), (dur, 540, 1160, 1.42, 0)], hand=3)
    cam.apply(ctx, t)
    sc.draw("study_desk", ctx, S.T, night=False)
    st.person(ctx, 380, sc.FY(), 1.12, S.T, "hero", 1, "worried", **sc.act_typing(S.T), rim=sc.info("study_desk")["rim"])
    ctx.identity_matrix()
    card(ctx, S.T, T[2].start + .15, CX, 300, 880, 220, "-6.2%", "EXISTING HOME SALES", "#FF7A59")
    card(ctx, S.T, T[2].start + 2.6, CX, 1520, 880, 200, "3.49 MILLION", "ANNUAL SALES RATE", S1C)
    story_pill(ctx, "STORY 1 · HOUSING", S1C)

# ---- Water: median price $409,400 (15.46 - 21.79)
@film.scene(T[5].start, T[7].start, name="story 1: median price slips", trans="fade", td=.6)
def water_price(ctx, t, S):
    wt.ocean(ctx, t, 520, "sunset", cam_x=t * 14)
    wt.particles(ctx, t, 50, cam_x=t * 20, top=520)
    wt.seabed(ctx, t, 1780)
    wt.school(ctx, 720, 1620 - 120 * seg(t, 0, 6.3), t, 14, 5, .7)
    wt.bubbles(ctx, 540, 1400, t, .6, seed=7, rise=170)
    wt.counter(ctx, 90, 150, 900, 230, "MEDIAN HOME PRICE", 0, 409400, seg(t, .5, 3.6), fmt="${:,.0f}", unit="EXISTING HOMES · NOV 2026", c="#FFD27A")
    u = seg(S.T, T[6].start + .05, T[6].start + .5)
    if u > 0:
        text(ctx, "-0.1% Y/Y", CX, 900, 130, "#FF7A59", "display", align="center", a=u, shadow=("#000", 0, 4, .6))
        text(ctx, "SECOND STRAIGHT YEARLY DECLINE", CX, 980, 40, "#FFE2B0", "sans", True, align="center", a=u, track=.06, max_w=960)
    story_pill(ctx, "STORY 1 · HOUSING", S1C)

# ---- Stickman: mortgage 7.20% vs 6.24% (21.79 - 27.54)
@film.scene(T[7].start, T[8].start, name="story 1: mortgage 7.20 percent", trans="push", td=.5)
def stick_mortgage(ctx, t, S):
    dur = T[8].start - T[7].start
    cam = Cam([(0, 430, 1130, 1.30, 0), (dur, 450, 1170, 1.50, 0)], hand=3)
    cam.apply(ctx, t)
    sc.draw("living_room", ctx, S.T, night=False)
    st.person(ctx, 360, sc.FY(), 1.12, S.T, "hero", 1, "worried", dict(l="hip", r="phone"), None, (0, .3), sit=True, rim=sc.info("living_room")["rim"], hold=st.phone)
    ctx.identity_matrix()
    card(ctx, S.T, T[7].start + .15, CX, 300, 880, 220, "7.20%", "30-YEAR MORTGAGE AVERAGE", "#FF7A59")
    card(ctx, S.T, T[7].start + 2.7, CX, 1520, 880, 200, "6.24%", "A YEAR AGO", S1C)
    story_pill(ctx, "STORY 1 · HOUSING", S1C)

# ---- Board B: affordability (27.54 - 32.10)
BB = bd.Board("paper_bright")
b1 = BB.card("doc", 2500, 1300, 780, rot=-2, t0=27.7, title="AFFORDABILITY INDEX", date="NOV 2026", lines=["104.3 today.", "Historical average: 126.2."], size=42)
BB.underline(b1, 0, t0=28.9, phrase="104.3")
BB.stamp((2500, 1520), "WELL BELOW AVERAGE", 30.2, angle=-8, size=64)
bcamB = BB.cam([(27.5, 2500, 1280, 1.3, 0), (29.2, 2500, 1320, 1.34, 0), (32.1, 2500, 1380, 1.42, 0)])

@film.scene(T[8].start, T[9].start, name="story 1: affordability out of reach", trans="wipe", td=.5)
def board_b(ctx, t, S):
    BB.draw(ctx, S.T, bcamB)
    story_pill(ctx, "STORY 1 · HOUSING", S1C)

# ---- Empire: Warsh admits housing wrong direction (32.10 - 37.39)
US_BLOB = [[(-97, 32), (-93, 43), (-85, 45), (-76, 42), (-74, 36), (-79, 31), (-90, 30)]]

@film.scene(T[9].start, T[10].start, name="story 1: wrong direction", trans="wipe", td=.6)
def empire_warsh(ctx, t, S):
    dur = T[10].start - T[9].start
    P = em.MapCam([(0, -86, 38, 28), (dur, -85, 38, 23, "io")]).proj(t)
    em.parchment(ctx); em.basemap(ctx, P, t)
    em.territory(ctx, P, US_BLOB, em.RED, seg(t, .5, 3.2), (-93, 38), t, a=.55)
    em.city(ctx, P, -93, 40, "HOUSING", seg(t, .5, 1.2), "capital", "r", 42)
    em.city(ctx, P, -77, 38.9, "THE FED", seg(t, 1.5, 2.2), "fort", "l", 42)
    em.route(ctx, P, [(-93, 40), (-85, 39), (-77, 38.9)], em.INK, seg(t, 1.8, 3.4), width=11)
    em.year_plate(ctx, 2026, x=70, y=80, label="FED CHAIR WARSH", u=seg(t, .4, 1.0), w=380)
    em.title_card(ctx, "WRONG DIRECTION", "HOUSING, PER FED CHAIR KEVIN WARSH", seg(t, .3, 1.2) * (1 - seg(t, dur - .8, dur)), y=1580)
    em.compass(ctx, 930, 250, 70, t); em.frame(ctx, .9, 30)
    text(ctx, "SCHEMATIC MAP — NOT TO SCALE", CX, 1845, 32, "#4D3520", "sans", align="center", max_w=920)
    story_pill(ctx, "STORY 1 · HOUSING", S1C)

# ---- Stickman: HELOC boom (37.39 - 43.28)
@film.scene(T[10].start, T[11].start, name="story 1: heloc boom", trans="whip", td=.5)
def stick_heloc(ctx, t, S):
    dur = T[11].start - T[10].start
    cam = Cam([(0, 500, 1130, 1.28, 0), (dur, 480, 1160, 1.40, 0)], hand=3)
    cam.apply(ctx, t)
    sc.draw("office_cubicle", ctx, S.T, night=False)
    st.person(ctx, 430, sc.FY(), 1.12, S.T, "hero", 1, "think", **sc.act_typing(S.T), rim=sc.info("office_cubicle")["rim"])
    ctx.identity_matrix()
    card(ctx, S.T, T[10].start + .15, CX, 300, 880, 220, "$481 BILLION", "HELOC BALANCES", S1C)
    card(ctx, S.T, T[10].start + 2.4, CX, 1520, 880, 200, "+$23 BILLION", "BIGGEST JUMP SINCE 2005", "#FF7A59")
    story_pill(ctx, "STORY 1 · HOUSING", S1C)

# ---- Board C: story 1 finale (43.28 - 47.21)
BC = bd.Board("cork_warm", seed=7)
c1 = BC.card("news", 2500, 1250, 820, rot=0, t0=43.4, date="STORY 1 · THE BOTTOM LINE", headline="The Squeeze Stays", lines=["Buyers locked out.", "Sellers stuck.", "Until rates fall."], h=720)
BC.stamp((2500, 1700), "STUCK", 45.9, angle=-10, size=96)
bcamC = BC.cam([(43.2, 2500, 1200, 1.26, 0), (44.6, 2500, 1250, 1.3, 0), (END, 2500, 1280, 1.3, 0)])

@film.scene(T[11].start, SPLIT, name="story 1: the squeeze stays", trans="zoom", td=.5)
def board_c(ctx, t, S):
    BC.draw(ctx, S.T, bcamC)
    story_pill(ctx, "STORY 1 · HOUSING", S1C)

# ====================================================================== PART 2 — HOUSEHOLD DEBT
# ---- Board D: story 2 hook (47.21 - 51.93)
BD = bd.Board("dossier_navy")
d1 = BD.card("news", 2500, 980, 760, rot=-3, t0=47.35, date="STORY 2 · HOUSEHOLD DEBT", headline="Holiday Spending Looks Strong.", lines=["Your statement tells another story."], h=680)
BD.stamp((2500, 1450), "THE OTHER SIDE", T[14].start + .35, angle=-10, size=74)
bcamD = BD.cam([(47.2, 2500, 980, 1.28, 0), (49.6, 2500, 1020, 1.26, 0), (51.9, 2500, 1060, 1.32, 0)])

@film.scene(SPLIT, T[15].start, name="story 2: holiday spending looks strong", trans="wipe", td=.6)
def board_d(ctx, t, S):
    BD.draw(ctx, S.T, bcamD)
    story_pill(ctx, "STORY 2 · DEBT", S2C)
    part_banner(ctx, S.T, SPLIT, "2", "HOUSEHOLD DEBT", S2C)

# ---- Water: retail sales $748.7B (51.93 - 60.07)
@film.scene(T[15].start, T[16].start, name="story 2: retail sales 748.7 billion", trans="fade", td=.6)
def water_retail(ctx, t, S):
    wt.ocean(ctx, t, 500, "tropical", cam_x=t * 12)
    wt.particles(ctx, t, 50, cam_x=t * 16, top=500)
    wt.seabed(ctx, t, 1780)
    wt.school(ctx, 760, 1500 - 140 * seg(t, 0, 8), t, 14, 5, .7)
    wt.bubbles(ctx, 540, 1400, t, .8, seed=3, rise=200)
    wt.counter(ctx, 90, 150, 900, 240, "NOVEMBER RETAIL SALES", 0, 748.7, seg(t, .5, 3.4), fmt="${:,.1f}", unit="$ BILLION", c=S2C)
    text(ctx, "$748.7B", CX, 820, 140, "#FFFFFF", "display", align="center", a=seg(t, .8, 1.6), shadow=("#000", 0, 5, .6))
    text(ctx, "+6.2% FROM A YEAR AGO", CX, 900, 52, "#FFE2B0", "sans", True, align="center", a=seg(t, 1.4, 2.2), track=.06)
    story_pill(ctx, "STORY 2 · DEBT", S2C)

# ---- Stickman: market stall, 220M shoppers + $346.73 (60.07 - 68.78)
@film.scene(T[16].start, T[18].start, name="story 2: 220 million shoppers", trans="whip", td=.5)
def stick_shoppers(ctx, t, S):
    dur = T[18].start - T[16].start
    cam = Cam([(0, 540, 1080, 1.08, 0), (dur, 540, 1120, 1.28, 0)], hand=3)
    cam.apply(ctx, t)
    sc.draw("market_stall", ctx, S.T, time="festival")
    rim = sc.info("market_stall")["rim"]
    st.person(ctx, 420, sc.GY(), 1.02, S.T, "boss", 1, "happy", dict(l="down", r="wave"), None, (.6, 0), rim=rim)
    st.person(ctx, 760, sc.GY(), 1.08, S.T, "hero", -1, "happy", dict(l="hold_up", r="down"), None, (-.5, 0), rim=rim)
    ctx.identity_matrix()
    card(ctx, S.T, T[16].start + .15, CX, 300, 900, 220, "220 MILLION", "SHOPPED THANKSGIVING TO CYBER MONDAY", S2C)
    card(ctx, S.T, T[17].start + .15, CX, 1520, 880, 200, "$346.73", "AVERAGE HOLIDAY SPEND", S2C)
    story_pill(ctx, "STORY 2 · DEBT", S2C)

# ---- Pivot: now the other side (68.78 - 70.02)
@film.scene(T[18].start, T[19].start, name="story 2: now the other side", trans="cut", td=.4)
def pivot(ctx, t, S):
    ctx.rectangle(0, 0, 1080, 1920); fill(ctx, "#0C1526")
    u = seg(S.T, T[18].start + .05, T[18].start + .5)
    k = max(.05, back_out(u))
    text(ctx, "NOW", CX, 820, 92, S2C, "display", align="center", a=u, track=.12)
    text(ctx, "THE OTHER SIDE", CX, 980, 130, "#FFFFFF", "display", align="center", max_w=960, a=u)
    rrect(ctx, CX - 420 * k, 1060, 840 * k, 10, 5); fill(ctx, S2C, .9)
    text(ctx, "THE DEBT LEDGER", CX, 1150, 44, "#FFD9A0", "sans", True, align="center", track=.16, a=seg(S.T, T[18].start + .25, T[18].start + .65))
    story_pill(ctx, "STORY 2 · DEBT", S2C)

# ---- Empire: household debt $19.1T (70.02 - 77.99)
@film.scene(T[19].start, T[20].start, name="story 2: household debt 19.1 trillion", trans="wipe", td=.6)
def empire_debt(ctx, t, S):
    dur = T[20].start - T[19].start
    P = em.MapCam([(0, -87, 38, 30), (dur, -86, 38, 24, "io")]).proj(t)
    em.parchment(ctx); em.basemap(ctx, P, t)
    em.territory(ctx, P, US_BLOB, em.BLUE, seg(t, .4, 4.8), (-93, 39), t, a=.6)
    em.city(ctx, P, -95, 38, "MORTGAGES", seg(t, .5, 1.2), "capital", "r", 40)
    em.city(ctx, P, -80, 40, "CARDS", seg(t, 1.6, 2.3), "fort", "l", 40)
    em.city(ctx, P, -85, 34, "AUTO", seg(t, 2.4, 3.1), "dot", "b", 40)
    em.route(ctx, P, [(-95, 38), (-87, 39), (-80, 40)], em.INK, seg(t, 2.0, 3.6), width=10)
    em.year_plate(ctx, 2026, x=70, y=80, label="HOUSEHOLD DEBT", u=seg(t, .4, 1.0), w=380)
    em.title_card(ctx, "$19.1 TRILLION", "UP $334 BILLION IN ONE QUARTER", seg(t, .3, 1.2) * (1 - seg(t, dur - .8, dur)), y=1580)
    em.compass(ctx, 930, 250, 70, t); em.frame(ctx, .9, 30)
    text(ctx, "SCHEMATIC MAP — NOT TO SCALE", CX, 1845, 32, "#4D3520", "sans", align="center", max_w=920)
    story_pill(ctx, "STORY 2 · DEBT", S2C)

# ---- Board E: 5% delinquent (77.99 - 79.63)
BE = bd.Board("slate_teal")
e1 = BE.card("doc", 2500, 1250, 780, rot=-2, t0=78.0, title="5.0% OF ALL DEBT", date="Q3 2026", lines=["In some stage of delinquency.", "Up 0.3 points in a quarter."], size=42)
bcamE = BE.cam([(77.9, 2500, 1230, 1.3, 0), (79.6, 2500, 1270, 1.36, 0)])

@film.scene(T[20].start, T[21].start, name="story 2: five percent delinquent", trans="zoom", td=.4)
def board_e(ctx, t, S):
    BE.draw(ctx, S.T, bcamE)
    story_pill(ctx, "STORY 2 · DEBT", S2C)

# ---- Stickman: credit cards 12.9% vs 8.4% (79.63 - 87.78)
@film.scene(T[21].start, T[22].start, name="story 2: credit cards 12.9 percent", trans="whip", td=.5)
def stick_cards(ctx, t, S):
    dur = T[22].start - T[21].start
    cam = Cam([(0, 420, 1140, 1.28, 0), (dur, 420, 1170, 1.44, 0)], hand=3)
    cam.apply(ctx, t)
    sc.draw("kitchen", ctx, S.T, night=True)
    st.person(ctx, 330, sc.FY(), 1.12, S.T, "hero", 1, "worried", dict(l="hip", r="phone"), None, (0, .4), rim=sc.info("kitchen")["rim"], hold=st.phone)
    ctx.identity_matrix()
    card(ctx, S.T, T[21].start + .15, CX, 300, 880, 220, "12.9%", "CREDIT CARDS 90+ DAYS LATE", "#FF7A59")
    if S.T >= T.at("versus eight point four") - .15:
        card(ctx, S.T, T.at("versus eight point four") - .15, CX, 1520, 880, 200, "8.4%", "BEFORE THE PANDEMIC", S2C)
    story_pill(ctx, "STORY 2 · DEBT", S2C)

# ---- Board F: student + auto loans (87.78 - 91.31)
BG = bd.Board("dossier_navy", seed=9)
g1 = BG.card("doc", 2500, 1000, 720, rot=-3, t0=87.8, title="STUDENT LOANS", date="90+ DAYS LATE", lines=["10.9% seriously delinquent."], size=38)
g2 = BG.card("doc", 2500, 1720, 720, rot=3, t0=88.85, title="AUTO LOANS", date="90+ DAYS LATE", lines=["5.7% seriously delinquent."], size=38)
BG.string(g1, g2, 89.2, ub=(0, .46))
BG.circle(g1, 0, t0=88.0, phrase="10.9%")
BG.circle(g2, 0, t0=89.0, phrase="5.7%")
bcamG = BG.cam([(87.7, 2500, 1380, 1.26, 0), (89.0, 2500, 1400, 1.26, 0), (91.3, 2500, 1480, 1.34, 0)])

@film.scene(T[22].start, T[24].start, name="story 2: student and auto loans", trans="zoom", td=.4)
def board_f(ctx, t, S):
    BG.draw(ctx, S.T, bcamG)
    story_pill(ctx, "STORY 2 · DEBT", S2C)

# ---- Stickman: still spending, borrowed money (91.31 - 99.06)
@film.scene(T[24].start, T[26].start, name="story 2: borrowed money at higher rates", trans="fade", td=.5)
def stick_borrowed(ctx, t, S):
    dur = T[26].start - T[24].start
    cam = Cam([(0, 430, 1130, 1.30, 0), (dur, 450, 1170, 1.48, 0)], hand=3)
    cam.apply(ctx, t)
    sc.draw("living_room", ctx, S.T, night=True)
    st.person(ctx, 360, sc.FY(), 1.12, S.T, "hero", 1, "think", dict(l="hip", r="phone"), None, (0, .35), sit=True, rim=sc.info("living_room")["rim"], hold=st.phone)
    ctx.identity_matrix()
    if S.T < T[25].start:
        card(ctx, S.T, T[24].start + .15, CX, 300, 880, 220, "STILL SPENDING", "RETAIL SALES UP 6.2%", S2C)
    else:
        card(ctx, S.T, T[25].start + .12, CX, 300, 880, 220, "BORROWED MONEY", "AT HIGHER RATES", "#FF7A59")
    story_pill(ctx, "STORY 2 · DEBT", S2C)

# ---- Board G: story 2 finale (99.06 - END)
BH = bd.Board("dossier_navy", seed=5)
h1 = BH.card("news", 2500, 1220, 820, rot=0, t0=99.2, date="STORY 2 · THE BOTTOM LINE", headline="The Bill Comes Due", lines=["More spending on borrowed money.", "Higher rates.", "The bill arrives in 2027."], h=740)
BH.stamp(h1, "2027", T[26].start + 1.3, angle=-10, size=112, u=(.12, .3))
bcamH = BH.cam([(99.0, 2500, 1180, 1.26, 0), (100.6, 2500, 1220, 1.3, 0), (END, 2500, 1260, 1.3, 0)])

@film.scene(T[26].start, END, name="story 2: the bill comes due", trans="zoom", td=.5)
def board_g(ctx, t, S):
    BH.draw(ctx, S.T, bcamH)
    story_pill(ctx, "STORY 2 · DEBT", S2C)

# ====================================================================== SOUND
film.voice("voice.mp3")
# story 1 beds
film.bed("drone", 0, T[2].start, .5)
film.bed("room", T[2].start, T[3].start, .8)
film.bed("drone", T[3].start, T[5].start, .5)
film.bed("underwater", T[5].start, T[7].start, .7)
film.bed("room", T[7].start, T[8].start, .8)
film.bed("drone", T[8].start, T[9].start, .5)
film.bed("epic", T[9].start, T[10].start, .35).bed("wind", T[9].start, T[10].start, .35)
film.bed("room", T[10].start, T[11].start, .8)
film.bed("drone", T[11].start, SPLIT, .55)
# story 2 beds
film.bed("drone", SPLIT, T[15].start, .5)
film.bed("underwater", T[15].start, T[16].start, .7)
film.bed("warm", T[16].start, T[18].start, .55)
film.bed("drone", T[18].start, T[19].start, .5)
film.bed("epic", T[19].start, T[20].start, .35).bed("wind", T[19].start, T[20].start, .35)
film.bed("drone", T[20].start, T[21].start, .5)
film.bed("room", T[21].start, T[22].start, .75)
film.bed("drone", T[22].start, T[24].start, .5)
film.bed("room", T[24].start, T[26].start, .75)
film.bed("drone", T[26].start, END, .55)

# story 1 cues
film.cue(.35, "paper", gain=.5).cue(.5, "whoosh", gain=.45)
film.cue(T.at("sixteen-year low") - .03, "stamp", gain=.6)
film.cue(T[2].start - .03, "whoosh", gain=.5).cue(T.at("six point two") - .03, "pop", gain=.6)
film.cue(T[3].start - .03, "whoosh", gain=.5).cue(T.at("fourteen point seven") - .03, "stamp", gain=.55)
film.cue(T[4].start - .03, "ink", dur=1.0, gain=.5)
film.cue(T[5].start - .03, "whoosh", gain=.5).cue(T.at("four hundred nine") - .03, "bubbles", gain=.5)
film.cue(T[6].start - .03, "stamp", gain=.55)
film.cue(T[7].start - .03, "whoosh", gain=.5).cue(T.at("seven point two") - .03, "pop", gain=.6)
film.cue(T[7].start + 2.7, "ding", gain=.45)
film.cue(T[8].start - .03, "whoosh", gain=.5).cue(T.at("long-run average") - .03, "stamp", gain=.55)
film.cue(T[9].start - .03, "whoosh", gain=.5).cue(T.at("Kevin Warsh") - .03, "ink", dur=1.2, gain=.5)
film.cue(T.at("wrong direction") - .03, "stamp", gain=.6)
film.cue(T[10].start - .03, "whoosh", gain=.5).cue(T.at("home equity") - .03, "pop", gain=.6)
film.cue(T[10].start + 2.4, "ding", gain=.45)
film.cue(T[11].start - .03, "whoosh", gain=.5).cue(T.at("squeeze") - .03, "stamp", gain=.6)

# story 2 cues
film.cue(SPLIT - .05, "impact", weight=.7).cue(SPLIT, "whoosh", gain=.55)
film.cue(T[14].start - .03, "stamp", gain=.6)
film.cue(T[15].start - .03, "whoosh", gain=.5).cue(T.at("seven hundred forty-eight") - .03, "data", dur=1.6, gain=.5)
film.cue(T[16].start - .03, "whoosh", gain=.5).cue(T.at("two hundred twenty") - .03, "pop", gain=.6)
film.cue(T[17].start - .03, "ding", gain=.5)
film.cue(T[18].start - .03, "impact", weight=.6)
film.cue(T[19].start - .03, "whoosh", gain=.5).cue(T.at("nineteen point one") - .03, "ink", dur=1.4, gain=.6)
film.cue(T.at("three hundred thirty-four") - .03, "data", dur=1.4, gain=.45)
film.cue(T[20].start - .03, "stamp", gain=.6)
film.cue(T[21].start - .03, "whoosh", gain=.5).cue(T.at("twelve point nine") - .03, "pop", gain=.6)
film.cue(T.at("versus eight point four") - .03, "pop", gain=.55)
film.cue(T[22].start - .03, "pop", gain=.5).cue(T[23].start - .03, "pop", gain=.5)
film.cue(T[24].start - .03, "whoosh", gain=.5).cue(T.at("still spending") - .03, "pop", gain=.55)
film.cue(T[25].start - .03, "stamp", gain=.55)
film.cue(T[26].start - .03, "whoosh", gain=.5).cue(T.at("twenty twenty-seven") - .03, "stamp", gain=.6)

if __name__ == "__main__":
    film.run()
