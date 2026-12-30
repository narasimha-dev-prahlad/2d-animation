"""Srimad Bhagavad Gita, Chapter 6 — Dhyana Yoga. 9:16 Full HD 1080x1920 spiritual 2D animation.

Voice: user-supplied Bengali MP3/WAV (voice_full.wav, 179.69 s).
Render (Full HD 1080x1920): .venv/bin/python film.py all --jobs 4 --profile youtube --out final.mp4
Preview stills:       .venv/bin/python film.py stills 2,12,28,52,80,110,150,174
"""
import sys, math, json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = Path("/home/lnp/PROJECTS/2d-animation")
sys.path.insert(0, str(SKILL / "scripts"))
sys.path.insert(0, str(HERE))

import cairo
from techcm import *
from techcm.lipsync import LipSync
from techcm.timing import weight as bn_weight
from devotee import devotee
import bn_text as bt
import props as P
import krishna_arjuna as KA

T = Timing.load(str(HERE / "timing.json"))
LS = LipSync.load(str(HERE / "lipsync.json"))
END = 181.20
LW, LH = 1080, 1920

film = Film(size=(1080, 1920), finish=dict(grain=0.0, vignette=0.26, bloom=0.0), fade_in=0.55, fade_out=0.85)

# ---------------------------------------------------------------- helpers
def scene(t0, t1, name, trans="fade", td=0.45):
    def deco(fn):
        def wrapped(ctx, t, S):
            ctx.save()
            fn(ctx, t, S)
            ctx.restore()
        film.scene(t0, t1, wrapped, name=name, trans=trans, td=td)
        return fn
    return deco


def blink_at(TT):
    return clamp(1.0 - abs(((TT + 0.4) % 3.8) - 1.9) / 0.075)


def narrator(ctx, TT, pose="talk", x=834, y=1185, s=0.56, flip=-1, gesture=0.75):
    m = LS.at(TT) if 0 <= TT < LS.duration else 0.0
    devotee(ctx, x, y, s=s, t=TT, mouth=m, blink=blink_at(TT), flip=flip,
            gesture=gesture, pose=pose, energy=clamp(m * 1.15), aura=True)


def ambient(ctx, t, n_back=18, n_front=8):
    P.petals(ctx, t, n_back, front=False, seed=0)
    P.sparkles(ctx, 540, 560, 420, t, n=8, col=P.GOLD_LT, seed=3, a=0.55)


def front_petals(ctx, t):
    P.petals(ctx, t, 8, front=True, seed=1)


def bn_pill(ctx, text, cx, cy, w=None, h=62, size=32, u=1.0, bg="#1A0B20", border=P.GOLD, fg=P.CREAM, a=0.88):
    if u <= 0.01:
        return
    surf, sw, sh = bt.text_surface(text, max_w=(w - 36) if w else 760, size=size, font_path=bt.SANS_B,
                                   fg=P.rgba(fg, 255), shadow=0.0, max_lines=1, pad=4)
    if w is None:
        w = min(940, sw + 48)
    e = ease_out(clamp(u), 3)
    ctx.save(); ctx.translate(cx, cy + (1 - e) * 14)
    rrect(ctx, -w / 2, -h / 2, w, h, h / 2); P.fill_grad(ctx, P.lin_grad(0, -h / 2, 0, h / 2, [(0.0, bg, a), (1.0, "#0A0410", a)]), keep=True)
    P.set_rgba(ctx, border, 0.85); ctx.set_line_width(3.0); ctx.stroke()
    bt.blit(ctx, surf, 0, 1, anchor="c", alpha=clamp(u * 1.6))
    ctx.restore()


def stage_chip(ctx, label, cx, cy, w=270, h=64, size=30, u=1.0, active=False, num=None):
    if u <= 0.01:
        return
    e = ease_out(clamp(u), 3)
    surf, sw, sh = bt.text_surface(label, max_w=w - 64, size=size, font_path=bt.SANS_B, fg=P.rgba(P.CREAM, 255),
                                   shadow=0.0, max_lines=1, pad=3)
    ctx.save(); ctx.translate(cx, cy + (1 - e) * 18); k = 1.0 + (0.035 if active else 0.0); ctx.scale(k, k)
    if active:
        ctx.save(); ctx.set_operator(cairo.OPERATOR_SCREEN)
        ctx.set_source(P.rad_grad(0, 0, 4, 0, 0, w * 0.72, [(0.0, P.GOLD, 0.42), (1.0, P.GOLD, 0.0)]))
        ell(ctx, 0, 0, w * 0.72, h * 1.5); ctx.fill(); ctx.restore()
    rrect(ctx, -w / 2, -h / 2, w, h, 20)
    P.fill_grad(ctx, P.lin_grad(0, -h / 2, 0, h / 2, [(0.0, "#3A1220" if active else "#1B0B24", 0.94), (1.0, "#160714", 0.94)]), keep=True)
    P.set_rgba(ctx, P.GOLD if active else "#8A6A8A", 0.95 if active else 0.55); ctx.set_line_width(4.0 if active else 2.6); ctx.stroke()
    tx = 0
    if num is not None:
        P.grad_ell(ctx, -w / 2 + 36, 0, 22, 22, P.rad_grad(-w / 2 + 28, -8, 1, -w / 2 + 36, 0, 26, [(0.0, "#FFF6C8"), (0.5, P.GOLD), (1.0, "#8A5A14")]))
        text(ctx, str(num), -w / 2 + 36, 9, 26, "#3A1A04", "display", align="center")
        tx = 18
    bt.blit(ctx, surf, tx, 1, anchor="c", alpha=clamp(u * 1.5))
    ctx.restore()


def draw_bow(ctx, cx, cy, s, t, rot=-0.35, glow_a=0.45):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s); ctx.rotate(rot + 0.03 * math.sin(t * 1.5))
    if glow_a > 0:
        P.stage_halo(ctx, 0, 0, 170, t, "#FFE08A", "#FF8A3A", glow_a)
    # bow arc
    ctx.new_path(); ctx.arc(-30, 0, 150, -1.05, 1.05)
    P.set_rgba(ctx, "#3A1A08", 0.7); ctx.set_line_width(26); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ctx.new_path(); ctx.arc(-30, 0, 150, -1.05, 1.05)
    ctx.set_source(P.lin_grad(-170, -150, 30, 150, [(0.0, "#FFE08A"), (0.45, "#D49A32"), (1.0, "#7A4A12")])); ctx.set_line_width(18); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    # string
    ctx.new_path(); ctx.move_to(-30 + 150 * math.cos(-1.05), 150 * math.sin(-1.05)); ctx.line_to(-30 + 150 * math.cos(1.05), 150 * math.sin(1.05))
    P.set_rgba(ctx, "#FFF6D8", 0.85); ctx.set_line_width(4); ctx.stroke()
    # arrow
    ctx.new_path(); ctx.move_to(-150, 0); ctx.line_to(150, 0)
    P.set_rgba(ctx, "#4A2A08", 0.7); ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ctx.new_path(); ctx.move_to(-150, 0); ctx.line_to(150, 0); P.set_rgba(ctx, "#FFE8A8", 0.95); ctx.set_line_width(5); ctx.stroke()
    poly(ctx, [(178, 0), (146, -18), (154, 0), (146, 18)]); fill(ctx, "#FFF4C8", 0.95)
    for k in (-1, 1):
        poly(ctx, [(-150, 0), (-118, k * 22), (-132, 0)]); fill(ctx, "#FF9A5A", 0.9)
    ctx.restore()


