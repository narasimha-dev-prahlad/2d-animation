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
SPLIT = T[8].start  # 36.40 — story 2 begins
S1C = "#FFB84D"     # warm accent for story 1
S2C = "#7ED3FF"     # cool accent for story 2
CORAL = "#FF7A59"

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

# ====================================================================== PART 1 — BITCOIN
# ---- Board A: hook (0.00 - 7.35)
BA = bd.Board("cork_warm")
a1 = BA.card("news", 2500, 900, 780, rot=-3, t0=.25, date="JANUARY 2026",
             headline="From $97K to $50K", lines=["Opened near $88,000.", "Peaked above $97,000 in January."], h=700)
BA.circle(a1, 1, t0=T.at("ninety-seven") - .15, phrase="$97,000")
BA.stamp(a1, "LOST YEAR", T[1].start + 1.6, angle=-10, size=92, u=(.1, .32))
bcamA = BA.cam([(0, 2500, 880, 1.32, 0), (T[1].start, 2500, 920, 1.28, 0), (T[2].start, 2500, 950, 1.36, 0)])

@film.scene(0, T[2].start, name="board: from 97k to 50k", trans="cut", td=.5)
def board_a(ctx, t, S):
    BA.draw(ctx, S.T, bcamA)
    story_pill(ctx, "STORY 1 · BITCOIN", S1C)

# ---- Stickman: near fifty thousand (7.35 - 13.03)
@film.scene(T[2].start, T[3].start, name="stickman: near fifty thousand", trans="whip", td=.5)
def stick_price(ctx, t, S):
    dur = T[3].start - T[2].start
    cam = Cam([(0, 420, 1140, 1.28, 0), (dur, 420, 1170, 1.44, 0)], hand=3)
    cam.apply(ctx, t)
    sc.draw("study_desk", ctx, S.T, night=False)
    st.person(ctx, 380, sc.FY(), 1.12, S.T, "hero", 1, "worried", **sc.act_typing(S.T), rim=sc.info("study_desk")["rim"])
    ctx.identity_matrix()
    card(ctx, S.T, T[2].start + .15, CX, 300, 880, 220, "NEAR $50,000", "THIS WEEK", S1C)
    card(ctx, S.T, T.at("forty percent") - .15, CX, 1520, 880, 200, "DOWN 40%+", "YEAR TO DATE", CORAL)
    story_pill(ctx, "STORY 1 · BITCOIN", S1C)

# ---- Board B: December fifth low (13.03 - 20.71)
BB = bd.Board("dossier_navy")
b1 = BB.card("doc", 2500, 1050, 780, rot=-2, t0=T[3].start + .15, title="DECEMBER 5 LOW", date="2026",
             lines=["Touched $40,782 a coin.", "Lowest since early 2024."], size=42)
BB.circle(b1, 0, t0=T.at("forty thousand") - .2, phrase="$40,782")
BB.stamp((2500, 1340), "YEAR LOW", T.at("lowest since") - .1, angle=-9, size=96)
bcamB = BB.cam([(T[3].start, 2500, 1020, 1.30, 0), (T.at("lowest since"), 2500, 1060, 1.36, 0), (T[4].start, 2500, 1080, 1.38, 0)])

@film.scene(T[3].start, T[4].start, name="board: december fifth low", trans="zoom", td=.5)
def board_b(ctx, t, S):
    BB.draw(ctx, S.T, bcamB)
    story_pill(ctx, "STORY 1 · BITCOIN", S1C)

# ---- Stickman: three forces (20.71 - 27.87)
@film.scene(T[4].start, T[7].start, name="stickman: three forces", trans="whip", td=.5)
def stick_forces(ctx, t, S):
    dur = T[7].start - T[4].start
    cam = Cam([(0, 380, 1130, 1.30, 0), (dur, 380, 1170, 1.44, 0)], hand=3)
    cam.apply(ctx, t)
    sc.draw("living_room", ctx, S.T, night=False)
    rim = sc.info("living_room")["rim"]
    st.person(ctx, 360, sc.FY(), 1.12, S.T, "hero", 1, "worried", dict(l="hip", r="phone"), None, (0, .35), sit=True, rim=rim, hold=st.phone)
    ctx.identity_matrix()
    card(ctx, S.T, T[4].start + .1, CX, 300, 880, 200, "THREE FORCES", "ALL AT ONCE", S1C)
    if S.T < T[6].start:
        card(ctx, S.T, T[5].start + .1, CX, 1520, 900, 220, "QUANTUM SCARE", "NSA URGED POST-QUANTUM ENCRYPTION", CORAL)
    else:
        card(ctx, S.T, T[6].start + .05, CX, 1520, 880, 220, "TECH ROUT", "NVIDIA AND NASDAQ SLIDE", CORAL)
    story_pill(ctx, "STORY 1 · BITCOIN", S1C)

