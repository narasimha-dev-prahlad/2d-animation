"""SRILA PRABHUPADA - 2min Bengali, 9:16 vertical (1080x1920). Documentary board + 2D water + Empire map.
Voice: ElevenLabs Bengali MP3 (voice.mp3, 131.08s). Prabhupada never drawn: cards, ship, map, temples only.
Engine is natively 1920x1080: patch core/film W,H BEFORE importing board/water/empire (they capture at import).
Run: ../.venv/bin/python film.py stills 2,8,15,30,44,55,63,70,76,88,97,106,114,120,127 | all --out final.mp4
"""
import sys
from pathlib import Path
SKILL = Path("/home/lnp/PROJECTS/2d-animation")
sys.path.insert(0, str(SKILL / "scripts"))

import techcm.core as _C
_C.W, _C.H = 1080, 1920
import techcm.film as _F
_F.W, _F.H = 1080, 1920
import techcm as _pkg
_pkg.W, _pkg.H = 1080, 1920

from techcm import *
from techcm import board as bd, vintage as vt
from techcm import water as wt, empire as em
from techcm.core import at as _atp

T = Timing.load("timing.json")
END = T[22].end + 1.6
B = [0.0] + [round(T[i].start - .12, 2) for i in range(1, 23)] + [round(END, 2)]
film = Film(finish=dict(FINISH["board"], post=bd.glitch_post([END - 2.2])), fade_in=.6, fade_out=1.2)
PB = (0, 0, 1080, 1920)   # portrait Cam bounds (core default is landscape!)

def pcam(t0, keys, hand=4):
    return Cam([(k[0] - t0,) + tuple(k[1:]) for k in keys], hand=hand, bounds=PB)

def plate(ctx, s, u, y=1760, size=44):
    if u <= 0: return
    al = seg(u, 0, .4)
    ctx.save(); ctx.identity_matrix()
    w = text_w(ctx, s, "cond", size, track=.07) + 52
    x = lerp(-w - 60, 60, ease_out(seg(u, 0, .5)))
    rrect(ctx, x, y, w, 70, 10); fs(ctx, "#171220", "#1A1622", 4, al)
    text(ctx, s, x + 26, y + 48, size, "#FBD49B", "cond", a=al, track=.07)
    ctx.restore()

# ================= DOCUMENTARY BOARD (vertical column on the 5000x4100 world) =================
Bd = bd.Board("dossier", finale=T[22].start - .1)

def trunk_sketch(ctx, w, h):
    ctx.set_source(lin(0, 0, 0, h, [(0, "#3B2F63"), (1, "#F0A35E")])); ctx.rectangle(0, 0, w, h); ctx.fill()
    rrect(ctx, w/2 - 170, h - 190, 340, 110, 8); fs(ctx, "#6B4A2E", "#1A1622", 5)
    poly(ctx, [(w/2 - 170, h - 190), (w/2 - 140, h - 250), (w/2 + 140, h - 250), (w/2 + 170, h - 190)]); fs(ctx, "#7D5836", "#1A1622", 5)
    for i, c in enumerate(("#A8392B", "#35607E", "#5C7A46")):
        ctx.rectangle(w/2 + 190 + i * 30, h - 250, 26, 170); fs(ctx, c, "#1A1622", 4)
    ctx.save(); ctx.translate(w/2 - 250, h - 80); ctx.rotate(-.2)
    ctx.move_to(0, 0); ctx.line_to(0, -180); stroke(ctx, "#1A1622", 6)
    poly(ctx, [(-130, -175), (0, -235), (130, -175), (110, -160), (0, -185), (-110, -160)]); fs(ctx, "#3FA7A0", "#1A1622", 4); ctx.restore()
    rrect(ctx, w/2 - 80, h - 320, 160, 62, 6); fs(ctx, "#D8C98A", "#1A1622", 4)
    text(ctx, "Rs 40", w/2, h - 276, 38, "#5A4636", "cond", align="center")

