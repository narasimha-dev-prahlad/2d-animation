"""VIJAYANAGARA / HAMPI - Empire style, 1 minute. Voiceover: edge-tts hi-IN-MadhurNeural (voice.mp3).
1336 founded -> Krishnadevaraya peak -> Domingo Paes 1520 -> Talikota 23 Jan 1565 -> five months of sack -> ruins today.
Run:  ../.venv/bin/python film.py stills 3,7,12,16,20,24,29,34,39,43,47,52,57,62,67 | all --out final.mp4
"""
import sys
import math
from pathlib import Path
SKILL = Path("/home/lnp/PROJECTS/2d-animation")
sys.path.insert(0, str(SKILL / "scripts"))
from techcm import *
from techcm import empire as em, geo

T = Timing.load("timing.json")
END = round(T[16].end + 1.7, 2)
film = Film(finish="empire", fade_in=.8, fade_out=1.2)

B1 = T[2].start          # 9.21  -> brothers scene
B2 = T[3].start          # 14.48 -> rise map
B3 = T[5].start          # 21.32 -> bazaar scene
B4 = T[6].start          # 25.69 -> Paes map
B5 = T[9].start - .45    # 40.38 -> battle scene
B6 = T[13].start         # 54.18 -> fall map
B7 = T[15].start         # 60.64 -> ruins map

HAMPI = (76.46, 15.34)
GOA = (73.82, 15.50)
TALIKOTA = (76.45, 16.95)

# ---- territory shapes (approximate)
EARLY = [[(75.5, 15.9), (77.0, 16.1), (77.4, 15.2), (76.6, 14.5), (75.6, 14.8)]]
PEAK = geo.region(["Karnataka", "Andhra Pradesh", "Telangana", "Tamil Nadu", "Goa"])
TUNGA = [(74.9, 13.9), (75.6, 14.6), (76.2, 15.2), (76.6, 15.7), (77.2, 16.0), (78.1, 16.2)]
ROUTE = [(73.82, 15.50), (75.0, 15.15), (75.9, 15.2), (76.46, 15.34)]

# five Deccan sultanates (hand shapes, clipped to real land)
AHM = [[(73.2, 19.8), (74.6, 20.6), (75.4, 19.9), (75.3, 18.5), (74.2, 17.8), (73.2, 18.6)]]
BER = [[(75.6, 21.5), (77.6, 21.8), (79.6, 21.4), (79.6, 20.2), (77.4, 19.8), (75.7, 20.2)]]
BIJ = [[(74.4, 17.5), (75.8, 17.3), (76.7, 16.9), (76.5, 15.4), (75.2, 15.6), (74.6, 16.4)]]
GOL = [[(77.6, 19.2), (79.2, 19.4), (80.8, 18.6), (81.4, 16.8), (80.2, 15.9), (78.6, 16.4), (77.6, 17.4)]]
BID = [[(76.6, 18.4), (77.8, 18.6), (78.8, 17.8), (78.5, 16.9), (77.0, 16.8), (76.6, 17.5)]]
SULT = [(AHM, em.PURPLE, (74.6, 19.5)), (BER, em.GOLD, (77.5, 20.5)), (BIJ, em.BLUE, (75.6, 16.6)),
        (GOL, em.GREEN, (79.5, 17.8)), (BID, em.ORANGE, (77.6, 17.6))]


# ---- shared screen-space helpers
def plate(ctx, s, x, y, u, size=44, c=em.INK, bg="#F3E7C6", center=False):
    if u <= 0: return
    a = seg(u, 0, .35); k = max(.05, back_out(seg(u, 0, .5), 2.2))
    w = text_w(ctx, s, "cond", size, track=.08) + 64; h = size + 34
    ctx.save(); ctx.identity_matrix(); ctx.translate(x, y); ctx.scale(k, k)
    if center: ctx.translate(-w / 2, 0)
    drop_shadow(ctx, 0, 0, w, h, 8, 12, .35, 6)
    rrect(ctx, 0, 0, w, h, 8); fs(ctx, bg, em.INK, 3.5, a)
    text(ctx, s, 32, size + 6, size, c, "cond", a=a, track=.08)
    ctx.restore()