# ---- Water: forced selling (27.87 - 36.40)
@film.scene(T[7].start, T[8].start, name="water: forced selling", trans="fade", td=.6)
def water_liquidations(ctx, t, S):
    wt.ocean(ctx, t, 500, "sunset", cam_x=t * 14)
    wt.particles(ctx, t, 50, cam_x=t * 20, top=500)
    wt.seabed(ctx, t, 1780)
    wt.school(ctx, 720, 1520 - 200 * seg(t, 0, 8), t, 14, 5, .7)
    wt.bubbles(ctx, 540, 1400, t, .8, seed=7, rise=170)
    wt.counter(ctx, 90, 150, 900, 240, "LIQUIDATED IN 24 HOURS", 0, 3.62, seg(t, .5, 3.0), fmt="${:.2f}", unit="$ BILLION", c=CORAL)
    u = seg(S.T, T.at("half a million") - .3, T.at("half a million") + .1)
    if u > 0:
        text(ctx, "497,530", CX, 900, 130, "#FFFFFF", "display", align="center", a=u, shadow=("#000", 0, 4, .6))
        text(ctx, "TRADERS WIPED OUT", CX, 980, 44, "#FFD9A0", "sans", True, align="center", a=u, track=.08)
    story_pill(ctx, "STORY 1 · BITCOIN", S1C)

# ====================================================================== PART 2 — THE FED
# ---- Board C: story 2 hook (36.40 - 39.56)
BC = bd.Board("dossier_navy", seed=5)
c1 = BC.card("news", 2500, 1050, 780, rot=-2, t0=SPLIT + .15, date="STORY 2 · THE FED",
             headline="Four Days Later...", lines=["The Fed hiked rates again."], h=640)
bcamC = BC.cam([(SPLIT, 2500, 1020, 1.30, 0), (T[9].start, 2500, 1060, 1.36, 0)])

@film.scene(SPLIT, T[9].start, name="story 2: four days later", trans="wipe", td=.6)
def board_c(ctx, t, S):
    BC.draw(ctx, S.T, bcamC)
    story_pill(ctx, "STORY 2 · THE FED", S2C)
    part_banner(ctx, S.T, SPLIT, "2", "THE FED", S2C)

# ---- Stickman: Trump picked Warsh (39.56 - 44.36)
@film.scene(T[9].start, T[11].start, name="stickman: trump picked warsh", trans="whip", td=.5)
def stick_pick(ctx, t, S):
    dur = T[11].start - T[9].start
    cam = Cam([(0, 520, 1160, 1.32, 0), (dur, 540, 1200, 1.48, 0)], hand=3)
    cam.apply(ctx, t)
    sc.draw("office_cubicle", ctx, S.T, night=True)
    rim = sc.info("office_cubicle")["rim"]
    st.person(ctx, 430, sc.FY(), 1.12, S.T, "hero", 1, "worried", **sc.act_typing(S.T), rim=rim)
    st.person(ctx, 820, sc.FY(), 1.08, S.T, "boss", -1, "neutral", dict(r="point"), None, (-1, 0), rim=rim)
    ctx.identity_matrix()
    card(ctx, S.T, T[9].start + .1, CX, 300, 900, 220, "TRUMP'S PICK: WARSH", "TO CUT INTEREST RATES", S2C)
    card(ctx, S.T, T[10].start + .05, CX, 1520, 880, 200, "RAISED RATES", "UNANIMOUSLY", CORAL)
    story_pill(ctx, "STORY 2 · THE FED", S2C)

# ---- Empire: quarter-point hike (44.36 - 52.06)
US_BLOB = [[(-125, 32), (-123, 48), (-104, 49), (-84, 47), (-67, 45), (-67, 29), (-83, 25), (-104, 29), (-118, 31)]]