CX = 2500
c_trunk = Bd.card("photo", CX, 700, 720, rot=-2, t0=.05, draw=trunk_sketch, h=470, pin="pin")
Bd.circle(None, t0=T.at("চল্লিশ টাকা") + .5, at=c_trunk.anchor(0, .05), rx=350, ry=230)
Bd.tag(c_trunk, "Rs 40 - 1965", T[0].start + .6, offset=(90, -40), hold=99)

c_birth = Bd.card("doc", CX, 1300, 760, rot=2, t0=T[2].start - .2, title="BIRTH RECORD", date="1 SEPT 1896",
                  lines=["ABHAY CHARAN DE", "born in Calcutta, India", "to a pious family"])
Bd.underline(c_birth, 0, t0=T.at("অভয় চরণ") - .25, phrase="ABHAY CHARAN")
Bd.tag(c_birth, "KOLKATA - 1896", T[3].start + .2, offset=(90, -40), hold=99)
Bd.route([c_trunk.anchor(.3, .2), ((CX)*1.0, 1000), c_birth.anchor(-.2, -.3)], B[1] + .2, 2.2)

c_news = Bd.card("news", CX, 1880, 760, rot=-3, t0=T[4].start - .2, date="THE STATESMAN - 1920",
                 headline="STUDENT REFUSES DEGREE", lines=["Scottish Church College", "inspired by Gandhi's movement"], h=520)
Bd.stamp(c_news, "REFUSED", T.at("অস্বীকার") - .15, angle=-11, size=105, u=(.52, .3))

c_order = Bd.card("note", CX, 2480, 640, rot=3, t0=T[6].start - .2, lines=["Spread bhakti", "in English", "to the whole world."], pin="tape")
Bd.underline(c_order, 1, t0=T.at("ইংরেজিতে") - .2, phrase="English", kind="hi")
Bd.string(c_birth, c_order, T.at("ভক্তির বার্তা") - .3, dur=.9, ua=(.3, -.46), ub=(-.3, -.46))
Bd.tag(c_order, "THE 1922 ORDER", T[6].start + .4, offset=(90, -40), hold=99)

c_btg = Bd.card("news", CX, 3020, 760, rot=-2, t0=T[7].start - .2, date="CALCUTTA - 1944",
                headline="BACK TO GODHEAD", lines=["One man. One magazine.", "started amid wartime"], h=520)
Bd.tag(c_btg, "BACK TO GODHEAD - 1944", T[7].start + .4, offset=(-340, -40), hold=99)
Bd.string(c_order, c_btg, T[7].start + .5, dur=.9, ua=(.3, .46), ub=(-.3, -.46))

c_iskcon = Bd.card("doc", CX, 3620, 760, rot=2, t0=T[17].start - .2, title="ISKCON FOUNDED", date="JULY 1966",
                   lines=["International Society", "for Krishna Consciousness", "26 Second Avenue, New York"])
Bd.stamp(c_iskcon, "ESTABLISHED", T.at("ইসকন") - .1, angle=-9, size=95, u=(.55, .32))
Bd.string(c_btg, c_iskcon, T[17].start + .6, dur=.9, ua=(.3, .46), ub=(-.3, -.46))

def board_scene(i0, i1, cx, cy, z0, z1, name, dimfn=None, trans="cut", extra=None):
    cam = Bd.cam([(B[i0], cx, cy, z0, 0), (B[i1], cx, cy + 40, z1, 0, "io")], hand=4)
    @film.scene(B[i0], B[i1], name=name, trans=trans, td=.55)
    def sc(ctx, t, S):
        Bd.draw(ctx, S.T, cam, dim=dimfn(S.T) if dimfn else 0.0)
        if extra: extra(ctx, t, S)

