#!/usr/bin/env python3
"""Festive 2D caption-illustrated landscape film for the Chuchura seminar promo.
Source video stays untouched; output is 1920x1080@30 H.264 High 4.2 + loudnorm audio.
Left column: white box with bold Bengali captions + festive 2D motion-graphics stage.
"""
from __future__ import annotations

import argparse
import base64
import gzip
import io
import json
import math
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import cairo
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[0]
sys.path.insert(0, str(ROOT / "scripts"))
from caption_illustrated.asr import ffmpeg_exe  # noqa: E402

W, H, FPS = 1920, 1080, 30
SRC = ROOT / "videos" / "km_20261230_720p_60f_20261230_134425.mp4"
OUT_DEFAULT = ROOT / "videos" / "chuchura_seminar_festive_20261230_1080p.mp4"
DUR = 67.57

# left overlay panel geometry (absolute canvas px)
OX, OY = 22, 20
OW, OH = 860, 1052
CAP_X, CAP_Y, CAP_W, CAP_H = 10, 14, 824, 248
STAGE_X, STAGE_Y, STAGE_W, STAGE_H = 2, 272, 840, 744

FONT_SANS = "/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf"
FONT_SERIF = "/usr/share/fonts/truetype/noto/NotoSerifBengali-Bold.ttf"
FONT_EN = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"

# palette
MAROON = (0.33, 0.04, 0.09)
MAROON2 = (0.56, 0.07, 0.12)
DEEP = (0.095, 0.025, 0.07)
GOLD = (0.96, 0.78, 0.38)
GOLD_L = (1.0, 0.91, 0.66)
GOLD_D = (0.72, 0.46, 0.12)
SAFFRON = (0.93, 0.45, 0.12)
CREAM = (1.0, 0.965, 0.87)
INK = (0.085, 0.06, 0.05)
TEAL = (0.10, 0.55, 0.54)
GREEN = (0.18, 0.60, 0.36)
PINK = (0.86, 0.27, 0.46)
BLUE = (0.16, 0.47, 0.72)

# ---------------------------------------------------------------- captions/scenes
# (start, end, caption text)
SEGMENTS = [
    (0.00, 5.85, "আগামী দশই জানুয়ারি আমরা একটি চমৎকার সেমিনারের আয়োজন করছি"),
    (5.95, 8.65, "তার নাম ‘যম-যাত্রা’।"),
    (8.80, 12.75, "মৃত্যুর পরে আমাদের কী হয়, কোন দিন কী গতি হয়"),
    (13.90, 18.80, "কখন আমরা নরকে যাই, কখনো স্বর্গে যাই"),
    (19.00, 21.60, "পিতৃলোকী পিণ্ডদান কেন করা হয়, শ্রাদ্ধ কেন করা হয়"),
    (22.05, 24.80, "কত দিন পর পুনরায় জন্মগ্রহণ করার সুযোগ পায়"),
    (25.05, 29.55, "তো এরকম অজস্র প্রশ্নের উত্তর আমরা এই সেমিনারে আয়োজন করব"),
    (30.05, 34.45, "তো এই সেমিনারটি শুনলে আমাদের জীবনের গতিপথ পাল্টে যাবে"),
    (34.95, 39.10, "অবশ্যই আপনি নিচে ডিসক্রিপশন বক্সের লিংকে ক্লিক করে রেজিস্ট্রেশন করুন"),
    (39.40, 43.25, "মূল্য মাত্র ১৫০ টাকা"),
    (43.35, 47.20, "আপনি দুপুরে পেট ভরে কৃষ্ণপ্রসাদ পাবেন"),
    (47.80, 50.85, "এবং সারাদিন সেমিনার শুনতে পারবেন"),
    (51.40, 57.90, "এটি অনুষ্ঠিত হবে হুগলি জেলার চুঁচুড়া শহরে, স্টেশন থেকে একটু কাছেই শিমলা পল্লীতে"),
    (58.25, 61.95, "তো আপনি সব পরিবারকে, সব বন্ধুদের এই সেমিনারে আসুন"),
    (62.40, 67.57, "আমরা সবাই থাকব, আপনাদের সকলকে আন্তরিকভাবে স্বাগত জানাই"),
]
SCENES = [(i, s, e) for i, (s, e, _) in enumerate(SEGMENTS)]

# ---------------------------------------------------------------- small helpers
def clamp(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))


