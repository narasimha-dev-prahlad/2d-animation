import math
import sys
from pathlib import Path

SKILL = Path(r"/home/lnp/PROJECTS/2d-animation")
sys.path.insert(0, str(SKILL / "scripts"))
from techcm import *
from techcm import stick as st, board as bd, empire as em, water as wt, stick_scenes as sc

em.set_palette("vibrant")
T = Timing.load("timing.json")
film = Film(preset="shorts", finish="golden_hour", fade_in=.4, fade_out=.8)
END = T[-1].end + 1.4
CX = 540
AMBER, CORAL, SKY, MINT = "#FFB84D", "#FF7A59", "#7ED3FF", "#7ED3A0"


# ---------- shared portrait helpers ----------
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


def pill(ctx, label="THE $1,000 RULE", accent=AMBER):
    w = 34 + len(label) * 16.5
    x1, y, h = 1040, 48, 56
    rrect(ctx, x1 - w, y, w, h, 28)
    fill(ctx, "#0E1220", .84)
    stroke(ctx, accent, 3)
    text(ctx, label, x1 - w / 2, y + 37, 26, accent, "sans", True, align="center", track=.04)


def map_node(ctx, P, lon, lat, label, u, kind="dot", size=36):
    if u <= 0:
        return
    em.city(ctx, P, lon, lat, None, u, kind, "r", size)
    x, y = P.xy(lon, lat)
    al = seg(u, .35, 1)
    w = text_w(ctx, label, "sc", size)
    tx, ty = x - w / 2, y - 32
    for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2), (-2, -2), (2, 2), (-2, 2), (2, -2)):
        text(ctx, typed(label, al), tx + dx, ty + dy, size, "#F3E7C6", "sc", a=.9)
    text(ctx, typed(label, al), tx, ty, size, em.INK, "sc")


def ribbon_sub(ctx, y, s):
    if s:
        text(ctx, s, CX, y + 66, 34, "#FFFFFF", "sans", True, align="center", track=.06, max_w=900,
             shadow=("#4A0A08", 0, 3, .9))


# ====================================================================== 1. board hook
BA = bd.Board("cork_warm", seed=3)
h1 = BA.card("news", 2500, 900, 760, rot=-2, t0=.12, date="DEC 27, 2026 · MONEY",
             headline="Pay 22% or Save 4.6%?", lines=["Same $1,000. Two jobs."], h=460, size=42)
h2 = BA.card("doc", 2500, 1550, 740, rot=2, t0=.55, title="THE $1,000 RULE", date="A 60-SECOND LESSON",
             lines=["Card APR: 22.36%", "Top savings: 4.60%"], h=360, size=38)
BA.string(h1, h2, 1.2, ua=(0, .46), ub=(0, -.46))
BA.underline(h1, 0, t0=1.5, phrase="$1,000")
BA.stamp(h1, "WHICH WINS?", 2.25, angle=-9, size=76, u=(.05, .32))
bcam1 = BA.cam([(0, 2500, 1200, 1.26, 0), (1.3, 2500, 1210, 1.28, 0), (T[1].start, 2500, 1230, 1.30, 0)])


@film.scene(0, T[1].start, name="board: pay 22 or save 4.6", trans="cut", td=.5)
def s1(ctx, t, S):
    BA.draw(ctx, S.T, bcam1)
    pill(ctx)


# ====================================================================== 2. stickman: 22.36% card rate
@film.scene(T[1].start, T[2].start, name="stickman: 22.36 percent card rate", trans="whip", td=.45)
def s2(ctx, t, S):
    dur = T[2].start - T[1].start
    cam = Cam([(0, 420, 1140, 1.28, 0), (dur, 420, 1170, 1.44, 0)], hand=3)
    cam.apply(ctx, t)
    sc.draw("study_desk", ctx, S.T, night=False)
    st.person(ctx, 380, sc.FY(), 1.12, S.T, "hero", 1, "worried", **sc.act_typing(S.T), rim=sc.info("study_desk")["rim"])
    ctx.identity_matrix()
    ov_card(ctx, S.T, T[1].start + .15, 300, "22.36%", "AVERAGE CARD RATE", CORAL)
    ov_card(ctx, S.T, T[1].start + .55, 1480, "Q3 2026", "ACCOUNTS ASSESSED INTEREST", AMBER)
    pill(ctx)