board_scene(0, 1, CX, 700, 1.22, 1.36, "board trunk")
board_scene(1, 2, CX, 1050, 1.1, 1.0, "board year 1965", dimfn=lambda gt: seg(gt, B[1] + .8, B[1] + 1.6) * (1 - seg(gt, B[2] - 1.2, B[2] - .2)) * .92,
            extra=lambda ctx, t, S: bd.year_card(ctx, 1965, t, .8, dur=(B[2] - B[1] - .6), sub="AGE 69 - SOLO VOYAGE"))
board_scene(2, 4, CX, 1300, 1.08, 1.2, "board birth record")
n2020cam = Bd.cam([(B[4], CX, 1880, 1.1, 0), (B[5], CX, 1880, 1.22, 0, "io")], hand=4).shake(T.at("অস্বীকার") - .15, 13, .45)
@film.scene(B[4], B[5], name="board 1920 refusal")
def s_news(ctx, t, S): Bd.draw(ctx, S.T, n2020cam)
board_scene(6, 7, CX, 2480, 1.18, 1.3, "board the order")
board_scene(7, 8, CX, 3020, 1.1, 1.2, "board back to godhead")

# ================= EMPIRE 1922 KOLKATA =================
mc22 = em.MapCam([(0, 82, 24, 38), (B[6] - B[5], 88.37, 22.57, 13, "io")])
@film.scene(B[5], B[6], name="empire kolkata 1922", trans="fade", td=.6)
def s1922(ctx, t, S):
    P = mc22.proj(t); em.parchment(ctx); em.basemap(ctx, P, t)
    em.sea_label(ctx, P, 88, 34, "BAY OF BENGAL", 30)
    em.city(ctx, P, 88.37, 22.57, "Kolkata", seg(t, 1.2, 2.0), kind="capital", side="l", size=44)
    em.frame(ctx); em.year_plate(ctx, 1922, label="THE TURNING POINT", u=seg(t, .2, .9))
    plate(ctx, "KOLKATA - 1922", seg(t, 1.2, 1.9))

# ================= EMPIRE VRINDAVAN 1959 =================
@film.scene(B[8], B[9], name="empire vrindavan 1959", trans="fade", td=.6)
def s1959(ctx, t, S):
    em.backdrop(ctx, S.T, "dusk", 1420, "#9C8256", cam_x=t * 10)
    em.skyline(ctx, 540, 1420, 1.05, "temple", "#6B4A2E", .95)
    ctx.save(); ctx.translate(540, 1710); ctx.scale(1.25, 1.25)   # open manuscript on a low desk
    ctx.rectangle(-330, 60, 660, 90); fs(ctx, "#5A4636", em.INK, 4)
    poly(ctx, [(0, 55), (-210, 15), (-210, -85), (0, -45)]); fs(ctx, "#F4F1E8", em.INK, 4)
    poly(ctx, [(0, 55), (210, 15), (210, -85), (0, -45)]); fs(ctx, "#EFE7D2", em.INK, 4)
    for i in range(3):
        ctx.move_to(-185, -58 + i * 26); ctx.line_to(-25, -30 + i * 26); stroke(ctx, "#8A7A5C", 3)
        ctx.move_to(25, -30 + i * 26); ctx.line_to(185, -58 + i * 26); stroke(ctx, "#8A7A5C", 3)
    ctx.restore()
    em.year_plate(ctx, 1959, label="SANNYASA", u=seg(t, .3, 1.0))
    plate(ctx, "VRINDAVAN - 1959", seg(t, 1.0, 1.7))

# ================= WATER CROSS-SECTION (Jaladuta departs) =================
wc = pcam(B[9], [(0, 540, 920, 1.0, 0), (B[11] - B[9], 540, 1120, 1.14, 0, "io")], hand=5)
@film.scene(B[9], B[11], name="water jaladuta crossing", trans="dip", td=.6)
def sw1(ctx, t, S):
    wc.apply(ctx, t)
    wt.ocean(ctx, S.T, 760, "dusk")
    wt.particles(ctx, S.T, 80, top=760)
    wt.caustics(ctx, S.T, 840, 1450, .10)
    wt.seabed(ctx, S.T, 1780, "kelp")
    wt.boat(ctx, 540, 760, S.T, .78, "ship")
    label_y = None
    plate(ctx, "MV JALADUTA - 13 AUG 1965", seg(t, .8, 1.5))