def stall(ctx, x, y, s, c1, c2):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -150, -110, 300, 110, 6); fs(ctx, "#7A5A3A", em.INK, 3)
    poly(ctx, [(-165, -120), (165, -120), (150, -160), (-150, -160)]); fs(ctx, c1, em.INK, 3)
    for px in (-140, 140): ctx.move_to(px, -160); ctx.line_to(px, -330); stroke(ctx, "#4A3420", 7)
    poly(ctx, [(-180, -320), (180, -320), (150, -370), (-150, -370)]); fs(ctx, c2, em.INK, 3)
    for i in (-90, -30, 30, 90): ctx.move_to(i, -320); ctx.line_to(i * 1.15, -370); stroke(ctx, em.PAPER, 5)
    for i, cc in enumerate((em.RED, em.GREEN, em.GOLD, em.RED, em.BLUE)):
        ell(ctx, -110 + i * 52, -128, 12, 9); fs(ctx, cc, em.INK, 2)
    ctx.restore()


# ====================================================================== 1. founding map
cam1 = em.MapCam([(0, 79.0, 13.8, 34), (3.4, 77.4, 15.6, 18, "io"), (B1, 77.15, 15.72, 16.2)])

@film.scene(0, B1, name="founding map", trans="fade", td=.6)
def founding(ctx, t, S):
    tt = S.T; P = cam1.proj(tt)
    em.parchment(ctx); em.basemap(ctx, P, tt)
    em.sea_label(ctx, P, 80.8, 11.2, "BAY OF BENGAL", 46)
    em.sea_label(ctx, P, 72.6, 12.0, "ARABIAN SEA", 36)
    # Tungabhadra river (hand line, real rivers data has no Tungabhadra)
    pts = spline_pts([P.xy(*q) for q in TUNGA], 10)
    ru_t = seg(tt, .8, 2.8)
    if ru_t > 0: poly(ctx, part(pts, ru_t), False); stroke(ctx, "#5E7F8E", 9, .6)
    lx, ly = P.xy(76.15, 14.55)
    text(ctx, typed("TUNGABHADRA", seg(tt, 1.8, 2.8)), lx, ly + 26, 28, "#3D5A66", "sc", a=.9, track=.14)
    em.territory(ctx, P, EARLY, em.RED, seg(tt, 5.3, 7.0), origin=HAMPI, t=tt, a=.55)
    em.city(ctx, P, *HAMPI, "Hampi", seg(tt, 5.8, 6.6), "capital", "r", 40)
    em.frame(ctx); em.compass(ctx, 1730, 915, 70, tt)
    em.year_plate(ctx, 1336, label="BORDERS APPROXIMATE", u=seg(tt, .4, 1.2))
    em.title_card(ctx, "VIJAYANAGARA", "TUNGABHADRA KE KINARE · 1336", seg(tt, .5, 1.7) * (1 - seg(tt, 3.5, 4.3)))


# ====================================================================== 2. two brothers, dawn
c2 = Cam([(B1, 960, 540, 1.0, 0), (B1 + 2.2, 985, 535, 1.06, 0, "out"), (B2 + .8, 1040, 520, 1.15, 0, "io")], hand=5)

@film.scene(B1, B2, name="brothers", trans="wipe", td=.7)
def brothers(ctx, t, S):
    tt = S.T
    c2.apply(ctx, tt); em.backdrop(ctx, tt, "dawn", 800, "#9C8356", hills=3)
    ctx.identity_matrix()
    # river band
    ctx.rectangle(-100, 800, W + 200, 96); fill(ctx, "#8FA9A6", .9)
    for i in range(4):
        yy = 816 + i * 20
        poly(ctx, spline_pts([(x, yy + 7 * math.sin(tt * 2 + x * .01 + i * 1.3)) for x in range(-60, W + 60, 60)], 3), False); stroke(ctx, "#DCE6E0", 4, .55)
    ctx.rectangle(-100, 896, W + 200, 300); fill(ctx, "#B89B62"); ctx.move_to(-100, 896); ctx.line_to(W + 100, 896); stroke(ctx, em.INK, 3, .7)
    c2.apply(ctx, tt, .6); em.skyline(ctx, 1180, 800, .66, "temple", "#8F7A5C", .85)
    ctx.identity_matrix()
    c2.apply(ctx, tt)
    # two brothers on the bank
    em.figure(ctx, 600, 1010, 1.05, tt, "scholar", "point", flip=False, hat="turban", coat="#7A4E38", weapon=None, beard="mous")
    em.figure(ctx, 800, 1020, 1.0, tt, "king", "stand", flip=True, hat="turban", weapon="sword", cape=None, coat="#8E5A34", trim=em.GOLD)
    em.tent(ctx, 1360, 1010, .85, "#C9B58C", em.RED)
    em.flag(ctx, 1500, 760, 1.0, tt, em.RED, "sun")
    ctx.identity_matrix()
    plate(ctx, "HAMPI · 1336", 92, 930, seg(tt, B1 + .5, B1 + 1.1))