def ease_out(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def ease_io(t):
    t = clamp(t)
    return 4 * t * t * t if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2


def smooth(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def back_out(t, s=1.70158):
    t = clamp(t) - 1
    return 1 + t * t * ((s + 1) * t + s)


def lerp(a, b, t):
    return a + (b - a) * t


def mix(c1, c2, t):
    return tuple(lerp(a, b, t) for a, b in zip(c1, c2))


def rgb(c, a=1.0):
    return (c[0], c[1], c[2], a)


def rr(ctx, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


def fill_rr(ctx, x, y, w, h, r, color=None, alpha=1.0, pattern=None, keep=False):
    rr(ctx, x, y, w, h, r)
    if pattern is not None:
        ctx.set_source(pattern)
    else:
        ctx.set_source_rgba(*rgb(color, alpha))
    if keep:
        ctx.fill_preserve()
    else:
        ctx.fill()


def stroke_rr(ctx, x, y, w, h, r, color, alpha=1.0, lw=2.0):
    rr(ctx, x, y, w, h, r)
    ctx.set_source_rgba(*rgb(color, alpha))
    ctx.set_line_width(lw)
    ctx.stroke()


def lin(x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for p, c, a in stops:
        g.add_color_stop_rgba(p, c[0], c[1], c[2], a)
    return g


def radial(cx, cy, r0, r1, stops):
    g = cairo.RadialGradient(cx, cy, r0, cx, cy, r1)
    for p, c, a in stops:
        g.add_color_stop_rgba(p, c[0], c[1], c[2], a)
    return g


def glow(ctx, cx, cy, r, color, alpha=0.5, inner=0.0):
    if alpha <= 0.003 or r <= 1:
        return
    ctx.save()
    ctx.set_source(radial(cx, cy, max(0, r * inner), r, [(0, color, alpha), (0.45, color, alpha * 0.42), (1, color, 0)]))
    ctx.arc(cx, cy, r, 0, 2 * math.pi)
    ctx.fill()
    ctx.restore()


def surface_to_rgba(surf):
    arr = np.frombuffer(surf.get_data(), dtype=np.uint8).reshape((surf.get_height(), surf.get_width(), 4)).copy()
    b, g, r, a = arr[..., 0], arr[..., 1], arr[..., 2], arr[..., 3]
    out = np.empty_like(arr)
    out[..., 3] = a
    nz = a > 0
    af = a[nz].astype(np.float32) / 255.0
    out[..., 0][nz] = np.clip(r[nz] / af, 0, 255).astype(np.uint8)
    out[..., 1][nz] = np.clip(g[nz] / af, 0, 255).astype(np.uint8)
    out[..., 2][nz] = np.clip(b[nz] / af, 0, 255).astype(np.uint8)
    out[..., 0][~nz] = out[..., 1][~nz] = out[..., 2][~nz] = 0
    return out


def blend_rgba(dst_rgb, src_rgba, y, x, opacity=1.0):
    if opacity <= 0.003:
        return
    sh, sw = src_rgba.shape[:2]
    y0, y1 = max(0, y), min(dst_rgb.shape[0], y + sh)
    x0, x1 = max(0, x), min(dst_rgb.shape[1], x + sw)
    if y1 <= y0 or x1 <= x0:
        return
    s = src_rgba[y0 - y:y1 - y, x0 - x:x1 - x]
    a = (s[..., 3:4].astype(np.float32) / 255.0) * opacity
    region = dst_rgb[y0:y1, x0:x1].astype(np.float32)
    dst_rgb[y0:y1, x0:x1] = np.clip(region * (1 - a) + s[..., :3].astype(np.float32) * a, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- text patches (Pillow RAQM -> Cairo surface)
_PATCHES = {}
_PROJ = {}


def _font(path, size):
    return ImageFont.truetype(path, int(size))


def _pil_to_cairo(im):
    arr = np.array(im.convert("RGBA"), dtype=np.uint8)
    h, w = arr.shape[:2]
    a = arr[..., 3:4].astype(np.float32) / 255.0
    bgra = np.empty((h, w, 4), dtype=np.uint8)
    bgra[..., 0] = np.clip(arr[..., 2].astype(np.float32) * a[..., 0], 0, 255).astype(np.uint8)
    bgra[..., 1] = np.clip(arr[..., 1].astype(np.float32) * a[..., 0], 0, 255).astype(np.uint8)
    bgra[..., 2] = np.clip(arr[..., 0].astype(np.float32) * a[..., 0], 0, 255).astype(np.uint8)
    bgra[..., 3] = arr[..., 3]
    surf = cairo.ImageSurface.create_for_data(memoryview(bgra), cairo.FORMAT_ARGB32, w, h, w * 4)
    return surf, bgra


def patch(text, size, fill=CREAM, font="sans", stroke=None, grad=None, blur=0, max_w=None, pad=10, stroke_w=0):
    """Returns (cairo_surface, w, h) cached. Text is centered in the patch."""
    fill = tuple(round(c * 255) for c in fill[:3])
    stroke = tuple(round(c * 255) for c in stroke[:3]) if stroke else None
    grad = tuple(tuple(round(c * 255) for c in g[:3]) for g in grad) if grad else None
    key = (text, int(size), fill, font, stroke, grad, blur, max_w, pad, stroke_w)
    if key in _PATCHES:
        return _PATCHES[key][0]
    path = {"sans": FONT_SANS, "serif": FONT_SERIF, "en": FONT_EN}[font]
    f = _font(path, size)
    tmp = Image.new("L", (8, 8))
    td = ImageDraw.Draw(tmp)
    bb = td.textbbox((0, 0), text, font=f, stroke_width=stroke_w)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    if max_w and tw > max_w:
        size = max(12, int(size * max_w / tw))
        f = _font(path, size)
        bb = td.textbbox((0, 0), text, font=f, stroke_width=stroke_w)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
    bw, bh = int(tw + pad * 2), int(th + pad * 2)
    margin = int(blur * 3) if blur else 0
    im = Image.new("RGBA", (bw + margin * 2, bh + margin * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    tx, ty = margin + pad - bb[0], margin + pad - bb[1]
    if grad:
        mask = Image.new("L", im.size, 0)
        md = ImageDraw.Draw(mask)
        if stroke:
            md.text((tx, ty), text, font=f, fill=255, stroke_width=stroke_w, stroke_fill=255)
        else:
            md.text((tx, ty), text, font=f, fill=255)
        col = Image.new("RGBA", im.size, (0, 0, 0, 0))
        px = col.load()
        for y in range(im.size[1]):
            k = clamp((y - margin - pad) / max(1, th))
            c = tuple(int(lerp(grad[0][i], grad[1][i], k)) for i in range(3))
            for x in range(margin + pad, margin + pad + bw - pad * 2):
                px[x, y] = (c[0], c[1], c[2], 255)
        col.putalpha(mask)
        im.alpha_composite(col)
    elif stroke:
        d.text((tx, ty), text, font=f, fill=fill + (255,), stroke_width=stroke_w, stroke_fill=stroke + (255,))
    else:
        d.text((tx, ty), text, font=f, fill=fill + (255,))
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    surf, keep = _pil_to_cairo(im)
    _PATCHES[key] = (surf, keep, im.size[0], im.size[1])
    return surf


def patch_size(text, size, font="sans", stroke_w=0, max_w=None):
    p = patch(text, size, font=font, stroke_w=stroke_w, max_w=max_w)
    w = p.get_width()
    h = p.get_height()
    return w, h


def draw_patch(ctx, text, size, cx, cy, fill=CREAM, font="sans", alpha=1.0, scale=1.0, rot=0.0,
               stroke=None, grad=None, blur=0, max_w=None, pad=10, stroke_w=0):
    if alpha <= 0.003 or scale <= 0.01:
        return
    surf = patch(text, size, fill=fill, font=font, stroke=stroke, grad=grad, blur=blur, max_w=max_w, pad=pad, stroke_w=stroke_w)
    w, h = surf.get_width(), surf.get_height()
    ctx.save()
    ctx.translate(cx, cy)
    if rot:
        ctx.rotate(rot)
    if scale != 1.0:
        ctx.scale(max(0.01, scale), max(0.01, scale))
    ctx.set_source_surface(surf, -w / 2, -h / 2)
    ctx.paint_with_alpha(clamp(alpha))
    ctx.restore()


# ---------------------------------------------------------------- festive vector primitives
def star4(ctx, x, y, r, color=GOLD_L, alpha=1.0, rot=0.0):
    if alpha <= 0.003 or r <= 0.2:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.set_source_rgba(*rgb(color, alpha))
    ctx.new_path()
    for i in range(8):
        ang = i * math.pi / 4
        rr_ = r if i % 2 == 0 else r * 0.28
        px, py = math.cos(ang) * rr_, math.sin(ang) * rr_
        if i == 0:
            ctx.move_to(px, py)
        else:
            ctx.line_to(px, py)
    ctx.close_path()
    ctx.fill()
    ctx.restore()


def diya(ctx, x, y, s=1.0, t=0.0, alpha=1.0, lit=True):
    """Small festive clay diya, base centered at (x,y), scale s."""
    if alpha <= 0.003:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.push_group()
    # glow + flame
    if lit:
        fl = 1.0 + 0.08 * math.sin(t * 11.0) + 0.04 * math.sin(t * 17.3 + 0.7)
        glow(ctx, 0, -28, 74 * fl, SAFFRON, 0.35)
        glow(ctx, 0, -24, 34, GOLD_L, 0.55)
        # flame
        ctx.new_path()
        ctx.move_to(0, -8)
        ctx.curve_to(-15, -20, -8, -42 * fl, 2 * math.sin(t * 8), -58 * fl)
        ctx.curve_to(9, -40, 16, -22, 0, -8)
        ctx.close_path()
        ctx.set_source(lin(0, -58, 0, -8, [(0, GOLD_L, 1), (0.5, SAFFRON, 1), (1, (1.0, 0.86, 0.3), 1)]))
        ctx.fill()
        ctx.new_path()
        ctx.move_to(0, -9)
        ctx.curve_to(-7, -20, -2, -34 * fl, 1, -42 * fl)
        ctx.curve_to(5, -30, 8, -20, 0, -9)
        ctx.close_path()
        ctx.set_source_rgba(1.0, 0.98, 0.75, 0.9)
        ctx.fill()
        # wick
        ctx.set_source_rgba(0.2, 0.1, 0.05, 1)
        ctx.rectangle(-1.6, -10, 3.2, 8)
        ctx.fill()
    # bowl
    ctx.new_path()
    ctx.move_to(-38, -4)
    ctx.curve_to(-34, 20, 34, 20, 38, -4)
    ctx.curve_to(22, 3, -22, 3, -38, -4)
    ctx.close_path()
    ctx.set_source(lin(-38, 0, 38, 0, [(0, (0.45, 0.16, 0.08), 1), (0.45, (0.78, 0.35, 0.14), 1), (1, (0.42, 0.12, 0.07), 1)]))
    ctx.fill()
    ctx.new_path()
    ctx.move_to(-38, -4)
    ctx.curve_to(-22, 3, 22, 3, 38, -4)
    ctx.set_line_width(4)
    ctx.set_source_rgba(*rgb(GOLD, 0.95))
    ctx.stroke()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(clamp(alpha))
    ctx.restore()


def marigold_flower(ctx, x, y, r, color=SAFFRON, alpha=1.0):
    if alpha <= 0.003:
        return
    ctx.save()
    ctx.set_source_rgba(*rgb(color, alpha))
    for i in range(7):
        a = i * 2 * math.pi / 7
        ctx.arc(x + math.cos(a) * r * 0.38, y + math.sin(a) * r * 0.38, r * 0.58, 0, 2 * math.pi)
        ctx.fill()
    ctx.set_source_rgba(*rgb(GOLD_L, alpha * 0.9))
    ctx.arc(x, y, r * 0.34, 0, 2 * math.pi)
    ctx.fill()
    ctx.restore()


def leaf(ctx, x, y, l=14, ang=0.0, color=GREEN, alpha=1.0):
    if alpha <= 0.003:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.new_path()
    ctx.move_to(0, 0)
    ctx.curve_to(l * 0.5, -l * 0.55, l, -l * 0.25, l, 0)
    ctx.curve_to(l, l * 0.25, l * 0.5, l * 0.55, 0, 0)
    ctx.close_path()
    ctx.set_source_rgba(*rgb(color, alpha))
    ctx.fill()
    ctx.restore()


def draw_garland(ctx, t, W_=STAGE_W, y0=13, sag=28):
    """Persistent marigold garland across the top of the stage."""
    n = 29
    left = 20
    right = W_ - 20
    for k in range(2):
        x0, x1 = (left, W_ / 2) if k == 0 else (W_ / 2, right)
        xm = (x0 + x1) / 2
        ctx.new_path()
        ctx.move_to(x0, y0)
        ctx.curve_to(x0 + (xm - x0) * 0.5, y0 + sag * 1.3, xm + (x1 - xm) * 0.5, y0 + sag * 1.3, x1, y0)
        ctx.set_source_rgba(*rgb(GOLD_D, 0.55))
        ctx.set_line_width(2)
        ctx.stroke()
    for i in range(n):
        k = 0 if i < n // 2 else 1
        x0, x1 = (left, W_ / 2) if k == 0 else (W_ / 2, right)
        u = (i - k * (n // 2)) / max(1, (n // 2 - (1 if k else 0)))
        u = clamp(u)
        # cubic bezier sample
        xm = (x0 + x1) / 2
        p0 = (x0, y0); p1 = (x0 + (xm - x0) * 0.5, y0 + sag * 1.3); p2 = (xm + (x1 - xm) * 0.5, y0 + sag * 1.3); p3 = (x1, y0)
        mt = 1 - u
        x = mt**3 * p0[0] + 3 * mt**2 * u * p1[0] + 3 * mt * u**2 * p2[0] + u**3 * p3[0]
        y = mt**3 * p0[1] + 3 * mt**2 * u * p1[1] + 3 * mt * u**2 * p2[1] + u**3 * p3[1]
        y += 2 * math.sin(t * 1.7 + i * 0.9)
        if i % 2 == 0:
            leaf(ctx, x - 6, y - 2, 12, 1.9 + 0.3 * math.sin(t * 1.5 + i), GREEN, 0.85)
            leaf(ctx, x + 4, y - 2, 12, 1.1 - 0.3 * math.sin(t * 1.5 + i), (0.28, 0.66, 0.34), 0.85)
        col = SAFFRON if i % 2 == 0 else (0.99, 0.63, 0.12)
        marigold_flower(ctx, x, y + 6 + 3 * (i % 2), 9.2, col, 0.98)


def draw_corner_diyas(ctx, t):
    diya(ctx, 47, 716, 0.78, t, 0.98, True)
    diya(ctx, STAGE_W - 47, 716, 0.78, t + 1.3, 0.98, True)


def draw_particles(ctx, t, seed=11, n=18):
    rng = np.random.RandomState(seed)
    for i in range(n):
        bx = rng.uniform(40, STAGE_W - 40)
        by = rng.uniform(70, STAGE_H - 70)
        sp = rng.uniform(6, 22)
        ph = rng.uniform(0, 6.28)
        y = (by - (t * sp + ph * 20) % (STAGE_H - 100) + STAGE_H) % (STAGE_H - 100) + 60
        x = bx + 16 * math.sin(t * 0.9 + ph)
        tw = 0.35 + 0.55 * abs(math.sin(t * 1.8 + ph * 2.1))
        if i % 5 == 0:
            leaf(ctx, x, y, 9, ph + t * 0.8, (0.98, 0.55, 0.18), 0.55 * tw)
        else:
            star4(ctx, x, y, 4.2 + 2.2 * math.sin(ph) ** 2, GOLD_L, 0.55 * tw, rot=t * 0.4 + ph)


def pill(ctx, cx, cy, w, h, fill=MAROON, border=GOLD, alpha=1.0, lw=2.0):
    if alpha <= 0.003:
        return
    fill_rr(ctx, cx - w / 2, cy - h / 2, w, h, h / 2, fill, alpha * 0.94)
    stroke_rr(ctx, cx - w / 2, cy - h / 2, w, h, h / 2, border, alpha * 0.88, lw)


def rangoli(ctx, cx, cy, r, rot=0.0, alpha=1.0, color=GOLD):
    if alpha <= 0.003:
        return
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(rot)
    for k, rr_ in enumerate([r, r * 0.78, r * 0.52]):
        ctx.new_path()
        ctx.arc(0, 0, rr_, 0, 2 * math.pi)
        ctx.set_source_rgba(*rgb(color, alpha * (0.42 - k * 0.06)))
        ctx.set_line_width(2.0)
        ctx.stroke()
    n = 16
    for i in range(n):
        a = i * 2 * math.pi / n
        ctx.save()
        ctx.rotate(a)
        ctx.new_path()
        ctx.move_to(r * 0.52, 0)
        ctx.curve_to(r * 0.68, -r * 0.12, r * 0.95, -r * 0.08, r, 0)
        ctx.curve_to(r * 0.95, r * 0.08, r * 0.68, r * 0.12, r * 0.52, 0)
        ctx.close_path()
        ctx.set_source_rgba(*rgb(color, alpha * 0.28))
        ctx.fill()
        ctx.new_path()
        ctx.arc(r * 1.04, 0, max(1.6, r * 0.035), 0, 2 * math.pi)
        ctx.set_source_rgba(*rgb(color, alpha * 0.55))
        ctx.fill()
        ctx.restore()
    ctx.restore()


# ---------------------------------------------------------------- scene draw functions
def scene0_calendar(ctx, t, dur):
    """Date: 10 January 2027, calendar + marigolds."""
    a_in = ease_out(t / 0.55)
    ctx.push_group()
    glow(ctx, 420, 360, 360, SAFFRON, 0.20)
    # backdrop dotted ring
    ctx.save()
    ctx.translate(420, 390)
    ctx.rotate(t * 0.12)
    ctx.set_dash([5, 13])
    ctx.new_path()
    ctx.arc(0, 0, 262, 0, 2 * math.pi)
    ctx.set_source_rgba(*rgb(GOLD, 0.40))
    ctx.set_line_width(3)
    ctx.stroke()
    ctx.restore()
    # drifting sparkles behind
    rng = np.random.RandomState(3)
    for i in range(16):
        ang = rng.uniform(0, 6.28) + t * (0.15 + 0.08 * (i % 3))
        rad = rng.uniform(230, 330)
        x, y = 420 + math.cos(ang) * rad, 390 + math.sin(ang) * rad * 0.82
        star4(ctx, x, y, 5 + 3 * (i % 2), GOLD_L, 0.45 + 0.35 * abs(math.sin(t * 2 + i)), rot=ang)

    # left/right festive diyas
    diya(ctx, 112, 548, 0.92, t + 0.4, 0.98, True)
    diya(ctx, 728, 548, 0.92, t + 1.9, 0.98, True)

    # calendar card entrance
    pop = back_out(t / 0.65)
    rot = -0.035 + 0.012 * math.sin(t * 1.1)
    ctx.save()
    ctx.translate(420, 392)
    ctx.rotate(rot)
    ctx.scale(max(0.05, 0.78 + 0.22 * pop), max(0.05, 0.78 + 0.22 * pop))
    # shadow
    fill_rr(ctx, -216, -180, 432, 400, 28, (0, 0, 0), 0.42)
    # body
    fill_rr(ctx, -210, -190, 420, 390, 28, (1.0, 0.975, 0.90), 0.99)
    stroke_rr(ctx, -210, -190, 420, 390, 28, GOLD, 0.9, 3)
    # header band
    rr(ctx, -210, -190, 420, 98, 28)
    ctx.set_source(lin(-210, -190, 210, -90, [(0, MAROON2, 1), (1, (0.30, 0.04, 0.10), 1)]))
    ctx.fill()
    # binder rings
    for rx in (-112, 112):
        fill_rr(ctx, rx - 11, -208, 22, 44, 11, INK, 0.85)
        fill_rr(ctx, rx - 7, -203, 14, 32, 7, GOLD, 0.95)
    draw_patch(ctx, "জানুয়ারি ২০২৭", 31, 0, -137, fill=GOLD_L, font="sans", alpha=0.98)
    # big date
    draw_patch(ctx, "১০", 142, 0, -18, fill=MAROON2, font="serif", alpha=0.99, scale=1.0, stroke=None)
    # underline flourish
    ctx.new_path()
    ctx.move_to(-150, 68)
    ctx.curve_to(-80, 80, 80, 80, 150, 68)
    ctx.set_source_rgba(*rgb(SAFFRON, 0.85))
    ctx.set_line_width(4)
    ctx.stroke()
    draw_patch(ctx, "জানুয়ারি", 48, 0, 114, fill=INK, font="sans", alpha=0.95)
    fill_rr(ctx, -118, 152, 236, 44, 22, (0.93, 0.45, 0.12), 0.95)
    draw_patch(ctx, "রবিবার  |  ২০২৭", 24, 0, 174, fill=(1, 0.97, 0.88), font="sans", alpha=0.98)
    ctx.restore()

    # side tags popping in
    p2 = ease_out((t - 0.55) / 0.5)
    if p2 > 0:
        ctx.save()
        ctx.translate(168, 236)
        ctx.rotate(-0.12)
        ctx.scale(0.8 + 0.2 * p2, 0.8 + 0.2 * p2)
        pill(ctx, 0, 0, 152, 48, MAROON, GOLD, p2, 2)
        draw_patch(ctx, "আগামী", 27, 0, 0, fill=GOLD_L, alpha=p2)
        ctx.restore()
        ctx.save()
        ctx.translate(678, 566)
        ctx.rotate(0.09)
        ctx.scale(0.8 + 0.2 * p2, 0.8 + 0.2 * p2)
        pill(ctx, 0, 0, 242, 56, (0.97, 0.55, 0.16), MAROON, p2, 2)
        draw_patch(ctx, "চমৎকার সেমিনার", 28, 0, 0, fill=MAROON, alpha=p2)
        ctx.restore()
    # top-left kicker
    pill(ctx, 154, 78, 240, 46, MAROON, GOLD, a_in, 2)
    draw_patch(ctx, "আসছে সেমিনার", 26, 154, 78, fill=GOLD_L, alpha=a_in)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a_in)
    return


def scene1_title(ctx, t, dur):
    a = ease_out(t / 0.5)
    ctx.push_group()
    glow(ctx, 420, 340, 320, SAFFRON, 0.24)
    # rangoli behind
    rangoli(ctx, 420, 368, 236, rot=t * 0.1, alpha=0.55, color=GOLD)
    # title
    sc = 0.84 + 0.16 * back_out(t / 0.75)
    # glow + shadow copies
    draw_patch(ctx, "যম-যাত্রা", 112, 420, 365, fill=(1.0, 0.45, 0.12), font="serif", alpha=0.55 * a, scale=sc, blur=14)
    draw_patch(ctx, "যম-যাত্রা", 112, 420, 365, fill=(0, 0, 0), font="serif", alpha=0.55 * a, scale=sc, pad=10)
    draw_patch(ctx, "যম-যাত্রা", 112, 420, 355, fill=GOLD_L, font="serif", alpha=a, scale=sc,
               grad=(GOLD_L, SAFFRON), stroke=MAROON, stroke_w=0)
    # shimmer sweep
    sw = (t % 2.6) / 2.6
    if 0.12 < sw < 0.72:
        sx = lerp(180, 660, (sw - 0.12) / 0.6)
        ctx.save()
        ctx.set_source(lin(sx - 30, 280, sx + 30, 440, [(0, GOLD_L, 0.0), (0.5, (1, 1, 0.9), 0.35), (1, GOLD_L, 0.0)]))
        ctx.new_path()
        ctx.move_to(sx, 290); ctx.line_to(sx + 26, 290); ctx.line_to(sx + 78, 430); ctx.line_to(sx + 52, 430); ctx.close_path()
        ctx.fill()
        ctx.restore()
    # subtitle
    p2 = ease_out((t - 0.45) / 0.4)
    draw_patch(ctx, "একটি চমৎকার সেমিনার", 33, 420, 484, fill=CREAM, alpha=0.95 * p2)
    ctx.set_source_rgba(*rgb(GOLD, 0.7 * p2))
    ctx.set_line_width(2.5)
    ctx.new_path(); ctx.move_to(250, 516); ctx.line_to(590, 516); ctx.stroke()
    star4(ctx, 420, 516, 9, GOLD_L, p2, rot=0.78)
    # two big diyas
    diya(ctx, 118, 594, 1.15, t + 0.3, 0.98 * ease_out((t - 0.2) / 0.4), True)
    diya(ctx, 722, 594, 1.15, t + 1.7, 0.98 * ease_out((t - 0.35) / 0.4), True)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)


def scene2_question(ctx, t, dur):
    a = ease_out(t / 0.5)
    ctx.push_group()
    glow(ctx, 420, 355, 290, (0.98, 0.62, 0.2), 0.22)
    # dashed orbit ellipse
    ctx.save()
    ctx.translate(420, 350)
    ctx.rotate(-0.16 + 0.04 * math.sin(t * 0.7))
    ctx.set_dash([14, 12])
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.new_path(); ctx.save(); ctx.scale(1, 0.62); ctx.arc(0, 0, 286, 0, 2 * math.pi); ctx.restore()
    ctx.set_source_rgba(*rgb(GOLD, 0.55)); ctx.set_line_width(2.5); ctx.stroke()
    ctx.restore()
    # big glowing question mark
    sc = 0.55 + 0.45 * back_out(t / 0.7)
    draw_patch(ctx, "?", 236, 420, 346, fill=SAFFRON, font="en", alpha=0.6, scale=sc, blur=14)
    draw_patch(ctx, "?", 236, 420, 350, fill=(0, 0, 0), font="en", alpha=0.45, scale=sc)
    draw_patch(ctx, "?", 236, 420, 344, fill=GOLD_L, font="en", alpha=1.0, scale=sc, grad=(GOLD_L, SAFFRON), stroke=MAROON2, stroke_w=5)
    # orbiting chips
    labels = ["কী হয়?", "কী গতি?", "কোথায় যায়?"]
    for k, lab in enumerate(labels):
        ang = t * 0.95 + k * 2 * math.pi / 3 - 0.6
        x = 420 + math.cos(ang) * 294
        y = 350 + math.sin(ang) * 172 - 6
        depth = 0.85 + 0.15 * math.sin(ang)
        p = patch(lab, 28, fill=CREAM)
        w = max(164, p.get_width() + 26)
        ctx.save(); ctx.translate(x, y); ctx.scale(depth, depth)
        pill(ctx, 0, 0, w, 52, MAROON2, GOLD, 0.96 * a, 2.2)
        draw_patch(ctx, lab, 28, 0, 0, fill=CREAM, alpha=0.98 * a)
        ctx.restore()
    # bottom strip label
    p2 = ease_out((t - 0.35) / 0.5)
    fill_rr(ctx, 156, 614, 528, 54, 27, (0.15, 0.03, 0.08), 0.72 * p2)
    stroke_rr(ctx, 156, 614, 528, 54, 27, GOLD, 0.55 * p2, 1.8)
    draw_patch(ctx, "মৃত্যুর পরে আমাদের কী হয়?", 30, 420, 641, fill=GOLD_L, alpha=p2)
    # floating mini "?" particles
    for k in range(6):
        ang = k * 1.7 + t * 0.4
        rad = 215 + 28 * math.sin(t + k)
        draw_patch(ctx, "?", 30 + 10 * (k % 2), 420 + math.cos(ang) * rad, 330 + math.sin(ang) * rad * 0.66,
                   fill=GOLD, font="en", alpha=0.35 + 0.25 * abs(math.sin(t * 1.3 + k)))
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)


def flame_icon(ctx, cx, cy, s=1.0, t=0.0):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    glow(ctx, 0, 0, 105, (1.0, 0.32, 0.12), 0.34)
    for k, (ox, hh, col) in enumerate([(-36, 88, (0.86, 0.16, 0.10)), (34, 98, (0.90, 0.22, 0.10)), (0, 132, (1.0, 0.42, 0.10))]):
        fl = 1 + 0.08 * math.sin(t * 9 + k * 1.9)
        ctx.new_path()
        ctx.move_to(ox - 28, 56)
        ctx.curve_to(ox - 40, 8, ox - 18, -hh * 0.45 * fl, ox + 6 * math.sin(t * 6 + k), -hh * fl)
        ctx.curve_to(ox + 26, -hh * 0.4, ox + 40, 10, ox + 28, 56)
        ctx.curve_to(ox + 10, 70, ox - 10, 70, ox - 28, 56)
        ctx.close_path()
        ctx.set_source(lin(ox, -hh, ox, 60, [(0, col, 0.98), (1, (1.0, 0.75, 0.25), 0.98)]))
        ctx.fill()
    ctx.new_path()
    ctx.move_to(-16, 54); ctx.curve_to(-26, 20, -2, 8, 4, -34); ctx.curve_to(18, 2, 26, 24, 16, 54); ctx.close_path()
    ctx.set_source_rgba(1.0, 0.95, 0.62, 0.95); ctx.fill()
    ctx.restore()


def sun_icon(ctx, cx, cy, r=64, t=0.0):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(1.0, 1.0)
    glow(ctx, 0, 0, r * 2.5, GOLD_L, 0.42)
    ctx.save(); ctx.rotate(t * 0.25)
    for i in range(12):
        a = i * 2 * math.pi / 12
        ctx.new_path(); ctx.move_to(math.cos(a) * r * 1.28, math.sin(a) * r * 1.28)
        ctx.line_to(math.cos(a) * r * (1.62 + 0.10 * math.sin(t * 3 + i)), math.sin(a) * r * (1.62 + 0.10 * math.sin(t * 3 + i)))
        ctx.set_source_rgba(*rgb(GOLD, 0.9)); ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ctx.restore()
    ctx.set_source(radial(-r * 0.25, -r * 0.25, r * 0.1, r, [(0, (1.0, 0.95, 0.62), 1), (0.65, GOLD, 1), (1, SAFFRON, 1)]))
    ctx.arc(0, 0, r, 0, 2 * math.pi); ctx.fill()
    stroke_rr(ctx, -r, -r, 2 * r, 2 * r, r, GOLD_L, 0.6, 2)
    ctx.restore()


def scene3_heaven_hell(ctx, t, dur):
    a = ease_out(t / 0.45)
    ctx.push_group()
    glow(ctx, 420, 360, 360, (0.45, 0.22, 0.72), 0.14)
    # two cards
    cards = [
        ("নরক", 54, "কখন আমরা যাই?", "flame", (0.12, 0.08, 0.26), (0.08, 0.05, 0.16)),
        ("স্বর্গ", 458, "কখনো যাই?", "sun", (0.99, 0.78, 0.35), (0.95, 0.48, 0.18)),
    ]
    for i, (name, x, sub, kind, c1, c2) in enumerate(cards):
        p = ease_out((t - i * 0.12) / 0.55)
        if p <= 0:
            continue
        w, y0, h = 328, 166, 448
        dx = (-36 if i == 0 else 36) * (1 - p)
        ctx.save(); ctx.translate(dx, 0)
        fill_rr(ctx, x, y0 + 12, w, h, 32, (0, 0, 0), 0.42 * p)
        fill_rr(ctx, x, y0, w, h, 32, None, p, pattern=lin(x, y0, x, y0 + h, [(0, c1, 0.97 * p), (1, c2, 0.98 * p)]))
        stroke_rr(ctx, x, y0, w, h, 32, GOLD if i == 1 else (0.72, 0.55, 0.90), 0.75 * p, 2.6)
        cx = x + w / 2
        # header
        draw_patch(ctx, name, 50, cx, y0 + 62, fill=CREAM if i == 0 else MAROON2, alpha=p)
        fill_rr(ctx, x + 40, y0 + 98, w - 80, 3, 1.5, GOLD if i == 1 else (0.70, 0.55, 0.92), 0.65 * p)
        if kind == "flame":
            flame_icon(ctx, cx, y0 + 252, 1.05, t)
        else:
            sun_icon(ctx, cx, y0 + 250, 62, t)
            for j in range(3):
                ox = (j - 1) * 68
                yy = y0 + 304 + 8 * math.sin(t * 1.4 + j * 1.3)
                fill_rr(ctx, cx + ox - 42, yy - 16, 84, 32, 16, (1.0, 0.97, 0.9), 0.55 * p)
        draw_patch(ctx, sub, 25, cx, y0 + h - 44, fill=CREAM if i == 0 else MAROON2, alpha=0.92 * p)
        ctx.restore()
    # central soul orb travelling forks
    p2 = ease_out((t - 0.45) / 0.5)
    if p2 > 0:
        # fork dotted paths
        for side, ex in ((-1, 232), (1, 608)):
            px0, py0 = 420, 250
            px1, py1 = 420 + side * 40, 310
            px2, py2 = ex - side * 12, 342
            px3, py3 = ex, 386
            ctx.save()
            ctx.new_path(); ctx.move_to(px0, py0); ctx.curve_to(px1, py1, px2, py2, px3, py3)
            ctx.set_dash([8, 10], -t * 34)
            ctx.set_source_rgba(*rgb(GOLD, 0.75 * p2)); ctx.set_line_width(3); ctx.stroke()
            ctx.restore()
        # orb path: left for 1.2s then across to right
        cyc = (t * 0.42) % 1.0
        if cyc < 0.42:
            u = cyc / 0.42
            side = -1; ex = 232
        elif cyc < 0.55:
            u = (cyc - 0.42) / 0.13
            side = 0; ex = 420
        else:
            u = (cyc - 0.55) / 0.45
            side = 1; ex = 608
        if side == 0:
            ox, oy = 420, lerp(386, 386, u)
        else:
            # quadratic-ish bezier
            p0 = (420, 250); p1 = (420 + side * 40, 310); p2_ = (ex - side * 12, 342); p3 = (ex, 386)
            mt = 1 - u
            ox = mt**3*p0[0] + 3*mt*mt*u*p1[0] + 3*mt*u*u*p2_[0] + u**3*p3[0]
            oy = mt**3*p0[1] + 3*mt*mt*u*p1[1] + 3*mt*u*u*p2_[1] + u**3*p3[1]
        glow(ctx, ox, oy, 52, GOLD_L, 0.5)
        ctx.set_source_rgba(*rgb((1.0, 0.97, 0.78), 1.0)); ctx.arc(ox, oy, 15, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(*rgb(GOLD, 0.95)); ctx.set_line_width(3); ctx.arc(ox, oy, 21, 0, 2 * math.pi); ctx.stroke()
    # kicker chip
    pill(ctx, 420, 84, 308, 46, MAROON, GOLD, a, 2)
    draw_patch(ctx, "দুই পথ  |  দুই গতি", 26, 420, 84, fill=GOLD_L, alpha=a)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)


def scene4_rituals(ctx, t, dur):
    a = ease_out(t / 0.5)
    ctx.push_group()
    glow(ctx, 420, 350, 330, GOLD, 0.12)
    # two tiles
    tiles = [("পিণ্ডদান", 44, "কেন করা হয়?"), ("শ্রাদ্ধ", 436, "কেন করা হয়?")]
    for i, (title, x, sub) in enumerate(tiles):
        p = ease_out((t - i * 0.1) / 0.5)
        if p <= 0:
            continue
        y0, w, h = 148, 360, 470
        fill_rr(ctx, x, y0 + 12, w, h, 30, (0, 0, 0), 0.38 * p)
        fill_rr(ctx, x, y0, w, h, 30, (0.24, 0.045, 0.085), 0.96 * p)
        stroke_rr(ctx, x, y0, w, h, 30, GOLD, 0.72 * p, 2.4)
        cx = x + w / 2
        draw_patch(ctx, title, 46, cx, y0 + 56, fill=GOLD_L, alpha=p)
        fill_rr(ctx, x + 48, y0 + 92, w - 96, 2.5, 1.2, GOLD, 0.45 * p)
        # plate + icon
        cy = y0 + 248
        glow(ctx, cx, cy, 132, SAFFRON, 0.25 * p)
        ctx.save(); ctx.translate(cx, cy); ctx.scale(max(0.05, p), max(0.05, p))
        if i == 0:
            # brass plate
            ctx.set_source(radial(-18, -18, 6, 112, [(0, (1.0, 0.88, 0.52), 1), (0.65, (0.86, 0.55, 0.16), 1), (1, (0.58, 0.30, 0.08), 1)]))
            ctx.arc(0, 0, 104, 0, 2 * math.pi); ctx.fill()
            ctx.set_source_rgba(*rgb(GOLD_D, 0.8)); ctx.set_line_width(4); ctx.arc(0, 0, 88, 0, 2 * math.pi); ctx.stroke()
            ctx.set_source_rgba(*rgb((0.97, 0.94, 0.82), 0.95))
            ctx.save(); ctx.scale(1, 0.82); ctx.arc(0, 4, 68, 0, 2 * math.pi); ctx.fill(); ctx.restore()
            # three pinda balls popping in
            for k, (ox, oy) in enumerate([(-30, -8), (28, -6), (-2, 22)]):
                pt = back_out((t - 0.45 - k * 0.26) / 0.4)
                if pt <= 0:
                    continue
                rr_ = 24 * pt
                ctx.set_source(radial(ox - 7, oy - 9, 2, rr_, [(0, (1, 0.9, 0.62), 1), (1, (0.82, 0.55, 0.20), 1)]))
                ctx.arc(ox, oy, rr_, 0, 2 * math.pi); ctx.fill()
            # steam
            for k in range(2):
                ctx.new_path()
                x0 = -18 + k * 36
                ctx.move_to(x0, -34)
                for j in range(1, 8):
                    yy = -34 - j * 9
                    xx = x0 + 8 * math.sin(t * 2.6 + j * 0.9 + k * 1.7)
                    ctx.line_to(xx, yy)
                ctx.set_source_rgba(1, 0.96, 0.86, 0.45); ctx.set_line_width(3); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        else:
            # banana leaf plate
            ctx.set_source(lin(-130, -70, 130, 80, [(0, (0.24, 0.62, 0.28), 1), (1, (0.12, 0.42, 0.20), 1)]))
            ctx.save(); ctx.rotate(-0.12)
            ctx.new_path(); ctx.move_to(-138, 0); ctx.curve_to(-80, -88, 84, -80, 138, 12); ctx.curve_to(80, 92, -84, 76, -138, 0); ctx.close_path(); ctx.fill()
            ctx.set_source_rgba(*rgb((0.72, 0.88, 0.52), 0.55)); ctx.set_line_width(2)
            ctx.move_to(-130, 4); ctx.line_to(130, 2); ctx.stroke()
            ctx.restore()
            # rice mound
            ctx.set_source_rgba(1.0, 0.97, 0.86, 0.98); ctx.save(); ctx.scale(1, 0.72); ctx.arc(-38, 16, 52, 0, 2 * math.pi); ctx.fill(); ctx.restore()
            # laddu
            for k, (ox, oy) in enumerate([(42, -8), (76, 12)]):
                ctx.set_source(radial(ox - 7, oy - 8, 2, 26, [(0, (1.0, 0.74, 0.28), 1), (1, (0.70, 0.30, 0.06), 1)]))
                ctx.arc(ox, oy, 26, 0, 2 * math.pi); ctx.fill()
            # diya on plate
            diya(ctx, -4, 66, 0.44, t + 0.6, 1.0, True)
            # steam
            for k in range(2):
                ctx.new_path(); x0 = -54 + k * 60; ctx.move_to(x0, -42)
                for j in range(1, 7):
                    ctx.line_to(x0 + 8 * math.sin(t * 2.4 + j + k * 1.4), -42 - j * 9)
                ctx.set_source_rgba(1, 0.96, 0.86, 0.42); ctx.set_line_width(3); ctx.stroke()
        ctx.restore()
        # question tag
        p3 = ease_out((t - 0.6 - i * 0.15) / 0.45)
        if p3 > 0:
            pill(ctx, cx, y0 + h - 66, 252, 50, (0.51, 0.07, 0.11), GOLD, 0.95 * p3, 2)
            draw_patch(ctx, sub, 26, cx, y0 + h - 66, fill=CREAM, alpha=p3)
        # big "?" corner
        draw_patch(ctx, "?", 52, x + w - 40, y0 + 48, fill=SAFFRON, font="en", alpha=0.85 * p, rot=0.18)
    # kicker
    pill(ctx, 420, 84, 356, 46, MAROON, GOLD, a, 2)
    draw_patch(ctx, "পিতৃলোকী পিণ্ডদান  |  শ্রাদ্ধ", 25, 420, 84, fill=GOLD_L, alpha=a, max_w=320)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)


def scene5_cycle(ctx, t, dur):
    a = ease_out(t / 0.5)
    ctx.push_group()
    glow(ctx, 420, 392, 300, TEAL, 0.16)
    cx, cy, R = 420, 392, 192
    # rings
    for rr_, al in ((R + 58, 0.25), (R, 0.55), (R - 36, 0.22)):
        ctx.new_path(); ctx.arc(cx, cy, rr_, 0, 2 * math.pi)
        ctx.set_source_rgba(*rgb(GOLD, al)); ctx.set_line_width(2.4); ctx.stroke()
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(t * 0.25)
    ctx.set_dash([10, 14]); ctx.new_path(); ctx.arc(0, 0, R + 76, 0, 2 * math.pi)
    ctx.set_source_rgba(*rgb(GOLD, 0.45)); ctx.set_line_width(2); ctx.stroke(); ctx.restore()
    # rotating arrow arcs
    for k in range(3):
        a0 = k * 2 * math.pi / 3 + 0.35 + t * 0.3
        a1 = a0 + 1.2
        ctx.new_path(); ctx.arc(cx, cy, R, a0, a1)
        ctx.set_source_rgba(*rgb(GOLD, 0.82)); ctx.set_line_width(7); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        # arrow head at a1
        hx, hy = cx + math.cos(a1) * R, cy + math.sin(a1) * R
        tang = a1 + math.pi / 2
        ctx.save(); ctx.translate(hx, hy); ctx.rotate(tang)
        ctx.new_path(); ctx.move_to(18, 0); ctx.line_to(-8, -13); ctx.line_to(-8, 13); ctx.close_path()
        ctx.set_source_rgba(*rgb(GOLD, 0.95)); ctx.fill(); ctx.restore()
    # nodes
    nodes = [("জন্ম", "flower", -math.pi / 2, GREEN), ("জীবন", "diya", math.pi / 6, SAFFRON), ("মৃত্যু", "leaf", 5 * math.pi / 6, TEAL)]
    for name, kind, ang, col in nodes:
        x, y = cx + math.cos(ang) * R, cy + math.sin(ang) * R
        glow(ctx, x, y, 70, col, 0.24)
        fill_rr(ctx, x - 46, y - 46, 92, 92, 46, (0.16, 0.04, 0.09), 0.97)
        stroke_rr(ctx, x - 46, y - 46, 92, 92, 46, GOLD, 0.9, 3)
        if kind == "flower":
            marigold_flower(ctx, x, y, 24, (0.98, 0.62, 0.16))
        elif kind == "diya":
            diya(ctx, x, y + 16, 0.42, t, 1.0, True)
        else:
            leaf(ctx, x - 20, y + 4, 44, -0.35 + 0.1 * math.sin(t * 2), TEAL, 0.95)
            leaf(ctx, x + 2, y - 4, 34, 2.7 - 0.1 * math.sin(t * 2), (0.35, 0.72, 0.70), 0.9)
        # label chip below/outside node
        lx = x + (0 if abs(x - cx) < 30 else (58 if x > cx else -58))
        ly = y + (62 if y > cy else -62 if abs(x - cx) < 30 else 4)
        if abs(x - cx) < 30:
            lx = x
        pill(ctx, lx, ly, 108, 40, MAROON2, GOLD, 0.94, 1.8)
        draw_patch(ctx, name, 25, lx, ly, fill=CREAM, alpha=0.98)
    # travelling soul orb
    oang = t * 1.25 - math.pi / 2
    ox, oy = cx + math.cos(oang) * R, cy + math.sin(oang) * R
    glow(ctx, ox, oy, 40, GOLD_L, 0.55)
    ctx.set_source_rgba(1, 0.97, 0.8, 1); ctx.arc(ox, oy, 10, 0, 2 * math.pi); ctx.fill()
    # center text
    draw_patch(ctx, "পুনর্জন্ম?", 46, cx, cy - 14, fill=GOLD_L, alpha=0.98)
    draw_patch(ctx, "কত দিন পরে?", 31, cx, cy + 34, fill=CREAM, alpha=0.9)
    pill(ctx, 420, 84, 314, 46, MAROON, GOLD, a, 2)
    draw_patch(ctx, "পুনরায় জন্মগ্রহণের চক্র", 25, 420, 84, fill=GOLD_L, alpha=a)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)


def open_book(ctx, cx, cy, s=1.0, t=0.0):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    # shadow
    fill_rr(ctx, -190, -82, 392, 178, 18, (0, 0, 0), 0.38)
    # pages
    for side in (-1, 1):
        ctx.new_path()
        ctx.move_to(0, -40)
        ctx.curve_to(side * 70, -72, side * 160, -56, side * 192, -30)
        ctx.line_to(side * 192, 86)
        ctx.curve_to(side * 150, 66, side * 70, 62, 0, 98)
        ctx.close_path()
        ctx.set_source(lin(0, -60, side * 190, 90, [(0, (1, 0.98, 0.92), 1), (1, (0.93, 0.82, 0.64), 1)]))
        ctx.fill()
        ctx.set_source_rgba(*rgb(GOLD_D, 0.55)); ctx.set_line_width(3); ctx.stroke()
        # text lines
        for j in range(4):
            yy = -6 + j * 18
            ctx.new_path(); ctx.move_to(side * 38, yy); ctx.line_to(side * 148, yy - 4)
            ctx.set_source_rgba(0.35, 0.20, 0.12, 0.35); ctx.set_line_width(4); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    # spine
    ctx.new_path(); ctx.move_to(0, -40); ctx.line_to(0, 98)
    ctx.set_source_rgba(*rgb(GOLD_D, 0.9)); ctx.set_line_width(5); ctx.stroke()
    # small diya flame above book
    diya(ctx, 0, -54, 0.46, t, 1.0, True)
    ctx.restore()


def scene6_answers(ctx, t, dur):
    a = ease_out(t / 0.45)
    ctx.push_group()
    glow(ctx, 420, 350, 320, GOLD, 0.18)
    # rays behind book
    p_rays = ease_out((t - 0.9) / 0.8)
    if p_rays > 0:
        ctx.save(); ctx.translate(420, 420); ctx.rotate(t * 0.12)
        for i in range(18):
            ang = i * 2 * math.pi / 18
            r0, r1 = 170, 170 + (108 if i % 2 == 0 else 72) * p_rays
            ctx.new_path(); ctx.move_to(math.cos(ang) * r0, math.sin(ang) * r0 * 0.8)
            ctx.line_to(math.cos(ang) * r1, math.sin(ang) * r1 * 0.8)
            ctx.set_source_rgba(*rgb(GOLD, 0.26 * p_rays)); ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        ctx.restore()
    # converging question bubbles
    labels = ["?", "কেন?", "কখন?", "কী হয়?", "?", "কত দিন?", "কোথায়?", "কেন?", "?", "কী গতি?"]
    conv = ease_io((t - 0.25) / 2.3)
    for i, lab in enumerate(labels):
        ang = i * 2 * math.pi / len(labels) + 0.35
        r0 = 340 + 34 * math.sin(i * 1.7)
        r = lerp(r0, 120, conv)
        x = 420 + math.cos(ang + t * 0.35) * r
        y = 400 + math.sin(ang + t * 0.35) * r * 0.78
        al = (1 - max(0, conv - 0.82) / 0.18) * a
        sc = 1.0 - 0.22 * conv
        pt = patch(lab, 27, fill=CREAM)
        w = pt.get_width() + 28
        if al > 0.01:
            ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc)
            pill(ctx, 0, 0, w, 46, MAROON2, GOLD, 0.94 * al, 1.8)
            draw_patch(ctx, lab, 27, 0, 0, fill=CREAM, alpha=0.98 * al)
            ctx.restore()
    # book rising in center
    p_book = back_out((t - 0.75) / 0.65)
    if p_book > 0:
        glow(ctx, 420, 470, 220, SAFFRON, 0.15 * p_book)
        open_book(ctx, 440, 470, (0.72 + 0.28 * p_book) * 0.95, t)
    # check badge pops after 1.9s
    p_chk = back_out((t - 1.85) / 0.45)
    if p_chk > 0:
        bx, by = 640, 300
        ctx.save(); ctx.translate(bx, by); ctx.scale(p_chk, p_chk)
        glow(ctx, 0, 0, 86, GREEN, 0.35)
        ctx.set_source_rgba(*rgb((0.16, 0.63, 0.40), 1)); ctx.arc(0, 0, 42, 0, 2 * math.pi); ctx.fill()
        stroke_rr(ctx, -42, -42, 84, 84, 42, GOLD_L, 0.95, 3)
        ctx.set_source_rgba(1, 0.98, 0.9, 1); ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.new_path(); ctx.move_to(-19, 2); ctx.line_to(-5, 16); ctx.line_to(22, -14); ctx.stroke()
        ctx.restore()
    # bottom ribbon
    p_rib = ease_out((t - 1.6) / 0.5)
    if p_rib > 0:
        pill(ctx, 420, 642, 372, 54, MAROON2, GOLD, 0.96 * p_rib, 2)
        draw_patch(ctx, "অজস্র প্রশ্নের উত্তর পাবেন", 28, 420, 642, fill=GOLD_L, alpha=p_rib, max_w=330)
    pill(ctx, 420, 84, 286, 46, MAROON, GOLD, a, 2)
    draw_patch(ctx, "প্রশ্নের উত্তর  |  এই সেমিনারে", 24, 420, 84, fill=GOLD_L, alpha=a, max_w=255)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)


def scene7_path(ctx, t, dur):
    a = ease_out(t / 0.5)
    ctx.push_group()
    # sky gradient inside stage (soft sunrise)
    fill_rr(ctx, 26, 56, STAGE_W - 52, 652, 28, None, 0.55 * a,
            pattern=lin(0, 80, 840, 700, [(0, (0.10, 0.05, 0.16), 0.55), (0.6, (0.34, 0.10, 0.14), 0.35), (1, (0.62, 0.26, 0.10), 0.45)]))
    # sun rising
    sun_p = ease_out(t / 2.6)
    sx, sy = 652, lerp(350, 250, sun_p)
    glow(ctx, sx, sy, 190, GOLD_L, 0.34)
    ctx.set_source(radial(sx - 20, sy - 20, 8, 78, [(0, (1, 0.96, 0.7), 1), (0.7, GOLD, 1), (1, SAFFRON, 1)]))
    ctx.arc(sx, sy, 76, 0, 2 * math.pi); ctx.fill()
    # hills
    for col, yy, dx in [((0.12, 0.05, 0.10), 610, 0), ((0.18, 0.06, 0.10), 642, -34)]:
        ctx.new_path(); ctx.move_to(26, 706); ctx.line_to(26, yy)
        ctx.curve_to(180, yy - 90 + dx, 310, yy - 28, 430, yy - 46)
        ctx.curve_to(560, yy - 68, 700, yy - 112, 814, yy - 44)
        ctx.line_to(814, 706); ctx.close_path(); ctx.set_source_rgba(*rgb(col, 0.92 * a)); ctx.fill()
    # old dull path (fades)
    old_a = (1 - smooth((t - 0.7) / 1.6)) * a
    if old_a > 0.01:
        ctx.new_path(); ctx.move_to(92, 642)
        ctx.curve_to(200, 560, 336, 590, 360, 476)
        ctx.curve_to(380, 390, 268, 372, 248, 438)
        ctx.set_source_rgba(0.62, 0.60, 0.66, 0.7 * old_a); ctx.set_line_width(18); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        ctx.new_path(); ctx.move_to(348, 424); ctx.line_to(254, 400); ctx.line_to(276, 480); ctx.close_path()
        ctx.set_source_rgba(0.62, 0.60, 0.66, 0.8 * old_a); ctx.fill()
    # new golden path: draw progressive + glow
    pth = ease_out((t - 0.35) / 2.1)
    if pth > 0:
        pts = [(92, 642), (190, 556), (300, 522), (408, 454), (522, 368), (628, 316), (708, 248)]
        # sample cubic smooth path via catmull-ish simple polyline with curves: use bezier segments
        def bez(u):
            # two cubic segments
            if u < 0.5:
                v = u / 0.5
                p0, p1, p2, p3 = pts[0], pts[1], pts[2], pts[3]
            else:
                v = (u - 0.5) / 0.5
                p0, p1, p2, p3 = pts[3], pts[4], pts[5], pts[6]
            mt = 1 - v
            return (mt**3*p0[0] + 3*mt*mt*v*p1[0] + 3*mt*v*v*p2[0] + v**3*p3[0],
                    mt**3*p0[1] + 3*mt*mt*v*p1[1] + 3*mt*v*v*p2[1] + v**3*p3[1])
        # glow wide
        ctx.new_path()
        n = 40
        for j in range(int(n * pth) + 1):
            x, y = bez(j / n)
            if j == 0: ctx.move_to(x, y)
            else: ctx.line_to(x, y)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_source_rgba(*rgb(SAFFRON, 0.32)); ctx.set_line_width(34); ctx.stroke_preserve()
        ctx.set_source(lin(92, 642, 708, 248, [(0, GOLD_D, 0.95), (0.55, GOLD, 1), (1, GOLD_L, 1)])); ctx.set_line_width(16); ctx.stroke()
        ctx.set_dash([3, 17], -t * 48); ctx.set_source_rgba(1, 0.98, 0.86, 0.8); ctx.set_line_width(3.5); ctx.stroke()
        # arrow at current tip
        u_tip = pth
        x1, y1 = bez(u_tip); x0, y0 = bez(max(0, u_tip - 0.02))
        ang = math.atan2(y1 - y0, x1 - x0)
        ctx.save(); ctx.translate(x1, y1); ctx.rotate(ang)
        ctx.new_path(); ctx.move_to(34, 0); ctx.line_to(-12, -22); ctx.line_to(-12, 22); ctx.close_path()
        ctx.set_source_rgba(*rgb(GOLD_L, 0.98)); ctx.fill(); ctx.restore()
    # travelling orb along path
    if t > 0.5:
        u = ((t - 0.5) * 0.34) % 1.0
        if u < 0.5:
            v = u / 0.5; p0, p1, p2, p3 = [(92, 642), (190, 556), (300, 522), (408, 454)][0:4]
            # use same bez helper logic
        # recompute bez
        def bez2(u):
            if u < 0.5:
                v = u / 0.5; p0, p1, p2, p3 = (92, 642), (190, 556), (300, 522), (408, 454)
            else:
                v = (u - 0.5) / 0.5; p0, p1, p2, p3 = (408, 454), (522, 368), (628, 316), (708, 248)
            mt = 1 - v
            return (mt**3*p0[0] + 3*mt*mt*v*p1[0] + 3*mt*v*v*p2[0] + v**3*p3[0],
                    mt**3*p0[1] + 3*mt*mt*v*p1[1] + 3*mt*v*v*p2[1] + v**3*p3[1])
        ox, oy = bez2(u)
        glow(ctx, ox, oy, 44, GOLD_L, 0.55)
        ctx.set_source_rgba(1, 0.98, 0.82, 1); ctx.arc(ox, oy, 12, 0, 2 * math.pi); ctx.fill()
    # labels
    p2 = ease_out((t - 0.6) / 0.5)
    pill(ctx, 420, 84, 296, 46, MAROON, GOLD, a, 2)
    draw_patch(ctx, "জীবনের গতিপথ", 25, 420, 84, fill=GOLD_L, alpha=a)
    pill(ctx, 566, 624, 326, 56, (0.99, 0.58, 0.16), MAROON2, 0.97 * p2, 2.2)
    draw_patch(ctx, "পাল্টে যাবে", 34, 566, 624, fill=MAROON, alpha=p2)
    pill(ctx, 186, 590, 196, 44, (0.16, 0.14, 0.22), (0.7, 0.7, 0.78), 0.9 * (1 - smooth((t - 0.9) / 1.0)), 1.6)
    draw_patch(ctx, "পুরনো পথ", 23, 186, 590, fill=(0.92, 0.92, 0.96), alpha=0.85 * (1 - smooth((t - 0.9) / 1.0)))
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)


def cursor_arrow(ctx, x, y, s=1.0, alpha=1.0):
    if alpha <= 0.003:
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.new_path()
    ctx.move_to(0, 0); ctx.line_to(0, 52); ctx.line_to(14, 39); ctx.line_to(25, 62); ctx.line_to(37, 56); ctx.line_to(26, 34); ctx.line_to(45, 33); ctx.close_path()
    ctx.set_source_rgba(0, 0, 0, 0.5 * alpha); ctx.set_line_width(9); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke_preserve()
    ctx.set_source_rgba(*rgb(CREAM, alpha)); ctx.fill_preserve()
    ctx.set_source_rgba(*rgb(MAROON2, alpha)); ctx.set_line_width(3); ctx.stroke()
    ctx.restore()


def scene8_register(ctx, t, dur):
    a = ease_out(t / 0.5)
    ctx.push_group()
    glow(ctx, 420, 360, 320, TEAL, 0.16)
    # description box panel
    px, py, pw, ph = 118, 132, 604, 492
    fill_rr(ctx, px, py + 12, pw, ph, 24, (0, 0, 0), 0.4 * a)
    fill_rr(ctx, px, py, pw, ph, 24, (0.98, 0.96, 0.91), 0.98 * a)
    stroke_rr(ctx, px, py, pw, ph, 24, GOLD, 0.8 * a, 2.6)
    # title bar
    rr(ctx, px, py, pw, 70, 24); ctx.set_source(lin(px, py, px + pw, py + 70, [(0, (0.20, 0.05, 0.10), 0.98 * a), (1, (0.42, 0.08, 0.14), 0.98 * a)])); ctx.fill()
    fill_rr(ctx, px, py + 46, pw, 24, 0, (0.20, 0.05, 0.10), 0.98 * a)
    draw_patch(ctx, "ডেস্ক্রিপশন বক্স", 31, px + 34, py + 35, fill=GOLD_L, alpha=a)
    # window dots
    for j, col in enumerate([(0.95, 0.42, 0.34), (0.98, 0.76, 0.30), (0.30, 0.72, 0.48)]):
        ctx.set_source_rgba(*rgb(col, 0.95 * a)); ctx.arc(px + pw - 32 - j * 22, py + 35, 7, 0, 2 * math.pi); ctx.fill()
    # fake description lines
    for j, ww in enumerate([430, 510, 360, 470]):
        fill_rr(ctx, px + 36, py + 100 + j * 28, ww, 12, 6, (0.62, 0.57, 0.52), 0.35 * a)
    # link row
    bx, by, bw, bh = px + 44, py + 262, pw - 88, 86
    p_click = smooth((t - 1.9) / 0.3)
    glow(ctx, bx + bw / 2, by + bh / 2, 170, SAFFRON, 0.2 * a + 0.15 * p_click)
    fill_rr(ctx, bx, by + 6, bw, bh, 20, (0, 0, 0), 0.25 * a)
    fill_rr(ctx, bx, by, bw, bh, 20, None, a, pattern=lin(bx, by, bx + bw, by + bh, [(0, (0.99, 0.72, 0.30), 1), (1, (0.93, 0.45, 0.12), 1)]))
    stroke_rr(ctx, bx, by, bw, bh, 20, GOLD_L, 0.9 * a, 2.6)
    # chain link icon
    lx, ly = bx + 44, by + bh / 2
    ctx.save(); ctx.translate(lx, ly); ctx.rotate(-0.7)
    stroke_rr(ctx, -20, -9, 30, 18, 9, MAROON2, 0.95 * a, 5)
    stroke_rr(ctx, -10, -9, 30, 18, 9, MAROON2, 0.95 * a, 5)
    ctx.restore()
    draw_patch(ctx, "রেজিস্ট্রেশন লিংক", 34, bx + bw / 2 + 26, by + bh / 2, fill=MAROON2, alpha=a)
    # click ring
    if p_click > 0 and p_click < 1:
        cx_, cy_ = bx + bw - 118, by + 44
        ctx.set_source_rgba(*rgb(GOLD_L, 0.8 * (1 - p_click))); ctx.set_line_width(5)
        ctx.arc(cx_, cy_, 18 + p_click * 58, 0, 2 * math.pi); ctx.stroke()
    # sub lines after link
    for j, ww in enumerate([380, 300]):
        fill_rr(ctx, px + 36, py + 378 + j * 28, ww, 12, 6, (0.62, 0.57, 0.52), 0.32 * a)
    # cursor path
    cp = ease_io((t - 0.45) / 1.45)
    cxp = lerp(628, bx + bw - 150, cp) + 7 * math.sin(t * 5) * (1 - clamp((t - 1.9) / 0.2))
    cyp = lerp(586, by + 56, cp) - 5 * math.cos(t * 4) * (1 - clamp((t - 1.9) / 0.2))
    cursor_arrow(ctx, cxp, cyp, 1.02, 0.98 * a)
    # click label pop
    p_lab = ease_out((t - 2.0) / 0.35)
    if p_lab > 0:
        pill(ctx, 600, 398, 146, 42, GREEN, GOLD_L, 0.96 * p_lab, 1.8)
        draw_patch(ctx, "ক্লিক করুন", 23, 600, 398, fill=(1, 0.98, 0.9), alpha=p_lab)
    # top label with downward chevrons
    pill(ctx, 420, 84, 292, 46, MAROON, GOLD, a, 2)
    draw_patch(ctx, "নিচে ডেস্ক্রিপশন বক্সে", 24, 420, 84, fill=GOLD_L, alpha=a, max_w=260)
    for j in range(3):
        ph = (t * 1.5 + j * 0.25) % 1.0
        xx, yy = 420, 648 + j * 15 + 8 * ph
        ctx.new_path(); ctx.move_to(xx - 22, yy - 7); ctx.line_to(xx, yy + 8); ctx.line_to(xx + 22, yy - 7)
        ctx.set_source_rgba(*rgb(GOLD_L, 0.65 * (1 - ph) * a)); ctx.set_line_width(6); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)


