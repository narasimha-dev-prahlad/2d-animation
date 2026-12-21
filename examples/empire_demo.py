"""STYLE 4 worked example - EMPIRE (Ottoman-style rise and fall). 31 s: title, ink-spread map, siege scene, peak map
with a ruler medallion, then the collapse. Copy for a new video (scripts/new_film.py empire <folder>).
Run:  python3 empire_demo.py storyboard | stills 3,8,13 | all --out empire.mp4
"""
import sys
from pathlib import Path
SKILL = Path(__file__).resolve().parent.parent          # new_film.py rewrites this line with the real skill path
sys.path.insert(0, str(SKILL / "scripts"))
from techcm import *
from techcm import empire as em, geo

film = Film(finish="empire", fade_in=.8, fade_out=1.0)

# ---- territories: hand-made lon/lat shapes for early stages, modern countries as an APPROXIMATE shape for the peak.
BEYLIK = [[(29.3, 40.6), (30.9, 40.6), (31.2, 39.7), (30.2, 39.3), (29.2, 39.7)]]
T1453 = [[(26.0, 42.6), (21.5, 42.6), (20.5, 40.5), (21.5, 38.3), (24.5, 39.6), (27, 40.2), (27.5, 37.5), (30.5, 36.8), (34, 37.2), (36.5, 39), (36, 41.5), (32, 42.2), (29.5, 41.4), (28.0, 42.2)]]
PEAK = geo.region(["Turkey", "Greece", "Bulgaria", "Serbia", "Bosnia and Herz.", "Albania", "North Macedonia", "Montenegro", "Romania",
                   "Hungary", "Moldova", "Syria", "Lebanon", "Israel", "Palestine", "Jordan", "Iraq", "Kuwait", "Cyprus", "Tunisia"]) + [
    [(25, 31.8), (30, 31.8), (34.3, 31.4), (34.9, 29.5), (33.6, 27.6), (35.6, 24), (33.2, 22), (31, 22), (30.2, 27), (27, 29.4)],   # Egypt: the Nile valley and coast, not the whole desert
    [(34.5, 28), (39.5, 28), (43.5, 17), (45, 12.8), (43, 12.5), (39, 21), (35, 27)],                 # Hejaz and Yemen coast
    [(9, 37.3), (11, 33), (20, 30), (25, 31), (25.2, 32.2), (20, 33), (12, 34)], [(-1, 36.6), (9, 37.4), (9, 34.5), (-1, 34)]]   # North African coast
TURKEY = geo.region(["Turkey"])
ISTANBUL, SOGUT = (28.98, 41.01), (30.18, 40.02)

cam = em.MapCam([(0, 31, 40, 26), (4, 30, 40.3, 15, "io"), (10, 27.5, 40.5, 13, "io")])
@film.scene(0, 10, name="rise map")
def rise(ctx, t, S):
    P = cam.proj(t); em.parchment(ctx); em.basemap(ctx, P, t)
    em.sea_label(ctx, P, 34, 43.4, "BLACK SEA", 44); em.sea_label(ctx, P, 25, 36.0, "AEGEAN", 30); em.sea_label(ctx, P, 33.5, 39, "ANATOLIA", 40, .35, em.INK, role="sc")
    em.territory(ctx, P, T1453, em.RED, seg(t, 5.0, 8.6), SOGUT, t)
    em.territory(ctx, P, BEYLIK, em.RED, seg(t, 3.4, 4.6), SOGUT, t, a=.7)
    em.city(ctx, P, *SOGUT, "Sogut", seg(t, 3.0, 3.8), "capital", "b")
    em.city(ctx, P, 29.06, 40.19, "Bursa", seg(t, 5.4, 6.2), side="l"); em.city(ctx, P, 26.56, 41.68, "Edirne", seg(t, 6.4, 7.2), side="t")
    em.city(ctx, P, *ISTANBUL, "Constantinople", seg(t, 7.0, 7.8), "fort", "r", 34)
    pts = em.route(ctx, P, [(26.56, 41.68), (27.6, 41.6), (28.9, 41.06)], em.INK, seg(t, 7.6, 8.8), width=11)
    em.marcher(ctx, pts, seg(t, 7.6, 8.8), t, "horse", .3)
    em.battle(ctx, P, *ISTANBUL, t, 9.0, None)
    em.frame(ctx); em.compass(ctx, 1740, 900, 74, t)
    em.year_plate(ctx, int(lerp(1299, 1453, ease_io(seg(t, 4.6, 9.0), 2))), u=seg(t, 3.0, 3.8), label="BORDERS APPROXIMATE")
    em.title_card(ctx, "OSMANI SALTANAT", "EK CHHOTI RIYASAT SE TEEN CONTINENTS TAK", seg(t, .5, 1.6) * (1 - seg(t, 2.6, 3.2)))