def draw_bowl(ctx, cx, cy, s, t):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    P.stage_halo(ctx, 0, 0, 150, t, "#FFE08A", "#FF9A5A", 0.35)
    # steam
    for k in (-1, 0, 1):
        ctx.new_path()
        for i in range(16):
            u = i / 15.0
            x = k * 34 + 10 * math.sin(u * 6 + t * 2.2 + k * 1.7); y = -56 - u * 88
            ctx.move_to(x, y) if i == 0 else ctx.line_to(x, y)
        P.set_rgba(ctx, "#FFF4D8", 0.35); ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    # bowl
    ctx.new_path(); ctx.move_to(-92, -8); ctx.curve_to(-84, 74, 84, 74, 92, -8); ctx.close_path()
    P.fill_grad(ctx, P.lin_grad(-92, -8, 92, 70, [(0.0, "#FFF2C8"), (0.45, "#E8B64A"), (1.0, "#8A4E10")]))
    ctx.new_path(); ctx.move_to(-92, -8); ctx.curve_to(-84, 74, 84, 74, 92, -8); P.set_rgba(ctx, "#5A3408", 0.8); ctx.set_line_width(6); ctx.stroke()
    # food mound
    P.grad_ell(ctx, 0, -12, 84, 34, P.rad_grad(-20, -24, 2, 0, -12, 92, [(0.0, "#FFFBE0"), (0.45, "#FFD27A"), (1.0, "#D88A2A")]))
    for i in range(6):
        ang = i * 1.05 + 0.3; P.grad_ell(ctx, math.cos(ang) * 46, -16 + math.sin(ang) * 16, 15, 15, P.rad_grad(-4, -4, 1, 0, 0, 18, [(0.0, "#FFB0B0"), (1.0, "#D8382B")]))
    # banana / fruit on side
    P.grad_ell(ctx, 72, -28, 24, 44, P.rad_grad(64, -40, 1, 72, -28, 48, [(0.0, "#FFF6A8"), (1.0, "#E8B62A")]), rot=0.55)
    ctx.restore()


def draw_rest(ctx, cx, cy, s, t):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    P.stage_halo(ctx, 0, 0, 150, t, "#A9B8FF", "#6A4AE0", 0.35)
    # crescent moon
    ctx.new_path(); ctx.arc(0, -30, 76, 0, TAU); fill(ctx, "#FFF2B8")
    ctx.new_path(); ctx.arc(26, -46, 66, 0, TAU); fill(ctx, "#17104A")
    for i, (sx, sy, rr) in enumerate(((-86, -84, 8), (-48, -118, 6), (82, -96, 7), (102, -40, 5))):
        P._star4(ctx, sx, sy, rr * 1.8, "#FFF6D8", 0.8 + 0.2 * math.sin(t * 2 + i))
    # zzz
    for i in range(3):
        zz = (t * 0.55 + i * 0.33) % 1.0
        text(ctx, "z", 60 + i * 22 + zz * 16, -54 - i * 28 - zz * 26, 34 + i * 8, "#FFF2C8", "display", align="center", a=(1 - zz) * 0.85)
    # soft bed / cushion
    rrect(ctx, -116, 58, 232, 38, 19); P.fill_grad(ctx, P.lin_grad(0, 58, 0, 96, [(0.0, "#FFE9A8"), (1.0, "#C98A2E")]))
    rrect(ctx, -92, 40, 86, 34, 17); fill(ctx, "#FFF6DE", 0.95)
    ctx.restore()


# ---------------------------------------------------------------- 0. Title / Hare Krishna
@scene(0.00, 6.40, "hare krishna title", "fade", td=0.5)
def s00(ctx, t, S):
    KA.battlefield(ctx, S.T, "sunset")
    P.petals(ctx, S.T, 14, front=False, seed=0)
    # greeting + chapter line below the top caption
    u0 = seg(t, 0.05, 0.75)
    if u0 > 0.01:
        srf, sw, sh = bt.text_surface("হরে কৃষ্ণ!", max_w=820, size=78, font_path=bt.SERIF_B, fg=P.rgba("#FFE9A8", 255), shadow=0.7, max_lines=1, pad=8)
        bt.blit(ctx, srf, 540, 256 + (1 - ease_out(u0)) * 16, anchor="c", alpha=clamp(u0 * 1.4))
    srf2, _, _ = bt.text_surface("শ্রীমদ্ভগবদ্গীতার ষষ্ঠ অধ্যায় — ধ্যানযোগ", max_w=860, size=36, font_path=bt.SANS_B, fg=P.rgba(P.CREAM, 255), shadow=0.6, max_lines=1, pad=4)
    bt.blit(ctx, srf2, 540, 334, anchor="c", alpha=clamp(seg(t, 0.6, 1.3) * 1.4))
    # Krishna & Arjuna on the Kurukshetra chariot
    KA.draw_chariot(ctx, 525, 930, 0.86, S.T, mode="namaste", show_horses=True, glow_col="#FFE08A")
    # devotee devotee in namaste below the chariot
    narrator(ctx, S.T, pose="namaste", x=540, y=1165, s=0.50, flip=1, gesture=0.0)
    front_petals(ctx, S.T)


# ---------------------------------------------------------------- 1. Six topics overview
@scene(6.40, 24.05, "six topics overview", "fade", td=0.5)
def s01(ctx, t, S):
    P.draw_bg(ctx, "teal", S.T); ambient(ctx, S.T, 18)
    P.draw_gita_book(ctx, 540, 402, w=192, h=318, t=S.T, u=seg(t, 0.1, 1.0), glow_a=0.6, bob=5.0)
    labels = ["ধ্যানযোগ কী?", "কীভাবে ধ্যান করবেন?", "কী কী বাধা আসে?", "সফল না হলে কী হবে?", "সফল হলে কী লাভ?", "প্রকৃত শ্রেষ্ঠ যোগী কে?"]
    active_t = [T[3].start, T[4].start, T[5].start, T[6].start, T[7].start, T[8].start]
    active_i = -1
    for i, at in enumerate(active_t):
        if S.T >= at - 0.06:
            active_i = i
    for i, lab in enumerate(labels):
        col = i % 2; row = i // 2
        cx = 286 if col == 0 else 794; cy = 642 + row * 130
        u_app = seg(t, 0.55 + i * 0.48, 1.05 + i * 0.48)
        act = (i == active_i)
        stage_chip(ctx, lab, cx, cy, w=440, h=104, size=34, u=u_app, active=act, num=i + 1)
    P.draw_key_card(ctx, t, 17.65, "OVERVIEW", "ষষ্ঠ অধ্যায়ের ছয়টি মূল বিষয়", accent="#6FE7DD")
    narrator(ctx, S.T)
    front_petals(ctx, S.T)


# ---------------------------------------------------------------- 2. What is Dhyana Yoga?
@scene(24.05, 30.10, "what is dhyana yoga", "fade", td=0.45)
def s02(ctx, t, S):
    KA.battlefield(ctx, S.T, "dawn")
    P.petals(ctx, S.T, 14, front=False, seed=0)
    # full Kurukshetra scene: Krishna standing and advising Arjuna on the chariot
    KA.draw_chariot(ctx, 525, 925, 0.86, S.T, mode="advice", show_horses=True, glow_col="#FFE08A")
    P.draw_key_card(ctx, t, 6.05, "DEFINITION", "ধ্যানযোগ কী? — হৃদয়ে পরমাত্মা শ্রীকৃষ্ণের প্রতি মন একাগ্র করা", accent="#FFD27A")
    narrator(ctx, S.T)
    front_petals(ctx, S.T)