def coin(ctx, x, y, r, t=0.0, alpha=1.0, label="৳"):
    if alpha <= 0.003:
        return
    glow(ctx, x, y, r * 2.1, GOLD_L, 0.25 * alpha)
    ctx.set_source(radial(x - r * 0.3, y - r * 0.3, r * 0.1, r, [(0, (1, 0.95, 0.62), 1), (0.6, GOLD, 1), (1, GOLD_D, 1)]))
    ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*rgb((0.64, 0.38, 0.08), 0.9 * alpha)); ctx.set_line_width(4); ctx.arc(x, y, r * 0.84, 0, 2 * math.pi); ctx.stroke()
    if label:
        draw_patch(ctx, label, int(r * 1.05), x, y - 2, fill=MAROON2, font="sans", alpha=alpha)


def scene9_fee(ctx, t, dur):
    a = ease_out(t / 0.5)
    ctx.push_group()
    glow(ctx, 420, 360, 360, GOLD, 0.26)
    # burst coins
    for k in range(8):
        ang = k * 2 * math.pi / 8 + 0.3
        p = ease_out((t - 0.25) / 0.9)
        rad = 250 + 50 * (k % 2) + 10 * math.sin(t * 2 + k)
        x = 420 + math.cos(ang) * rad * p
        y = 360 + math.sin(ang) * rad * 0.62 * p
        coin(ctx, x, y, 19 + 5 * (k % 2), t + k, 0.85 * p, "৳" if k % 2 == 0 else "")
    # ticket entrance
    pop = back_out(t / 0.65)
    ctx.save(); ctx.translate(420, 360); ctx.rotate(-0.055 + 0.012 * math.sin(t * 1.3)); ctx.scale(max(0.05, 0.72 + 0.3 * pop), max(0.05, 0.72 + 0.3 * pop))
    fill_rr(ctx, -292, -146, 592, 312, 30, (0, 0, 0), 0.42)
    fill_rr(ctx, -286, -158, 572, 310, 28, None, 1, pattern=lin(-286, -158, 286, 152, [(0, (1.0, 0.93, 0.72), 1), (0.55, (0.98, 0.79, 0.40), 1), (1, (0.91, 0.55, 0.18), 1)]))
    stroke_rr(ctx, -286, -158, 572, 310, 28, MAROON2, 0.9, 4)
    # inner border
    stroke_rr(ctx, -268, -140, 536, 274, 20, (1, 0.98, 0.86), 0.55, 2)
    # left perforation
    ctx.set_dash([9, 9]); ctx.new_path(); ctx.move_to(-108, -142); ctx.line_to(-108, 136)
    ctx.set_source_rgba(*rgb(MAROON2, 0.55)); ctx.set_line_width(3); ctx.stroke(); ctx.set_dash([])
    # left stub text
    draw_patch(ctx, "মাত্র", 42, -196, -84, fill=MAROON2, alpha=0.98)
    draw_patch(ctx, "রেজি.", 26, -196, -24, fill=MAROON2, alpha=0.75)
    # big amount
    draw_patch(ctx, "১৫০", 152, 56, -4, fill=MAROON2, font="serif", alpha=0.99, stroke=(1, 0.98, 0.86), stroke_w=0)
    draw_patch(ctx, "টাকা", 54, 62, 92, fill=MAROON2, alpha=0.98)
    # top band text
    draw_patch(ctx, "রেজিস্ট্রেশন মূল্য", 28, 56, -128, fill=MAROON2, alpha=0.85)
    # shimmer sweep
    sw = (t % 1.9) / 1.9
    if 0.08 < sw < 0.75:
        sx = lerp(-260, 300, (sw - 0.08) / 0.67)
        ctx.save()
        ctx.new_path(); ctx.move_to(sx, -158); ctx.line_to(sx + 44, -158); ctx.line_to(sx + 120, 152); ctx.line_to(sx + 76, 152); ctx.close_path()
        ctx.set_source(lin(sx, -158, sx + 80, 152, [(0, (1, 1, 0.96), 0.0), (0.5, (1, 1, 0.96), 0.55), (1, (1, 1, 0.96), 0.0)]))
        ctx.fill(); ctx.restore()
    ctx.restore()
    # coin stack at bottom-left / right
    for i in range(3):
        coin(ctx, 138, 612 - i * 17, 34, t + i, 0.95, "৳" if i == 2 else "")
    for i in range(2):
        coin(ctx, 712, 612 - i * 17, 34, t + 1.4 + i, 0.95, "৳" if i == 1 else "")
    # sparkles
    rng = np.random.RandomState(8)
    for i in range(12):
        ang = rng.uniform(0, 6.28) + t * 0.5
        rad = rng.uniform(220, 330)
        star4(ctx, 420 + math.cos(ang) * rad, 360 + math.sin(ang) * rad * 0.6, 5 + 2 * (i % 2), GOLD_L, 0.45 + 0.35 * abs(math.sin(t * 2.2 + i)), rot=ang)
    pill(ctx, 420, 84, 292, 46, MAROON, GOLD, a, 2)
    draw_patch(ctx, "রেজিস্ট্রেশন মূল্য", 25, 420, 84, fill=GOLD_L, alpha=a)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)