# ================= WATER HUD (35 days, heart attacks) =================
HA1 = T.at("দুবার হার্ট অ্যাটাক") - .4
@film.scene(B[11], B[12], name="water hud 35 days", trans="cut")
def sw2(ctx, t, S):
    wt.hud_bg(ctx, S.T, "MV JALADUTA", "KOLKATA TO BOSTON", u=seg(t, 0, .6))
    wt.counter(ctx, 140, 330, 800, 330, "DAYS AT SEA", 0, 35, seg(t, .3, 3.4), unit="13 AUG - 17 SEPT 1965")
    for (px, py, at) in ((300, 1010, HA1), (790, 1260, HA1 + 1.6)):
        pu = pulse(S.T, at, .08, .8)
        if pu > .02: ell(ctx, px, py, 60 + 120 * (1 - pu), 60 + 120 * (1 - pu)); stroke(ctx, wt.AMBER, 5, pu)
    wt.callout(ctx, (300, 1010), (110, 950), "HEART ATTACK", "DAY 1", seg(t, HA1 - B[11], HA1 - B[11] + .8), side=1)
    wt.callout(ctx, (790, 1260), (760, 1370), "HEART ATTACK", "AGAIN AT SEA", seg(t, HA1 - B[11] + 1.6, HA1 - B[11] + 2.4), side=-1)
    wt.stages(ctx, ["KOLKATA", "COLOMBO", "BOSTON"], seg(t, 3.2, 5.0), y=1580, active=1)
    plate(ctx, "35 DAYS AT SEA", seg(t, .5, 1.2), y=1820)

# ================= WATER TOP-DOWN (Boston arrival) =================
@film.scene(B[12], B[14], name="water topdown boston", trans="fade", td=.6)
def sw3(ctx, t, S):
    wt.ocean_top(ctx, S.T, "ocean", cam=(t * 20, 0))
    route = [(150, 1560), (320, 1220), (490, 950), (650, 680), (830, 450), (905, 330)]
    pts = spline_pts(route, 10)
    u = seg(t, .3, 6.5)
    dashes(ctx, pts, "#F5C242", 6, u, (26, 18))
    if 0 < u < 1:
        (x, y), ang = _atp(pts, u)
        ctx.save(); ctx.translate(x, y); ctx.rotate(ang + math.pi / 2); ctx.scale(1.35, 1.35)
        poly(ctx, [(-24, 85), (24, 85), (64, 200), (-64, 200)]); fill(ctx, "#DDF5FA", .30)
        poly(ctx, [(0, -95), (30, -20), (24, 85), (-24, 85), (-30, -20)]); fs(ctx, "#283845", wt.INK, 3)
        ctx.rectangle(-16, -30, 32, 70); fs(ctx, "#E9E3D2", wt.INK, 3)
        ctx.rectangle(-6, -75, 12, 30); fs(ctx, "#B6402F", wt.INK, 2)
        ctx.restore()
    wt.ripples(ctx, 830, 450, S.T, n=2, period=2.0)
    plate(ctx, "BOSTON - 17 SEPT 1965", seg(S.T, T.at("বস্টনে") - .2, T.at("বস্টনে") + .5))
    plate(ctx, "NEW YORK - 19 SEPT", seg(t, 5.2, 5.9), y=100)