# ---------------------------------------------------------------- 3. Restless mind -> heart focus
@scene(30.10, 38.85, "mind to heart focus", "fade", td=0.45)
def s03(ctx, t, S):
    P.draw_bg(ctx, "indigo", S.T); ambient(ctx, S.T, 18)
    calm = ease_io(seg(t, 2.6, 6.8))
    P.draw_whirl_mind(ctx, 292, 560, 0.64, S.T, chaos=1.0 - 0.9 * calm, calm=calm)
    P.draw_heart_lotus(ctx, 788, 560, 0.70, S.T, u=seg(t, 2.2, 4.4), glow_a=0.7, show_beam=True)
    # dashed golden thread from mind to heart
    ua = ease_out(seg(t, 2.0, 4.2))
    if ua > 0.01:
        pts = spline_pts([(420, 560), (500, 520), (580, 600), (660, 552)], 12)
        ctx.new_path(); ctx.move_to(*pts[0])
        for i, p in enumerate(pts[1:]):
            if i / (len(pts) - 1) <= ua:
                ctx.line_to(*p)
        P.set_rgba(ctx, P.GOLD, 0.95); ctx.set_line_width(6); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_dash([16, 14]); ctx.stroke(); ctx.set_dash([])
        tip = pts[min(len(pts) - 1, int(ua * (len(pts) - 1)))]
        poly(ctx, [(tip[0] + 22, tip[1]), (tip[0] - 6, tip[1] - 16), (tip[0] + 2, tip[1]), (tip[0] - 6, tip[1] + 16)]); fill(ctx, P.GOLD, 0.95)
    P.draw_key_card(ctx, t, 8.75, "DHYANA YOGA", "চঞ্চল মন সরিয়ে হৃদয়ে পরমাত্মা শ্রীকৃষ্ণের প্রতি একাগ্র করাই ধ্যানযোগ", accent="#FFB07A")
    narrator(ctx, S.T)
    front_petals(ctx, S.T)


# ---------------------------------------------------------------- 4. Reconnect the forgotten relationship
@scene(38.85, 44.85, "reconnect relationship", "fade", td=0.45)
def s04(ctx, t, S):
    P.draw_bg(ctx, "rose", S.T); ambient(ctx, S.T, 18)
    P.draw_gita_book(ctx, 268, 548, w=206, h=346, t=S.T, u=seg(t, 0.05, 0.85), glow_a=0.55, bob=5.0)
    P.draw_heart_lotus(ctx, 812, 548, 0.64, S.T, u=seg(t, 0.25, 1.3), glow_a=0.75, show_beam=False)
    # golden thread of relationship, drawn across with petals flowing
    u = ease_out(seg(t, 0.7, 3.2))
    pts = spline_pts([(372, 548), (450, 430), (540, 660), (630, 430), (708, 548)], 14)
    if u > 0.01:
        ctx.new_path(); ctx.move_to(*pts[0])
        n = max(1, int(u * (len(pts) - 1)))
        for p in pts[1:n + 1]:
            ctx.line_to(*p)
        P.set_rgba(ctx, P.GOLD, 0.42); ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        ctx.new_path(); ctx.move_to(*pts[0])
        for p in pts[1:n + 1]:
            ctx.line_to(*p)
        P.set_rgba(ctx, P.GOLD_LT, 0.98); ctx.set_line_width(5.5); ctx.stroke()
    # flowing petals along the thread
    for i in range(7):
        k = (t * 0.28 + i / 7.0) % 1.0
        if k <= u:
            pt, _ = at(pts, k)
            P.draw_petal(ctx, pt[0], pt[1] - 8 + 6 * math.sin(t * 2 + i), 15 + 5 * (i % 2), t * 0.9 + i, P._PETAL_COLS[i % 4], 0.9)
    # central knot / heart
    P.grad_ell(ctx, 540, 548, 44, 44, P.rad_grad(526, 534, 2, 540, 548, 48, [(0.0, "#FFFBD0"), (0.5, P.GOLD), (1.0, "#A86A14")]))
    ctx.new_path(); ctx.arc(540, 548, 44, 0, TAU); P.set_rgba(ctx, "#5A3408", 0.8); ctx.set_line_width(4.5); ctx.stroke()
    P.sparkles(ctx, 540, 548, 120, S.T, 10, P.GOLD_LT, seed=6, a=0.85)
    bn_pill(ctx, "ভগবান", 268, 800, w=190, h=56, size=30, u=seg(t, 0.4, 1.0), bg="#3A1220", border=P.GOLD)
    bn_pill(ctx, "আমার হৃদয়", 812, 800, w=250, h=56, size=30, u=seg(t, 0.7, 1.3), bg="#3A1220", border="#FFB07A")
    P.draw_key_card(ctx, t, 6.0, "RECONNECT", "ভগবানের সঙ্গে ভুলে যাওয়া সম্পর্ক পুনরায় উপলব্ধি", accent="#FFC7A8")
    narrator(ctx, S.T)
    front_petals(ctx, S.T)


# ---------------------------------------------------------------- 5. How to meditate?
@scene(44.85, 47.65, "how to meditate", "fade", td=0.4)
def s05(ctx, t, S):
    P.draw_bg(ctx, "forest", S.T); ambient(ctx, S.T, 16)
    P.draw_grove(ctx, 540, 590, 0.94, S.T, moon_rise=seg(t, 0.1, 1.8), diya_glow=seg(t, 0.4, 1.3))
    srf, sw, sh = bt.text_surface("কীভাবে এই ধ্যান করবেন?", max_w=780, size=58, font_path=bt.SERIF_B, fg=P.rgba(P.CREAM, 255), shadow=0.6, max_lines=1, pad=6)
    bt.blit(ctx, srf, 540, 936, anchor="c", alpha=clamp(seg(t, 0.5, 1.2) * 1.4))
    P.draw_key_card(ctx, t, 2.8, "THE METHOD", "কীভাবে এই ধ্যান করতে হবে?", accent="#FFE08A")
    narrator(ctx, S.T)
    front_petals(ctx, S.T)


# ---------------------------------------------------------------- 6. Secluded place, regulated life, practice
@scene(47.65, 58.35, "secluded grove practice", "fade", td=0.45)
def s06(ctx, t, S):
    P.draw_bg(ctx, "forest", S.T); ambient(ctx, S.T, 18)
    P.draw_grove(ctx, 540, 560, 0.94, S.T, moon_rise=1.0, diya_glow=1.0)
    P.draw_key_card(ctx, t, 10.7, "SADHANA SETUP", "নির্জন স্থান • সংযত জীবন • নিয়মিত অভ্যাস", accent="#8EF0B0")
    narrator(ctx, S.T)
    front_petals(ctx, S.T)


# ---------------------------------------------------------------- 7. Sit, eat, rest
@scene(58.35, 65.05, "sit eat rest", "fade", td=0.45)
def s07(ctx, t, S):
    P.draw_bg(ctx, "teal", S.T); ambient(ctx, S.T, 16)
    P.stage_halo(ctx, 540, 560, 360, S.T, "#FFE08A", "#8EF0B0", 0.34)
    cols = [("বসা", 190), ("আহার", 540), ("বিশ্রাম", 890)]
    for i, (lab, cx) in enumerate(cols):
        u = seg(t, 0.1 + i * 0.55, 0.75 + i * 0.55)
        if u <= 0.01:
            continue
        e = ease_out(clamp(u), 3)
        ctx.save(); ctx.translate(cx, 560 + (1 - e) * 30); ctx.scale(0.9 + 0.1 * e, 0.9 + 0.1 * e)
        rrect(ctx, -145, -205, 290, 430, 30)
        P.fill_grad(ctx, P.lin_grad(0, -205, 0, 225, [(0.0, "#2A1038", 0.86), (1.0, "#0E0618", 0.9)]), keep=True)
        P.set_rgba(ctx, P.GOLD, 0.65); ctx.set_line_width(3.4); ctx.stroke()
        if i == 0:
            # mat + seated silhouette
            rrect(ctx, -116, 62, 232, 30, 15); P.fill_grad(ctx, P.lin_grad(0, 62, 0, 92, [(0.0, "#FFE08A"), (1.0, "#B87A1E")]))
            P.draw_seated(ctx, 0, 54, 0.60, S.T, col="#1A0B24", rim=P.GOLD, a=1.0)
        elif i == 1:
            draw_bowl(ctx, 0, 32, 0.92, S.T)
        else:
            draw_rest(ctx, 0, 20, 0.9, S.T)
        ctx.restore()
        bn_pill(ctx, lab, cx, 800, w=190, h=56, size=32, u=seg(t, 0.35 + i * 0.55, 0.95 + i * 0.55), bg="#1B0B24", border=P.GOLD)
    P.draw_key_card(ctx, t, 6.7, "DISCIPLINE", "সঠিক বসা • পরিমিত আহার • পর্যাপ্ত বিশ্রাম", accent="#6FE7DD")
    narrator(ctx, S.T)
    front_petals(ctx, S.T)