# ====================================================================== 3. rise map
cam2 = em.MapCam([(B2, 77.2, 13.8, 28), (B2 + 3.2, 77.6, 14.3, 20, "io"), (B3, 77.7, 14.4, 19)])

@film.scene(B2, B3, name="rise map", trans="wipe", td=.7)
def rise(ctx, t, S):
    tt = S.T; P = cam2.proj(tt)
    em.parchment(ctx); em.basemap(ctx, P, tt, rivers=True)
    em.sea_label(ctx, P, 80.4, 11.2, "BAY OF BENGAL", 42)
    em.sea_label(ctx, P, 72.7, 12.2, "ARABIAN SEA", 34)
    em.territory(ctx, P, PEAK, em.RED, seg(tt, B2 + 1.2, B2 + 4.8), origin=HAMPI, t=tt, a=.5)
    em.territory(ctx, P, EARLY, em.RED, .85, origin=HAMPI, t=tt, a=.3)
    em.city(ctx, P, *HAMPI, "Hampi", 1, "capital", "r", 40)
    em.frame(ctx); em.compass(ctx, 1730, 915, 70, tt)
    # year rolls 1336 -> 1509 -> 1529
    y1 = lerp(1336, 1509, ease_io(seg(tt, B2 + .6, B2 + 1.5), 2))
    y2 = lerp(1509, 1529, ease_io(seg(tt, B2 + 1.5, B2 + 4.4), 2))
    em.year_plate(ctx, int(y2 if tt > B2 + 1.5 else y1), label="BORDERS APPROXIMATE")
    # gold beat: sheher sona ban gaya
    hx, hy = P.xy(*HAMPI)
    gold = pulse(tt, T[4].start, .06, .7)
    if gold > .01: glow(ctx, hx, hy, 240, "#FFD46A", .85 * gold)
    # ruler medallion
    mu = seg(tt, B2 + .5, B2 + 1.4) * (1 - seg(tt, B3 - 1.1, B3 - .5))
    em.medallion(ctx, 1540, 265, 112, mu, "king", "KRISHNADEVARAYA", "1509 - 1529", tt, hat="turban", coat="#8E2F2B", trim=em.GOLD, cape=em.GOLD, beard="mous")
    plate(ctx, "SONA BAN GAYA", 1290, 70, seg(tt, T[4].start, T[4].start + .5) * (1 - seg(tt, B3 - .5, B3)), size=42)


# ====================================================================== 4. bazaar scene
c4 = Cam([(B3, 960, 540, 1.02, 0), (B4 + .6, 1090, 515, 1.13, 0, "io")], hand=5)

