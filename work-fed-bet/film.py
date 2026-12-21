"""THE FED'S BET - Style 2 documentary evidence board (paper surface).
Voiceover 55.07 s (ElevenLabs MP3 in this folder). All marks pinned to timing.json.
Run: python3 film.py stills 2,5,12,16,25,30,34,41,47,53 | all --out final.mp4
"""
import sys
from pathlib import Path
SKILL = Path(r"/home/lnp/PROJECTS/2d-animation")
sys.path.insert(0, str(SKILL / "scripts"))
from techcm import *
from techcm import board as bd

T = Timing.load("timing.json")
END_TITLE = 55.35
END = 57.4
film = Film(finish=dict(FINISH["board"], post=bd.glitch_post([END_TITLE])), fade_in=.6, fade_out=1.0)

def market_chart(ctx, w, h):
    src(ctx, "#EFE7D2"); ctx.rectangle(0, 0, w, h); ctx.paint()
    for i in range(1, 8):
        ctx.move_to(w * i / 8, 30); ctx.line_to(w * i / 8, h - 70); stroke(ctx, "#1E1A16", 2, .18)
        ctx.move_to(20, h * i / 8); ctx.line_to(w - 20, h * i / 8); stroke(ctx, "#1E1A16", 2, .18)
    pts = [(30, h * .42), (w * .32, h * .52), (w * .46, h * .68), (w * .7, h * .76), (w - 30, h * .92)]
    poly(ctx, spline_pts(pts, 6), False); stroke(ctx, "#1E1A16", 9)
    for p in pts:
        ell(ctx, p[0], p[1], 13, 13); fill(ctx, "#1E1A16")
    text(ctx, "S&P 500", 36, 92, 62, "#1E1A16", "serif", True)
    text(ctx, "-5% IN 10 DAYS", 36, 152, 44, "#1E1A16", "mono")

def dot_plot(ctx, w, h):
    src(ctx, "#EFE7D2"); ctx.rectangle(0, 0, w, h); ctx.paint()
    text(ctx, "FED DOT PLOT", 36, 92, 58, "#1E1A16", "serif", True)
    text(ctx, "MEDIAN RATE", 36, 148, 42, "#1E1A16", "mono")
    def Y(v): return h - 130 - (v - 3.7) / 1.4 * (h - 330)
    for v in (4.0, 4.5, 5.0):
        ctx.move_to(70, Y(v)); ctx.line_to(w - 40, Y(v)); stroke(ctx, "#1E1A16", 2, .25)
        text(ctx, f"{v:.1f}%", 78, Y(v) - 14, 36, "#1E1A16", "mono")
    cols = [(w * .34, [(4.0, -18), (4.25, 18), (4.12, 0)], "2026"),
            (w * .58, [(4.6, 0), (4.4, -20), (4.85, 20)], "2027"),
            (w * .82, [(4.6, 0), (4.9, -20), (5.1, 20)], "2028")]
    for x, dots, lab in cols:
        for v, dx in dots:
            ell(ctx, x + dx, Y(v), 15, 15); fill(ctx, "#1E1A16")
        text(ctx, lab, x, h - 42, 46, "#1E1A16", "mono", align="center")

# ---- board layout (5000 x 4100 world) ----
B = bd.Board("paper", finale=T[14].start - .2)
jobs = B.card("news", 1100, 1050, 640, rot=-3, t0=1.35, date="DEC 2026", headline="-6,000 JOBS",
              lines=["America lost 6,000 jobs", "in a single report."], h=600)
B.circle(jobs, 0, t0=T.at("six thousand") - .45, phrase="6,000")
market = B.card("photo", 2450, 1050, 700, rot=3, t0=3.6, draw=market_chart)
B.string(jobs, market, T.at("five percent") - .35, ua=(.5, 0), ub=(-.5, 0))
fomc = B.card("doc", 3800, 1100, 760, rot=-2, t0=7.4, h=560, title="FOMC DECISION", date="DEC 9, 2026",
              lines=["Officials voted 12-0 unanimous", "Target range: 4.00%-4.25%", "Second hike of 2026.", "More hikes projected in 2027.", ""])
t_stamp1 = T.at("interest rates") - .25
B.stamp(fomc, "RATE HIKE", t_stamp1, angle=-12, size=92, u=(-.12, .3))
B.underline(fomc, 0, t0=T.at("twelve to zero") - .4, kind="hi", phrase="12-0")
B.circle(fomc, 1, t0=T.at("four point two five") - .45, phrase="4.00%-4.25%")
B.tag(fomc, "2ND HIKE OF 2026", T[5].start + .1, offset=(60, -130), hold=9.0)
note = B.card("note", 3800, 2050, 520, rot=5, t0=T[6].start + .25, lines=["WHY HIKE", "NOW?"], pin="tape")
B.string(fomc, note, T.at("sell-off") - .3, ua=(0, .46))
pce = B.card("doc", 1100, 2350, 760, rot=2, t0=T[7].start + .8, title="PCE INFLATION", date="NOV 2026",
             lines=["PCE inflation: 3.8%", "Fed target: 2.0%", "Over half of prices rising fast", "52% of items above 3%"])