@film.scene(T[11].start, T[12].start, name="empire: quarter point hike", trans="wipe", td=.6)
def empire_hike(ctx, t, S):
    dur = T[12].start - T[11].start
    P = em.MapCam([(0, -86, 38, 27), (dur, -84, 38, 22, "io")]).proj(t)
    em.parchment(ctx); em.basemap(ctx, P, t)
    em.territory(ctx, P, US_BLOB, em.BLUE, seg(t, .5, 3.6), (-95, 38), t, a=.55)
    em.city(ctx, P, -91.5, 40, "RATES", seg(t, .5, 1.2), "capital", "r", 42)
    em.city(ctx, P, -81, 39.4, "THE FED", seg(t, 1.6, 2.3), "fort", "l", 42)
    em.route(ctx, P, [(-91.5, 40), (-86, 39), (-81, 39.4)], em.INK, seg(t, 1.9, 3.6), width=11)
    em.year_plate(ctx, 2026, x=70, y=80, label="DECEMBER 9", u=seg(t, .4, 1.0), w=400)
    em.title_card(ctx, "4.00%–4.25%", "A QUARTER-POINT HIKE", seg(t, .3, 1.2) * (1 - seg(t, dur - .8, dur)), y=1580)
    em.compass(ctx, 930, 250, 70, t); em.frame(ctx, .9, 30)
    text(ctx, "SCHEMATIC MAP — NOT TO SCALE", CX, 1845, 32, "#4D3520", "sans", align="center", max_w=920)
    story_pill(ctx, "STORY 2 · THE FED", S2C)

# ---- Board D: vote and 2027 projection (52.06 - 59.23)
BD = bd.Board("paper_bright")
d1 = BD.card("doc", 2500, 1050, 780, rot=-2, t0=T[12].start + .15, title="THE VOTE", date="DEC 9, 2026",
             lines=["Vote: 12 to 0.", "Second hike this year."], size=42)
BD.circle(d1, 0, t0=T.at("twelve to zero") - .2, phrase="12 to 0")
d2 = BD.card("doc", 2500, 1900, 780, rot=2, t0=T[13].start - .05, title="2027 PROJECTION", date="MEDIAN DOT PLOT",
             lines=["Two more hikes.", "Year-end rate: ~4.6%."], size=42)
BD.string(d1, d2, T[13].start + .2)
BD.stamp((2500, 2210), "TWO MORE HIKES", T.at("two more hikes") + .1, angle=-8, size=76)
bcamD = BD.cam([(T[12].start, 2500, 1020, 1.30, 0), (T[13].start - .3, 2500, 1060, 1.32, 0),
                (T[13].start + .3, 2500, 1880, 1.28, 0, "io"), (T[14].start, 2500, 1920, 1.32, 0)])

@film.scene(T[12].start, T[14].start, name="board: vote and 2027", trans="zoom", td=.5)
def board_d(ctx, t, S):
    BD.draw(ctx, S.T, bcamD)
    story_pill(ctx, "STORY 2 · THE FED", S2C)

# ---- Stickman: aide email (59.23 - 66.08)
@film.scene(T[14].start, T[16].start, name="stickman: aide email", trans="whip", td=.5)
def stick_email(ctx, t, S):
    dur = T[16].start - T[14].start
    cam = Cam([(0, 400, 1140, 1.30, 0), (dur, 420, 1170, 1.44, 0)], hand=3)
    cam.apply(ctx, t)
    sc.draw("study_desk", ctx, S.T, night=True)
    st.person(ctx, 380, sc.FY(), 1.12, S.T, "hero", 1, "shock", **sc.act_typing(S.T), rim=sc.info("study_desk")["rim"])
    ctx.identity_matrix()
    card(ctx, S.T, T[14].start + .1, CX, 300, 900, 200, "TRUMP DID NOT WAIT", "PRESSURE ON THE FED", S2C)
    card(ctx, S.T, T[15].start + .1, CX, 1520, 900, 220, "AIDE EMAILED FED GOVS", "DEMANDED A \"GIANT\" CUT", CORAL)
    story_pill(ctx, "STORY 2 · THE FED", S2C)