# ---- illustrated scene: the siege. Layers by depth, a slow push-in, the cannon fires on a beat.
scam = Cam([(0, 960, 540, 1.0, 0), (7, 1010, 520, 1.12, 0, "io")], hand=6).shake(3.0, 22, .6)
@film.scene(10, 17, name="siege", trans="wipe", td=.7)
def siege(ctx, t, S):
    scam.apply(ctx, t, .3); em.backdrop(ctx, t, "dusk", 800, "#9C8256"); ctx.identity_matrix()
    scam.apply(ctx, t, .6); em.skyline(ctx, 1380, 640, .7, "ottoman", "#7E6748", .55)
    em.fort(ctx, 1420, 800, 900, 300, "stone", 3); ctx.identity_matrix()
    scam.apply(ctx, t)
    em.smoke(ctx, 1260, 520, t, 3.25, 2.2, drift=20, c="#5E5448"); em.flag(ctx, 1420, 250, 1.2, t, "#6B4A7D")
    em.army(ctx, 600, 930, 12, t, "janissary", rows=2, gap=104, s=.64, march=False, banner=em.RED)
    em.tent(ctx, 180, 830, 1.0)
    em.horse(ctx, 300, 1000, .8, t, gallop=0, rider=dict(role="sultan"), c="#D9D0BE")
    em.cannon(ctx, 960, 980, 1.0, t, fire_t=3.0)
    ctx.identity_matrix(); flash(ctx, .5 * pulse(t, 3.0, .03, .25), "#FFE9B0")
    text(ctx, typed("29 MAY 1453", seg(t, 4.4, 5.4)), 110, 150, 70, "#F7EED6", "title", shadow=("#2A1A0C", 0, 5, .7))

cam2 = em.MapCam([(0, 28, 40.5, 15), (2.4, 30, 33, 58, "io"), (9, 32, 33, 62), (13, 33, 37, 40, "io")])
@film.scene(17, 31, name="peak and fall", trans="wipe", td=.7)
def peak(ctx, t, S):
    P = cam2.proj(t); em.parchment(ctx); em.basemap(ctx, P, t, rivers=True)
    em.sea_label(ctx, P, 18, 35, "MEDITERRANEAN SEA", 46); em.sea_label(ctx, P, 34, 43.4, "BLACK SEA", 34)
    shrink = seg(t, 9.0, 12.0)
    em.territory(ctx, P, PEAK, em.RED, seg(t, 1.2, 5.0) * (1 - shrink), ISTANBUL, t)
    em.territory(ctx, P, T1453, em.RED, 1 - seg(t, 1.2, 2.0), ISTANBUL, t)
    em.territory(ctx, P, TURKEY, em.BLUE, seg(t, 10.6, 12.2), (32.85, 39.93), t)
    em.city(ctx, P, *ISTANBUL, "Istanbul", 1, "capital", "t", 32)
    em.city(ctx, P, 16.37, 48.21, "Vienna", seg(t, 4.2, 5.0), "fort", "t"); em.city(ctx, P, 31.24, 30.04, "Cairo", seg(t, 3.0, 3.8), side="l")
    em.city(ctx, P, 44.36, 33.31, "Baghdad", seg(t, 3.4, 4.2)); em.city(ctx, P, 39.83, 21.42, "Mecca", seg(t, 3.8, 4.6)); em.city(ctx, P, 32.85, 39.93, "Ankara", seg(t, 11.4, 12.2), side="r")
    em.battle(ctx, P, 16.37, 48.21, t, 6.2, "VIENNA", 1683)
    em.frame(ctx)
    yr = lerp(1453, 1683, ease_io(seg(t, 1.2, 6.2), 2)) if t < 9 else lerp(1683, 1922, ease_io(seg(t, 9.0, 12.0), 2))
    em.year_plate(ctx, int(yr), label="BORDERS APPROXIMATE")
    em.medallion(ctx, 1650, 235, 125, seg(t, 5.0, 6.0) * (1 - seg(t, 8.4, 9.0)), "sultan", "SULEIMAN I", "1520 - 1566", t)   # placed clear of every city label
    em.title_card(ctx, "1922", "SALTANAT KHATM", seg(t, 11.8, 12.8), y=880, c=em.BLUE)

# ---- sound
film.bed("wind", 0, 10, .5).bed("epic", 0, 31, .55).bed("battle", 10, 17, .7).bed("fire", 10, 17, .4)
film.cue(.5, "whoosh", dur=.9, lo=150, hi=1500).cue(.6, "drum").cue(3.0, "pop").cue(3.4, "ink", dur=1.2).cue(5.0, "ink", dur=3.4, gain=.5)
film.cue(5.4, "pop").cue(6.4, "pop").cue(7.0, "pop").cue(7.6, "hooves", dur=1.2).cue(9.0, "swords").cue(9.0, "impact")
film.cue(9.9, "whoosh").cue(10.4, "horn").cue(13.0, "cannon", weight=1.2).cue(13.3, "crowd", dur=3).cue(14.4, "keys", n=11)
film.cue(16.9, "whoosh").cue(18.2, "ink", dur=3.6, gain=.5).cue(20.0, "pop").cue(20.4, "pop").cue(20.8, "pop").cue(21.2, "pop")
film.cue(22.0, "whoosh", dur=.4).cue(23.2, "swords").cue(23.2, "impact").cue(26.0, "boom", weight=.8).cue(26.2, "ink", dur=2.8).cue(28.8, "drum").cue(28.8, "paper")

if __name__ == "__main__":
    film.run()
