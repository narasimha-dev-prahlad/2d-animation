import sys
from math import cos, sin
from pathlib import Path
SKILL = Path(r"/home/lnp/PROJECTS/2d-animation")
sys.path.insert(0, str(SKILL / "scripts"))
from techcm import *
from techcm import astro as az

# Mesha 2027 Rashifal 9:16 — 24 fast slides over the given Hindi voiceover (61.96 s). Vertical port of work-mesha-2027.
# On-screen text: short Roman Hinglish only. No engine edits; helpers below are local.
T = Timing.load("timing.json")
END = T[-1].end + 0.5
W_, H_ = 1080, 1920

def fr(i, f):
    return T[i].start + f * (T[i].end - T[i].start)

# 10 aligned sentences -> 25 boundaries -> 24 slides (~2.6 s each)
B = [0.0,
     T[1].start, fr(1, .55),
     T[2].start, fr(2, .5),
     T[3].start, fr(3, .5),
     T[4].start, fr(4, .34), fr(4, .67),
     T[5].start, fr(5, .26), fr(5, .52), fr(5, .76),
     T[6].start, fr(6, .36), fr(6, .68),
     T[7].start, fr(7, .5),
     T[8].start, fr(8, .5),
     T[9].start, fr(9, .34), fr(9, .67),
     END]
assert len(B) == 25, len(B)

TRANS = ["fade", "whip", "zoom", "iris", "fade", "wipe", "push", "fade"]


def bg(ctx, t, pal, seed, glow_color=None):
    az.set_palette(pal)
    az.cosmos(ctx, t, pal=pal, seed=seed)
    az.yantra_bg(ctx, W_ / 2, 1050, 520, t, a=0.10, color=glow_color)


def banner(ctx, t, title, sub, color=None):
    az.transit_banner(ctx, title, sub, u=seg(t, .05, .85), color=color)


def big(ctx, s, y, size, color, u, x=W_ / 2, role="display"):
    if u > 0.01:
        text(ctx, s, x, y, size, color, role, align="center", bold=True, a=u, max_w=W_ - 60)


def meters(ctx, t, items, x, y, w, step=128):
    for i, (lbl, val) in enumerate(items):
        az.bhagya_meter(ctx, x, y + i * step, w, lbl, val, t, u=seg(t, .45 + i * .2, 1.5 + i * .2))


def diya(ctx, cx, cy, r, t, u):
    if u <= 0.01:
        return
    fl = 1 + 0.14 * noise1(t * 3.1, 7)
    ctx.save(); ctx.translate(cx, cy); ctx.scale(max(.05, u), max(.05, u))
    ctx.set_source(rad(0, -r * .35, 0, r * 1.5, [(0, "#FFB84D", .55 * u), (1, "#FFB84D", 0)]))
    ctx.arc(0, -r * .35, r * 1.5, 0, TAU); ctx.fill()
    ctx.save(); ctx.scale(1, .42); ctx.arc(0, 0, r, 0, TAU); ctx.restore()
    src(ctx, "#7C2D12", u); ctx.fill_preserve(); src(ctx, az.GOLD_LT, u); ctx.set_line_width(5); ctx.stroke()
    ctx.save(); ctx.translate(0, -r * .38); ctx.scale(1, 1.35 * fl)
    ctx.set_source(rad(0, 0, 0, r * .42, [(0, "#FFF3C4", .95 * u), (.55, "#FF8C32", u), (1, "#FF8C32", 0)]))
    ctx.arc(0, 0, r * .34, 0, TAU); ctx.fill(); ctx.restore()
    ctx.restore()


def eclipse(ctx, cx, cy, r, t, dur, u):
    if u <= 0.01:
        return
    ph = clamp(t / max(dur, .1), 0, 1)
    mx = cx + (0.5 - ph) * -2 * r * 1.25
    ctx.save()
    for i in range(24):
        a = i * TAU / 24 + t * .15
        ctx.move_to(cx + r * 1.12 * cos(a), cy + r * 1.12 * sin(a))
        ctx.line_to(cx + r * 1.38 * cos(a), cy + r * 1.38 * sin(a))
    src(ctx, az.GOLD_LT, .7 * u); ctx.set_line_width(5); ctx.stroke()
    ctx.set_source(rad(cx, cy, 0, r * 1.15, [(0, "#FFE899", u), (.8, "#FF8C32", u), (1, "#FF8C32", .25 * u)]))
    ctx.arc(cx, cy, r, 0, TAU); ctx.fill()
    ctx.arc(mx, cy, r * .96, 0, TAU); src(ctx, "#0B0B1E", .97 * u); ctx.fill_preserve()
    src(ctx, az.CYAN, .9 * u); ctx.set_line_width(4); ctx.stroke()
    ctx.restore()