@film.scene(B3, B4, name="bazaar", trans="wipe", td=.7)
def bazaar(ctx, t, S):
    tt = S.T
    c4.apply(ctx, tt); em.backdrop(ctx, tt, "day", 790, "#B89B62", hills=2)
    em.skyline(ctx, 520, 790, .72, "temple", "#8F7A5C", .8)
    em.fort(ctx, 1560, 830, 560, 220, "stone", 2)
    ctx.identity_matrix()
    c4.apply(ctx, tt)
    stall(ctx, 400, 930, 1.0, em.GOLD, em.RED)
    stall(ctx, 820, 910, .88, em.GREEN, em.GOLD)
    stall(ctx, 1260, 925, .98, em.BLUE, em.RED)
    em.figure(ctx, 1020, 1010, 1.18, tt, "merchant", "raise", flip=True)
    em.figure(ctx, 640, 1020, 1.0, tt, "peasant", "walk", flip=False)
    em.figure(ctx, 1450, 1015, 1.02, tt, "scholar", "stand", flip=True, hat="turban", coat="#3E5C4B", weapon=None)
    ctx.identity_matrix()
    # measuring bar: 1 km bazaar (screen space, above the finish edge)
    ubar = ease_out(seg(tt, T[5].start + .9, T[5].start + 2.4), 3)
    if ubar > 0:
        x0, x1 = 120, 1800; yy = 1040; xe = lerp(x0, x1, ubar)
        ctx.move_to(x0, yy); ctx.line_to(xe, yy); stroke(ctx, em.RED, 7)
        for yy2 in (yy - 14, yy + 14): ctx.move_to(x0, yy2); ctx.line_to(xe, yy2); stroke(ctx, em.INK, 2.5, .7)
        ctx.move_to(x0, yy - 18); ctx.line_to(x0, yy + 18); stroke(ctx, em.RED, 7)
        if ubar >= 1: ctx.move_to(x1, yy - 18); ctx.line_to(x1, yy + 18); stroke(ctx, em.RED, 7)
    plate(ctx, "1 KM BAZAAR", 780, 60, seg(tt, T[5].start + 1.1, T[5].start + 1.7), size=54, center=True)


# ====================================================================== 5. Paes map
cam3 = em.MapCam([(B4, 75.9, 15.3, 18), (B4 + 2.6, 75.5, 15.45, 14, "io"), (T[7].start + 1.5, 76.8, 15.7, 11.5, "io"), (B5, 77.0, 15.8, 11)])

@film.scene(B4, B5, name="paes map", trans="wipe", td=.7)
def paes(ctx, t, S):
    tt = S.T; P = cam3.proj(tt)
    em.parchment(ctx); em.basemap(ctx, P, tt, rivers=True)
    em.sea_label(ctx, P, 72.9, 14.3, "ARABIAN SEA", 32)
    problem = seg(tt, T[8].start, T[8].start + 1.2)
    em.territory(ctx, P, PEAK, em.RED, 1, origin=HAMPI, t=tt, a=.5 - .2 * problem)
    em.city(ctx, P, *HAMPI, "Hampi", 1, "capital", "r", 40)
    em.city(ctx, P, *GOA, "Goa", seg(tt, B4 + .4, B4 + 1.0), "dot", "l", 36)
    # Paes' ship route Goa -> Hampi
    ru = seg(tt, B4 + 1.2, B4 + 3.6)
    pts = em.route(ctx, P, ROUTE, em.INK, ru, "dash", 7)
    em.marcher(ctx, pts, ru, tt, "ship", .5, em.RED)
    em.frame(ctx); em.compass(ctx, 1730, 915, 70, tt)
    if tt < T[8].start:
        yv = int(lerp(1529, 1520, ease_io(seg(tt, B4, B4 + 1.2), 2)))
    else:
        yv = int(lerp(1520, 1565, ease_io(seg(tt, T[8].start, B5), 2)))
    em.year_plate(ctx, yv, label="BORDERS APPROXIMATE")
    plate(ctx, "DOMINGO PAES · 1520", 1360, 70, seg(tt, B4 + 1.4, B4 + 2.0) * (1 - seg(tt, T[8].start - .2, T[8].start + .3)), size=40)
    # Rome stamp lands on "Rome jitna bada hai"
    su = seg(tt, T[7].start + .25, T[7].start + .75) * (1 - seg(tt, T[8].start - .1, T[8].start + .5))
    if su > 0:
        k = max(.05, back_out(seg(tt, T[7].start + .25, T[7].start + .65), 2.6))
        ctx.save(); ctx.identity_matrix(); ctx.translate(W / 2, 900); ctx.rotate(math.radians(-3)); ctx.scale(k, k)
        drop_shadow(ctx, -520, -70, 1040, 140, 10, 16, .4, 8)
        rrect(ctx, -520, -70, 1040, 140, 10); fs(ctx, "#F3E7C6", em.INK, 4, seg(su, 0, .2))
        rrect(ctx, -504, -54, 1008, 108, 6); stroke(ctx, em.RED, 4, seg(su, 0, .2))
        text(ctx, "ROME JAISA BADA", 0, 26, 74, em.RED, "title", align="center", a=seg(su, .1, .4), max_w=980)
        ctx.restore()
    # trouble: five rival origins start to glow
    if problem > 0:
        for i, (ring, col, org) in enumerate(SULT):
            gu = stagger(problem, i, 5, .14)
            if gu > 0:
                x, y = P.xy(*org); glow(ctx, x, y, 120, "#2A1E14", .55 * gu); ell(ctx, x, y, 13, 13); fs(ctx, col, em.INK, 3, seg(gu, 0, .4))