def scene10_prasad(ctx, t, dur):
    a = ease_out(t / 0.5)
    ctx.push_group()
    glow(ctx, 420, 400, 360, SAFFRON, 0.24)
    # decorative ring
    ctx.save(); ctx.translate(420, 392); ctx.rotate(t * 0.1)
    ctx.set_dash([6, 12]); ctx.new_path(); ctx.arc(0, 0, 285, 0, 2 * math.pi)
    ctx.set_source_rgba(*rgb(GOLD, 0.4)); ctx.set_line_width(3); ctx.stroke(); ctx.restore()
    pop = back_out(t / 0.6)
    ctx.save(); ctx.translate(420, 396); ctx.scale(max(0.05, 0.78 + 0.22 * pop), max(0.05, 0.78 + 0.22 * pop))
    # shadow
    fill_rr(ctx, -232, -170, 488, 424, 80, (0, 0, 0), 0.4)
    # brass thali
    ctx.set_source(radial(-58, -62, 10, 246, [(0, (1.0, 0.89, 0.52), 1), (0.6, (0.86, 0.54, 0.15), 1), (1, (0.52, 0.25, 0.06), 1)]))
    ctx.arc(12, 36, 232, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*rgb(GOLD_D, 0.85)); ctx.set_line_width(6); ctx.arc(12, 36, 204, 0, 2 * math.pi); ctx.stroke()
    ctx.set_source_rgba(*rgb((1.0, 0.95, 0.75), 0.35)); ctx.set_line_width(3); ctx.arc(12, 36, 186, 0, 2 * math.pi); ctx.stroke()
    # banana leaf
    ctx.save(); ctx.translate(12, 36); ctx.rotate(-0.16)
    ctx.set_source(lin(-150, 0, 150, 0, [(0, (0.20, 0.56, 0.24), 1), (1, (0.10, 0.38, 0.17), 1)]))
    ctx.new_path(); ctx.move_to(-172, 0); ctx.curve_to(-90, -112, 96, -108, 172, 8); ctx.curve_to(96, 108, -90, 102, -172, 0); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(0.72, 0.9, 0.55, 0.5); ctx.set_line_width(3); ctx.move_to(-168, 2); ctx.line_to(168, 2); ctx.stroke()
    ctx.restore()
    # rice mound
    ctx.set_source(radial(-40, -30, 8, 90, [(0, (1, 0.99, 0.93), 1), (0.6, (0.97, 0.94, 0.82), 1), (1, (0.83, 0.76, 0.56), 1)]))
    ctx.save(); ctx.translate(-56, 28); ctx.scale(1.18, 0.78); ctx.arc(0, 0, 82, 0, 2 * math.pi); ctx.fill(); ctx.restore()
    # grain texture dots
    rng = np.random.RandomState(4)
    for i in range(26):
        gx, gy = rng.uniform(-130, 10), rng.uniform(-28, 82)
        ctx.set_source_rgba(1, 1, 0.94, 0.85); ctx.arc(gx, gy, 2.8, 0, 2 * math.pi); ctx.fill()
    # puris
    for ox, oy, rr_ in [(88, -42, 50), (130, 22, 48)]:
        ctx.set_source(radial(ox - 12, oy - 12, 4, rr_, [(0, (1.0, 0.84, 0.42), 1), (0.65, (0.93, 0.61, 0.18), 1), (1, (0.65, 0.33, 0.06), 1)]))
        ctx.arc(ox, oy, rr_, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(0.7, 0.35, 0.06, 0.5); ctx.set_line_width(3); ctx.arc(ox, oy, rr_ * 0.72, 0.2, 2.2); ctx.stroke()
    # laddu
    ctx.set_source(radial(24, -58, 5, 40, [(0, (1.0, 0.78, 0.34), 1), (0.7, (0.93, 0.50, 0.12), 1), (1, (0.58, 0.25, 0.05), 1)]))
    ctx.arc(36, -62, 40, 0, 2 * math.pi); ctx.fill()
    # barfi squares
    for j, (ox, oy) in enumerate([(86, 86), (126, 74)]):
        ctx.save(); ctx.translate(ox, oy); ctx.rotate(0.22)
        fill_rr(ctx, -24, -18, 48, 36, 8, (1.0, 0.93, 0.72), 0.98); stroke_rr(ctx, -24, -18, 48, 36, 8, GOLD_D, 0.6, 2)
        ctx.restore()
    # small bowl
    ctx.set_source(radial(-108, 94, 4, 44, [(0, (1.0, 0.88, 0.5), 1), (1, (0.6, 0.3, 0.08), 1)]))
    ctx.arc(-108, 94, 36, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.98, 0.74, 0.22, 0.98); ctx.arc(-108, 94, 26, 0, 2 * math.pi); ctx.fill()
    # steam
    for k in range(4):
        x0 = -110 + k * 66
        ctx.new_path(); ctx.move_to(x0, -46)
        for j in range(1, 10):
            yy = -46 - j * 10
            xx = x0 + 10 * math.sin(t * 2.4 + j * 0.8 + k * 1.6)
            ctx.line_to(xx, yy)
        ctx.set_source_rgba(1, 0.97, 0.88, 0.42); ctx.set_line_width(4); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ctx.restore()
    # labels
    p2 = ease_out((t - 0.5) / 0.45)
    pill(ctx, 420, 84, 270, 46, MAROON, GOLD, a, 2)
    draw_patch(ctx, "দুপুরের প্রসাদ", 25, 420, 84, fill=GOLD_L, alpha=a)
    fill_rr(ctx, 186, 640, 468, 58, 29, (0.51, 0.07, 0.11), 0.95 * p2); stroke_rr(ctx, 186, 640, 468, 58, 29, GOLD, 0.8 * p2, 2.2)
    draw_patch(ctx, "পেট ভরে কৃষ্ণপ্রসাদ", 31, 420, 668, fill=GOLD_L, alpha=p2, max_w=420)
    # sparkles
    for k in range(6):
        star4(ctx, 140 + k * 108, 180 + 26 * math.sin(k * 2.1 + t * 1.4), 7 + (k % 2) * 3, GOLD_L, 0.4 + 0.35 * abs(math.sin(t * 2 + k)))
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)