B.circle(pce, 0, t0=T.at("three point eight") - .45, phrase="3.8%")
B.underline(pce, 1, t0=T.at("two percent") - .4, phrase="2.0%")
B.tag(pce, "52% ABOVE 3%", T.at("half of prices") - .1, offset=(60, -120), hold=9.0)
gdp = B.card("doc", 2450, 2350, 760, rot=-3, t0=T[11].start - .6, title="GROWTH & JOBS", date="DEC 2026",
             lines=["GDP forecast: 2.9%", "Unemployment: 4.0%", "Economy still expanding."])
B.string(pce, gdp, T[11].start + .2, ua=(.5, 0), ub=(-.5, 0))
B.circle(gdp, 0, t0=T.at("two point nine") - .45, phrase="2.9%")
dots = B.card("photo", 3800, 2350, 700, rot=2, t0=T[12].start + .6, draw=dot_plot)
B.route([(4180, 2080), (4470, 2350), (4180, 2620)], T[12].start + 2.4, 1.8)
t_stamp2 = T.at("twenty twenty-eight") - .3
B.stamp(dots, "HIGHER LONGER", t_stamp2, angle=-10, size=76, u=(-.05, .2))

cam = B.cam([
    (0, 2500, 2050, .34, 0), (0.9, 2500, 2050, .36, 0),
    (2.0, 1100, 1050, 1.25, -2, "io"), (3.4, 1170, 1080, 1.3, -1.5),
    (4.6, 2450, 1050, 1.25, 2, "io"), (6.4, 2500, 1080, 1.3, 1),
    (11.0, 2520, 1090, 1.32, 1),
    (12.2, 3800, 1100, 1.3, -2, "io"), (13.4, 3800, 1120, 1.45, -1), (21.5, 3750, 1150, 1.5, -1),
    (23.2, 4050, 1520, .7, 0, "io"), (26.2, 4050, 1545, .72, 0),
    (27.4, 1100, 2350, 1.35, 2, "io"), (35.5, 1150, 2380, 1.42, 1.5),
    (38.2, 2450, 2350, 1.3, -3, "io"), (42.8, 2500, 2380, 1.38, -1.5),
    (44.4, 3800, 2350, 1.3, 2, "io"), (49.6, 3830, 2380, 1.38, 1),
    (50.8, 2500, 2050, .36, 0, "io"), (END, 2500, 2050, .39, 0),
]).shake(t_stamp1, 14, .4).shake(t_stamp2, 14, .4)

@film.scene(0, END, name="board")
def board(ctx, t, S):
    Tnow = S.T
    B.draw(ctx, Tnow, cam, dim=.9 * (1 - seg(Tnow, 1.6, 2.4)))
    bd.year_card(ctx, 2026, Tnow, .25, 1.6, "DECEMBER  *  UNITED STATES")
    bd.thesis(ctx, "Market panic", "Inflation first", Tnow, T[14].start - .2, 3.4)
    bd.end_title(ctx, "THE FED'S BET", Tnow, END_TITLE, "A TECHCM DOCUMENTARY")

film.voice("voice.mp3")
film.bed("drone", 0, END, .7).bed("pulse", T[7].start, T[11].start, .45)
film.cue(.25, "boom", weight=.7).cue(.3, "riser", dur=1.6, gain=.4)
film.cue(1.15, "whoosh").cue(1.25, "paper").cue(T.at("six thousand") - .5, "scratch", dur=.45)
film.cue(3.55, "whoosh").cue(3.7, "paper").cue(T.at("five percent") - .4, "swish")
film.cue(7.3, "whoosh", dur=.9).cue(7.5, "paper").cue(t_stamp1 - .05, "stamp")
film.cue(T.at("twelve to zero") - .45, "scratch", dur=.4, gain=.3).cue(T.at("four point two five") - .5, "scratch", dur=.45)
film.cue(T[5].start + .05, "keys", n=16)
film.cue(T[6].start + .2, "whoosh").cue(T[6].start + .3, "paper").cue(T.at("sell-off") - .35, "swish")
film.cue(T[7].start + .5, "whoosh").cue(T[7].start + .7, "paper")
film.cue(T.at("three point eight") - .5, "scratch", dur=.45).cue(T.at("two percent") - .45, "scratch", dur=.4)
film.cue(T.at("half of prices") - .15, "keys", n=13)
film.cue(T[10].start + .1, "whoosh").cue(T[11].start - .7, "paper").cue(T[11].start + .15, "swish")
film.cue(T.at("two point nine") - .5, "scratch", dur=.45)
film.cue(T[12].start + .5, "whoosh").cue(T[12].start + .65, "paper")
film.cue(T[12].start + 2.35, "whoosh", dur=1.0, lo=150, hi=1200).cue(t_stamp2 - .05, "stamp")
film.cue(T[14].start - .3, "riser", dur=1.2, gain=.35).cue(T[14].start + .1, "keys", n=12)
film.cue(END_TITLE, "glitch").cue(END_TITLE, "boom")

if __name__ == "__main__":
    film.run()