# ====================================================================== 6. battle at Talikota
c6 = Cam([(B5, 960, 540, 1.0, 0), (B5 + 4.5, 990, 530, 1.08, 0, "io"), (B5 + 9.0, 1030, 535, 1.14, 0, "io"), (B6 + .8, 1080, 520, 1.18, 0, "out")], hand=7)
c6.shake(T[9].start, 26, .6)
c6.shake(T[12].start + 1.5, 24, .6)

@film.scene(B5, B6, name="talikota", trans="white", td=.35)
def talikota(ctx, t, S):
    tt = S.T
    c6.apply(ctx, tt); em.backdrop(ctx, tt, "dusk", 780, "#9C7A4E", hills=2)
    em.fort(ctx, 1560, 800, 720, 260, "stone", 3)
    em.smoke(ctx, 1180, 720, tt, B5 + .4, 2.0, drift=24, c="#5E5448", life=6)
    ctx.identity_matrix()
    c6.apply(ctx, tt)
    # five sultanate banners arrive on "Dakkan ke paanch sultanate"
    cols = (em.PURPLE, em.GOLD, em.BLUE, em.GREEN, em.ORANGE)
    for i, c in enumerate(cols):
        ui = stagger(seg(tt, T[11].start - .4, T[11].start + .9), i, 5, .15)
        if ui > 0:
            em.flag(ctx, 1180 + i * 106, 180 + (i % 2) * 34, max(.05, 1.05 * back_out(ui)), tt + i, c, None, "rect", 270)
    # right army (Deccan) and left army (Vijayanagara)
    em.army(ctx, 1580, 965, 12, tt, "janissary", rows=2, gap=84, s=.62, march=tt > T[11].start, flip=True, banner=em.PURPLE, seed=4)
    ret = ease_in(seg(tt, T[12].start + .4, T[12].start + 3.2), 2)
    em.army(ctx, lerp(380, 110, ret), 965, 12, tt, "rajput", rows=2, gap=84, s=.62, march=ret < .5, flip=False, banner=em.RED, seed=7)
    em.army(ctx, 1320, 1015, 7, tt, "soldier", rows=1, gap=96, s=.66, march=True, flip=True, banner=None, seed=3, coat="#4A6A8A")
    # cannons fire on "Talikota" and on the rout
    em.cannon(ctx, 900, 1015, 1.0, tt, fire_t=T[9].start + .05)
    em.cannon(ctx, 1560, 1030, 1.0, tt, fire_t=T[12].start + 1.3, flip=True)
    em.smoke(ctx, 760, 900, tt, T[9].start + .1, 1.4, drift=20, c="#6E6252", life=3.2)
    em.smoke(ctx, 1240, 900, tt, T[12].start + 1.4, 1.4, drift=-24, c="#6E6252", life=3.2)
    # commander on horse rides forward on the charge
    hx = lerp(300, 640, ease_io(seg(tt, T[11].start, T[11].start + 2.6), 2))
    if tt > T[11].start:
        em.horse(ctx, hx, 1040, .92, tt, gallop=1, flip=False, rider=dict(role="rajput", coat="#8E2F2B", sash=em.GOLD))
    # the red standard falls
    fu = ease_in(seg(tt, T[12].start + 1.5, T[12].start + 2.5), 2)
    ctx.save(); ctx.translate(520, 1010); ctx.rotate(math.radians(82 * fu)); em.flag(ctx, 0, -270, 1.05, tt, em.RED, "sun", "swallow", 270); ctx.restore()
    ctx.identity_matrix()
    flash(ctx, .55 * pulse(tt, T[9].start + .05, .03, .22), "#FFE9B0")
    flash(ctx, .35 * pulse(tt, T[12].start + 1.3, .03, .22), "#FFE9B0")
    dw = text_w(ctx, "TALIKOTA · 23 JAN 1565", "title", 62)
    rrect(ctx, 76, 78, dw + 56, 104, 10); fs(ctx, "#2A1A0C", em.INK, 3, .86 * seg(tt, T[10].start, T[10].start + .3))
    text(ctx, typed("TALIKOTA · 23 JAN 1565", seg(tt, T[10].start, T[10].start + 1.6)), 104, 152, 62, "#F7EED6", "title", max_w=1200)