# ---------------------------------------------------------------- 8. Biggest problem: mind control
@scene(65.05, 69.70, "biggest problem mind", "fade", td=0.45)
def s08(ctx, t, S):
    KA.battlefield(ctx, S.T, "storm")
    P.petals(ctx, S.T, 12, front=False, seed=0)
    # storm lightning in the sky
    for bx, by, flip, ph in ((150, 250, 1, 0.0), (920, 320, -1, 1.9)):
        a = max(0.0, 0.45 + 0.55 * math.sin(S.T * 6.2 + ph)) ** 2
        if a > 0.06:
            pts = [(bx, by), (bx - 34 * flip, by + 64), (bx + 12 * flip, by + 68), (bx - 28 * flip, by + 140), (bx + 16 * flip, by + 144), (bx - 22 * flip, by + 220)]
            poly(ctx, pts, False); P.set_rgba(ctx, "#FFF2A8", 0.8 * a); ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()
            poly(ctx, pts, False); P.set_rgba(ctx, "#FFFFFF", 0.75 * a); ctx.set_line_width(3.5); ctx.stroke()
    # Arjuna in distress on the chariot; Krishna calm and standing beside him
    KA.draw_chariot(ctx, 525, 925, 0.86, S.T, mode="doubt", show_horses=True, glow_col="#C8D2FF")
    P.draw_key_card(ctx, t, 4.65, "THE BIGGEST CHALLENGE", "সবচেয়ে বড় সমস্যা — মনকে নিয়ন্ত্রণ করা", accent="#FF9A9A")
    narrator(ctx, S.T, gesture=0.95)
    front_petals(ctx, S.T)


# ---------------------------------------------------------------- 9. Arjuna: restless & strong mind
@scene(69.70, 74.90, "arjuna doubt", "fade", td=0.45)
def s09(ctx, t, S):
    P.draw_bg(ctx, "royal", S.T); ambient(ctx, S.T, 18)
    P.draw_storm_wind(ctx, 540, 565, 1.02, S.T, calm=0.0)
    draw_bow(ctx, 188, 430, 0.52, S.T, rot=-0.25, glow_a=0.45)
    # exclamation bubble
    ub = seg(t, 0.4, 1.0)
    if ub > 0.01:
        bx, by = 880, 360
        e = max(0.05, back_out(ub))
        ctx.save(); ctx.translate(bx, by); ctx.scale(e, e)
        P.grad_ell(ctx, 0, 0, 58, 58, P.rad_grad(-16, -18, 2, 0, 0, 64, [(0.0, "#FFFFFF"), (0.6, "#FFE0D0"), (1.0, "#FF8A8A")]))
        ctx.new_path(); ctx.arc(0, 0, 58, 0, TAU); P.set_rgba(ctx, "#8A2A3A", 0.65); ctx.set_line_width(5); ctx.stroke()
        text(ctx, "!", 0, 26, 86, "#8A1A2A", "display", align="center")
        ctx.restore()
    P.draw_key_card(ctx, t, 5.2, "ARJUNA'S DOUBT", "মন অত্যন্ত চঞ্চল ও শক্তিশালী", accent="#9AD8FF")
    narrator(ctx, S.T, gesture=0.85)
    front_petals(ctx, S.T)


# ---------------------------------------------------------------- 10. Wind vs mind
@scene(74.90, 81.75, "wind versus mind", "fade", td=0.45)
def s10(ctx, t, S):
    P.draw_bg(ctx, "royal", S.T); ambient(ctx, S.T, 18)
    P.draw_storm_wind(ctx, 540, 560, 1.08, S.T, calm=0.0)
    bn_pill(ctx, "প্রবল বাতাস", 220, 884, w=260, h=58, size=32, u=seg(t, 0.35, 1.0), bg="#141C63", border="#9AD8FF")
    bn_pill(ctx, "চঞ্চল মন", 860, 884, w=240, h=58, size=32, u=seg(t, 0.6, 1.25), bg="#3A1220", border="#FF9A9A")
    P.draw_key_card(ctx, t, 6.85, "WIND & MIND", "প্রবল বাতাস নিয়ন্ত্রণ করা যতটা কঠিন, মন নিয়ন্ত্রণও ততটা কঠিন", accent="#9AD8FF")
    narrator(ctx, S.T, gesture=0.8)
    front_petals(ctx, S.T)


# ---------------------------------------------------------------- 11. Krishna: you are right
@scene(81.75, 85.55, "krishna reply", "fade", td=0.4)
def s11(ctx, t, S):
    KA.battlefield(ctx, S.T, "golden")
    P.petals(ctx, S.T, 14, front=False, seed=0)
    # close-up: Krishna standing and blessing/advising; Arjuna listening below-left
    KA.draw_krishna_closeup(ctx, 752, 540, 0.64, S.T, pose="bless", flip=-1, glow_a=0.75)
    KA.draw_arjuna_listener(ctx, 296, 606, 0.52, S.T, flip=1)
    P.draw_key_card(ctx, t, 3.8, "KRISHNA'S REPLY", "শ্রীকৃষ্ণ: অর্জুন, তোমার কথা সত্য", accent="#FFE08A")
    narrator(ctx, S.T)
    front_petals(ctx, S.T)


# ---------------------------------------------------------------- 12. Practice + detachment
@scene(85.55, 92.45, "practice and detachment", "fade", td=0.45)
def s12(ctx, t, S):
    P.draw_bg(ctx, "teal", S.T); ambient(ctx, S.T, 18)
    calm = ease_io(seg(t, 0.6, 4.8))
    P.draw_whirl_mind(ctx, 540, 560, 1.0, S.T, chaos=1.0 - 0.92 * calm, calm=calm)
    bn_pill(ctx, "নিয়মিত অভ্যাস", 196, 900, w=300, h=62, size=32, u=seg(t, 0.4, 1.1), bg="#3A1220", border=P.GOLD)
    text(ctx, "+", 382, 916, 52, P.GOLD_LT, "display", align="center", a=clamp(seg(t, 0.9, 1.4)))
    bn_pill(ctx, "বৈরাগ্য", 550, 900, w=230, h=62, size=32, u=seg(t, 1.2, 1.9), bg="#3A1220", border="#8EF0B0")
    text(ctx, "=", 702, 916, 52, P.GOLD_LT, "display", align="center", a=clamp(seg(t, 1.7, 2.2)))
    bn_pill(ctx, "মন নিয়ন্ত্রণ", 886, 900, w=270, h=62, size=30, u=seg(t, 2.0, 2.7), bg="#0A3A2E", border="#8EF0B0")
    P.draw_key_card(ctx, t, 6.9, "THE WAY OUT", "নিয়মিত অভ্যাস ও বৈরাগ্যের মাধ্যমে মনকে নিয়ন্ত্রণ করা সম্ভব", accent="#8EF0B0")
    narrator(ctx, S.T)
    front_petals(ctx, S.T)


# ---------------------------------------------------------------- 13. Uncontrolled mind = enemy
@scene(92.45, 96.35, "enemy mind", "fade", td=0.4)
def s13(ctx, t, S):
    P.draw_bg(ctx, "maroon", S.T); ambient(ctx, S.T, 16)
    P.draw_friend_enemy(ctx, 540, 555, 1.0, S.T, mode="enemy", u=seg(t, 0.05, 0.85))
    P.draw_key_card(ctx, t, 3.9, "THE UNTRAINED MIND", "যার মন নিয়ন্ত্রণে নেই, তার মনই তার শত্রু", accent="#FF8A8A")
    narrator(ctx, S.T, gesture=0.9)
    front_petals(ctx, S.T)