def scene11_allday(ctx, t, dur):
    a = ease_out(t / 0.5)
    ctx.push_group()
    glow(ctx, 420, 360, 340, (0.97, 0.55, 0.22), 0.18)
    # sun arc across top
    acx, acy, arx, ary = 420, 250, 252, 128
    for k in range(28):
        ang = math.pi + k * math.pi / 27
        x = acx + math.cos(ang) * arx
        y = acy + math.sin(ang) * ary * 2.0
        ctx.set_source_rgba(*rgb(GOLD, 0.28)); ctx.arc(x, y, 4.5, 0, 2 * math.pi); ctx.fill()
    sp = clamp(t / max(0.1, dur) * 0.9 + 0.05)
    sang = math.pi + sp * math.pi
    sx = acx + math.cos(sang) * arx
    sy = acy + math.sin(sang) * ary * 2.0
    glow(ctx, sx, sy, 78, GOLD_L, 0.42)
    ctx.set_source(radial(sx - 8, sy - 8, 2, 38, [(0, (1, 0.97, 0.72), 1), (1, SAFFRON, 1)]))
    ctx.arc(sx, sy, 36, 0, 2 * math.pi); ctx.fill()
    # clock
    ccx, ccy, R = 286, 442, 148
    fill_rr(ctx, ccx - R - 18, ccy - R - 6, 2 * R + 36, 2 * R + 30, R + 12, (0, 0, 0), 0.42)
    ctx.set_source(lin(ccx - R, ccy - R, ccx + R, ccy + R, [(0, (1.0, 0.95, 0.80), 1), (1, (0.91, 0.70, 0.36), 1)]))
    ctx.arc(ccx, ccy, R, 0, 2 * math.pi); ctx.fill()
    ctx.set_source(radial(ccx - 46, ccy - 50, 10, R - 18, [(0, (1, 0.99, 0.94), 1), (1, (0.93, 0.88, 0.76), 1)]))
    ctx.arc(ccx, ccy, R - 20, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*rgb(GOLD_D, 0.9)); ctx.set_line_width(7); ctx.arc(ccx, ccy, R - 10, 0, 2 * math.pi); ctx.stroke()
    # numerals bengali
    for j, lab in enumerate(["১২", "৩", "৬", "৯"]):
        ang = -math.pi / 2 + j * math.pi / 2
        nx = ccx + math.cos(ang) * (R - 46)
        ny = ccy + math.sin(ang) * (R - 46)
        draw_patch(ctx, lab, 27, nx, ny, fill=MAROON2, alpha=0.92)
    # tick marks
    for j in range(12):
        ang = j * math.pi / 6
        r0, r1 = R - 30, R - 38
        ctx.set_source_rgba(*rgb(MAROON2, 0.55 if j % 3 else 0.85)); ctx.set_line_width(3 if j % 3 else 5); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.new_path(); ctx.move_to(ccx + math.cos(ang) * r0, ccy + math.sin(ang) * r0); ctx.line_to(ccx + math.cos(ang) * r1, ccy + math.sin(ang) * r1); ctx.stroke()
    # hands: 10:00 -> 6:00 along hour, minute; simple animate hour hand from -60deg to 180deg
    hp = clamp(t / max(0.1, dur))
    hang = lerp(-math.pi / 3, math.pi, hp * 0.82 + 0.09)
    mangle = hp * 2 * math.pi * 1.0 - math.pi / 2
    # minute hand
    ctx.set_source_rgba(*rgb(MAROON2, 0.9)); ctx.set_line_width(7); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.new_path(); ctx.move_to(ccx, ccy); ctx.line_to(ccx + math.cos(mangle) * 96, ccy + math.sin(mangle) * 96); ctx.stroke()
    ctx.set_line_width(10)
    ctx.new_path(); ctx.move_to(ccx, ccy); ctx.line_to(ccx + math.cos(hang) * 66, ccy + math.sin(hang) * 66); ctx.stroke()
    ctx.set_source_rgba(*rgb(GOLD, 1)); ctx.arc(ccx, ccy, 11, 0, 2 * math.pi); ctx.fill()
    # right info
    draw_patch(ctx, "সারাদিন", 62, 600, 348, fill=GOLD_L, alpha=a, font="serif")
    draw_patch(ctx, "সেমিনার", 62, 600, 422, fill=CREAM, alpha=a, font="serif")
    fill_rr(ctx, 458, 480, 286, 54, 27, (0.97, 0.55, 0.16), 0.95 * a); stroke_rr(ctx, 458, 480, 286, 54, 27, GOLD_L, 0.8 * a, 2.2)
    draw_patch(ctx, "শুনতে পারবেন", 30, 601, 507, fill=MAROON2, alpha=a)
    # small open book icon
    ctx.save(); ctx.translate(602, 604)
    for side in (-1, 1):
        fill_rr(ctx, 0 if side == 1 else -62, -22, 62, 46, 8, (0.98, 0.95, 0.86), 0.94)
        stroke_rr(ctx, 0 if side == 1 else -62, -22, 62, 46, 8, GOLD, 0.8, 2)
    ctx.set_source_rgba(*rgb(GOLD_D, 0.8)); ctx.set_line_width(3); ctx.move_to(0, -20); ctx.line_to(0, 24); ctx.stroke(); ctx.restore()
    pill(ctx, 420, 84, 312, 46, MAROON, GOLD, a, 2)
    draw_patch(ctx, "সারাদিন সেমিনার", 25, 420, 84, fill=GOLD_L, alpha=a)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)