# ================= JOURNAL (Boston harbour prayer) - portrait page =================
@film.scene(B[14], B[15], name="journal prayer", trans="fade", td=.6)
def sj(ctx, t, S):
    ctx.set_source(rad(540, 960, 200, 1100, [(0, "#3A2B20"), (1, "#120C08")])); ctx.rectangle(0, 0, 1080, 1920); ctx.fill()
    ctx.save(); ctx.translate(540, 960 + 5 * math.sin(S.T * .4)); ctx.rotate(math.radians(-1.6 + .15 * math.sin(S.T * .3)))
    drop_shadow(ctx, -450, -560, 900, 1120, 6, 34, .6, 18)
    ctx.rectangle(-450, -560, 900, 1120); fill(ctx, "#F2EAD3")
    ctx.rectangle(-330, -560, 3, 1120); fill(ctx, "#C93B2B", .65)
    text(ctx, "17 SEPTEMBER 1965", 400, -470, 40, "#5A4632", "serif", italic=True, align="right")
    text(ctx, "MARKINE BHAGAVATA DHARMA", 0, -380, 54, "#2B2118", "sc", align="center", max_w=840)
    lines = ["Boston harbour,", "a prayer written", "in Bengali,", "on the Jaladuta."]
    for i, ln in enumerate(lines):
        uu = seg(t, .4 + i * .55, 1.1 + i * .55)
        text(ctx, typed(ln, uu), -350, -240 + i * 110, 62, "#2B2118", "serif", italic=True)
    iu = seg(t, 2.2, 3.1)
    if iu > 0:
        x0 = -350; x1 = x0 + text_w(ctx, "a prayer written", "serif", 62, italic=True)
        brush(ctx, [(x0 - 4, -240 + 110 + 18), ((x0 + x1) / 2, -240 + 110 + 24), (x1 + 8, -240 + 110 + 16)], "#C93B2B", 10, ease_io(iu), taper=.2, seed=2)
    ctx.restore()
    plate(ctx, "JALADUTA DIARY", seg(t, .5, 1.2))

# ================= VINTAGE PARK + INTERTITLE =================
@film.scene(B[15], B[16] + 1.5, name="vintage tompkins park", trans="iris", td=.8)
@vt.silent()
def spark(ctx, t, S):
    em.backdrop(ctx, t, "dusk", 1450, "#7A6A4E", cam_x=t * 6)
    em.skyline(ctx, 540, 1450, .85, "town", "#6E5F4C", .8)
    for (tx, ts) in ((250, 1.1), (830, 1.3)):
        ctx.save(); ctx.translate(tx, 1450); ctx.scale(ts, ts)
        ctx.move_to(0, 0); ctx.line_to(0, -260); stroke(ctx, "#2E2118", 22)
        blob(ctx, [(-150, -280), (-90, -390), (60, -420), (150, -310), (110, -230), (-60, -220)]); fs(ctx, "#3E2A1A", "#241A10", 4)
        ctx.restore()
    for i, x in enumerate((360, 470, 580, 690, 800)):
        em.figure(ctx, x, 1520, .78, t, "peasant", "raise" if i == 2 else "stand", flip=(i % 2 == 0))
    text(ctx, "TOMPKINS SQUARE PARK", 540, 1740, 52, "#E9DDBF", "serif", align="center", a=seg(t, 1.0, 1.8), max_w=980)

@film.scene(B[16] + 1.5, B[17], name="intertitle park", trans="cut")
def sint(ctx, t, S):
    vt.intertitle(ctx, ["NEW YORK, 1965"], t, sub="a song gathers strangers")

# ================= BOARD ISKCON =================
board_scene(17, 18, CX, 3620, 1.1, 1.2, "board iskcon founded", trans="iris")