# ---------------------------------------------------------------- 14. Controlled mind = friend
@scene(96.35, 101.20, "friend mind", "fade", td=0.4)
def s14(ctx, t, S):
    P.draw_bg(ctx, "green", S.T); ambient(ctx, S.T, 16)
    P.draw_friend_enemy(ctx, 540, 555, 1.0, S.T, mode="friend", u=seg(t, 0.05, 0.85))
    P.draw_key_card(ctx, t, 4.85, "THE TRAINED MIND", "যার মন নিয়ন্ত্রণে আছে, তার মনই তার সবচেয়ে বড় বন্ধু", accent="#8EF0B0")
    narrator(ctx, S.T)
    front_petals(ctx, S.T)


# ---------------------------------------------------------------- 15. Arjuna asks: what if I fail midway?
def draw_forked_path(ctx, t, u):
    if u <= 0.01:
        return
    ctx.save(); ctx.translate(540, 560)
    P.stage_halo(ctx, 0, 0, 280, t, "#FFD1A8", "#B45A9E", 0.40)
    # hills
    blob(ctx, [(-340, 160), (-180, 90), (-30, 130), (120, 70), (320, 30), (340, 250), (-340, 250)], n=8)
    P.fill_grad(ctx, P.lin_grad(0, 20, 0, 250, [(0.0, "#5A2A6A"), (0.55, "#341650"), (1.0, "#160A28")]))
    # main path from bottom center to fork
    ctx.new_path(); ctx.move_to(-30, 240); ctx.curve_to(-20, 170, 10, 130, 0, 70)
    P.set_rgba(ctx, "#FFE08A", 0.30); ctx.set_line_width(50); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ctx.new_path(); ctx.move_to(-30, 240); ctx.curve_to(-20, 170, 10, 130, 0, 70)
    P.set_rgba(ctx, "#FFF4C8", 0.8); ctx.set_line_width(7); ctx.set_dash([22, 18]); ctx.stroke(); ctx.set_dash([])
    # good branch (left, continues upward glowing)
    gb = spline_pts([(0, 70), (-70, 20), (-120, -40), (-210, -86)], 10)
    ctx.new_path(); ctx.move_to(*gb[0])
    for p in gb[1:]:
        ctx.line_to(*p)
    P.set_rgba(ctx, "#FFE08A", 0.30); ctx.set_line_width(40); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ctx.new_path(); ctx.move_to(*gb[0])
    for p in gb[1:]:
        ctx.line_to(*p)
    P.set_rgba(ctx, "#FFF4C8", 0.85); ctx.set_line_width(6); ctx.set_dash([20, 16]); ctx.stroke(); ctx.set_dash([])
    P.grad_ell(ctx, -222, -94, 46, 46, P.rad_grad(-236, -110, 2, -222, -94, 52, [(0.0, "#FFFBE0"), (0.5, "#FFD05A"), (1.0, "#E07A1A")]))
    # broken branch (right, fades into mist)
    bb = spline_pts([(0, 70), (76, 36), (124, 10), (156, 2)], 10)
    ctx.new_path(); ctx.move_to(*bb[0])
    for p in bb[1:]:
        ctx.line_to(*p)
    P.set_rgba(ctx, "#D8B8E8", 0.26); ctx.set_line_width(40); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ctx.new_path(); ctx.move_to(*bb[0])
    for p in bb[1:]:
        ctx.line_to(*p)
    P.set_rgba(ctx, "#FFF4F8", 0.7); ctx.set_line_width(6); ctx.set_dash([20, 16]); ctx.stroke(); ctx.set_dash([])
    # broken gap
    for i, (gx, gy) in enumerate(((170, 4), (196, -8), (218, -22))):
        P.set_rgba(ctx, "#FF8A9A", 0.8 - i * 0.2); ctx.set_line_width(7); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.new_path(); ctx.move_to(gx, gy); ctx.line_to(gx + 14, gy - 20); ctx.stroke()
    # seeker sitting at the fork
    P.draw_seated(ctx, 14, 104, 0.38, t, col="#1A0B24", rim=P.GOLD, a=1.0)
    # big question bubble
    q = clamp(seg(u, 0.35, 0.8))
    if q > 0.01:
        e = max(0.05, back_out(q)); ctx.save(); ctx.translate(128, -150); ctx.scale(e, e)
        P.grad_ell(ctx, 0, 0, 68, 68, P.rad_grad(-18, -20, 2, 0, 0, 74, [(0.0, "#FFFFFF"), (0.6, "#FFE0F0"), (1.0, "#C86AD8")]))
        ctx.new_path(); ctx.arc(0, 0, 68, 0, TAU); P.set_rgba(ctx, "#4A1A5A", 0.65); ctx.set_line_width(5.5); ctx.stroke()
        text(ctx, "?", 0, 30, 104, "#5A1A6A", "display", align="center")
        ctx.restore()
    P.sparkles(ctx, 0, 0, 270, t, 10, "#FFF4C8", seed=15, a=0.75)
    ctx.restore()


@scene(101.20, 109.45, "arjuna asks failure", "fade", td=0.45)
def s15(ctx, t, S):
    KA.battlefield(ctx, S.T, "dusk")
    P.petals(ctx, S.T, 14, front=False, seed=0)
    # Arjuna asks on the battlefield; Krishna stands beside him, calm and reassuring
    KA.draw_chariot(ctx, 525, 925, 0.86, S.T, mode="doubt", show_horses=True, glow_col="#FFD8A8")
    P.draw_key_card(ctx, t, 8.25, "ARJUNA ASKS", "যোগসাধনা শুরু করে মাঝপথে ব্যর্থ হলে কী হবে?", accent="#FFC7A8")
    narrator(ctx, S.T, gesture=0.85)
    front_petals(ctx, S.T)


# ---------------------------------------------------------------- 16. No effort is wasted
@scene(109.45, 116.20, "no effort wasted", "fade", td=0.45)
def s16(ctx, t, S):
    P.draw_bg(ctx, "saffron", S.T); ambient(ctx, S.T, 18)
    P.draw_heart_lotus(ctx, 540, 520, 0.86, S.T, u=seg(t, 0.1, 1.2), glow_a=0.8, show_beam=True)
    # row of diyas lighting up along a path (none extinguished)
    for i in range(5):
        u = seg(t, 0.8 + i * 0.5, 1.25 + i * 0.5)
        if u > 0.01:
            e = max(0.05, back_out(u))
            ctx.save(); ctx.translate(178 + i * 181, 892); ctx.scale(0.46 * e, 0.46 * e)
            P.draw_diya(ctx, 0, 0, 1.0, S.T + i * 0.7, 0.72)
            ctx.restore()
    P.draw_key_card(ctx, t, 6.75, "ASSURANCE", "এই আধ্যাত্মিক পথে করা কোনো প্রচেষ্টাই কখনো নষ্ট হয় না", accent="#FFE08A")
    narrator(ctx, S.T)
    front_petals(ctx, S.T)


# ---------------------------------------------------------------- 17. Next life: favorable environment, journey continues
@scene(116.20, 126.45, "journey continues", "fade", td=0.45)
def s17(ctx, t, S):
    P.draw_bg(ctx, "green", S.T); ambient(ctx, S.T, 18)
    P.draw_seed_tree(ctx, 540, 590, 1.0, S.T, u=seg(t, 0.15, 8.0))
    P.draw_key_card(ctx, t, 10.25, "THE JOURNEY CONTINUES", "পরবর্তী জীবনে আবার অনুকূল পরিবেশ ও সুযোগ — আধ্যাত্মিক যাত্রা এগিয়ে যায়", accent="#8EF0B0")
    narrator(ctx, S.T)
    front_petals(ctx, S.T)