# ---------------------------------------------------------------- map scene
_MAPS = {}


def _load_geo():
    if _MAPS:
        return _MAPS
    g = json.loads(gzip.decompress(base64.b64decode(json.load(open(ROOT / "assets" / "geo.json"))["gz_b64"])))
    ind = []
    for name, rings in g["india_states"].items():
        ind.append((name, rings))
    wb = json.load(open(HERE / "assets" / "wb_districts.json"))["features"]
    _MAPS["india"] = ind
    _MAPS["wb"] = wb
    return _MAPS


class Fit:
    def __init__(self, rings, box, coslat=1.0):
        self.x0, self.y0, self.w, self.h = box
        self.coslat = coslat
        xs, ys = [], []
        for ring in rings:
            for lon, lat in ring:
                xs.append(lon * coslat); ys.append(lat)
        self.minx, self.maxx, self.miny, self.maxy = min(xs), max(xs), min(ys), max(ys)
        sx = self.w / (self.maxx - self.minx); sy = self.h / (self.maxy - self.miny)
        self.s = min(sx, sy)
        self.ox = self.x0 + (self.w - (self.maxx - self.minx) * self.s) / 2
        self.oy = self.y0 + (self.h - (self.maxy - self.miny) * self.s) / 2

    def pt(self, lon, lat):
        return (self.ox + (lon * self.coslat - self.minx) * self.s,
                self.oy + (self.maxy - lat) * self.s)


def _iter_rings(geom):
    if geom["type"] == "Polygon":
        for ring in geom["coordinates"]:
            yield ring
    elif geom["type"] == "MultiPolygon":
        for poly in geom["coordinates"]:
            for ring in poly:
                yield ring


def _poly_path(ctx, ring, fit):
    ctx.new_path()
    for i, (lon, lat) in enumerate(ring):
        x, y = fit.pt(lon, lat)
        if i == 0:
            ctx.move_to(x, y)
        else:
            ctx.line_to(x, y)
    ctx.close_path()


def _collect_rings(india_list):
    rings = []
    for name, polys in india_list:
        for p in polys:
            rings.append(p)
    return rings


def _fit_for_ring(ring, box):
    xs = [p[0] for p in ring]; ys = [p[1] for p in ring]
    return min(xs), max(xs), min(ys), max(ys)


def scene12_map(ctx, t, dur):
    a = ease_out(t / 0.5)
    maps = _load_geo()
    # dark map panel
    px, py, pw, ph = 20, 52, 800, 664
    fill_rr(ctx, px, py + 10, pw, ph, 28, (0, 0, 0), 0.42 * a)
    fill_rr(ctx, px, py, pw, ph, 28, None, 0.98 * a, pattern=lin(px, py, px + pw, py + ph, [(0, (0.055, 0.20, 0.25), 1), (1, (0.03, 0.085, 0.12), 1)]))
    stroke_rr(ctx, px, py, pw, ph, 28, GOLD, 0.7 * a, 2.4)
    # grid lines subtle
    ctx.save()
    rr(ctx, px + 3, py + 3, pw - 6, ph - 6, 25); ctx.clip()
    for gx in range(px + 40, px + pw, 64):
        ctx.set_source_rgba(*rgb(GOLD, 0.06)); ctx.set_line_width(1); ctx.new_path(); ctx.move_to(gx, py); ctx.line_to(gx, py + ph); ctx.stroke()
    for gy in range(py + 40, py + ph, 64):
        ctx.set_source_rgba(*rgb(GOLD, 0.06)); ctx.set_line_width(1); ctx.new_path(); ctx.move_to(px, gy); ctx.line_to(px + pw, gy); ctx.stroke()
    ctx.restore()

    # per-scene alpha; push a group for scene (bounded by a)
    ctx.push_group()

    # ---------- Phase A: India + West Bengal ----------
    pA = 1 - smooth((t - 1.85) / 0.55)
    if pA > 0.003:
        ctx.push_group()
        # India map
        india_rings = _collect_rings(maps["india"])
        fit_i = Fit(india_rings, (60, 188, 190, 272), coslat=0.90)
        for name, polys in maps["india"]:
            for ring in polys:
                _poly_path(ctx, ring, fit_i)
                ctx.set_source_rgba(0.12, 0.38, 0.42, 0.85 if name != "West Bengal" else 0.0)
                ctx.fill_preserve()
                ctx.set_source_rgba(*rgb(CREAM, 0.32 if name != "West Bengal" else 0.9))
                ctx.set_line_width(1.4 if name != "West Bengal" else 2.2)
                ctx.stroke()
        # highlight West Bengal in gold
        for name, polys in maps["india"]:
            if name == "West Bengal":
                for ring in polys:
                    _poly_path(ctx, ring, fit_i)
                    ctx.set_source_rgba(*rgb(GOLD, 0.95)); ctx.fill_preserve()
                    ctx.set_source_rgba(*rgb(GOLD_L, 0.95)); ctx.set_line_width(2.4); ctx.stroke()
        # pulse pin on WB
        wx, wy = fit_i.pt(88.0, 23.2)
        pul = (t * 0.9) % 1.0
        glow(ctx, wx, wy, 38, SAFFRON, 0.45)
        ctx.set_source_rgba(*rgb(SAFFRON, 0.85 * (1 - pul))); ctx.set_line_width(3); ctx.arc(wx, wy, 5 + pul * 28, 0, 2 * math.pi); ctx.stroke()
        ctx.set_source_rgba(*rgb((1, 0.96, 0.85), 1)); ctx.arc(wx, wy, 6.5, 0, 2 * math.pi); ctx.fill()
        draw_patch(ctx, "ভারত", 28, 155, 492, fill=CREAM, alpha=0.92)
        # arrow
        ax0, ay0 = 276, 330
        ctx.new_path(); ctx.move_to(ax0, ay0); ctx.curve_to(ax0 + 24, ay0 - 18, ax0 + 44, ay0 - 18, ax0 + 68, ay0)
        ctx.set_source_rgba(*rgb(GOLD, 0.9)); ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        ctx.new_path(); ctx.move_to(ax0 + 60, ay0 - 10); ctx.line_to(ax0 + 76, ay0 + 1); ctx.line_to(ax0 + 56, ay0 + 8); ctx.close_path(); ctx.set_source_rgba(*rgb(GOLD, 0.9)); ctx.fill()
        # West Bengal district map
        wb_rings = []
        for f in maps["wb"]:
            for ring in _iter_rings(f["geometry"]):
                wb_rings.append(ring)
        fit_w = Fit(wb_rings, (392, 164, 396, 438))
        for f in maps["wb"]:
            is_h = f["properties"].get("district") == "Hooghly"
            for ring in _iter_rings(f["geometry"]):
                _poly_path(ctx, ring, fit_w)
                if is_h:
                    ctx.set_source_rgba(*rgb(GOLD, 0.97)); ctx.fill_preserve()
                    ctx.set_source_rgba(*rgb((1, 0.95, 0.75), 0.95)); ctx.set_line_width(2.2); ctx.stroke()
                else:
                    ctx.set_source_rgba(0.10, 0.34, 0.39, 0.85); ctx.fill_preserve()
                    ctx.set_source_rgba(*rgb(CREAM, 0.34)); ctx.set_line_width(1.2); ctx.stroke()
        # highlight pulse around Hooghly
        hx, hy = fit_w.pt(88.12, 22.86)
        pul = (t * 0.9 + 0.4) % 1.0
        ctx.set_source_rgba(*rgb(GOLD_L, 0.85 * (1 - pul))); ctx.set_line_width(3); ctx.arc(hx, hy, 8 + pul * 38, 0, 2 * math.pi); ctx.stroke()
        glow(ctx, hx, hy, 46, SAFFRON, 0.42)
        ctx.set_source_rgba(*rgb(SAFFRON, 1)); ctx.arc(hx, hy, 7, 0, 2 * math.pi); ctx.fill()
        # labels
        draw_patch(ctx, "পশ্চিমবঙ্গ", 30, 586, 134, fill=GOLD_L, alpha=0.97)
        pill(ctx, 630, 512, 128, 42, MAROON2, GOLD_L, 0.96, 1.8)
        draw_patch(ctx, "হুগলি", 25, 630, 512, fill=GOLD_L, alpha=0.98)
        ctx.set_source_rgba(*rgb(GOLD_L, 0.7)); ctx.set_line_width(2); ctx.new_path(); ctx.move_to(630, 490); ctx.line_to(hx, hy); ctx.stroke()
        pill(ctx, 398, 100, 356, 44, MAROON, GOLD, 0.96, 2)
        draw_patch(ctx, "ভারত  |  পশ্চিমবঙ্গ  |  হুগলি", 24, 398, 100, fill=GOLD_L, alpha=0.98, max_w=320)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(pA)

    # ---------- Phase B: Hooghly district + inset route ----------
    pB = smooth((t - 1.85) / 0.55)
    if pB > 0.003:
        ctx.push_group()
        hooghly_feat = None
        for f in maps["wb"]:
            if f["properties"].get("district") == "Hooghly":
                hooghly_feat = f; break
        rings = hooghly_feat["geometry"]["coordinates"]
        outer = rings[0]
        # fit to left part of panel
        box = (48, 262, 466, 306)
        fit_h = Fit([outer], box)
        # header
        draw_patch(ctx, "সেমিনার ভেন্যু", 22, 190, 80, fill=GOLD, alpha=0.95)
        draw_patch(ctx, "চুঁচুড়া, হুগলি", 47, 208, 126, fill=CREAM, alpha=0.98)
        draw_patch(ctx, "পশ্চিমবঙ্গ  |  স্টেশন থেকে একটু কাছেই", 23, 262, 182, fill=GOLD_L, alpha=0.88, max_w=440)
        # district fill
        _poly_path(ctx, outer, fit_h)
        ctx.set_source(lin(box[0], box[1], box[0] + box[2], box[1] + box[3], [(0, (0.98, 0.91, 0.74), 1), (1, (0.92, 0.77, 0.52), 1)]))
        ctx.fill_preserve()
        ctx.set_source_rgba(*rgb(GOLD_L, 0.95)); ctx.set_line_width(3.6); ctx.stroke()
        # subtle district texture lines
        ctx.save(); _poly_path(ctx, outer, fit_h); ctx.clip()
        for k in range(1, 6):
            ctx.new_path(); ctx.move_to(box[0], box[1] + k * 52); ctx.line_to(box[0] + box[2], box[1] + k * 52 - 18)
            ctx.set_source_rgba(*rgb(MAROON2, 0.08)); ctx.set_line_width(1.5); ctx.stroke()
        # river Hooghly stylized on eastern flank
        riv = [(88.40, 23.12), (88.43, 23.02), (88.42, 22.94), (88.39, 22.86), (88.405, 22.78), (88.39, 22.69), (88.405, 22.61)]
        ctx.new_path()
        for i, (lon, lat) in enumerate(riv):
            x, y = fit_h.pt(lon, lat)
            if i == 0: ctx.move_to(x, y)
            else: ctx.line_to(x, y)
        ctx.set_source_rgba(0.18, 0.55, 0.80, 0.78); ctx.set_line_width(11); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()
        ctx.set_source_rgba(0.55, 0.82, 0.95, 0.55); ctx.set_line_width(3); ctx.stroke()
        ctx.restore()
        draw_patch(ctx, "হুগলি নদী", 19, fit_h.pt(88.40, 22.70)[0] + 24, fit_h.pt(88.40, 22.70)[1] - 18, fill=(0.62, 0.86, 0.98), alpha=0.86, rot=1.25)
        # Chuchura region circle and zoom lines
        hx, hy = fit_h.pt(88.40, 22.905)
        pul = (t * 1.1) % 1.0
        ctx.set_source_rgba(*rgb(GOLD, 0.85 * (1 - pul))); ctx.set_line_width(3); ctx.arc(hx, hy, 26 + pul * 26, 0, 2 * math.pi); ctx.stroke()
        ctx.set_dash([6, 5]); ctx.set_source_rgba(*rgb(GOLD, 0.85)); ctx.set_line_width(2.5); ctx.arc(hx, hy, 29, 0, 2 * math.pi); ctx.stroke(); ctx.set_dash([])
        glow(ctx, hx, hy, 44, SAFFRON, 0.4)
        ctx.set_source_rgba(*rgb(SAFFRON, 1)); ctx.arc(hx, hy, 6.5, 0, 2 * math.pi); ctx.fill()
        # zoom connect lines to inset panel
        ix0, iy0, iw, ih = 536, 238, 268, 338
        ctx.set_source_rgba(*rgb(GOLD_L, 0.55)); ctx.set_line_width(2)
        ctx.new_path(); ctx.move_to(hx + 20, hy - 8); ctx.line_to(ix0, iy0 + 142); ctx.stroke()
        ctx.new_path(); ctx.move_to(hx + 18, hy + 14); ctx.line_to(ix0, iy0 + 250); ctx.stroke()
        # label for district
        draw_patch(ctx, "হুগলি জেলা", 28, 272, 594, fill=GOLD_L, alpha=0.94)
        # small pin label Chuchura on map
        pill(ctx, hx - 46, hy - 46, 132, 38, MAROON2, GOLD_L, 0.96, 1.8)
        draw_patch(ctx, "চুঁচুড়া", 23, hx - 46, hy - 46, fill=GOLD_L, alpha=0.98)
        # inset zoom panel
        fill_rr(ctx, ix0, iy0 + 8, iw, ih, 24, (0, 0, 0), 0.4)
        fill_rr(ctx, ix0, iy0, iw, ih, 24, None, 0.98, pattern=lin(ix0, iy0, ix0 + iw, iy0 + ih, [(0, (0.19, 0.055, 0.10), 1), (1, (0.10, 0.03, 0.08), 1)]))
        stroke_rr(ctx, ix0, iy0, iw, ih, 24, GOLD, 0.85, 2.6)
        draw_patch(ctx, "স্টেশন থেকে ভেন্যু", 23, ix0 + iw / 2, iy0 + 34, fill=GOLD, alpha=0.95, max_w=230)
        # route curved dotted line station -> venue
        stx, sty = ix0 + 74, iy0 + 252
        vnx, vny = ix0 + 194, iy0 + 148
        rp = ease_out((t - 2.25) / 1.1)
        p0r = (stx, sty - 32); p3r = (vnx, vny + 24); p1r = (stx + 26, sty - 92); p2r = (vnx - 52, vny + 70)
        ctx.save()
        ctx.new_path(); ctx.move_to(*p0r)
        ctx.curve_to(p1r[0], p1r[1], p2r[0], p2r[1], p3r[0], p3r[1])
        ctx.set_dash([7, 10], -t * 40)
        ctx.set_source_rgba(*rgb(GOLD_L, 0.95)); ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        ctx.restore()
        ctx.set_dash([])
        # arrow head toward venue
        a_ang = math.atan2(p3r[1] - p2r[1], p3r[0] - p2r[0])
        ctx.save(); ctx.translate(p3r[0] + 2, p3r[1] + 2); ctx.rotate(a_ang)
        ctx.new_path(); ctx.move_to(18, 0); ctx.line_to(-8, -12); ctx.line_to(-8, 12); ctx.close_path()
        ctx.set_source_rgba(*rgb(GOLD_L, 0.95)); ctx.fill(); ctx.restore()
        # station icon (train)
        glow(ctx, stx, sty, 54, SAFFRON, 0.35)
        ctx.save(); ctx.translate(stx, sty); ctx.scale(0.88, 0.88)
        fill_rr(ctx, -34, -28, 68, 42, 11, (0.16, 0.46, 0.62), 1); stroke_rr(ctx, -34, -28, 68, 42, 11, GOLD_L, 0.9, 2.4)
        for wx in (-18, 2):
            fill_rr(ctx, wx, -18, 16, 14, 4, (0.98, 0.94, 0.78), 0.98)
        fill_rr(ctx, -24, 14, 48, 7, 3, INK, 0.9)
        for cx_ in (-20, 20):
            ctx.set_source_rgba(*rgb(GOLD_L, 1)); ctx.arc(cx_, 26, 8, 0, 2 * math.pi); ctx.fill()
            ctx.set_source_rgba(*rgb(INK, 1)); ctx.arc(cx_, 26, 3.5, 0, 2 * math.pi); ctx.fill()
        ctx.restore()
        # venue marker (house/diya)
        glow(ctx, vnx, vny, 54, GOLD_L, 0.38)
        ctx.save(); ctx.translate(vnx, vny); ctx.scale(0.82, 0.82)
        ctx.new_path(); ctx.move_to(-30, -8); ctx.line_to(0, -38); ctx.line_to(30, -8); ctx.line_to(22, -8); ctx.line_to(22, 24); ctx.line_to(-22, 24); ctx.line_to(-22, -8); ctx.close_path()
        ctx.set_source_rgba(*rgb(SAFFRON, 1)); ctx.fill_preserve(); ctx.set_source_rgba(*rgb(GOLD_L, 1)); ctx.set_line_width(2.4); ctx.stroke()
        fill_rr(ctx, -7, 2, 14, 22, 4, MAROON2, 0.95)
        diya(ctx, 0, 0, 0.22, t, 1.0, True)
        ctx.restore()
        # pulse ring on venue pin when revealed
        vp = ease_out((t - 2.4) / 0.5)
        if vp > 0:
            ctx.set_source_rgba(*rgb(GOLD_L, 0.75 * (1 - ((t * 1.4) % 1.0)))); ctx.set_line_width(2.5)
            ctx.arc(vnx, vny, 24 + ((t * 1.4) % 1.0) * 20, 0, 2 * math.pi); ctx.stroke()
        # route labels
        pill(ctx, vnx, iy0 + 80, 148, 38, (0.97, 0.58, 0.17), MAROON2, 0.97 * vp, 1.8)
        draw_patch(ctx, "শিমলা পল্লী", 24, vnx, iy0 + 80, fill=MAROON2, alpha=0.98 * vp)
        pill(ctx, ix0 + 88, iy0 + 307, 164, 38, MAROON2, GOLD_L, 0.97 * vp, 1.6)
        draw_patch(ctx, "চুঁচুড়া স্টেশন", 21, ix0 + 88, iy0 + 307, fill=GOLD_L, alpha=0.98 * vp, max_w=144)
        # bottom note
        draw_patch(ctx, "স্কিমেটিক ম্যাপ  |  আনুমানিক অবস্থান", 19, 244, 668, fill=CREAM, alpha=0.55)
        # moving little marker along route
        if t > 2.5:
            u = ease_io(((t - 2.5) * 0.42) % 1.0)
            mt = 1 - u
            mx = mt**3*p0r[0] + 3*mt*mt*u*p1r[0] + 3*mt*u*u*p2r[0] + u**3*p3r[0]
            my = mt**3*p0r[1] + 3*mt*mt*u*p1r[1] + 3*mt*u*u*p2r[1] + u**3*p3r[1]
            glow(ctx, mx, my, 22, GOLD_L, 0.5)
            ctx.set_source_rgba(1, 0.98, 0.84, 1); ctx.arc(mx, my, 6, 0, 2 * math.pi); ctx.fill()
        ctx.pop_group_to_source(); ctx.paint_with_alpha(pB)

    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)


