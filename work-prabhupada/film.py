"""SRILA PRABHUPADA - Stickman + Empire hybrid. 64.13 s ElevenLabs Bengali voiceover (script.txt).
Prabhupada never drawn as a character: journey told through trunk, ship, desk lamp, park seekers, temples.
Run: ../.venv/bin/python film.py stills 1,6,12,28,36,44,50,56 | all --out final.mp4
"""
import sys
from pathlib import Path
SKILL = Path("/home/lnp/PROJECTS/2d-animation")
sys.path.insert(0, str(SKILL / "scripts"))
from techcm import *
from techcm import stick as st
from techcm import empire as em

T = Timing.load("timing.json")
END = T[11].end + 1.6
film = Film(finish="stick", fade_in=.8, fade_out=1.2)
B = [0.0] + [round(T[i].start - .12, 2) for i in range(1, 12)] + [round(END, 2)]
GY = 930
RIM = "#FFD49A"

# ---------- shared props (stick palette, OUT outlines) ----------
def label(ctx, s, u, y=952):
    if u <= 0: return
    al = seg(u, 0, .4); x = lerp(-460, 90, ease_out(seg(u, 0, .5)))
    ctx.save(); ctx.identity_matrix(); ctx.translate(x, y)   # screen-space: camera zoom must not crop labels
    w = text_w(ctx, s, "cond", 46, track=.08) + 56
    rrect(ctx, 0, 0, w, 72, 10); fs(ctx, "#171220", st.OUT, 4, al)
    text(ctx, s, 28, 50, 46, "#FBD49B", "cond", a=al, track=.08)
    ctx.restore()

def trunk(ctx, x, y, s=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -190, -120, 380, 120, 10); fs(ctx, "#6B4A2E", st.OUT, 5)          # box
    poly(ctx, [(-190, -120), (-160, -185), (160, -185), (190, -120)]); fs(ctx, "#7D5836", st.OUT, 5)  # lid
    for lx in (-120, 120): ctx.rectangle(lx - 12, -185, 24, 185); fill(ctx, "#2E2118")
    ctx.rectangle(-26, -150, 52, 44); fs(ctx, "#C9962B", st.OUT, 4)              # latch
    ctx.restore()

def books(ctx, x, y, cols=("#A8392B", "#35607E", "#5C7A46", "#C9962B")):
    for i, c in enumerate(cols):
        rrect(ctx, x + i * 34, y - 130 - (i % 2) * 22, 30, 130 + (i % 2) * 22, 4); fs(ctx, c, st.OUT, 4)
        ctx.move_to(x + i * 34 + 6, y - 96); ctx.line_to(x + i * 34 + 24, y - 96); stroke(ctx, "#F4F1E8", 3)