# ---- Board E: Trump attacks the Fed (66.08 - 75.06)
BE = bd.Board("slate_teal")
e1 = BE.card("news", 2500, 1050, 780, rot=-3, t0=T[16].start + .15, date="AFTER THE VOTE",
             headline="Trying to Kill the Economy", lines=["Trump's post, Dec 9."], h=660)
e2 = BE.card("news", 2500, 1880, 780, rot=2, t0=T[17].start + .05, date="DEC 23, 2026",
             headline="Bigger Problem Than China", lines=["\"It's the Fed.\""], h=660)
BE.string(e1, e2, T[17].start + .3, ub=(0, .46))
BE.stamp(e2, "BIGGER THAN CHINA", T.at("bigger problem") + .15, angle=-8, size=72, u=(.06, .34))
bcamE = BE.cam([(T[16].start, 2500, 1020, 1.30, 0), (T[17].start - .3, 2500, 1060, 1.32, 0),
                (T[17].start + .3, 2500, 1860, 1.28, 0, "io"), (T[18].start, 2500, 1900, 1.32, 0)])

@film.scene(T[16].start, T[18].start, name="board: trump attacks fed", trans="zoom", td=.5)
def board_e(ctx, t, S):
    BE.draw(ctx, S.T, bcamE)
    story_pill(ctx, "STORY 2 · THE FED", S2C)

# ---- Stickman: Warsh stands firm (75.06 - 79.44)
@film.scene(T[18].start, T[20].start, name="stickman: warsh stands firm", trans="whip", td=.5)
def stick_quote(ctx, t, S):
    dur = T[20].start - T[18].start
    cam = Cam([(0, 560, 1180, 1.34, 0), (dur, 580, 1210, 1.50, 0)], hand=3)
    cam.apply(ctx, t)
    sc.draw("office_cubicle", ctx, S.T, night=True)
    rim = sc.info("office_cubicle")["rim"]
    st.person(ctx, 430, sc.FY(), 1.12, S.T, "hero", 1, "think", **sc.act_typing(S.T), rim=rim)
    st.person(ctx, 800, sc.FY(), 1.08, S.T, "boss", -1, "neutral", dict(l="hip", r="down"), None, (-1, 0), rim=rim)
    ctx.identity_matrix()
    card(ctx, S.T, T[18].start + .15, CX, 300, 920, 220, "INDEPENDENT DOES NOT", "MEAN ISOLATED — WARSH", S2C)
    story_pill(ctx, "STORY 2 · THE FED", S2C)

# ---- Stickman: inflation too high (79.44 - 87.11)
@film.scene(T[20].start, T[22].start, name="stickman: inflation too high", trans="fade", td=.5)
def stick_inflation(ctx, t, S):
    dur = T[22].start - T[20].start
    cam = Cam([(0, 420, 1140, 1.30, 0), (dur, 440, 1170, 1.46, 0)], hand=3)
    cam.apply(ctx, t)
    sc.draw("study_desk", ctx, S.T, night=True)
    rim = sc.info("study_desk")["rim"]
    st.person(ctx, 380, sc.FY(), 1.12, S.T, "hero", 1, "worried", dict(l="hip", r="phone"), None, (0, .35), sit=True, rim=rim, hold=st.phone)
    ctx.identity_matrix()
    card(ctx, S.T, T[20].start + .1, CX, 300, 920, 220, "INFLATION IS TOO HIGH", "FED CHAIR KEVIN WARSH", CORAL)
    card(ctx, S.T, T[21].start + .1, CX, 1520, 880, 220, "CORE PCE: 3.4%", "THREE-YEAR HIGH · NOV 2026", S2C)
    story_pill(ctx, "STORY 2 · THE FED", S2C)

# ---- Board F: finale (87.11 - END)
BF = bd.Board("cork_warm", seed=7)
f1 = BF.card("news", 2500, 1250, 820, rot=0, t0=T[22].start + .2, date="THE BOTTOM LINE",
             headline="Easy Money Is Not Coming Back", lines=["Borrowing costs: higher for longer.", "Savings yields can rise.", "Bitcoin: near $50K."], h=760, size=40)