def person_icon(ctx, x, y, s=1.0, color=TEAL, child=False, t=0.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    # shadow ellipse on ground (caller coordinates: feet at y)
    ctx.set_source_rgba(0, 0, 0, 0.35); ctx.save(); ctx.scale(1, 0.32); ctx.arc(0, 6, 42, 0, 2 * math.pi); ctx.fill(); ctx.restore()
    # body
    ctx.new_path()
    ctx.move_to(-30, -62); ctx.curve_to(-34, -126, -22, -152, 0, -152); ctx.curve_to(22, -152, 34, -126, 30, -62); ctx.close_path()
    ctx.set_source(lin(-30, -150, 30, -60, [(0, color, 1), (1, mix(color, INK, 0.35), 1)])); ctx.fill()
    # arms
    for side in (-1, 1):
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(20); ctx.set_source_rgba(*rgb(mix(color, INK, 0.15), 1))
        ctx.new_path(); ctx.move_to(side * 24, -122); ctx.curve_to(side * 48, -108, side * 50, -84, side * (40 if child else 44), -70 + 4 * math.sin(t * 2 + side)); ctx.stroke()
    # head
    ctx.set_source_rgba(*rgb((0.98, 0.84, 0.62) if not child else (0.98, 0.85, 0.66), 1)); ctx.arc(0, -186, 37, 0, 2 * math.pi); ctx.fill()
    # hair
    ctx.new_path(); ctx.arc(0, -196, 37, math.pi, 2 * math.pi); ctx.curve_to(22, -212, -22, -212, -37, -196); ctx.close_path()
    ctx.set_source_rgba(*rgb((0.10, 0.07, 0.06), 0.96)); ctx.fill()
    # simple smile
    ctx.set_source_rgba(0.35, 0.16, 0.10, 0.8); ctx.set_line_width(3); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.new_path(); ctx.arc(0, -178, 12, 0.25, math.pi - 0.25); ctx.stroke()
    # collar
    fill_rr(ctx, -24, -160, 48, 12, 6, GOLD, 0.85)
    ctx.restore()


def heart_shape(ctx, x, y, s=1.0, color=PINK, alpha=1.0):
    if alpha <= 0.003:
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.new_path()
    ctx.move_to(0, 14)
    ctx.curve_to(-26, -4, -22, -24, -6, -20)
    ctx.curve_to(-2, -19, 0, -15, 0, -11)
    ctx.curve_to(0, -15, 2, -19, 6, -20)
    ctx.curve_to(22, -24, 26, -4, 0, 14)
    ctx.close_path()
    ctx.set_source_rgba(*rgb(color, alpha)); ctx.fill()
    ctx.restore()


def scene13_invite(ctx, t, dur):
    a = ease_out(t / 0.5)
    ctx.push_group()
    glow(ctx, 420, 310, 340, SAFFRON, 0.22)
    # invitation card
    pop = back_out(t / 0.65)
    ctx.save(); ctx.translate(420, 286); ctx.rotate(0.018 * math.sin(t * 1.1)); ctx.scale(max(0.05, 0.76 + 0.24 * pop), max(0.05, 0.76 + 0.24 * pop))
    fill_rr(ctx, -238, -148, 490, 322, 24, (0, 0, 0), 0.42)
    fill_rr(ctx, -242, -160, 484, 314, 22, None, 1, pattern=lin(-242, -160, 242, 154, [(0, (1, 0.97, 0.9), 1), (1, (0.97, 0.86, 0.64), 1)]))
    stroke_rr(ctx, -242, -160, 484, 314, 22, MAROON2, 0.9, 3.5)
    stroke_rr(ctx, -226, -144, 452, 282, 14, GOLD_D, 0.55, 2)
    # corner florals
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        marigold_flower(ctx, sx * 204, sy * 122, 15, SAFFRON, 0.95)
        leaf(ctx, sx * 186, sy * 122, 22, (0 if sx > 0 else math.pi) + sy * 0.4, GREEN, 0.85)
    draw_patch(ctx, "আসুন সবাই", 66, 0, -52, fill=MAROON2, font="serif", alpha=0.99)
    ctx.set_source_rgba(*rgb(SAFFRON, 0.85)); ctx.set_line_width(3); ctx.new_path(); ctx.move_to(-132, -2); ctx.line_to(132, -2); ctx.stroke()
    draw_patch(ctx, "পরিবার ও বন্ধুদের সাথে", 31, 0, 38, fill=INK, alpha=0.94)
    fill_rr(ctx, -126, 74, 252, 42, 21, MAROON2, 0.94)
    draw_patch(ctx, "১০ জানুয়ারি  |  চুঁচুড়া", 22, 0, 95, fill=GOLD_L, alpha=0.98)
    ctx.restore()
    # people rising
    people = [(182, 646, 0.80, TEAL, False), (300, 640, 0.64, (0.82, 0.40, 0.15), True), (432, 648, 0.86, (0.58, 0.16, 0.25), False), (566, 646, 0.84, (0.18, 0.48, 0.35), False), (690, 642, 0.78, (0.20, 0.38, 0.62), False)]
    for i, (px_, py_, ps, col, child) in enumerate(people):
        p = ease_out((t - 0.25 - i * 0.11) / 0.5)
        if p <= 0:
            continue
        person_icon(ctx, px_ + 3 * math.sin(t * 1.2 + i), py_ + (1 - p) * 110, ps * (0.9 + 0.1 * p), col, child, t + i)
        # hearts above
        hx = px_ + 30 + 7 * math.sin(t * 1.2 + i); hy = py_ - 208 * ps - 24 - 12 * math.sin(t * 2 + i)
        heart_shape(ctx, hx, hy, 0.62 + 0.16 * (i % 2), PINK if i % 2 else SAFFRON, 0.62 * p * (0.6 + 0.4 * math.sin(t + i) ** 2))
    # petals falling
    rng = np.random.RandomState(14)
    for i in range(12):
        x = rng.uniform(70, 770); ph = rng.uniform(0, 6.28)
        y = 130 + ((t * 34 + ph * 90) % 560)
        leaf(ctx, x + 12 * math.sin(t + ph), y, 8, t * 0.8 + ph, (0.98, 0.55, 0.16) if i % 2 else PINK, 0.55)
    pill(ctx, 420, 84, 288, 46, MAROON, GOLD, a, 2)
    draw_patch(ctx, "আপনার আমন্ত্রণ", 25, 420, 84, fill=GOLD_L, alpha=a)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)


def scene14_welcome(ctx, t, dur):
    a = ease_out(t / 0.5)
    ctx.push_group()
    glow(ctx, 420, 330, 360, GOLD, 0.28)
    # rotating rangoli behind
    rangoli(ctx, 420, 360, 292, rot=t * 0.14, alpha=0.62, color=GOLD)
    # torana arch
    ctx.new_path(); ctx.move_to(96, 236); ctx.curve_to(180, 60, 660, 60, 744, 236)
    ctx.set_source(lin(96, 70, 744, 236, [(0, SAFFRON, 0.95), (0.5, GOLD_L, 0.98), (1, SAFFRON, 0.95)]))
    ctx.set_line_width(16); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ctx.set_source_rgba(*rgb(MAROON2, 0.55)); ctx.set_line_width(4); ctx.stroke()
    # hanging marigolds along arch
    for k in range(13):
        u = k / 12.0
        mt = 1 - u
        # cubic arch points approx
        x = mt**3*96 + 3*mt*mt*u*180 + 3*mt*u*u*660 + u**3*744
        y = mt**3*236 + 3*mt*mt*u*60 + 3*mt*u*u*60 + u**3*236
        marigold_flower(ctx, x, y + 20 + 4 * math.sin(t * 1.7 + k), 10.5, SAFFRON if k % 2 == 0 else (0.99, 0.62, 0.12), 0.98)
    # headline
    sc = 0.86 + 0.14 * back_out(t / 0.8)
    draw_patch(ctx, "আন্তরিক স্বাগত", 96, 420, 330, fill=(1.0, 0.45, 0.10), font="serif", alpha=0.55 * a, scale=sc, blur=14)
    draw_patch(ctx, "আন্তরিক স্বাগত", 96, 420, 330, fill=(0, 0, 0), font="serif", alpha=0.42 * a, scale=sc)
    draw_patch(ctx, "আন্তরিক স্বাগত", 96, 420, 322, fill=GOLD_L, font="serif", alpha=a, scale=sc, grad=(GOLD_L, SAFFRON))
    draw_patch(ctx, "সকলকে", 40, 420, 424, fill=CREAM, alpha=0.95 * a)
    # ribbon
    p2 = ease_out((t - 0.55) / 0.5)
    if p2 > 0:
        pill(ctx, 420, 502, 438, 58, (0.51, 0.07, 0.11), GOLD, 0.96 * p2, 2.4)
        draw_patch(ctx, "আমরা সবাই থাকব", 31, 420, 502, fill=GOLD_L, alpha=p2)
    # row of diyas lighting up sequentially
    diya_x = [186, 296, 420, 544, 654]
    for i, dx_ in enumerate(diya_x):
        lit_t = 0.6 + i * 0.18
        p = ease_out((t - lit_t) / 0.4)
        dy_ = 618 + 8 * math.sin((i - 2) * 0.5)
        diya(ctx, dx_, dy_, 0.72 if i != 2 else 0.86, t + i * 0.7, 0.98, lit=(p > 0.05))
        if p <= 0.05:
            glow(ctx, dx_, dy_ - 28, 40, GOLD_L, 0.1)
    # falling petals and sparkles
    rng = np.random.RandomState(21)
    for i in range(16):
        x = rng.uniform(70, 770); ph = rng.uniform(0, 6.28); sp = rng.uniform(26, 46)
        y = 90 + ((t * sp + ph * 80) % 590)
        if i % 3 == 0:
            star4(ctx, x, y, 4.5 + 2.5 * abs(math.sin(t * 2 + ph)), GOLD_L, 0.5 + 0.35 * abs(math.sin(t * 1.7 + ph)), rot=t + ph)
        else:
            leaf(ctx, x, y, 8.5, t * 0.9 + ph, (0.98, 0.55, 0.16) if i % 2 else PINK, 0.6)
    # periodic firework sparkles at top corners
    for k, (fx, fy) in enumerate([(128, 470), (712, 470), (150, 180), (690, 180)]):
        ph = (t * 0.55 + k * 0.27) % 1.0
        if ph < 0.55:
            rr_ = ph * 96
            for j in range(8):
                ang = j * 2 * math.pi / 8
                star4(ctx, fx + math.cos(ang) * rr_, fy + math.sin(ang) * rr_, 4.5 * (1 - ph / 0.55), GOLD_L, 0.85 * (1 - ph / 0.55), rot=ang)
    pill(ctx, 420, 84, 232, 46, MAROON, GOLD, a, 2)
    draw_patch(ctx, "স্বাগতম", 26, 420, 84, fill=GOLD_L, alpha=a)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)