# ---------------------------------------------------------------- 18. Perfected yogi: beyond sense pleasures
def draw_sense_shield(ctx, t, u):
    if u <= 0.01:
        return
    ctx.save(); ctx.translate(540, 560)
    P.stage_halo(ctx, 0, 0, 300, t, "#C8B8FF", "#6A4AE0", 0.42)
    # rotating protective rings
    for i, rr in enumerate((258, 292)):
        ctx.new_path(); ctx.arc(0, 0, rr, 0, TAU); P.set_rgba(ctx, "#FFE08A" if i == 0 else "#B8A8FF", 0.5); ctx.set_line_width(5); ctx.set_dash([18, 16]); ctx.stroke(); ctx.set_dash([])
    # petals behind the yogi
    for i in range(12):
        ctx.save(); ctx.rotate(i * TAU / 12 + 0.08 * math.sin(t * 0.5))
        L = 200; Wd = 58
        ctx.new_path(); ctx.move_to(0, -70); ctx.curve_to(Wd, -L * 0.6, Wd * 0.6, -L * 0.9, 0, -L)
        ctx.curve_to(-Wd * 0.6, -L * 0.9, -Wd, -L * 0.6, 0, -70); ctx.close_path()
        P.fill_grad(ctx, P.lin_grad(0, -L, 0, -70, [(0.0, "#FFF0F8", 0.82), (0.55, "#FFB0D0", 0.72), (1.0, "#B84A9A", 0.55)]), keep=True)
        P.set_rgba(ctx, "#FFFFFF", 0.45); ctx.set_line_width(3); ctx.stroke(); ctx.restore()
    P.grad_ell(ctx, 0, 20, 150, 140, P.rad_grad(-30, -20, 4, 0, 20, 170, [(0.0, "#FFF6D8", 0.95), (0.55, "#FFD1A8", 0.8), (1.0, "#B04A8A", 0.5)]))
    P.draw_seated(ctx, 0, 60, 0.84, t, col="#160A24", rim=P.GOLD, a=1.0)
    # five sense bubbles outside the shield, drifting away and fading
    icons = ["eye", "ear", "tongue", "nose", "touch"]
    for i, kind in enumerate(icons):
        ang = -math.pi * 0.86 + i * math.pi * 0.43 + 0.2 * math.sin(t * 0.6 + i)
        drift = 36 + 36 * ease_io(seg(u, 0.15 + i * 0.06, 0.9))
        bx = math.cos(ang) * (330 + drift); by = math.sin(ang) * (250 + drift * 0.7)
        a = 0.78 - 0.38 * ease_io(seg(u, 0.2 + i * 0.05, 0.95))
        P.grad_ell(ctx, bx, by, 40, 40, P.rad_grad(bx - 12, by - 12, 2, bx, by, 46, [(0.0, "#FFFFFF", a), (0.6, "#D8D0F8", a * 0.9), (1.0, "#6A5AB8", a * 0.8)]))
        ctx.new_path(); ctx.arc(bx, by, 40, 0, TAU); P.set_rgba(ctx, "#2A1A5A", 0.6 * a); ctx.set_line_width(4); ctx.stroke()
        P.set_rgba(ctx, "#3A1A5A", 0.85 * a); ctx.set_line_width(4.2); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        if kind == "eye":
            ctx.new_path(); ctx.move_to(bx - 22, by); ctx.curve_to(bx - 8, by - 16, bx + 8, by - 16, bx + 22, by); ctx.curve_to(bx + 8, by + 16, bx - 8, by + 16, bx - 22, by); ctx.stroke()
            ell(ctx, bx, by, 8, 8); ctx.fill()
        elif kind == "ear":
            ctx.new_path(); ctx.arc(bx - 2, by - 2, 15, -1.2, 2.4); ctx.stroke()
            ctx.new_path(); ctx.arc(bx + 2, by + 2, 6, -0.8, 2.2); ctx.stroke()
        elif kind == "tongue":
            ctx.new_path(); ctx.move_to(bx - 18, by - 6); ctx.curve_to(bx - 6, by - 12, bx + 8, by - 10, bx + 18, by - 2); ctx.curve_to(bx + 6, by + 16, bx - 8, by + 16, bx - 18, by - 6); ctx.close_path(); ctx.stroke()
        elif kind == "nose":
            ctx.new_path(); ctx.move_to(bx, by - 20); ctx.curve_to(bx - 6, by - 2, bx - 14, by + 8, bx - 8, by + 14); ctx.curve_to(bx, by + 18, bx + 10, by + 14, bx + 8, by + 8); ctx.stroke()
        else:
            for k in range(3):
                ctx.new_path(); ctx.move_to(bx - 16 + k * 10, by - 6); ctx.line_to(bx - 16 + k * 10, by - 24 + abs(k - 1) * 6); ctx.stroke()
            ctx.new_path(); ctx.arc(bx, by + 8, 15, 0.1, math.pi - 0.1); ctx.stroke()
    ctx.restore()


@scene(126.45, 131.70, "sense shield", "fade", td=0.45)
def s18(ctx, t, S):
    P.draw_bg(ctx, "royal", S.T); ambient(ctx, S.T, 16)
    draw_sense_shield(ctx, S.T, seg(t, 0.1, 4.2))
    P.draw_key_card(ctx, t, 5.25, "PERFECTED YOGI", "সিদ্ধ যোগী ইন্দ্রিয়ভোগের প্রতি আসক্ত থাকেন না", accent="#C8B8FF")
    narrator(ctx, S.T)
    front_petals(ctx, S.T)


# ---------------------------------------------------------------- 19. Equal vision scale
@scene(131.70, 138.00, "equal vision scale", "fade", td=0.45)
def s19(ctx, t, S):
    P.draw_bg(ctx, "royal", S.T); ambient(ctx, S.T, 18)
    P.draw_scale(ctx, 540, 585, 1.06, S.T, u=seg(t, 0.05, 0.9), tilt=0.0, left_kind="sun", right_kind="stone")
    P.draw_key_card(ctx, t, 6.3, "EQUAL VISION", "সুখ-দুঃখ, মান-অপমান, মাটি-পাথর-সোনার মধ্যে সমদৃষ্টি বজায় রাখেন", accent="#FFE08A")
    narrator(ctx, S.T)
    front_petals(ctx, S.T)


# ---------------------------------------------------------------- 20. Final decision spotlight
@scene(138.00, 142.45, "final verdict spotlight", "fade", td=0.4)
def s20(ctx, t, S):
    P.draw_bg(ctx, "maroon", S.T); ambient(ctx, S.T, 16)
    P.draw_chakra(ctx, 540, 545, 270, S.T, col=P.GOLD, a=0.9, glow_a=0.55)
    P.draw_gita_book(ctx, 540, 545, w=300, h=500, t=S.T, u=seg(t, 0.05, 0.9), glow_a=0.8, bob=7.0)
    # light rays from top
    ctx.save(); ctx.set_operator(cairo.OPERATOR_SCREEN)
    for k in (-2, -1, 0, 1, 2):
        poly(ctx, [(540 - 60, 180), (540 + 60, 180), (540 + k * 180 + 100, 1000), (540 + k * 180 - 100, 1000)])
        ctx.set_source(P.lin_grad(0, 180, 0, 1000, [(0.0, "#FFF2B0", 0.20), (1.0, "#FFF2B0", 0.0)])); ctx.fill()
    ctx.restore()
    P.draw_ribbon(ctx, "চূড়ান্ত সিদ্ধান্ত", 540, 942, u=seg(t, 0.5, 1.2), w=380, h=58, size=32)
    P.draw_key_card(ctx, t, 4.45, "THE FINAL VERDICT", "ষষ্ঠ অধ্যায়ের সবচেয়ে গুরুত্বপূর্ণ সিদ্ধান্ত", accent="#FFE08A")
    narrator(ctx, S.T, gesture=0.95)
    front_petals(ctx, S.T)