BF.stamp(f1, "2027", T.at("easy money") + .2, angle=-10, size=112, u=(.12, .34))
bcamF = BF.cam([(T[22].start, 2500, 1200, 1.26, 0), (T[23].start, 2500, 1230, 1.28, 0), (END, 2500, 1260, 1.32, 0)])

@film.scene(T[22].start, END, name="board: easy money is not coming back", trans="zoom", td=.5)
def board_f(ctx, t, S):
    BF.draw(ctx, S.T, bcamF)
    story_pill(ctx, "STORY 2 · THE FED", S2C)

# ====================================================================== SOUND
film.voice("voice.mp3")
# story 1 beds
film.bed("drone", 0, T[2].start, .5)
film.bed("room", T[2].start, T[3].start, .8)
film.bed("drone", T[3].start, T[4].start, .5)
film.bed("room", T[4].start, T[7].start, .75)
film.bed("underwater", T[7].start, T[8].start, .7)
# story 2 beds
film.bed("drone", SPLIT, T[9].start, .5)
film.bed("room", T[9].start, T[11].start, .8)
film.bed("epic", T[11].start, T[12].start, .35).bed("wind", T[11].start, T[12].start, .35)
film.bed("drone", T[12].start, T[14].start, .5)
film.bed("room", T[14].start, T[16].start, .8)
film.bed("drone", T[16].start, T[18].start, .5)
film.bed("room", T[18].start, T[20].start, .8)
film.bed("room", T[20].start, T[22].start, .75)
film.bed("drone", T[22].start, END, .55)

# story 1 cues
film.cue(.35, "paper", gain=.5).cue(.5, "whoosh", gain=.45)
film.cue(T.at("ninety-seven") - .1, "pop", gain=.5)
film.cue(T[1].start + 1.5, "stamp", gain=.55)
film.cue(T[2].start - .05, "whoosh", gain=.5).cue(T.at("forty percent") - .1, "pop", gain=.6)
film.cue(T[3].start - .05, "whoosh", gain=.5).cue(T.at("forty thousand") - .2, "scratch", dur=.5, gain=.45)
film.cue(T.at("lowest since") - .1, "stamp", gain=.55)
film.cue(T[4].start - .05, "whoosh", gain=.5).cue(T[5].start - .05, "pop", gain=.55)
film.cue(T[6].start - .05, "pop", gain=.5)
film.cue(T[7].start - .05, "whoosh", gain=.5).cue(T.at("three point six") - .1, "bubbles", gain=.5)
film.cue(T.at("half a million") - .1, "impact", weight=.6)
# story 2 cues
film.cue(SPLIT - .05, "impact", weight=.7).cue(SPLIT, "whoosh", gain=.55)
film.cue(T[9].start - .05, "whoosh", gain=.5).cue(T[10].start - .05, "stamp", gain=.6)
film.cue(T[11].start - .05, "whoosh", gain=.5).cue(T.at("December ninth") - .1, "ink", dur=1.2, gain=.5)
film.cue(T.at("four point two five") - .1, "ding", gain=.45)
film.cue(T[12].start - .05, "whoosh", gain=.5).cue(T.at("twelve to zero") - .15, "scratch", dur=.45, gain=.45)
film.cue(T[13].start - .05, "whoosh", gain=.5).cue(T.at("two more hikes") - .1, "stamp", gain=.55)
film.cue(T[14].start - .05, "whoosh", gain=.5).cue(T[15].start - .05, "keys", n=12, gain=.4).cue(T.at("giant") - .05, "pop", gain=.55)
film.cue(T[16].start - .05, "whoosh", gain=.5).cue(T.at("kill the economy") - .1, "stamp", gain=.55)
film.cue(T[17].start - .05, "whoosh", gain=.5).cue(T.at("bigger problem") - .1, "stamp", gain=.6)
film.cue(T[18].start - .05, "whoosh", gain=.5).cue(T[19].start - .05, "pop", gain=.5)
film.cue(T[20].start - .05, "whoosh", gain=.5).cue(T.at("too high") - .1, "stamp", gain=.55)
film.cue(T[21].start - .05, "pop", gain=.5).cue(T.at("three-year high") - .1, "ding", gain=.45)
film.cue(T[22].start - .05, "whoosh", gain=.5).cue(T.at("easy money") - .1, "stamp", gain=.6)

if __name__ == "__main__":
    film.run()