# ====================================================================== 3. empire: 18-point gap
US_BLOB = [[(-125, 32), (-123, 48), (-104, 49), (-84, 47), (-67, 45), (-67, 29), (-83, 25), (-104, 29), (-118, 31)]]


@film.scene(T[2].start, T[4].start, name="empire: 18 point gap", trans="wipe", td=.6)
def s3(ctx, t, S):
    dur = T[4].start - T[2].start
    P = em.MapCam([(0, -87, 38, 36), (dur, -87, 38, 30, "io")]).proj(t)
    em.parchment(ctx)
    em.basemap(ctx, P, t)
    em.territory(ctx, P, US_BLOB, em.BLUE, seg(t, .4, 2.2), (-96, 38), t, a=.30)
    em.route(ctx, P, [(-96, 40), (-88, 39), (-80, 37)], em.INK, seg(t, 1.8, 3.2), width=11)
    map_node(ctx, P, -96, 40, "CARD 22.36%", seg(t, .45, 1.1), "capital")
    map_node(ctx, P, -80, 37, "SAVINGS 4.60%", seg(t, 1.1, 1.8), "fort")
    em.year_plate(ctx, 2026, x=70, y=80, label="RATE GAP", u=seg(t, .3, .9), w=400)
    em.title_card(ctx, "18-POINT GAP", None, seg(t, .3, 1.1) * (1 - seg(t, dur - .8, dur)), y=1380)
    ribbon_sub(ctx, 1380, "CARD 22.36% VS SAVINGS 4.60%")
    em.compass(ctx, 920, 250, 70, t)
    em.frame(ctx, .9, 30)
    text(ctx, "SCHEMATIC MAP — NOT TO SCALE", CX, 1580, 32, "#4D3520", "sans", align="center", max_w=920)
    pill(ctx)


# ====================================================================== 4. water: $224 cost on $1,000
@film.scene(T[4].start, T[5].start, name="water: 224 dollar card cost", trans="fade", td=.6)
def s4(ctx, t, S):
    wt.ocean(ctx, t, 560, "sunset", cam_x=t * 14)
    wt.particles(ctx, t, 50, cam_x=t * 20, top=560)
    wt.seabed(ctx, t, 1780)
    wt.bubbles(ctx, 540, 1260, t, .4, seed=7, rise=170)
    wt.counter(ctx, 90, 170, 900, 240, "CARD COST PER YEAR", 0, 224, seg(t, .5, 3.0), fmt="${:.0f}",
               unit="ON $1,000 AT 22.36%", c=CORAL)
    bob = 10 * math.sin(t * 1.7)
    ctx.save()
    ctx.translate(CX, 1080 + bob)
    ctx.rotate(math.radians(3 * math.sin(t * 1.2)))
    drop_shadow(ctx, -280, -170, 560, 340, 24, 22, .45, 14)
    rrect(ctx, -280, -170, 560, 340, 26)
    fill(ctx, "#14233F", .96)
    stroke(ctx, CORAL, 6)
    rrect(ctx, -220, -100, 96, 70, 12)
    fill(ctx, AMBER)
    text(ctx, "CREDIT CARD", 220, -40, 34, "#FFD9A0", "cond", True, align="right")
    text(ctx, "$1,000", 0, 80, 96, "#FFFFFF", "display", align="center")
    text(ctx, "22.36% APR", 0, 134, 34, CORAL, "sans", True, align="center", track=.06)
    ctx.restore()
    pill(ctx)


# ====================================================================== 5. board: $46 savings vs 22% return
BB = bd.Board("paper_bright", seed=5)
s5a = BB.card("doc", 2500, 900, 760, rot=-2, t0=T[5].start + .1, title="SAVINGS EARNS $46", date="4.60% APY",
              lines=["$46 on $1,000 at 4.60%.", "Median account pays 3.65%."], h=380, size=40)
s5b = BB.card("doc", 2500, 1500, 760, rot=2, t0=T[5].start + .7, title="PAY CARD = 22%", date="TAX-FREE RETURN",
              lines=["No market risk.", "Like earning 22.36%."], h=380, size=40)