def open_book(ctx, x, y, s=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    poly(ctx, [(0, 0), (-170, -34), (-170, -150), (0, -110)]); fs(ctx, "#F4F1E8", st.OUT, 4)
    poly(ctx, [(0, 0), (170, -34), (170, -150), (0, -110)]); fs(ctx, "#EFE7D2", st.OUT, 4)
    for i in range(4):
        ctx.move_to(-150, -118 + i * 24); ctx.line_to(-22, -92 + i * 24); stroke(ctx, "#8A7A5C", 3)
        ctx.move_to(22, -92 + i * 24); ctx.line_to(150, -118 + i * 24); stroke(ctx, "#8A7A5C", 3)
    ctx.restore()

def umbrella(ctx, x, y, s=1.0, tilt=-.18):
    ctx.save(); ctx.translate(x, y); ctx.rotate(tilt); ctx.scale(s, s)
    ctx.move_to(0, 0); ctx.line_to(0, -210); stroke(ctx, st.OUT, 7)
    ctx.move_to(0, 0); ctx.curve_to(26, 6, 30, 26, 6, 34); stroke(ctx, st.OUT, 7)
    pts = [(-150, -205)] + [(x0, -205 - 52 * math.cos(x0 / 150 * math.pi / 2)) for x0 in range(-150, 151, 30)] + [(150, -205)]
    poly(ctx, pts + [(150, -190)] + [(x0, -190 - 8 * abs(math.sin(x0 / 60))) for x0 in range(150, -151, -30)]); fs(ctx, "#3FA7A0", st.OUT, 4)
    ctx.restore()

def note40(ctx, x, y, u):
    if u <= 0: return
    k = max(.05, back_out(seg(u, 0, .6), 2))
    ctx.save(); ctx.translate(x, y); ctx.rotate(-.12); ctx.scale(k, k)
    rrect(ctx, -85, -34, 170, 68, 6); fs(ctx, "#D8C98A", st.OUT, 4)
    text(ctx, "Rs 40", 0, 14, 40, "#5A4636", "cond", align="center")
    ctx.restore()

def ship(ctx, x, y, s, t, rock=1.0, dark=False):
    r = math.sin(t * .9) * 1.6 * rock
    ctx.save(); ctx.translate(x, y + 10 * math.sin(t * 1.1) * rock); ctx.rotate(math.radians(r)); ctx.scale(s, s)
    hull = "#23202E" if dark else "#3A3348"
    poly(ctx, [(-330, -40), (330, -40), (280, 60), (-260, 60)]); fs(ctx, hull, st.OUT, 5)
    ctx.rectangle(-330, -58, 660, 22); fill(ctx, "#8C3B2E" if not dark else "#4A2A24")
    ctx.rectangle(-90, -150, 180, 95); fs(ctx, "#E8DFC8" if not dark else "#7A7264", st.OUT, 4)
    ctx.rectangle(-60, -128, 34, 26); fill(ctx, "#FFD9A0"); ctx.rectangle(-14, -128, 34, 26); fill(ctx, "#FFD9A0"); ctx.rectangle(32, -128, 34, 26); fill(ctx, "#FFD9A0")
    ctx.rectangle(120, -185, 46, 130); fs(ctx, "#2B2D42", st.OUT, 4); ctx.rectangle(114, -185, 58, 18); fill(ctx, "#A8392B")
    ctx.move_to(-330, -40); ctx.line_to(-380, -170); stroke(ctx, st.OUT, 7)
    ctx.move_to(250, -55); ctx.line_to(250, -160); stroke(ctx, st.OUT, 6)
    for i in range(5): ell(ctx, -220 + i * 85, -8, 12, 12); fill(ctx, "#FFD9A0", .9)
    ctx.restore()

def porthole_pulse(ctx, x, y, t, t0):
    a = pulse(t, t0, .06, .55) + pulse(t, t0 + 1.15, .06, .55)
    if a > .01: glow(ctx, x, y, 260, "#FFB35C", .55 * a)

def waves(ctx, t, y0=880, n=4, dark=True):
    for i in range(n):
        pts = [(x, y0 + i * 42 + 14 * math.sin(t * 1.6 + x * .008 + i * 1.7)) for x in range(-60, W + 60, 60)]
        poly(ctx, spline_pts(pts, 3), False); stroke(ctx, "#15131F" if dark else "#3FA7A0", 7 - i, .55)

def temple(ctx, x, y, s, c="#241E33"):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.rectangle(-260, -150, 520, 150); fs(ctx, c, st.OUT, 4)
    for dx, r in ((-170, 85), (0, 120), (170, 85)):
        ctx.new_path(); ctx.arc(dx, -150, r, math.pi, 0); ctx.close_path(); fs(ctx, c, st.OUT, 4)
        ctx.move_to(dx, -150 - r); ctx.line_to(dx, -178 - r); stroke(ctx, c, 8)
        ell(ctx, dx, -186 - r, 11, 11); fill(ctx, "#E0A938")
    ctx.rectangle(-42, -80, 84, 80); fill(ctx, "#FFD9A0", .85)
    ctx.restore()

def diya(ctx, x, y, t, s=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    glow(ctx, 0, -26, 190, "#FFC36B", .5 + .1 * math.sin(t * 7))
    poly(ctx, [(-58, 0), (58, 0), (34, -34), (-34, -34)]); fs(ctx, "#8C5A2B", st.OUT, 5)
    fl = 1 + .16 * math.sin(t * 9) + .08 * math.sin(t * 23)
    ell(ctx, 0, -52 * fl, 13, 26 * fl); fill(ctx, "#FFD98A"); ell(ctx, 0, -46 * fl, 6, 13 * fl); fill(ctx, "#FFF3D0")
    ctx.restore()

def stat(ctx, x, s, u):
    if u <= 0: return
    w = text_w(ctx, s, "cond", 54, track=.06) + 44
    ctx.save(); ctx.identity_matrix()
    rrect(ctx, x - w / 2, 640, w, 84, 12); fs(ctx, "#171220", st.OUT, 4, seg(u, 0, .5))
    text(ctx, s, x, 698, 54, "#FBD49B", "cond", align="center", track=.06, a=seg(u, 0, .5))
    ctx.restore()

def cam(t0, keys, hand=3):
    return Cam([(k[0] - t0,) + tuple(k[1:]) for k in keys], hand=hand)

# ---------- S0 trunk on dock (T0) ----------
c0 = cam(B[0], [(0, 960, 720, 1.0, 0), (B[1], 980, 700, 1.22, 0, "io")])
@film.scene(B[0], B[1], name="trunk dock", trans="fade", td=.5)
def s0(ctx, t, S):
    c0.apply(ctx, t); st.street(ctx, S.T, "dusk", ground=800)
    def props(c):
        trunk(c, 860, 930); books(c, 1060, 930); umbrella(c, 620, 930, .9)
    st.reflect(ctx, props, 936, .25); props(ctx); note40(ctx, 860, 800, seg(t, .5, 1.1))
    st.rain(ctx, S.T, .8); label(ctx, "Rs 40 - 1965", seg(t, .4, 1.0))

# ---------- S1 empire map: voyage (T1) ----------
mcam = em.MapCam([(0, 8, 16, 198), (8.6, -2, 20, 175, "io")])
ROUTE = [(88.37, 22.57), (86, 15), (79.86, 6.93), (66, 8), (45.03, 12.8), (38, 20), (32, 31), (22, 36.5), (12, 38.5), (-2, 36), (-18, 37), (-34, 39), (-52, 41), (-71.06, 42.36)]
@film.scene(B[1], B[2], name="empire voyage map", trans="fade", td=.7)
def s1(ctx, t, S):
    P = mcam.proj(t); em.parchment(ctx); em.basemap(ctx, P, t)
    em.sea_label(ctx, P, 68, 30, "INDIA", 34); em.sea_label(ctx, P, -35, 24, "ATLANTIC", 40)
    u = seg(t, .6, 7.8)
    pts = em.route(ctx, P, ROUTE, em.RED, u, kind="dash")
    em.marcher(ctx, pts, u, t, "ship", .5)
    em.city(ctx, P, 88.37, 22.57, "Kolkata", seg(t, .2, .9), kind="capital", side="t")
    em.city(ctx, P, 79.86, 6.93, "Colombo", seg(t, 1.8, 2.5), side="b")
    em.city(ctx, P, -71.06, 42.36, "Boston", seg(t, 7.0, 7.8), kind="capital", side="t")
    em.compass(ctx, 1740, 900, 70, t)
    em.frame(ctx); em.year_plate(ctx, 1965, label="AGE 69 - SOLO VOYAGE", u=seg(t, .2, .9))
    em.title_card(ctx, "JALADUTA", "KOLKATA TO BOSTON", seg(t, .3, 1.2) * (1 - seg(t, 2.4, 3.1)), y=880)

# ---------- S2 desk lamp study (T2) ----------
c2 = cam(B[2], [(0, 960, 600, 1.05, 0), (B[3] - B[2], 1020, 620, 1.18, 0, "io")])
@film.scene(B[2], B[3], name="desk study", trans="fade", td=.6)
def s2(ctx, t, S):
    c2.apply(ctx, t); st.room(ctx, S.T, night=True, floor_y=840)
    st.table(ctx, 960, 840, 760, 150); st.lamp(ctx, 1320, 840, True, 300)
    open_book(ctx, 900, 692, 1.15); books(ctx, 1240, 692, ("#A8392B", "#35607E", "#5C7A46"))
    glow(ctx, 1320, 610, 300, "#FFD9A0", .35)
    label(ctx, "SRILA PRABHUPADA", seg(t, .5, 1.2))

# ---------- S3 notebook close-up (T3) ----------
c3 = cam(B[3], [(0, 1000, 640, 1.3, 0), (B[4] - B[3], 940, 660, 1.75, 0, "io")])
@film.scene(B[3], B[4], name="notebook 1922", trans="cut")
def s3(ctx, t, S):
    c3.apply(ctx, t); st.room(ctx, S.T, night=True, floor_y=840)
    st.table(ctx, 960, 840, 760, 150); st.lamp(ctx, 1330, 840, True, 300)
    open_book(ctx, 920, 692, 1.35)
    ctx.save(); ctx.translate(1200, 660)                      # compass
    ell(ctx, 0, 0, 44, 44); fs(ctx, "#E0A938", st.OUT, 4); ell(ctx, 0, 0, 30, 30); fill(ctx, "#F4F1E8")
    poly(ctx, [(0, -24), (7, 4), (0, 18), (-7, 4)]); fill(ctx, "#A8392B")
    ctx.restore()
    st.shaft(ctx, [(1330, 580), (1420, 580), (1080, 1040), (760, 1040)], "#FFD9A0", .14 + .03 * math.sin(S.T * 2))
    label(ctx, "KOLKATA - 1922", seg(t, T.at("কলকাতায়") - B[3], T.at("কলকাতায়") - B[3] + .7))

# ---------- S4 storm ship (T4) + S5 porthole pulses (T5) ----------
def storm_ship(ctx, t, S, close=False):
    st.sky(ctx, S.T, "storm", horizon=700)
    ctx.rectangle(0, 700, W, H - 700); fill(ctx, "#26313B")
    ship(ctx, 980 if close else 920, 790, 1.5 if close else 1.15, S.T, rock=1.2, dark=True)
    waves(ctx, S.T, 840, 4); st.rain(ctx, S.T, 1.2)
c4 = cam(B[4], [(0, 960, 600, 1.0, 0), (B[5] - B[4], 990, 590, 1.12, 1.5, "io")], hand=5)
@film.scene(B[4], B[5], name="storm sea", trans="dip", td=.5)
def s4(ctx, t, S): c4.apply(ctx, t); storm_ship(ctx, t, S)
HA = T.at("দুবার হার্ট অ্যাটাক")
c5 = cam(B[5], [(0, 980, 620, 1.25, -1.5, 0), (B[6] - B[5], 1010, 610, 1.45, 1, "io")], hand=5)
@film.scene(B[5], B[6], name="porthole pulses", trans="cut")
def s5(ctx, t, S):
    c5.apply(ctx, t); storm_ship(ctx, t, S, close=True)
    porthole_pulse(ctx, 960, 560, S.T, HA - .3)
    label(ctx, "JALADUTA - 35 DAYS", seg(t, .3, 1.0))

# ---------- S6 Boston dawn (T6) ----------
c6 = cam(B[6], [(0, 900, 640, 1.3, 0), (B[7] - B[6], 960, 620, 1.0, 0, "io")])
@film.scene(B[6], B[7], name="Boston dawn", trans="fade", td=.7)
def s6(ctx, t, S):
    c6.apply(ctx, t); st.street(ctx, S.T, "dawn", ground=800)
    ctx.rectangle(0, 800, W, 60); fill(ctx, "#4A4238")
    for px, ph in ((240, 190), (420, 250), (1560, 220)):     # pier posts + crates
        ctx.rectangle(px, 800 - ph, 26, ph); fill(ctx, "#241E33")
    ctx.rectangle(1400, 720, 260, 80); fs(ctx, "#4A3524", st.OUT, 4)
    ctx.rectangle(950, 762, W - 950, 98); fill(ctx, "#2E4A63")
    ship(ctx, 1420, 800, .62, S.T, rock=.4)
    label(ctx, "17 SEPTEMBER 1965", seg(t, T.at("সতেরোই সেপ্টেম্বর") - B[6], T.at("সতেরোই সেপ্টেম্বর") - B[6] + .7))

# ---------- S7 park seekers (T7) ----------
def seeker(t, t0, t1, x0, x1, steps=5):
    w = st.walk(t, t0, t1, x0, x1, steps)
    return dict(x=w["x"], walk=w if w["moving"] else None, plants=w["plants"])
c7 = cam(B[7], [(0, 900, 620, 1.0, 0), (B[8] - B[7], 1050, 620, 1.12, 0, "io")])
@film.scene(B[7], B[8], name="park seekers", trans="cut")
def s7(ctx, t, S):
    c7.apply(ctx, t); st.park(ctx, S.T, "dusk", ground=830)
    st.tree(ctx, 820, 840, 1.35, S.T, "#2F5240"); st.bench(ctx, 560, 930, 300)
    glow(ctx, 820, 560, 420, "#FFD9A0", .28)
    a = seeker(S.T, B[7] + .2, B[7] + 2.4, 250, 640, 5)
    b = seeker(S.T, B[7] + .7, B[7] + 3.0, 1620, 1120, 5)
    c = seeker(S.T, B[7] + 1.1, B[7] + 3.2, 1850, 1350, 4)
    def people(cc):
        st.person(cc, a["x"], GY, 1.0, S.T, "stranger", 1, "think" if t > 2.4 else "neutral", dict(r="front") if t > 2.4 else None, a["walk"], (1, -.3), rim=RIM)
        st.person(cc, b["x"], GY, .95, S.T, "woman", -1, "happy" if t > 3.0 else "neutral", dict(r="front") if t > 3.0 else None, b["walk"], (-1, -.3), rim=RIM, rim_side=-1)
        st.person(cc, c["x"], GY, .78, S.T, "kid", -1, "happy", None, c["walk"], (-1, -.4), rim=RIM, rim_side=-1)
    st.reflect(ctx, people, GY + 6, .15); people(ctx)
    label(ctx, "NEW YORK - 1966", seg(t, .6, 1.3))

# ---------- S8 storefront ISKCON (T8) ----------
c8 = cam(B[8], [(0, 1000, 620, 1.05, 0), (B[9] - B[8], 1030, 610, 1.18, 0, "io")])
@film.scene(B[8], B[9], name="storefront", trans="fade", td=.5)
def s8(ctx, t, S):
    c8.apply(ctx, t); st.street(ctx, S.T, "dusk", ground=800)
    ctx.rectangle(1020, 380, 560, 450); fs(ctx, "#2B2438", st.OUT, 5)          # shopfront block
    glow(ctx, 1300, 560, 380, "#FFD9A0", seg(t, .8, 1.8) * .5)
    ctx.rectangle(1100, 440, 300, 240); fs(ctx, "#FFD9A0" if t > .8 else "#4A4E69", st.OUT, 4, .95)
    text(ctx, "ISKCON", 1250, 520, 58, "#5A2A1A", "cond", align="center", a=seg(t, 1.0, 1.8))
    st.door(ctx, 1460, 830, seg(t, 1.1, 1.9))
    h = seeker(S.T, B[8] + .1, B[8] + 2.6, 450, 1380, 8)
    w2 = seeker(S.T, B[8] + .5, B[8] + 3.0, 800, 1440, 7)
    def people(cc):
        st.person(cc, h["x"], GY, 1.0, S.T, "hero", 1, "happy", None, h["walk"], (1, -.2), rim=RIM)
        st.person(cc, w2["x"], GY, .95, S.T, "woman", 1, "happy", None, w2["walk"], (1, -.2), rim=RIM)
    st.reflect(ctx, people, GY + 6, .2); people(ctx)
    label(ctx, "ISKCON - JULY 1966", seg(t, 1.0, 1.7))

# ---------- S9 stats triple (T9) ----------
c9 = cam(B[9], [(0, 960, 600, 1.0, 0), (B[10] - B[9], 960, 580, 1.08, 0, "io")])
@film.scene(B[9], B[10], name="14 tours 70 books 108 temples", trans="cut")
def s9(ctx, t, S):
    c9.apply(ctx, t); st.void(ctx, S.T, "#2A2350", "#E79A8A", horizon=860)
    ctx.rectangle(0, 860, W, H - 860); fill(ctx, "#241E33")
    u1 = seg(S.T, T.at("চোদ্দোবার বিশ্বভ্রমণ") - .35, T.at("চোদ্দোবার বিশ্বভ্রমণ") + .1)
    u2 = seg(S.T, T.at("সত্তরেরও বেশি") - .35, T.at("সত্তরেরও বেশি") + .1)
    u3 = seg(S.T, T.at("একশো আটটি") - .35, T.at("একশো আটটি") + .1)
    if u1 > 0:                                                # globe
        k = max(.05, back_out(u1, 1.8)); ctx.save(); ctx.translate(360, 470); ctx.scale(k, k)
        ell(ctx, 0, 0, 150, 150); fs(ctx, "#35607E", st.OUT, 5)
        for rx in (60, 110): ell(ctx, 0, 0, rx, 150); stroke(ctx, "#E9D9B4", 4)
        ctx.move_to(-150, 0); ctx.line_to(150, 0); stroke(ctx, "#E9D9B4", 4)
        ctx.restore(); stat(ctx, 360, count(0, 14, ease_out(u1), "{:.0f}") + " TOURS", u1)
    if u2 > 0:                                                # book tower
        ctx.save(); ctx.translate(960, 760)
        for i in range(7):
            uu = seg(u2, i * .06, i * .06 + .3); kk = max(.05, back_out(uu, 1.8))
            ctx.save(); ctx.translate(0, -i * 52); ctx.scale(kk, kk)
            rrect(ctx, -150 + (i % 3) * 14, -48, 300 - (i % 3) * 28, 46, 6); fs(ctx, ("#A8392B", "#35607E", "#5C7A46", "#C9962B", "#6B4A7D")[i % 5], st.OUT, 4); ctx.restore()
        ctx.restore(); stat(ctx, 960, count(0, 70, ease_out(u2), "{:.0f}") + "+ BOOKS", u2)
    if u3 > 0:
        em.skyline(ctx, 1560, 760, 1.15, "temple", "#4A3A2A", .9 * seg(u3, 0, .5))
        stat(ctx, 1560, count(0, 108, ease_out(u3), "{:.0f}") + " TEMPLES", u3)

# ---------- S10 Vrindavan diya (T10) ----------
c10 = cam(B[10], [(0, 880, 600, 1.22, 0), (B[11] - B[10], 960, 620, 1.0, 0, "io")])
@film.scene(B[10], B[11], name="Vrindavan diya", trans="fade", td=.8)
def s10(ctx, t, S):
    c10.apply(ctx, t); st.sky(ctx, S.T, "dusk", horizon=760)
    ctx.rectangle(0, 760, W, H - 760); fill(ctx, "#2A2438")
    temple(ctx, 600, 800, 1.3)
    ctx.rectangle(0, 860, W, 220); fill(ctx, "#241E33")
    diya(ctx, 1260, 990, S.T, 1.7)
    st.shaft(ctx, [(1180, 760), (1300, 760), (1420, 1080), (980, 1080)], "#FFD9A0", .12)
    label(ctx, "14 NOVEMBER 1977", seg(t, .6, 1.4))

# ---------- S11 trunk at dawn (T11) ----------
c11 = cam(B[11], [(0, 950, 660, 1.25, 0), (B[12] - B[11], 960, 640, 1.0, 0, "io")])
@film.scene(B[11], B[12], name="Rs40 to the world", trans="fade", td=.8)
def s11(ctx, t, S):
    c11.apply(ctx, t); st.park(ctx, S.T, "dawn", ground=830)
    em.skyline(ctx, 1450, 800, .9, "temple", "#5A4636", .55 * seg(t, 1.5, 3.2))
    def props(c):
        trunk(c, 800, 940, 1.25); books(c, 1080, 940); umbrella(c, 520, 940, 1.1)
    st.reflect(ctx, props, 946, .18); props(ctx)
    glow(ctx, 800, 700, 520, "#FFD9A0", .3 + .25 * seg(t, 1, 3.5))
    st.shaft(ctx, [(700, 140), (980, 140), (1180, 940), (560, 940)], "#FBD49B", .16 * seg(t, 1, 3))
    text(ctx, typed("Rs 40 TO THE WORLD", seg(t, .8, 2.6)), 960, 210, 84, "#FFF3D8", "display", align="center", track=.06, shadow=(st.OUT, 0, 4, .8))

# ---------- sound ----------
film.voice("voice.mp3")
film.bed("rain", 0, B[1], .55).bed("wind", B[1], B[2], .5).bed("epic", B[1], B[2], .22)
film.bed("room", B[2], B[4], .8).bed("wind", B[4], B[6], .7).bed("rain", B[4], B[6], .65)
film.bed("street", B[6], B[9], .45).bed("night", B[10], B[11], .5).bed("warm", B[10], END, .3).bed("street", B[11], END, .35)
film.cue(.25, "sfx", file="impactwood-heavy-001", gain=.6).cue(1.2, "pop")
film.cue(B[1] + .4, "whoosh", dur=.8).cue(B[1] + 1.2, "ink", dur=2.5, gain=.4).cue(B[1] + 5.5, "horn", gain=.7).cue(B[2] - .1, "whoosh")
film.cue(B[2] + 1.0, "paper").cue(T.at("সারা বিশ্বে ছড়িয়ে দাও") - .5, "scratch", dur=1.2, gain=.5)
film.cue(B[4] + .2, "whoosh", dur=1.0).cue(B[4] + 1.4, "horn", gain=.6)
film.cue(HA, "heartbeat", gain=1.0).cue(HA + 1.15, "heartbeat", gain=1.0)
film.cue(B[6] + .3, "riser", dur=1.2, gain=.4)
for i, p in enumerate(seeker(0, B[7] + .2, B[7] + 2.4, 250, 640, 5)["plants"]): film.cue(p - .03, "step", surface="grass", i=i, gain=.6)
for i, p in enumerate(seeker(0, B[8] + .1, B[8] + 2.6, 500, 1500, 8)["plants"]): film.cue(p - .03, "step", surface="concrete", i=i, gain=.55, pitch=.9)
film.cue(B[8] + 1.8, "sfx", file="dooropen-1", gain=.7).cue(B[8] + 2.2, "bell", gain=.5)
film.cue(T.at("চোদ্দোবার বিশ্বভ্রমণ") - .1, "ding", gain=.6).cue(T.at("সত্তরেরও বেশি") - .1, "ding", gain=.6).cue(T.at("একশো আটটি") - .1, "ding", gain=.6)
film.cue(B[10] + 1.2, "bell", gain=.35).cue(B[11] + .6, "riser", dur=2.0, gain=.35).cue(B[11] + 2.8, "bell", gain=.5)

if __name__ == "__main__":
    film.run()