# ---------------------------------------------------------------- 21. Supreme yogi: loving devotion & service
@scene(142.45, 153.25, "supreme yogi", "fade", td=0.45)
def s21(ctx, t, S):
    KA.battlefield(ctx, S.T, "golden")
    P.petals(ctx, S.T, 16, front=False, seed=0)
    P.stage_halo(ctx, 525, 640, 330, S.T, "#FFF2B0", "#FFB347", 0.30)
    # golden Kurukshetra moment: Arjuna listens with folded hands, Krishna smiling and blessing
    KA.draw_chariot(ctx, 525, 925, 0.86, S.T, mode="reassure", show_horses=True, glow_col="#FFE08A")
    P.sparkles(ctx, 525, 600, 300, S.T, 10, "#FFF4C8", seed=9, a=0.75)
    P.draw_key_card(ctx, t, 10.8, "THE SUPREME YOGI", "গভীর শ্রদ্ধা ও ভালোবাসায় তাঁর চিন্তায় মগ্ন ও ভক্তিভরে তাঁর সেবায় রত — তিনিই সর্বশ্রেষ্ঠ যোগী", accent="#FFE08A")
    narrator(ctx, S.T)
    front_petals(ctx, S.T)


# ---------------------------------------------------------------- 22. Bhakti yoga is the highest
@scene(153.25, 160.25, "bhakti yoga highest", "fade", td=0.45)
def s22(ctx, t, S):
    P.draw_bg(ctx, "rose", S.T); ambient(ctx, S.T, 20)
    P.draw_mandala(ctx, 540, 560, 370, S.T, P.GOLD, 0.22, 18, rings=True, rot_speed=0.08)
    P.draw_flute_feather(ctx, 540, 560, 0.86, S.T, rot=-0.52, glow_a=0.55)
    P.draw_lotus(ctx, 540, 742, 0.95, S.T, bloom=seg(t, 0.2, 1.8), glow_a=0.55)
    P.draw_heart_lotus(ctx, 540, 446, 0.56, S.T, u=seg(t, 0.4, 1.6), glow_a=0.7, show_beam=False)
    srf, sw, sh = bt.text_surface("ভক্তিযোগ", max_w=820, size=96, font_path=bt.SERIF_B, fg=P.rgba("#FFE9A8", 255), shadow=0.65, max_lines=1, pad=8)
    bt.blit(ctx, srf, 540, 272, anchor="c", alpha=clamp(seg(t, 0.5, 1.2) * 1.4))
    # ascending petals
    for i in range(10):
        k = (t * 0.16 + i / 10.0) % 1.0
        P.draw_petal(ctx, 120 + i * 92 + 30 * math.sin(k * 8 + i), 950 - k * 620, 16 + 6 * (i % 2), t + i, P._PETAL_COLS[i % 4], 0.55 + 0.35 * math.sin(k * math.pi))
    P.draw_key_card(ctx, t, 7.0, "BHAKTI YOGA", "প্রকৃত যোগের সর্বোচ্চ স্তর হলো ভক্তিযোগ — ভগবানের প্রতি নিঃস্বার্থ ভালোবাসা ও ভক্তি", accent="#FFD1DC")
    narrator(ctx, S.T)
    front_petals(ctx, S.T)


# ---------------------------------------------------------------- 23. Next episode: Chapter 7
@scene(160.25, 167.25, "next episode chapter 7", "fade", td=0.45)
def s23(ctx, t, S):
    P.draw_bg(ctx, "royal", S.T); ambient(ctx, S.T, 18)
    P.draw_gita_book(ctx, 282, 560, w=236, h=394, t=S.T, u=seg(t, 0.05, 0.9), glow_a=0.55, bob=6.0)
    # arrow to chapter 7 medallion
    ua = ease_out(seg(t, 0.5, 1.3))
    if ua > 0.01:
        ctx.new_path(); ctx.move_to(430, 560); ctx.line_to(430 + 128 * ua, 560)
        P.set_rgba(ctx, P.GOLD, 0.95); ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        poly(ctx, [(430 + 128 * ua + 26, 560), (430 + 128 * ua - 4, 542), (430 + 128 * ua + 6, 560), (430 + 128 * ua - 4, 578)]); fill(ctx, P.GOLD, 0.95)
    # chapter 7 medallion
    ub = seg(t, 0.8, 1.6)
    if ub > 0.01:
        e = max(0.05, back_out(ub))
        ctx.save(); ctx.translate(760, 540); ctx.scale(e, e)
        P.stage_halo(ctx, 0, 0, 190, S.T, "#FFE08A", "#FF9A4A", 0.65)
        P.grad_ell(ctx, 0, 0, 132, 132, P.rad_grad(-34, -38, 4, 0, 0, 146, [(0.0, "#FFFBE0"), (0.45, "#FFD05A"), (1.0, "#A85A14")]))
        ctx.new_path(); ctx.arc(0, 0, 132, 0, TAU); P.set_rgba(ctx, "#5A3408", 0.8); ctx.set_line_width(8); ctx.stroke()
        ctx.new_path(); ctx.arc(0, 0, 114, 0, TAU); P.set_rgba(ctx, "#FFF6D8", 0.65); ctx.set_line_width(3); ctx.stroke()
        s7, _, _ = bt.text_surface("৭", max_w=220, size=150, font_path=bt.SERIF_B, fg=P.rgba("#4A2408", 255), shadow=0.0, max_lines=1, pad=2)
        bt.blit(ctx, s7, 0, -4, anchor="c")
        ctx.restore()
    bn_pill(ctx, "সপ্তম অধ্যায়", 760, 716, w=290, h=58, size=32, u=seg(t, 1.2, 1.9), bg="#3A1220", border=P.GOLD)
    bn_pill(ctx, "ভক্তিযোগ", 760, 790, w=230, h=58, size=34, u=seg(t, 1.5, 2.2), bg="#0A3A2E", border="#8EF0B0")
    P.draw_key_card(ctx, t, 7.0, "NEXT EPISODE", "আগামী পর্ব — সপ্তম অধ্যায়: ভক্তিযোগ", accent="#FFE08A")
    narrator(ctx, S.T)
    front_petals(ctx, S.T)


# ---------------------------------------------------------------- 24. Free certified course
@scene(167.25, 171.55, "free certified course", "fade", td=0.4)
def s24(ctx, t, S):
    P.draw_bg(ctx, "green", S.T); ambient(ctx, S.T, 18)
    P.draw_course(ctx, 540, 550, 0.98, S.T, u=seg(t, 0.05, 1.0))
    P.draw_ribbon(ctx, "গীতা রহস্যম্ • সার্টিফায়েড কোর্স", 540, 932, u=seg(t, 0.7, 1.4), w=500, h=58, size=30, col="#FFE08A", fg="#2A1604")
    P.draw_key_card(ctx, t, 4.3, "FREE COURSE", "ঘরে বসে বিনামূল্যে গীতা রহস্যম্ সার্টিফায়েড কোর্স", accent="#8EF0B0")
    narrator(ctx, S.T)
    front_petals(ctx, S.T)