BB.circle(s5a, 0, t0=T.at("forty-six") - .12, phrase="$46")
BB.circle(s5b, 1, t0=T[6].start + .55, phrase="22.36%")
BB.stamp(s5b, "PAY THE CARD", T.at("tax-free") - .02, angle=-8, size=64, u=(.05, .32))
bcam5 = BB.cam([(T[5].start, 2500, 1180, 1.28, 0), (T[7].start, 2500, 1210, 1.30, 0)])


@film.scene(T[5].start, T[7].start, name="board: 46 dollars vs 22 percent", trans="zoom", td=.5)
def s5(ctx, t, S):
    BB.draw(ctx, S.T, bcam5)
    pill(ctx)


# ====================================================================== 6. stickman: the catch, 12.9% delinquent
@film.scene(T[7].start, T[9].start, name="stickman: the catch", trans="whip", td=.45)
def s6(ctx, t, S):
    dur = T[9].start - T[7].start
    cam = Cam([(0, 580, 1130, 1.28, 0), (dur, 600, 1170, 1.32, 0)], hand=3)
    cam.apply(ctx, t)
    sc.draw("living_room", ctx, S.T, night=False)
    st.person(ctx, 360, sc.FY(), 1.12, S.T, "hero", 1, "worried", dict(l="hip", r="phone"), None, (0, .35),
              sit=True, rim=sc.info("living_room")["rim"], hold=st.phone)
    ctx.identity_matrix()
    ov_card(ctx, S.T, T[7].start + .1, 300, "THE CATCH", "NEW YORK FED · Q3 2026", AMBER)
    ov_card(ctx, S.T, T[8].start + .05, 1480, "12.9%", "CARD BALANCES 90+ DAYS DELINQUENT", CORAL)
    pill(ctx)


# ====================================================================== 7. empire: 4.2% saving rate, the trap
@film.scene(T[9].start, T[11].start, name="empire: 4.2 percent saving rate", trans="wipe", td=.6)
def s7(ctx, t, S):
    dur = T[11].start - T[9].start
    P = em.MapCam([(0, -87, 38, 36), (dur, -87, 38, 30, "io")]).proj(t)
    em.parchment(ctx)
    em.basemap(ctx, P, t)
    em.territory(ctx, P, US_BLOB, em.RED, seg(t, .4, 2.4), (-80, 38), t, a=.32)
    em.route(ctx, P, [(-96, 40), (-88, 39), (-80, 37)], em.INK, seg(t, 1.8, 3.4), width=11)
    map_node(ctx, P, -96, 40, "SAVINGS", seg(t, .4, 1.0), "capital", 40)
    map_node(ctx, P, -80, 37, "EMERGENCY", seg(t, 1.2, 1.8), "fort", 40)
    em.year_plate(ctx, "4.2%", x=70, y=80, label="PERSONAL SAVING RATE", u=seg(t, .3, .9), w=420)
    em.title_card(ctx, "THE TRAP", None,
                  seg(t, .3, 1.1) * (1 - seg(t, dur - .8, dur)), y=1380)
    ribbon_sub(ctx, 1380, "4.2% PERSONAL SAVING RATE")
    em.compass(ctx, 920, 250, 70, t)
    em.frame(ctx, .9, 30)
    text(ctx, "SCHEMATIC MAP — NOT TO SCALE", CX, 1580, 32, "#4D3520", "sans", align="center", max_w=920)
    pill(ctx)


# ====================================================================== 8. water: build the $1,000 buffer
@film.scene(T[11].start, T[12].start, name="water: build 1000 dollar buffer", trans="fade", td=.6)
def s8(ctx, t, S):
    wt.ocean(ctx, t, 900, "emerald_river", cam_x=t * 10)
    wt.particles(ctx, t, 45, cam_x=t * 16, top=900)
    wt.seabed(ctx, t, 1780)
    wt.boat(ctx, 540, 900, t, s=1.15, kind="canoe")
    wt.bubbles(ctx, 540, 1320, t, .3, seed=4, rise=160)
    wt.counter(ctx, 90, 170, 900, 240, "STEP ONE · STARTER BUFFER", 0, 1000, seg(t, .1, 2.2), fmt="${:,.0f}",
               unit="KEEP IT SAFE", c=MINT)
    text(ctx, "$1,000", CX, 640, 132, "#FFFFFF", "display", align="center",
         a=seg(t, .3, .9), shadow=("#000", 0, 4, .6))
    text(ctx, "STARTER BUFFER", CX, 735, 44, "#0B3B2E", "sans", True, align="center",
         a=seg(t, .5, 1.1), track=.08)
    pill(ctx)