SCENE_FUNCS = [scene0_calendar, scene1_title, scene2_question, scene3_heaven_hell, scene4_rituals, scene5_cycle,
               scene6_answers, scene7_path, scene8_register, scene9_fee, scene10_prasad, scene11_allday,
               scene12_map, scene13_invite, scene14_welcome]


# ---------------------------------------------------------------- stage base / overlay / captions
_BASE_CACHE = {}
_SCENE_IDX_BY_TIME = [(s, e, i) for i, s, e in SCENES]


def _scene_at(t):
    for i, (_, s, e) in enumerate(SCENES):
        if s <= t < e:
            return i, t - s, e - s
    if t < SCENES[0][0]:
        return 0, 0.0, SCENES[0][1] - SCENES[0][0]
    i = len(SCENES) - 1
    return i, t - SCENES[i][0], SCENES[i][1] - SCENES[i][0]


def build_stage_base():
    if "surf" in _BASE_CACHE:
        return _BASE_CACHE["surf"]
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, STAGE_W, STAGE_H)
    ctx = cairo.Context(surf)
    # rounded background gradient
    rr(ctx, 0, 0, STAGE_W, STAGE_H, 34)
    ctx.set_source(lin(0, 0, STAGE_W, STAGE_H, [(0, (0.24, 0.040, 0.085), 0.985), (0.55, (0.14, 0.025, 0.08), 0.985), (1, (0.085, 0.018, 0.06), 0.99)]))
    ctx.fill_preserve()
    ctx.save(); ctx.clip()
    # warm top-right glow + teal bottom-left
    ctx.set_source(radial(710, 110, 10, 430, [(0, SAFFRON, 0.28), (1, SAFFRON, 0)])); ctx.rectangle(0, 0, STAGE_W, STAGE_H); ctx.fill()
    ctx.set_source(radial(30, 700, 10, 380, [(0, TEAL, 0.18), (1, TEAL, 0)])); ctx.rectangle(0, 0, STAGE_W, STAGE_H); ctx.fill()
    # subtle mandala arcs in corners
    for cx, cy, rr_ in ((760, 100, 190), (760, 100, 140), (760, 100, 92)):
        ctx.new_path(); ctx.arc(cx, cy, rr_, 0, 2 * math.pi)
        ctx.set_source_rgba(*rgb(GOLD, 0.10)); ctx.set_line_width(2); ctx.stroke()
    for cx, cy, rr_ in ((70, 700, 170), (70, 700, 120)):
        ctx.new_path(); ctx.arc(cx, cy, rr_, 0, 2 * math.pi)
        ctx.set_source_rgba(*rgb(GOLD, 0.08)); ctx.set_line_width(2); ctx.stroke()
    # diagonal subtle stripes
    ctx.save(); ctx.set_source_rgba(1, 1, 1, 0.016); ctx.set_line_width(2)
    for k in range(-H, W, 32):
        ctx.new_path(); ctx.move_to(k, 0); ctx.line_to(k + H, H); ctx.stroke()
    ctx.restore()
    ctx.restore()
    _BASE_CACHE["surf"] = surf
    return surf


def render_stage(t):
    base = build_stage_base()
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, STAGE_W, STAGE_H)
    ctx = cairo.Context(surf)
    ctx.set_source_surface(base, 0, 0); ctx.paint()
    ctx.save()
    rr(ctx, 5, 5, STAGE_W - 10, STAGE_H - 10, 30); ctx.clip()
    idx, lt, ldur = _scene_at(t)
    fn = SCENE_FUNCS[idx] if idx < len(SCENE_FUNCS) else None
    if fn:
        fn(ctx, lt, ldur)
    # persistent garland + corner diyas + particles
    draw_garland(ctx, t, STAGE_W, 13, 28)
    draw_corner_diyas(ctx, t)
    draw_particles(ctx, t, seed=17, n=16)
    ctx.restore()
    # gold borders
    rr(ctx, 1.6, 1.6, STAGE_W - 3.2, STAGE_H - 3.2, 33)
    ctx.set_source_rgba(*rgb(GOLD, 0.92)); ctx.set_line_width(3.2); ctx.stroke()
    rr(ctx, 6.5, 6.5, STAGE_W - 13, STAGE_H - 13, 28)
    ctx.set_source_rgba(*rgb(GOLD_L, 0.35)); ctx.set_line_width(1.3); ctx.stroke()
    return surface_to_rgba(surf)


def _caption_card(text):
    """White caption card with bold Bengali text; returns RGBA (CAP_H, CAP_W, 4)."""
    im = Image.new("RGBA", (CAP_W, CAP_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, CAP_W - 1, CAP_H - 1], radius=30, fill=(255, 252, 245, 249))
    # soft inner top highlight border
    d.rounded_rectangle([1, 1, CAP_W - 2, CAP_H - 2], radius=29, outline=(238, 150, 52, 185), width=2)
    # vertical accent bar
    d.rounded_rectangle([22, 28, 29, CAP_H - 28], radius=4, fill=(232, 117, 26, 255))
    d.rounded_rectangle([22, 28, 29, 112], radius=4, fill=(128, 22, 36, 255))
    # header pill
    f_head = ImageFont.truetype(FONT_SANS, 21)
    head_t = "সেমিনার ২০২৭"
    hb = d.textbbox((0, 0), head_t, font=f_head)
    hw = hb[2] - hb[0] + 30
    d.rounded_rectangle([42, 18, 42 + hw, 50], radius=16, fill=(122, 20, 34, 255))
    d.text((42 + hw / 2, 34), head_t, font=f_head, fill=(255, 238, 200, 255), anchor="mm")
    d.text((CAP_W - 26, 34), "১০ জানুয়ারি  |  চুঁচুড়া", font=f_head, fill=(110, 22, 30, 255), anchor="rm")
    # fit text in 3 lines inside x 44..(CAP_W-30), y 64..232
    max_w = CAP_W - 76
    area_h = 166
    chosen = None
    for size in (54, 50, 46, 42, 39, 36, 34, 32):
        f = ImageFont.truetype(FONT_SANS, size)
        words = text.split()
        lines, cur = [], ""
        for w in words:
            trial = (cur + " " + w).strip()
            if d.textlength(trial, font=f) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur); cur = w
        if cur:
            lines.append(cur)
        lh = int(round(size * 1.27))
        if len(lines) <= 3 and len(lines) * lh <= area_h and all(d.textlength(ln, font=f) <= max_w for ln in lines):
            chosen = (f, lines, lh, size)
            break
    if chosen is None:
        size = 32
        f = ImageFont.truetype(FONT_SANS, size)
        words = text.split(); lines = []; cur = ""
        for w in words:
            trial = (cur + " " + w).strip()
            if d.textlength(trial, font=f) <= max_w or not cur: cur = trial
            else: lines.append(cur); cur = w
        if cur: lines.append(cur)
        lines = lines[:3]
        lh = 40
        chosen = (f, lines, lh, size)
    f, lines, lh, size = chosen
    total_h = len(lines) * lh
    y_start = 62 + (area_h - total_h) / 2
    for i, ln in enumerate(lines):
        cy = y_start + i * lh + lh / 2
        d.text((46, cy), ln, font=f, fill=(22, 16, 13, 255), anchor="lm")
    arr = np.array(im, dtype=np.uint8)
    return arr


_CAPTION_CACHE = {}


def _caption_for(t):
    for s, e, text in SEGMENTS:
        if s <= t < e:
            if text not in _CAPTION_CACHE:
                _CAPTION_CACHE[text] = _caption_card(text)
            return _CAPTION_CACHE[text]
    # before first / after last: nearest
    idx = 0 if t < SEGMENTS[0][0] else len(SEGMENTS) - 1
    text = SEGMENTS[idx][2]
    if text not in _CAPTION_CACHE:
        _CAPTION_CACHE[text] = _caption_card(text)
    return _CAPTION_CACHE[text]


def build_overlay_bits():
    if "shadow" in _BASE_CACHE:
        return
    # shadow layer RGBA (black with soft alpha)
    mask = Image.new("L", (OW, OH), 0)
    dm = ImageDraw.Draw(mask)
    # caption shadow
    dm.rounded_rectangle([CAP_X, CAP_Y + 9, CAP_X + CAP_W, CAP_Y + CAP_H + 9], radius=30, fill=150)
    dm.rounded_rectangle([STAGE_X, STAGE_Y + 12, STAGE_X + STAGE_W, STAGE_Y + STAGE_H + 12], radius=34, fill=170)
    mask = mask.filter(ImageFilter.GaussianBlur(18))
    m = np.array(mask, dtype=np.float32) / 255.0 * 0.72
    sh = np.zeros((OH, OW, 4), dtype=np.uint8)
    sh[..., 3] = np.clip(m * 255, 0, 255).astype(np.uint8)
    _BASE_CACHE["shadow"] = sh
    # progress bar strip RGBA (gold gradient)
    bw, bh = STAGE_W, 8
    bar = np.zeros((bh, bw, 4), dtype=np.uint8)
    for x in range(bw):
        k = x / max(1, bw - 1)
        c = tuple(int(255 * lerp(a, b, k)) for a, b in zip(GOLD_L, SAFFRON))
        # rounded ends alpha mask
        a = 255
        if x < 4 or x >= bw - 4:
            a = int(255 * min(1.0, (min(x, bw - 1 - x) + 1) / 4.0))
        bar[:, x] = (c[0], c[1], c[2], a)
    _BASE_CACHE["bar"] = bar
    # progress track RGBA
    tr = np.zeros((bh, bw, 4), dtype=np.uint8)
    tr[..., :3] = (18, 10, 16); tr[..., 3] = 150
    tr[:, :4, 3] = 0; tr[:, -4:, 3] = 0
    _BASE_CACHE["track"] = tr


def compose_overlay(frame_rgb, t):
    """Blend shadows, stage, caption and progress bar onto frame_rgb in place."""
    build_overlay_bits()
    panel = frame_rgb[OY:OY + OH, OX:OX + OW]
    blend_rgba(panel, _BASE_CACHE["shadow"], 0, 0, 1.0)
    st = render_stage(t)
    blend_rgba(panel, st, STAGE_Y, STAGE_X, 1.0)
    cap = _caption_for(t)
    blend_rgba(panel, cap, CAP_Y, CAP_X, 1.0)
    # progress bar at local y=1028, x=10..850
    bx, by = 10, 1028
    track = _BASE_CACHE["track"]
    blend_rgba(panel, track, by, bx, 0.85)
    prog = clamp(t / DUR)
    bw = int(round(STAGE_W * prog))
    if bw > 1:
        bar = _BASE_CACHE["bar"][:, :bw]
        blend_rgba(panel, bar, by, bx, 1.0)
        # small glowing head
        hx = bx + bw - 1
        if 0 <= hx < OW and 0 <= by + 4 < OH:
            yy, xx = np.mgrid[by - 5:by + 13, max(0, hx - 8):min(OW, hx + 9)]
            pass
    return frame_rgb


# ---------------------------------------------------------------- rendering pipeline
def apply_for_test(frame_rgb, t):
    out = frame_rgb.copy()
    compose_overlay(out, t)
    return out


def still_frame(t):
    flt = f"scale={W}:{H}:flags=lanczos"
    p = subprocess.run([ffmpeg_exe(), "-hide_banner", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", str(SRC),
                        "-vf", flt, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True)
    raw = p.stdout
    if len(raw) < W * H * 3:
        raise RuntimeError(f"short frame at {t}s: {len(raw)}")
    fr = np.frombuffer(raw[:W * H * 3], dtype=np.uint8).reshape((H, W, 3)).copy()
    compose_overlay(fr, t)
    return fr


def proof_sheet(out_png, times=None, cols=4):
    if times is None:
        times = [2.8, 7.2, 10.8, 16.2, 20.2, 23.4, 27.4, 32.2, 37.0, 41.2, 45.2, 49.2, 55.2, 60.0, 64.2, 66.2]
    tw, th = 640, 360
    rows = (len(times) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * th), (14, 10, 14))
    dr = ImageDraw.Draw(sheet)
    for i, t in enumerate(times):
        fr = still_frame(t)
        im = Image.fromarray(fr).resize((tw, th), Image.Resampling.LANCZOS)
        r, c = divmod(i, cols)
        sheet.paste(im, (c * tw, r * th))
        dr.rectangle([c * tw, r * th, c * tw + tw, r * th + 24], fill=(0, 0, 0))
        dr.text((c * tw + 6, r * th + 5), f"{t:.1f}s", fill=(255, 220, 90))
    sheet.save(out_png, quality=92)
    return out_png


def render_full(out_path, progress=True):
    out_path = str(out_path)
    photo = f"scale={W}:{H}:flags=lanczos,fps={FPS}"
    dec_cmd = [ffmpeg_exe(), "-hide_banner", "-loglevel", "error", "-i", str(SRC), "-vf", photo,
               "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    enc_cmd = [ffmpeg_exe(), "-y", "-hide_banner", "-loglevel", "error",
               "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
               "-i", str(SRC), "-map", "0:v", "-map", "1:a",
               "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-profile:v", "high", "-level", "4.2",
               "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
               "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
               "-movflags", "+faststart", "-shortest", out_path]
    dec = subprocess.Popen(dec_cmd, stdout=subprocess.PIPE)
    enc = subprocess.Popen(enc_cmd, stdin=subprocess.PIPE)
    fbytes = W * H * 3
    fidx = 0
    t0 = time.time()
    try:
        while True:
            raw = dec.stdout.read(fbytes)
            if len(raw) < fbytes:
                break
            t = fidx / FPS
            frame = np.frombuffer(raw, dtype=np.uint8).reshape((H, W, 3)).copy()
            compose_overlay(frame, t)
            enc.stdin.write(frame.tobytes())
            fidx += 1
            if progress and fidx % 150 == 0:
                print(f"    frame {fidx} ({t:.1f}s) elapsed {time.time() - t0:.1f}s", flush=True)
    finally:
        dec.stdout.close(); dec.wait()
        enc.stdin.close(); rc = enc.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg encode failed rc={rc}")
    print(f"Rendered {fidx} frames in {time.time() - t0:.1f}s -> {out_path}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--still", type=float, default=None)
    ap.add_argument("--proof-out", default=None)
    ap.add_argument("--proof-times", default=None)
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--out", default=str(OUT_DEFAULT))
    args = ap.parse_args()
    if args.still is not None:
        fr = still_frame(args.still)
        Image.fromarray(fr).save(args.out if args.out != str(OUT_DEFAULT) else HERE / "still.png")
        print("still saved")
        return
    if args.proof_out:
        times = [float(x) for x in args.proof_times.split(",")] if args.proof_times else None
        print(proof_sheet(args.proof_out, times))
        return
    if args.render:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        render_full(args.out)
        return
    ap.print_help()


if __name__ == "__main__":
    main()