# ====================================================================== 7. fall map
cam4 = em.MapCam([(B6, 77.6, 16.8, 27), (B6 + 2.5, 77.4, 16.4, 22, "io"), (B7, 77.2, 16.0, 20)])

@film.scene(B6, B7, name="fall map", trans="wipe", td=.6)
def fall(ctx, t, S):
    tt = S.T; P = cam4.proj(tt)
    em.parchment(ctx); em.basemap(ctx, P, tt, rivers=True)
    em.sea_label(ctx, P, 72.4, 13.6, "ARABIAN SEA", 34)
    em.sea_label(ctx, P, 82.0, 12.2, "BAY OF BENGAL", 38)
    # Vijayanagara shrinks away on "phir kabhi koi wapas nahi aaya"
    gone = ease_io(seg(tt, T[14].start, T[14].start + 1.9), 2)
    em.territory(ctx, P, PEAK, em.RED, 1 - gone, origin=HAMPI, t=tt, a=.48)
    # five sultanates spread north to south
    for i, (ring, col, org) in enumerate(SULT):
        ui = stagger(seg(tt, B6 + .1, B6 + 3.1), i, 5, .12)
        em.territory(ctx, P, ring, col, ui, origin=org, t=tt, a=.5)
    em.battle(ctx, P, *TALIKOTA, tt, B6 + .1, "TALIKOTA", 1565, em.RED, 34)
    hx, hy = P.xy(*HAMPI)
    em.city(ctx, P, *HAMPI, "Hampi", 1, "fort", "r", 38)
    # city burns: smoke + orange glow for five months
    burn = seg(tt, T[13].start, T[13].start + .4) * (1 - seg(tt, B7 - .4, B7))
    if burn > 0:
        em.smoke(ctx, hx, hy - 10, tt, T[13].start, 1.5, drift=12, c="#4A4238", life=3.4, n=12, seed=9)
        glow(ctx, hx, hy, 130, "#FF8A3C", .6 * burn * (.7 + .3 * math.sin(tt * 7)))
    em.frame(ctx); em.compass(ctx, 1730, 915, 70, tt)
    em.year_plate(ctx, int(lerp(1565, 1600, ease_io(seg(tt, T[14].start, T[14].start + 1.8), 2))), label="BORDERS APPROXIMATE")
    plate(ctx, "5 MAHINE", 1420, 70, seg(tt, T[13].start + .2, T[13].start + .8) * (1 - seg(tt, B7 - .4, B7)), size=42)


# ====================================================================== 8. ruins today + end title
cam5 = em.MapCam([(B7, 76.6, 15.4, 14), (B7 + 3.0, 76.5, 15.35, 11, "io"), (END, 76.45, 15.34, 9.5)])