# ====================================================================== 9. board: pay minimums, attack highest rate
BC = bd.Board("dossier_navy", seed=7)
p1 = BC.card("doc", 2500, 1000, 760, rot=-2, t0=T[12].start + .1, title="PAY MINIMUMS", date="EVERY CARD",
             lines=["On time, every month.", "Protect your credit."], h=380, size=42)
p2 = BC.card("doc", 2500, 1580, 760, rot=2, t0=T[12].start + .6, title="ATTACK TOP RATE",
             date="EXTRA DOLLARS", lines=["Highest rate first.", "Then the next card."], h=380, size=42)
BC.string(p1, p2, T[12].start + 1.0, ua=(0, .46), ub=(0, -.46))
BC.circle(p2, 0, t0=T.at("highest-rate card") + .2, phrase="Highest rate")
BC.stamp(p2, "HIGHEST RATE FIRST", T.at("highest-rate card") + .5, angle=-8, size=64, u=(.05, .32))
bcam9 = BC.cam([(T[12].start, 2500, 1220, 1.28, 0), (T[13].start, 2500, 1240, 1.30, 0)])


@film.scene(T[12].start, T[13].start, name="board: pay minimums attack highest rate", trans="zoom", td=.5)
def s9(ctx, t, S):
    BC.draw(ctx, S.T, bcam9)
    pill(ctx)


# ====================================================================== 10. stickman: 3-6 months expenses
@film.scene(T[13].start, T[14].start, name="stickman: 3 to 6 months", trans="whip", td=.45)
def s10(ctx, t, S):
    dur = T[14].start - T[13].start
    cam = Cam([(0, 500, 1120, 1.28, 0), (dur, 520, 1150, 1.42, 0)], hand=3)
    cam.apply(ctx, t)
    sc.draw("kitchen", ctx, S.T, night=False)
    st.person(ctx, 600, sc.FY(), 1.12, S.T, "hero", 1, "happy", dict(r="wave"), None, (0, 0),
              rim=sc.info("kitchen")["rim"])
    ctx.identity_matrix()
    ov_card(ctx, S.T, T[13].start + .12, 300, "3-6 MONTHS", "FULL EMERGENCY FUND", MINT)
    ov_card(ctx, S.T, T[13].start + .55, 1480, "STEP THREE", "AFTER HIGH-RATE DEBT IS GONE", AMBER)
    pill(ctx)


# ====================================================================== 11. empire: safety first, then 22%
@film.scene(T[14].start, T[16].start, name="empire: safety first then 22 percent", trans="wipe", td=.6)
def s11(ctx, t, S):
    dur = T[16].start - T[14].start
    P = em.MapCam([(0, -87, 38, 34), (dur, -87, 38, 29, "io")]).proj(t)
    em.parchment(ctx)
    em.basemap(ctx, P, t)
    em.route(ctx, P, [(-96, 40), (-88, 39), (-80, 37)], em.INK, seg(t, 1.0, 2.2), width=12)
    map_node(ctx, P, -96, 40, "SAFETY", seg(t, .25, .8), "capital", 42)
    map_node(ctx, P, -80, 37, "22% RETURN", seg(t, .8, 1.4), "fort", 42)
    em.year_plate(ctx, "22%", x=70, y=80, label="TAX-FREE RETURN", u=seg(t, .2, .7), w=420)
    em.title_card(ctx, "SAFETY FIRST", None,
                  seg(t, .2, .9) * (1 - seg(t, dur - .6, dur)), y=1380)
    ribbon_sub(ctx, 1380, "THEN THE 22% RETURN")
    em.compass(ctx, 920, 250, 70, t)
    em.frame(ctx, .9, 30)
    text(ctx, "SCHEMATIC MAP — NOT TO SCALE", CX, 1580, 32, "#4D3520", "sans", align="center", max_w=920)
    pill(ctx)


