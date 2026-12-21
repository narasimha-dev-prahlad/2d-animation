"""STYLE 2 worked example - DOCUMENTARY evidence board. 30 s: year card, pinned cards, typed tags, red string, exact
circle + underline on document text, a stamp, a vintage silent-film insert, the thesis line and a glitch end title.
Copy for a new video (scripts/new_film.py documentary <folder>). The story here is invented sample text.
Run:  python3 documentary_demo.py storyboard | stills 3,8,13 | all --out documentary.mp4
"""
import sys
from pathlib import Path
SKILL = Path(__file__).resolve().parent.parent          # new_film.py rewrites this line with the real skill path
sys.path.insert(0, str(SKILL / "scripts"))
from techcm import *
from techcm import board as bd, empire as em, vintage as vt

END = 26.5
film = Film(finish=dict(FINISH["board"], post=bd.glitch_post([END])), fade_in=.6, fade_out=1.0)

# ---- the board: every card has a fixed place in one 5000 x 4100 world. The film is one camera move across it.
B = bd.Board("map", region=(66, 5, 99, 37), finale=22.0)          # real map of India laid into the board
MUM, DEL, KOL = B.geo(72.88, 19.08), B.geo(77.21, 28.61), B.geo(88.36, 22.57)
agent = B.card("photo", 1300, 1500, 520, rot=-5, t0=2.6, hat="fedora")
cable = B.card("doc", 3350, 1250, 720, rot=3, t0=6.0, title="CONFIDENTIAL CABLE", date="14 AUG 1947",
               lines=["Shipment leaves Bombay", "docks at midnight.", "Do not inform Delhi."])
news = B.card("news", 3500, 2950, 640, rot=-3, t0=10.4, date="THE DAILY RECORD", headline="Gold Vanishes From Sealed Train",
              lines=["No guard saw the doors open."], h=600)
note = B.card("note", 1500, 3050, 420, rot=6, t0=12.0, lines=["Who had", "the key?"], pin="tape")
B.tag(agent, "CODENAME: FOX", 3.4, (90, -60)).tag(MUM, "BOMBAY DOCKS", 8.6, (-420, 40))
B.circle(cable, 1, t0=7.6, phrase="midnight").underline(cable, 2, t0=8.9, phrase="Do not inform Delhi")
B.string(agent, cable, 9.6, ub=(-.5, 0)).string(cable.anchor(0, .5), MUM, 10.0, .7)
B.underline(news, 0, t0=11.4, kind="hi").stamp(news, "UNSOLVED", 12.8, angle=-12, size=96, u=(.1, .27))    # stamp sits in clear space, never on a headline
B.route([MUM, B.geo(76, 22), B.geo(81, 24), KOL], 13.6, 2.2)
cam = B.cam([(0, 2500, 2050, .34, 0), (2.2, 2500, 2050, .36, 0), (3.2, 1400, 1480, 1.35, -2, "io"), (5.6, 1440, 1500, 1.5, -1.5),
           (6.6, 3320, 1260, 1.25, 2, "io"), (9.4, 3380, 1290, 1.4, 1.2), (10.6, 2600, 1750, .52, 0, "io"), (11.2, 3470, 2960, 1.2, -2, "io"),
           (13.4, 3500, 2990, 1.3, -1.5), (14.6, 2500, 2100, .44, 0, "io"), (16.2, 2500, 2100, .47, 0),
           (22.0, 2500, 2050, .36, 0, "io"), (26.5, 2500, 2050, .4, 0)]).shake(12.8, 14, .4)

@film.scene(0, 16.2, name="board")
def board(ctx, t, S):
    B.draw(ctx, t, cam, dim=.9 * (1 - seg(t, 1.6, 2.4)))
    bd.year_card(ctx, 1947, t, .3, 2.1, "BOMBAY  *  SAMPLE STORY")

# ---- vintage insert: the moment nobody photographed, as an old film print, entered and left through an iris.
@film.scene(16.2, 20.2, name="vintage insert", trans="iris", td=.8)
@vt.silent()
def heist(ctx, t, S):
    em.backdrop(ctx, t, "night", 820, "#6E6048", cam_x=t * 60)
    em.fort(ctx, 1500 - t * 40, 820, 700, 240, "dark", 2, gate=False)
    em.horse(ctx, 300 + t * 260, 980, .9, t, 1, rider=dict(role="soldier", hat="cap", weapon=None, shield=False, coat="#3A3A3A"))
    em.smoke(ctx, 300 + t * 260 - 120, 960, t, 0, 1.2, drift=-120, c="#C9B58C", life=1.2)

@film.scene(20.2, 22.0, name="intertitle", trans="cut")
def card(ctx, t, S):
    vt.intertitle(ctx, ["By sunrise,", "the train was empty."], t)

# ---- back to the board for the network reveal, thesis and end title.
@film.scene(22.0, 28.5, name="finale", trans="iris", td=.8)
def finale(ctx, t, S):
    T = S.T; B.draw(ctx, T, cam)
    bd.thesis(ctx, "It was called a robbery.", "It was an inside job", T, 22.9, 3.6)
    bd.end_title(ctx, "THE MIDNIGHT TRAIN", T, END, "A TECHCM DOCUMENTARY SAMPLE")

film.bed("drone", 0, 16.2, .7).bed("pulse", 6, 16.2, .5).bed("projector", 16.2, 22, .8).bed("drone", 22, 28.5, .8)
film.cue(.3, "boom", weight=.7).cue(.4, "riser", dur=1.6, gain=.4).cue(2.4, "whoosh").cue(2.7, "paper").cue(3.4, "keys", n=13)
film.cue(5.8, "whoosh").cue(6.1, "paper").cue(7.6, "scratch", dur=.45).cue(8.6, "keys", n=12).cue(8.9, "scratch", dur=.4).cue(9.6, "swish").cue(10.0, "swish")
film.cue(10.3, "whoosh", dur=.8).cue(10.5, "paper").cue(11.4, "scratch", dur=.4, gain=.3).cue(12.0, "paper").cue(12.8, "stamp").cue(13.6, "whoosh", dur=1.0, lo=150, hi=1200)
film.cue(16.0, "riser", dur=.9, gain=.3).cue(16.6, "hooves", dur=3.2).cue(20.2, "impact", weight=.8).cue(22.9, "keys", n=22).cue(24.6, "scratch", dur=.4).cue(25.2, "impact", weight=.7)
film.cue(26.5, "glitch").cue(26.5, "boom")

if __name__ == "__main__":
    film.run()