@film.scene(B7, END, name="ruins today", trans="wipe", td=.7)
def ruins(ctx, t, S):
    tt = S.T; P = cam5.proj(tt)
    em.parchment(ctx); em.basemap(ctx, P, tt, rivers=True)
    em.sea_label(ctx, P, 72.8, 13.2, "ARABIAN SEA", 30)
    hx, hy = P.xy(*HAMPI)
    # symbolic dashed zone around the ruins (41 sq km is too small to draw true to scale at this zoom)
    bu = seg(tt, B7 + 1.0, B7 + 2.0)
    if bu > 0:
        k = max(.05, back_out(bu, 2))
        ctx.save(); ctx.translate(hx, hy); ctx.scale(k, k)
        dashes(ctx, [(-210, -120), (210, -120), (210, 60), (-210, 60), (-210, -120)], em.INK, 4, 1, (18, 12))
        ctx.restore()
    # ruined temple silhouette at Hampi
    ru = seg(tt, B7 + .5, B7 + 1.3)
    if ru > 0:
        em.skyline(ctx, hx, hy + 12, .22 * max(.05, back_out(ru, 2)), "temple", "#7E6A4C", .85)
    em.city(ctx, P, *HAMPI, None, 1, "fort", "r", 38)
    em.frame(ctx); em.compass(ctx, 1730, 700, 70, tt)
    em.year_plate(ctx, 2026, label="AAJ · HAMPI", u=seg(tt, B7 + .3, B7 + 1.1))
    plate(ctx, "41 SQ KM", hx + 60, hy - 220, seg(tt, B7 + 1.4, B7 + 2.0), size=44)
    em.title_card(ctx, "VIJAYANAGARA", "1336 - 1565 · YAADON MEIN ZINDA", seg(tt, T[16].start + 1.6, T[16].start + 2.6), y=900)


# ====================================================================== sound
film.voice("voice.mp3")
film.bed("wind", 0, B2, .45).bed("epic", 0, END, .5)
film.bed("wind", B4, B5, .5).bed("battle", B5, B6, .75).bed("fire", B6, B7, .45).bed("wind", B7, END, .4)

film.cue(.4, "whoosh", dur=.9, lo=140, hi=1400).cue(.5, "drum").cue(5.3, "ink", dur=1.6).cue(5.8, "pop")
film.cue(B1, "whoosh", dur=.8, lo=150, hi=1200).cue(B1 + .5, "stamp", weight=.7).cue(B1 + 2.4, "pop")
film.cue(B2, "whoosh", dur=.8, lo=140, hi=1300).cue(B2 + .5, "drum").cue(B2 + 1.2, "ink", dur=3.6, gain=.55)
film.cue(B2 + .8, "data", dur=2.6, gain=.5).cue(B2 + 1.4, "drum").cue(T[4].start, "ding", gain=.7)
film.cue(B3, "whoosh", dur=.8).cue(B3 + .4, "pop").cue(T[5].start + 1.1, "stamp", weight=.8).cue(T[5].start + 1.9, "pop")
film.cue(B4, "whoosh", dur=.9, lo=140, hi=1300).cue(B4 + .4, "pop").cue(B4 + 1.2, "arrow_fly", gain=.6).cue(B4 + 3.4, "pop")
film.cue(T[7].start + .2, "impact", weight=.8).cue(T[7].start + .25, "stamp")
film.cue(T[8].start, "boom", weight=.7).cue(T[8].start + .1, "riser", dur=B5 - T[8].start - .2, gain=.6)
film.cue(B5, "whoosh", dur=.6, lo=100, hi=900).cue(B5, "horn", gain=.7).cue(T[9].start, "cannon", weight=1.1).cue(T[9].start, "swords").cue(T[9].start + .05, "impact")
film.cue(T[10].start, "keys", n=8, rate=14, gain=.6).cue(T[11].start, "drums", n=4, gap=.35).cue(T[11].start, "hooves", dur=1.4, bpm=150)
film.cue(T[12].start, "swords", gain=.8).cue(T[12].start + 1.25, "cannon", weight=1.0).cue(T[12].start + 1.5, "hooves", dur=1.6, gain=.7)
film.cue(T[12].start + 2.1, "boom", weight=.9)
film.cue(B6, "whoosh", dur=.8).cue(B6 + .1, "swords").cue(B6 + .15, "impact")
film.cue(B6 + .2, "ink", dur=2.6, gain=.55).cue(B6 + .9, "ink", dur=2.4, gain=.5).cue(B6 + 1.6, "ink", dur=2.4, gain=.5)
film.cue(T[13].start + .2, "thunder", gain=.5).cue(T[14].start, "boom", weight=.8)
film.cue(B7, "whoosh", dur=1.0).cue(B7 + .5, "pop").cue(B7 + 1.4, "pop")
film.cue(T[16].start + 1.6, "drum").cue(T[16].start + 1.7, "paper")

if __name__ == "__main__":
    film.run()