# ====================================================================== 12. board finale: the $1,000 rule
BD = bd.Board("cork_warm", seed=9)
f1 = BD.card("news", 2500, 1150, 800, rot=-1, t0=T[16].start + .15, date="THE $1,000 RULE",
             headline="Safety First. Then 22%.", lines=["$1,000 starter buffer.", "Pay every minimum.", "Attack the highest rate.", "Then 3-6 months saved."],
             h=600, size=38)
BD.underline(f1, 0, t0=T[16].start + .5, phrase="$1,000")
BD.stamp(f1, "THE $1,000 RULE", T.at("one-thousand-dollar rule") - .1, angle=-7, size=58, u=(.04, .32))
bcam12 = BD.cam([(T[16].start, 2500, 1150, 1.28, 0), (T[16].start + 1.2, 2500, 1170, 1.30, 0), (END, 2500, 1190, 1.30, 0)])


@film.scene(T[16].start, END, name="board: the 1000 dollar rule", trans="zoom", td=.5)
def s12(ctx, t, S):
    BD.draw(ctx, S.T, bcam12)
    pill(ctx)


# ====================================================================== sound
film.voice("voice.mp3")
film.bed("drone", 0, T[1].start, .45)
film.bed("room", T[1].start, T[2].start, .7)
film.bed("epic", T[2].start, T[4].start, .32)
film.bed("underwater", T[4].start, T[5].start, .65)
film.bed("drone", T[5].start, T[7].start, .45)
film.bed("room", T[7].start, T[9].start, .7)
film.bed("epic", T[9].start, T[11].start, .32)
film.bed("underwater", T[11].start, T[12].start, .65)
film.bed("drone", T[12].start, T[13].start, .45)
film.bed("room", T[13].start, T[14].start, .7)
film.bed("epic", T[14].start, T[16].start, .32)
film.bed("drone", T[16].start, END, .45)

film.cue(.3, "paper", gain=.5)
film.cue(1.5, "scratch", gain=.45)
film.cue(2.25, "stamp", gain=.55)
film.cue(T[1].start - .03, "whoosh", gain=.45)
film.cue(T[1].start + .55, "pop", gain=.5)
film.cue(T[2].start - .03, "whoosh", gain=.45)
film.cue(T[2].start + 1.5, "ink", dur=1.2, gain=.45)
film.cue(T[3].start - .03, "impact", weight=.7)
film.cue(T[4].start - .03, "whoosh", gain=.45)
film.cue(T[4].start + .5, "bubbles", gain=.45)
film.cue(T.at("two hundred twenty-four") - .03, "blip", gain=.5)
film.cue(T[5].start - .03, "whoosh", gain=.45)
film.cue(T.at("forty-six") - .03, "ding", gain=.4)
film.cue(T[6].start - .03, "whoosh", gain=.45)
film.cue(T.at("tax-free") - .03, "stamp", gain=.45)
film.cue(T[7].start - .03, "whoosh", gain=.45)
film.cue(T[8].start - .03, "impact", weight=.65)
film.cue(T.at("twelve point nine") - .03, "pop", gain=.5)
film.cue(T[9].start - .03, "whoosh", gain=.45)
film.cue(T[10].start - .03, "impact", weight=.65)
film.cue(T[11].start - .03, "whoosh", gain=.45)
film.cue(T.at("starter buffer") - .03, "ding", gain=.45)
film.cue(T[12].start - .03, "whoosh", gain=.45)
film.cue(T.at("highest-rate card") - .03, "stamp", gain=.5)
film.cue(T[13].start - .03, "whoosh", gain=.45)
film.cue(T[13].start + .55, "pop", gain=.5)
film.cue(T[14].start - .03, "whoosh", gain=.45)
film.cue(T[15].start + .45, "ding", gain=.4)
film.cue(T[16].start - .03, "whoosh", gain=.45)
film.cue(T.at("one-thousand-dollar rule") - .03, "stamp", gain=.55)
film.cue(END - 1.2, "chime", gain=.35)

if __name__ == "__main__":
    film.run()