# ================= EMPIRE WORLD TOURS =================
TOUR = [(-74, 40.7), (-42, 44), (-6, 50), (6, 46), (22, 42), (42, 34), (62, 26), (80, 22), (96, 24), (116, 30), (139.7, 35.7)]
mtour = em.MapCam([(0, 78, 24, 68), (3.0, 25, 26, 68, "io"), (6.0, -15, 28, 68, "io"), (B[20] - B[18], -48, 30, 64, "io")])
@film.scene(B[18], B[20], name="empire world tours", trans="fade", td=.6)
def stour(ctx, t, S):
    P = mtour.proj(t); em.parchment(ctx); em.basemap(ctx, P, t)
    u = seg(t, .4, 7.6)
    pts = em.route(ctx, P, TOUR, em.RED, u, kind="dash")
    em.marcher(ctx, pts, u, t, "ship", .42)
    em.city(ctx, P, -74, 40.7, "New York", seg(t, .3, 1.0), "capital", "b", 40)
    em.city(ctx, P, -0.12, 51.5, "London", seg(t, 2.4, 3.1), side="t", size=36)
    em.city(ctx, P, 2.35, 48.85, "Paris", seg(t, 3.0, 3.7), side="r", size=36)
    em.city(ctx, P, 88.37, 22.57, "Kolkata", seg(t, 4.6, 5.3), side="t", size=36)
    em.city(ctx, P, 139.7, 35.7, "Tokyo", seg(t, 6.9, 7.6), side="l", size=36)
    em.frame(ctx); em.compass(ctx, 900, 1750, 62, t)
    em.year_plate(ctx, int(lerp(1966, 1977, ease_io(seg(t, 1.0, 8.0), 1))), label="14 WORLD TOURS", u=seg(t, .3, 1.0))
    plate(ctx, "14 TOURS - 6 CONTINENTS", seg(t, 1.2, 1.9))

# ================= EMPIRE 108 TEMPLES =================
mtemp = em.MapCam([(0, 30, 16, 98), (B[21] - B[20], -8, 18, 108, "io")])
@film.scene(B[20], B[21], name="empire 108 temples", trans="fade", td=.6)
def stemp(ctx, t, S):
    P = mtemp.proj(t); em.parchment(ctx); em.basemap(ctx, P, t)
    cities = [(-99.13, 19.43, "Mexico", .6), (-74, 40.7, "New York", 1.2), (-0.12, 51.5, "London", 2.0),
              (2.35, 48.85, "Paris", 2.6), (28.97, 41.0, "Istanbul", 3.2), (77.2, 28.6, "Delhi", 4.0),
              (72.87, 19.07, "Mumbai", 4.6), (103.8, 1.35, "Singapore", 5.4), (151.2, -33.86, "Sydney", 6.4)]
    for (lon, lat, nm, at) in cities:
        em.city(ctx, P, lon, lat, nm, seg(t, at, at + .7), kind="capital", side="t", size=34)
    em.frame(ctx); em.compass(ctx, 900, 1750, 62, t)
    em.year_plate(ctx, int(lerp(1966, 1977, seg(t, .5, 7.5))), label="BORDERS APPROXIMATE", u=seg(t, .3, 1.0))
    n = int(count(0, 108, ease_out(seg(S.T, T.at("একশো আটটি") - .6, T.at("একশো আটটি") + .4)), "{:.0f}"))
    plate(ctx, f"70+ BOOKS - {n} TEMPLES", seg(t, .8, 1.5))

# ================= EMPIRE VRINDAVAN DAWN 1977 =================
@film.scene(B[21], B[22], name="empire vrindavan 1977", trans="fade", td=.8)
def s1977(ctx, t, S):
    em.backdrop(ctx, S.T, "dawn", 1420, "#7A5F40", cam_x=t * 8)
    em.skyline(ctx, 540, 1420, 1.15, "temple", "#463322", .95)
    glow(ctx, 540, 1470, 300, "#FFD9A0", .35 + .08 * math.sin(S.T * 2.2))
    ell(ctx, 540, 1465, 16, 26); fill(ctx, "#FFD98A")
    em.year_plate(ctx, 1977, label="14 NOVEMBER", u=seg(t, .3, 1.0))
    plate(ctx, "VRINDAVAN - 1977", seg(t, 1.0, 1.7))