def month_strip(ctx, y, t, u):
    months = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    if u <= 0.01:
        return
    w, gap = 138, 14  # portrait: two rows of six
    x0 = (W_ - (6 * w + 5 * gap)) / 2
    ctx.save()
    for i, m in enumerate(months):
        best = 6 <= i <= 10
        x = x0 + (i % 6) * (w + gap)
        yy = y + (i // 6) * 112 + (1 - ease_out(seg(u, i * .04, i * .04 + .3), 3)) * 26
        rrect(ctx, x, yy, w, 86, 18)
        fill(ctx, "#FF8C32" if best else "#120C30", u * (.92 if best else .85))
        stroke(ctx, "#FFD166" if best else "#5B2CE0", 4 if best else 2)
        text(ctx, m, x + w / 2, yy + 54, 32, "#1A0E00" if best else "#FFF6E5", "display",
             align="center", bold=True, a=u)
        if best:
            text(ctx, "*", x + w / 2, yy + 80, 24, "#FFD166", "sans", align="center", a=u)
    ctx.restore()


# slide config: kind drives layout; palette rotates per beat for Indian temple/cosmic variety
SLIDES = [
 dict(kind="wheel", pal="cosmic", seed=3, title="MESHA 2027 RASHIFAL", sub="12 RASHIYON KA BHAGYA CHAKRA"),
 dict(kind="date", pal="vedic_gold", seed=11, title="3 JUNE 2027", sub="AAPKI ZINDAGI KA BADA TURN"),
 dict(kind="icon_meters", pal="cosmic", seed=23, title="POORE SAAL KA BHAGYA", sub="MESHA RASHI | ARIES"),
 dict(kind="orbit", pal="midnight", seed=31, title="SHANI DEV: MESHA MEIN ENTRY", sub="GRAHA: SHANI | PEAK PHASE SHURU", planet="shani", color="#60A5FA"),
 dict(kind="kundli", pal="vedic_gold", seed=41, title="SHANI LAGNA MEIN", sub="1ST HOUSE | SADHESATI PEAK", planet="shani", house=1, hl=[1], side="SADHESATI\nPEAK PHASE"),
 dict(kind="meters", pal="midnight", seed=53, title="SADHESATI PRESSURE", sub="GHABRAO MAT — RAASTA KHULEGA", color="#60A5FA",
      items=[("SADHESATI PRESSURE", 90), ("DHAIRYA / SABR", 78), ("MEHNAT KA FAL", 72)]),
 dict(kind="timeline", pal="vedic_gold", seed=61, title="20 OCTOBER: SHANI VAPAS", sub="PEAK KE BAAD RELIEF", color="#FFD166"),
 dict(kind="orbit", pal="cosmic", seed=71, title="RAHU IN CAREER HOUSE", sub="GRAHA: RAHU | POORE SAAL", planet="rahu", color="#A78BFA"),
 dict(kind="kundli", pal="vedic_gold", seed=83, title="RAHU: 10TH HOUSE", sub="CAREER HOUSE | MAUKE AUR GROWTH", planet="rahu", house=10, hl=[10], side="CAREER\nGROWTH"),
 dict(kind="meters", pal="midnight", seed=97, title="MAUKE + GROWTH", sub="SHORTCUT MAT LO", color="#A78BFA",
      items=[("CAREER MAUKE", 88), ("GROWTH", 84), ("SHORTCUT RISK", 30)]),
 dict(kind="kundli", pal="vedic_gold", seed=103, title="GURU IN 5TH HOUSE", sub="PAANCHVEIN BHAAT | GOLDEN TIME", planet="guru", house=5, hl=[5], side="GOLDEN\nTIME"),
 dict(kind="date_range", pal="vedic_gold", seed=109, title="26 JUN – 26 NOV 2027", sub="GURU KA GOLDEN PERIOD"),
 dict(kind="tiles", pal="cosmic", seed=113, title="GOLDEN TIME KHULEGA", sub="PAISA · LOVE · SHADI · INVESTMENT"),
 dict(kind="meters", pal="midnight", seed=127, title="GOLDEN TIME METERS", sub="JUN – NOV: SABSE BADHIYA", color="#F5C542",
      items=[("PAISA & DHAN", 92), ("LOVE LIFE", 88), ("SHADI YOG", 90), ("INVESTMENT", 86)]),
 dict(kind="eclipse", pal="midnight", seed=131, title="SURYA GRAHAN: 2 AUG 2027", sub="GRAHAN KE AASPAAS SAVDHAAN", color="#60A5FA"),
 dict(kind="warning", pal="vedic_gold", seed=139, title="PROPERTY DEAL SE BACHO", sub="2 AUG KE AASPAAS RUKO"),
 dict(kind="sleep", pal="midnight", seed=149, title="NEEND KA ROUTINE THEEK", sub="REST = TAAKAT", color="#6BE5FF"),
 dict(kind="months", pal="cosmic", seed=157, title="JUL – NOV: BEST MAHINE", sub="2027 KE SABSE SHUBH MAHINE"),
 dict(kind="months_meters", pal="vedic_gold", seed=163, title="JULY SE NOVEMBER", sub="HAR KAAM MEIN TEZI", color="#FFD166",
      items=[("BHAGYA SAATH", 94), ("KAAM MEIN TEZI", 89), ("LABH", 91)]),
 dict(kind="diya", pal="vedic_gold", seed=167, title="HAR SHANIVAR DIYA JALAO", sub="TIL KE TEL KA DEEPAK"),
 dict(kind="chalisa", pal="cosmic", seed=173, title="MANGALVAR: HANUMAN CHALISA", sub="PADHO — MAN KO SHAKTI MILEGI", color="#FF8C32"),
 dict(kind="wheel", pal="cosmic", seed=179, title="2027: TOOTEGA NAHI", sub="PEHLE SE ZYADA MAZBOOT"),
 dict(kind="pillar", pal="vedic_gold", seed=181, title="MAZBOOT BANO", sub="PEHLE SE ZYADA MAZBOOT"),
 dict(kind="finale", pal="cosmic", seed=191, title="MESHA 2027", sub="ROZ RASHIFAL KE LIYE SUBSCRIBE KAREIN"),
]

film = Film(preset="shorts", finish="vibrant_astro", fade_in=.5, fade_out=.8)


def draw_slide(idx, cfg):
    def fn(ctx, t, S):
        dur = max(S.dur if hasattr(S, "dur") else (B[idx + 1] - B[idx]), .1)
        bg(ctx, S.T, cfg["pal"], cfg["seed"], cfg.get("color"))
        banner(ctx, t, cfg["title"], cfg["sub"], cfg.get("color"))
        u1, u2 = seg(t, .3, 1.3), seg(t, .6, 1.7)
        k = cfg["kind"]
        if k == "wheel":
            az.yantra_bg(ctx, 540, 1020, 430, S.T, a=.14)
            az.zodiac_wheel(ctx, 540, 1020, 360, S.T, active="mesha", rot_speed=.05 if idx < 20 else -.045, u=u1)
        elif k == "finale":
            az.yantra_bg(ctx, 540, 1020, 450, S.T, a=.16)
            az.zodiac_wheel(ctx, 540, 1020, 360, S.T, active="mesha", rot_speed=-.04, u=u1)
            big(ctx, "2027", 1500, 72, az.GOLD_LT, u2)
            big(ctx, "PARAMPARIK MARGDARSHAN — MANORANJAN KE LIYE", 1620, 34, az.MUTED, u2, role="cond")
        elif k == "date":
            az.rashi_card(ctx, "mesha", S.T, u=u1, y=300,
                          sub="Teen June ko aapki zindagi mein ek bada turn aane waala hai.")
            big(ctx, "3 JUNE", 1250, 150, "#FFD166", u2)
            big(ctx, "2027", 1390, 110, az.TEXT, u2)
            az.constellation(ctx, 540, 1640, 150, S.T, "mesha", u=u2)
        elif k == "icon_meters":
            az.rashi_icon(ctx, 540, 650, 210, "mesha", t=S.T, u=u1, glow=True)
            meters(ctx, t, [("CAREER & VYAPAR", 88), ("DHAN & PAISA", 82), ("PREM & SAMBANDH", 76), ("SEHAT & URJA", 80)],
                   100, 1080, 880, step=150)
        elif k == "orbit":
            az.orbit_system(ctx, 540, 980, 400, S.T, highlight=cfg["planet"], u=u1)
            az.planet_badge(ctx, 540, 1500, 135, cfg["planet"], S.T, u=u2)
        elif k == "kundli":
            pl = {cfg["house"]: [{"shani": "Sa", "rahu": "Ra", "guru": "Gu"}[cfg["planet"]]]}
            az.kundli(ctx, 540, 820, 640, lagna="mesha", planets=pl, u=u1,
                      highlight_houses=cfg["hl"], title="LAGNA KUNDLI")
            az.planet_badge(ctx, 540, 1340, 130, cfg["planet"], S.T, u=u2)
            for j, line in enumerate(cfg["side"].split("\n")):
                big(ctx, line, 1580 + j * 85, 80, "#FFD166", u2)
        elif k == "meters":
            meters(ctx, t, cfg["items"], 110, 560, 860, step=180)
            az.yantra_bg(ctx, 540, 1500, 300, S.T, a=.14, color=cfg.get("color"))
        elif k == "timeline":
            y = 1000
            ctx.move_to(200, y); ctx.line_to(880, y)
            src(ctx, az.GOLD, .9 * u1); ctx.set_line_width(8); ctx.stroke()
            for mx in (380, 540, 700):
                ctx.arc(mx, y, 13, 0, TAU); src(ctx, az.GOLD_LT, .85 * u1); ctx.fill()
            for x, d, c in [(200, "3 JUN", "#FF5C7A"), (880, "20 OCT", "#2EE59D")]:
                ctx.arc(x, y, 26, 0, TAU); src(ctx, c, u2); ctx.fill()
                big(ctx, d, y - 80, 68, c, u2, x=x)
            big(ctx, "SHANI VAPAS LAUTEGE", 1200, 72, az.GOLD_LT, u2)
        elif k == "date_range":
            big(ctx, "26 JUN", 620, 170, "#FFD166", u1)
            big(ctx, "26 NOV", 820, 170, "#FFD166", u1)
            big(ctx, "2027  ·  GOLDEN TIME", 980, 72, az.TEXT, u2)
            big(ctx, "GURU: 5TH HOUSE", 1120, 76, "#FFD166", u2)
            az.yantra_bg(ctx, 540, 1450, 320, S.T, a=.14)
        elif k == "tiles":
            tiles = [("PAISA", "DHAN LABH", "#F5C542", 92), ("LOVE LIFE", "PREM MEIN TEZI", "#EC4899", 88),
                     ("SHADI", "RISHTA PAKKA", "#FF8C32", 90), ("INVESTMENT", "SAMJHDARI SE LABH", "#2EE59D", 86)]
            for i, (a_, b_, c_, v_) in enumerate(tiles):
                uu = seg(t, .35 + i * .18, 1.2 + i * .18)
                if uu <= .01:
                    continue
                x = 60 + (i % 2) * 500
                y0 = 430 + (i // 2) * 380
                rrect(ctx, x, y0, 460, 330, 26); fill(ctx, "#120C30", .92 * uu); stroke(ctx, c_, 5)
                big(ctx, a_, y0 + 150, 60, c_, uu, x=x + 230)
                big(ctx, b_, y0 + 225, 36, az.TEXT, uu, x=x + 230, role="cond")
                big(ctx, f"{v_}%", y0 + 300, 60, c_, uu, x=x + 230)
            az.yantra_bg(ctx, 540, 1520, 300, S.T, a=.12)
        elif k == "eclipse":
            eclipse(ctx, 540, 900, 260, t, dur, u1)
            big(ctx, "2 AUGUST 2027", 1400, 76, "#FFD166", u2)
        elif k == "warning":
            x, y = 540, 820
            ctx.new_path()
            ctx.move_to(x, y - 170); ctx.line_to(x - 190, y + 150); ctx.line_to(x + 190, y + 150); ctx.close_path()
            src(ctx, "#FF5C7A", .9 * u1); ctx.fill_preserve(); src(ctx, "#FFD166", u1); ctx.set_line_width(6); ctx.stroke()
            big(ctx, "!", y + 110, 190, "#1A0E00", u1)
            big(ctx, "PROPERTY DEAL SE BACHO", 1280, 76, "#FFD166", u2)
        elif k == "sleep":
            for i in range(5):
                x = 150 + i * 195
                r = 58 + i * 4
                ctx.arc(x, 820, r, 0, TAU); src(ctx, az.CYAN if i % 2 else az.GOLD, .85 * u1); ctx.fill()
                ctx.arc(x - r * .3, 800, r * .22, 0, TAU); src(ctx, "#0B0B1E", .35 * u1); ctx.fill()
                ctx.arc(x + r * .25, 845, r * .16, 0, TAU); src(ctx, "#0B0B1E", .35 * u1); ctx.fill()
            meters(ctx, t, [("NEEND ROUTINE", 80), ("REST & TAAKAT", 76)], 110, 1150, 860, step=150)
        elif k == "months":
            az.yantra_bg(ctx, 540, 1100, 420, S.T, a=.13)
            month_strip(ctx, 600, S.T, u1)
            big(ctx, "2027 KE BEST MAHINE", 1080, 88, "#FFD166", u2)
            big(ctx, "JULY · AUGUST · SEPTEMBER · OCTOBER · NOVEMBER", 1190, 48, az.TEXT, u2, role="cond")
        elif k == "months_meters":
            month_strip(ctx, 420, S.T, u1)
            meters(ctx, t, cfg["items"], 110, 840, 860, step=150)
        elif k == "diya":
            diya(ctx, 540, 950, 230, S.T, u1)
            big(ctx, "SHANIVAR — TIL TEL KA DIYA", 1420, 68, "#FFD166", u2)
        elif k == "chalisa":
            for sgn in (-1, 1):  # open book: two pages + spine
                rrect(ctx, 50 if sgn < 0 else 562, 560, 468, 380, 18)
                fill(ctx, "#FFF6E5", .95 * u1); stroke(ctx, "#FF8C32", 5)
            for ln in range(4):
                ctx.move_to(110, 660 + ln * 60); ctx.line_to(460, 660 + ln * 60)
                ctx.move_to(622, 660 + ln * 60); ctx.line_to(972, 660 + ln * 60)
            src(ctx, "#B45309", .95 * u1); ctx.set_line_width(9); ctx.stroke()
            for i in range(18):
                a_ = i * TAU / 18
                ctx.arc(540 + 330 * cos(a_), 1180 + 80 * sin(a_), 13, 0, TAU)
                src(ctx, "#FF8C32", .9 * u2); ctx.fill()
            big(ctx, "HANUMAN CHALISA PADHO", 1420, 64, "#FFD166", u2)
        elif k == "pillar":
            for i, h in enumerate([200, 320, 470, 640, 820]):
                uu = seg(t, .25 + i * .12, .95 + i * .12)
                if uu > .01:
                    x = 80 + i * 195
                    rrect(ctx, x, 1380 - h * uu, 130, h * uu, 14)
                    fill(ctx, "#FF8C32" if i < 4 else "#FFD166", .92 * uu); stroke(ctx, "#FFF1B8", 4)
            ctx.new_path()
            ctx.move_to(925, 430); ctx.line_to(855, 560); ctx.line_to(995, 560); ctx.close_path()
            src(ctx, "#2EE59D", u2); ctx.fill()
            big(ctx, "PEHLE SE ZYADA MAZBOOT", 1560, 60, "#FFD166", u2)
    return fn


NAMES = ["Mesha 2027 Rashifal", "3 June 2027 Bada Turn", "Poore Saal Ka Bhagya", "Shani Dev Entry",
          "Shani Lagna Peak Phase", "Sadesati Pressure", "20 October Shani Vapas", "Rahu Career House",
          "Rahu Dasham Bhaav", "Mauke Aur Growth", "Guru Paanchva Bhaav", "Golden Period Dates",
          "Golden Time Benefits", "Golden Time Meters", "Surya Grahan 2 August", "Property Deal Warning",
          "Neend Routine", "July November Best Months", "Best Months Meters", "Shanivar Til Tel Diya",
          "Mangalvar Hanuman Chalisa", "2027 Mazboot Bano", "Pehle Se Zyada Mazboot", "Mesha 2027 Subscribe"]

for i, cfg in enumerate(SLIDES):
    film.scene(B[i], B[i + 1], draw_slide(i, cfg), name=NAMES[i],
               trans=TRANS[i % len(TRANS)] if i else "cut", td=.3)

film.voice("voice.mp3")
film.bed("cosmic", 0, END, .40).bed("tanpura", 0, END, .22)
film.bed("pulse", T[6].start, T[7].start, .16).bed("fire", T[8].start, T[9].start, .12)
for b in B[1:-1]:
    film.cue(max(b - .1, 0), "whoosh", dur=.45, gain=.45)
for idx, freq in [(2, 660), (4, 392), (8, 330), (12, 784), (15, 262), (20, 528), (22, 880)]:
    film.cue(B[idx] + .2, "chime", freq=freq, gain=.42)
film.cue(B[15] - .9, "riser", dur=.9, gain=.4)

if __name__ == "__main__":
    film.run()