# ---------------------------------------------------------------- 25. Missed call + WhatsApp
@scene(171.55, 178.85, "missed call whatsapp", "fade", td=0.45)
def s25(ctx, t, S):
    P.draw_bg(ctx, "green", S.T); ambient(ctx, S.T, 18)
    P.stage_halo(ctx, 540, 560, 380, S.T, "#8EF0B0", "#FFD27A", 0.42)
    # big CTA panel
    u = seg(t, 0.05, 0.9)
    e = ease_out(clamp(u), 3)
    ctx.save(); ctx.translate(540, 560 + (1 - e) * 26); ctx.scale(0.92 + 0.08 * e, 0.92 + 0.08 * e)
    P.drop_shadow(ctx, -420, -350, 840, 700, 40, 26, 0.45, 16)
    rrect(ctx, -420, -350, 840, 700, 40)
    P.fill_grad(ctx, P.lin_grad(0, -350, 0, 350, [(0.0, "#0B4A34", 0.94), (0.55, "#063424", 0.95), (1.0, "#031A12", 0.96)]), keep=True)
    P.set_rgba(ctx, "#8EF0B0", 0.9); ctx.set_line_width(5); ctx.stroke_preserve()
    P.set_rgba(ctx, P.GOLD, 0.5); ctx.set_line_width(2); ctx.stroke()
    P.draw_whatsapp_icon(ctx, 0, -222, 0.74, S.T, 0.6)
    # number
    srf_n, _, _ = bt.text_surface("৭৩০০০০৩৩৭৬", max_w=760, size=92, font_path=bt.SANS_B, fg=P.rgba("#FFF4B0", 255), shadow=0.55, max_lines=1, pad=4)
    bt.blit(ctx, srf_n, 0, -36, anchor="c")
    # divider
    ctx.new_path(); ctx.move_to(-300, 34); ctx.line_to(300, 34); P.set_rgba(ctx, P.GOLD, 0.35); ctx.set_line_width(2.6); ctx.stroke()
    bn_pill(ctx, "মিসড কল দিন", 0, 108, w=380, h=74, size=38, u=seg(t, 0.55, 1.2), bg="#0A3A2E", border="#8EF0B0")
    bn_pill(ctx, "WhatsApp গ্রুপে যুক্ত হোন", 0, 210, w=600, h=70, size=34, u=seg(t, 1.0, 1.7), bg="#3A2A0A", border=P.GOLD)
    ctx.restore()
    # pulsing ring around panel
    pr = 0.5 + 0.5 * math.sin(S.T * 3.2)
    ctx.new_path(); ctx.arc(540, 560, 435 + 7 * pr, 0, TAU); P.set_rgba(ctx, "#8EF0B0", 0.18 + 0.22 * pr); ctx.set_line_width(6); ctx.set_dash([22, 18]); ctx.stroke(); ctx.set_dash([])
    P.draw_key_card(ctx, t, 7.3, "JOIN US", "এখনই মিসড কল দিন — আমাদের WhatsApp গ্রুপে যুক্ত হোন", accent="#8EF0B0")
    narrator(ctx, S.T, gesture=1.0)


# ---------------------------------------------------------------- 26. Hare Krishna finale
@scene(178.85, 181.20, "hare krishna finale", "fade", td=0.5)
def s26(ctx, t, S):
    KA.battlefield(ctx, S.T, "sunset")
    P.petals(ctx, S.T, 16, front=False, seed=0)
    srf, sw, sh = bt.text_surface("হরে কৃষ্ণ!", max_w=860, size=88, font_path=bt.SERIF_B, fg=P.rgba("#FFE9A8", 255), shadow=0.7, max_lines=1, pad=8)
    bt.blit(ctx, srf, 540, 266, anchor="c", alpha=clamp(seg(t, 0.05, 0.6) * 1.4))
    srf2, _, _ = bt.text_surface("শ্রীমদ্ভগবদ্গীতার ষষ্ঠ অধ্যায় — ধ্যানযোগ", max_w=860, size=34, font_path=bt.SANS_B, fg=P.rgba(P.CREAM, 255), shadow=0.6, max_lines=1, pad=4)
    bt.blit(ctx, srf2, 540, 342, anchor="c", alpha=0.96)
    # sunset Kurukshetra: Arjuna with folded hands, Krishna blessing
    KA.draw_chariot(ctx, 525, 918, 0.86, S.T, mode="namaste", show_horses=True, glow_col="#FFE08A")
    narrator(ctx, S.T, pose="namaste", x=540, y=1150, s=0.52, flip=1, gesture=0.0)
    front_petals(ctx, S.T)


# ---------------------------------------------------------------- captions & overlay
def build_captions():
    caps = []
    for i, s in enumerate(T.s):
        words = s.text.split()
        chunks, cur = [], []
        for w in words:
            cur.append(w)
            end_punct = w.endswith(("।", "?", "!", "—", ",", ";", ":"))
            if len(cur) >= 6 or (end_punct and len(cur) >= 3):
                chunks.append(" ".join(cur)); cur = []
        if cur:
            chunks.append(" ".join(cur))
        # merge tiny tails
        if len(chunks) > 1 and len(chunks[-1].split()) <= 2:
            chunks[-2] += " " + chunks[-1]; chunks.pop()
        ws = [max(1.0, bn_weight(c)) for c in chunks]
        tot = sum(ws); a = s.start; span = max(0.25, s.end - s.start)
        for c, w in zip(chunks, ws):
            b = a + span * w / tot
            caps.append((round(a, 2), round(b, 2), c))
            a = b
    return caps


CAPS = build_captions()


def active_caption(TT):
    for a, b, text_ in CAPS:
        if a - 0.04 <= TT <= b + 0.04:
            return a, b, text_
    return None


def overlay(ctx, TT, fi):
    ctx.save()
    # thin progress line at the very top edge
    p = clamp(TT / END, 0, 1)
    rrect(ctx, 42, 6, 996, 5, 2.5); fill(ctx, "#FFFFFF", 0.16)
    if p > 0.002:
        rrect(ctx, 42, 6, 996 * p, 5, 2.5)
        ctx.set_source(P.lin_grad(42, 0, 1038, 0, [(0.0, "#FFD27A", 0.98), (0.5, "#FF8A3A", 0.98), (1.0, "#6FE7DD", 0.98)])); ctx.fill()
    # caption pill at the very top (last layer)
    cap = active_caption(TT)
    if cap:
        a, b, txt = cap
        al = min(clamp((TT - a + 0.04) / 0.12), clamp((b + 0.04 - TT) / 0.10))
        srf, sw, sh = bt.caption_surface(txt, max_w=1000, size=36, max_lines=2)
        bt.blit(ctx, srf, 540, 196, anchor="bc", alpha=al)
    ctx.restore()


film.overlay(overlay)

# ---------------------------------------------------------------- audio
film.voice("voice_full.wav", at=0.0)
film.bed("cosmic", 0.0, END, 0.30)
film.bed("tanpura", 0.0, END, 0.18)

SCENE_CUES = [0.0, 6.40, 24.05, 30.10, 38.85, 44.85, 47.65, 58.35, 65.05, 69.70, 74.90, 81.75, 85.55, 92.45,
              96.35, 101.20, 109.45, 116.20, 126.45, 131.70, 138.00, 142.45, 153.25, 160.25, 167.25, 171.55, 178.85]
for ct in SCENE_CUES[1:]:
    film.cue(ct - 0.05, "whoosh", gain=0.26, dur=0.5)
for ct, name, gain in [(0.55, "chime", 0.34), (24.35, "chime", 0.28), (30.50, "chime", 0.22), (39.15, "chime", 0.22),
                       (48.05, "chime", 0.20), (58.75, "chime", 0.20), (65.25, "thunder", 0.20), (82.05, "chime", 0.24), (102.0, "bell", 0.20),
                       (110.0, "chime", 0.26), (132.0, "chime", 0.22), (138.3, "chime", 0.28), (142.9, "chime", 0.30),
                       (153.7, "chime", 0.30), (160.8, "chime", 0.24), (167.8, "chime", 0.24), (172.2, "ding", 0.28),
                       (179.2, "bell", 0.34), (179.6, "chime", 0.30)]:
    film.cue(ct, name, gain=gain)
# soft pops on six-topic tiles and diya lights
for i in range(6):
    film.cue(6.95 + i * 0.48, "pop", gain=0.25)
for i in range(5):
    film.cue(110.3 + i * 0.5, "pop", gain=0.20)

if __name__ == "__main__":
    film.run()