# ================= BOARD FINALE =================
fcam = Bd.cam([(B[22], CX, 1950, .50, 0), (END - 1.2, CX, 1900, .44, 0, "io")], hand=3)
@film.scene(B[22], B[23], name="board finale network", trans="fade", td=.7)
def sfin(ctx, t, S):
    Bd.draw(ctx, S.T, fcam)
    if t > 1.0:
        al = seg(t, 1.0, 2.2); s = typed("Rs 40 TO THE WORLD", seg(t, 1.0, 3.2))
        ctx.save(); ctx.identity_matrix()
        w = text_w(ctx, "Rs 40 TO THE WORLD", "display", 76, track=.05) + 70
        rrect(ctx, 540 - w / 2, 1650, w, 118, 14); fs(ctx, "#120E18", "#1A1622", 4, al)
        text(ctx, s, 540, 1732, 76, "#F3E9D2", "display", align="center", track=.05, a=al)
        ctx.restore()

# ================= SOUND =================
film.voice("voice.mp3")
film.bed("drone", 0, B[5], .5).bed("wind", B[5], B[6], .5).bed("epic", B[5], B[6], .3)
film.bed("drone", B[6], B[8], .5).bed("wind", B[8], B[9], .45).bed("night", B[8], B[9], .4)
film.bed("surface", B[9], B[11], .7).bed("underwater", B[9], B[11], .8)
film.bed("surface", B[12], B[14], .6).bed("room", B[14], B[15], .8)
film.bed("projector", B[15], B[17], .8).bed("drone", B[17], B[18], .5)
film.bed("epic", B[18], B[22], .45).bed("wind", B[21], B[23], .35).bed("drone", B[22], END, .45)
film.cue(.3, "paper").cue(T.at("চল্লিশ টাকা") + .4, "scratch", dur=.7, gain=.5).cue(B[1] + .6, "riser", dur=1.0, gain=.5).cue(B[1] + 1.6, "boom", weight=.7)
film.cue(B[2] + .3, "keys", n=9, gain=.6).cue(T.at("অভয় চরণ") - .3, "scratch", dur=.5, gain=.6)
film.cue(T.at("অস্বীকার") - .2, "stamp").cue(T.at("অস্বীকার") - .15, "paper")
film.cue(B[5] + .8, "pop").cue(B[6] + .5, "swish").cue(T.at("ইংরেজিতে") - .25, "scratch", dur=.8, gain=.6)
film.cue(B[7] + .4, "paper").cue(B[7] + .8, "keys", n=12, gain=.5)
film.cue(B[8] + 1.2, "bell", gain=.35)
film.cue(B[9] + .6, "horn", gain=.7).cue(B[10] + .3, "whoosh", dur=1.2, gain=.6)
film.cue(HA1, "heartbeat", gain=1.0).cue(HA1 + 1.6, "heartbeat", gain=1.0).cue(B[11] + 1.0, "sonar").cue(B[11] + 2.4, "data", dur=1.0, gain=.5)
film.cue(T.at("বস্টনে") - .1, "ding", gain=.6).cue(B[14] + .5, "scratch", dur=1.4, gain=.5)
film.cue(B[17] + 1.0, "stamp").cue(B[17] + 1.05, "boom", weight=.6)
film.cue(B[18] + 1.0, "drums", n=5, gap=.45, weight=1.0).cue(B[18] + 3.0, "ink", dur=2.0, gain=.45).cue(B[19] + 1.0, "hooves", dur=1.2, gain=.4)
for k, _at in enumerate((1.2, 2.6, 4.0, 5.2, 6.4)): film.cue(B[20] + _at, "pop", gain=.6, pitch=1 + k * .06)
film.cue(B[21] + 1.2, "bell", gain=.35).cue(B[22] + .6, "riser", dur=2.2, gain=.4).cue(B[22] + 2.2, "boom", weight=.5)

if __name__ == "__main__":
    film.run()
