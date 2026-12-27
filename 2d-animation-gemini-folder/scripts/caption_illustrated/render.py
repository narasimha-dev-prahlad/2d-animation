#!/usr/bin/env python3
"""Visual engine for captioned/illustrated 9:16 video: steady photo cutaways, 2D PyCairo scenes,
key-point cards, and frosted caption pill composited last. Built for 1080x1920@30."""
from __future__ import annotations

import json
import math
import re
import subprocess
import sys
import time
from pathlib import Path

import cairo
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .asr import ffmpeg_exe

W, H, FPS = 1080, 1920, 30
FONT_BOLD = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
if not Path(FONT_BOLD).exists():
    FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_BENGALI = "/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf"
if not Path(FONT_BENGALI).exists():
    FONT_BENGALI = FONT_BOLD
CAIRO_FAMILY = "Noto Sans" if Path("/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf").exists() else "DejaVu Sans"


def configure_font(path: str) -> None:
    global FONT_BOLD, CAIRO_FAMILY
    FONT_BOLD = path
    CAIRO_FAMILY = "Noto Sans" if "Noto" in Path(path).name else "DejaVu Sans"


def clamp(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))


def ease_out(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def ease_io(t):
    t = clamp(t)
    return 4 * t * t * t if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2


def rounded_rect(ctx, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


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
    out[..., 0][~nz] = 0
    out[..., 1][~nz] = 0
    out[..., 2][~nz] = 0
    return out


def alpha_blend_rgb(frame_rgb, overlay_rgba, y_offset, opacity=1.0, x_offset=0):
    if opacity <= 0.004:
        return frame_rgb
    oh, ow = overlay_rgba.shape[:2]
    y0 = max(0, y_offset)
    y1 = min(frame_rgb.shape[0], y_offset + oh)
    x0 = max(0, x_offset)
    x1 = min(frame_rgb.shape[1], x_offset + ow)
    if y1 <= y0 or x1 <= x0:
        return frame_rgb
    ov = overlay_rgba[y0 - y_offset:y1 - y_offset, x0 - x_offset:x1 - x_offset]
    region = frame_rgb[y0:y1, x0:x1].astype(np.float32)
    a = (ov[..., 3:4].astype(np.float32) / 255.0) * opacity
    rgb = ov[..., :3].astype(np.float32)
    frame_rgb[y0:y1, x0:x1] = np.clip(region * (1.0 - a) + rgb * a, 0, 255).astype(np.uint8)
    return frame_rgb


def pil_cover(im, tw, th, focus_x=0.5, focus_y=0.5):
    iw, ih = im.size
    scale = max(tw / iw, th / ih)
    nw, nh = int(round(iw * scale)), int(round(ih * scale))
    im2 = im.resize((nw, nh), Image.Resampling.LANCZOS)
    ox = int(round((nw - tw) * focus_x))
    oy = int(round((nh - th) * focus_y))
    ox = max(0, min(nw - tw, ox))
    oy = max(0, min(nh - th, oy))
    return im2.crop((ox, oy, ox + tw, oy + th))


def add_edge_vignette(im, top_alpha=0.52, bot_alpha=0.52, top_h=340, bot_h=460):
    arr = np.array(im, dtype=np.float32)
    mask = np.ones((H, 1, 1), dtype=np.float32)
    for y in range(top_h):
        k = (1.0 - y / top_h) ** 1.6
        mask[y, 0, 0] = 1.0 - top_alpha * k
    for i in range(bot_h):
        y = H - 1 - i
        k = (1.0 - i / bot_h) ** 1.6
        mask[y, 0, 0] = min(mask[y, 0, 0], 1.0 - bot_alpha * k)
    return Image.fromarray(np.clip(arr * mask, 0, 255).astype(np.uint8), "RGB")


def draw_centered_text_pil(draw, text, font, cx, y, fill):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    draw.text((cx - tw / 2 - bbox[0], y - bbox[1]), text, font=font, fill=fill)
    return tw, th


def make_top_card_rgba(kicker="", title="", pill_rgb=(92, 27, 27), accent_rgb=(240, 189, 76),
                       text_rgb=(255, 250, 240), max_w=940, y_top=76, icon=None):
    """Crisp RGBA card strip (1080x340) for caption-style key-point / top title banner."""
    surf_h = 340
    im = Image.new("RGBA", (W, surf_h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f_kick = ImageFont.truetype(FONT_BOLD, 28)
    f_title = ImageFont.truetype(FONT_BOLD, 48)
    if title:
        tw = d.textbbox((0, 0), title, font=f_title)[2]
        if tw > max_w - 92:
            f_title = ImageFont.truetype(FONT_BOLD, max(32, int(48 * (max_w - 92) / tw)))
    kick_w = d.textbbox((0, 0), kicker.upper(), font=f_kick)[2] if kicker else 0
    tit_w = d.textbbox((0, 0), title, font=f_title)[2] if title else 0
    tit_h = (d.textbbox((0, 0), title, font=f_title)[3] - d.textbbox((0, 0), title, font=f_title)[1]) if title else 0
    extra_icon = 66 if icon else 0
    card_w = int(min(max_w, max(kick_w + 80, tit_w + 84 + extra_icon)))
    pad_y = 22
    card_h = (42 if kicker else 0) + (tit_h + 18 if title else 0) + pad_y * 2 + (4 if kicker and title else 0)
    x0 = (W - card_w) // 2
    y0 = y_top
    sh = Image.new("RGBA", (W, surf_h), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x0, y0 + 8, x0 + card_w, y0 + card_h + 8], radius=24, fill=(0, 0, 0, 120))
    sh = sh.filter(ImageFilter.GaussianBlur(10))
    im = Image.alpha_composite(im, sh)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([x0, y0, x0 + card_w, y0 + card_h], radius=24,
                        fill=(pill_rgb[0], pill_rgb[1], pill_rgb[2], 232),
                        outline=(accent_rgb[0], accent_rgb[1], accent_rgb[2], 220), width=3)
    cy = y0 + pad_y
    if kicker:
        draw_centered_text_pil(d, kicker.upper(), f_kick, W / 2, cy, (accent_rgb[0], accent_rgb[1], accent_rgb[2], 255))
        cy += 44
    if title:
        tx_cx = W / 2 + (extra_icon / 2 if icon else 0)
        if icon in ("check", "cross"):
            ix = int(tx_cx - tit_w / 2 - 44)
            iy = int(cy + tit_h / 2)
            col = (44, 174, 118, 255) if icon == "check" else (210, 58, 54, 255)
            d.ellipse([ix - 22, iy - 22, ix + 22, iy + 22], fill=col)
            if icon == "check":
                d.line([(ix - 10, iy + 1), (ix - 2, iy + 9), (ix + 11, iy - 8)], fill=(255, 255, 255, 255), width=5)
            else:
                d.line([(ix - 9, iy - 9), (ix + 9, iy + 9)], fill=(255, 255, 255, 255), width=5)
                d.line([(ix + 9, iy - 9), (ix - 9, iy + 9)], fill=(255, 255, 255, 255), width=5)
        draw_centered_text_pil(d, title, f_title, tx_cx, cy, (text_rgb[0], text_rgb[1], text_rgb[2], 255))
    return np.array(im, dtype=np.uint8)


def make_equation_card_rgba(left, right, kicker="KEY CONCEPT", y_top=76, bg_rgb=(28, 20, 38),
                            accent_rgb=(240, 189, 76)):
    """A <- B equation card with vector left arrow."""
    surf_h = 340
    im = Image.new("RGBA", (W, surf_h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f_kick = ImageFont.truetype(FONT_BOLD, 26)
    f_main = ImageFont.truetype(FONT_BOLD, 37)
    lw = d.textbbox((0, 0), left, font=f_main)[2] - d.textbbox((0, 0), left, font=f_main)[0]
    rw = d.textbbox((0, 0), right, font=f_main)[2] - d.textbbox((0, 0), right, font=f_main)[0]
    box_pad, arrow_w, gap = 20, 56, 18
    content_w = (lw + box_pad * 2) + gap + arrow_w + gap + (rw + box_pad * 2)
    card_w = min(996, max(780, int(content_w + 56)))
    card_h = 158
    x0 = (W - card_w) // 2
    y0 = y_top
    sh = Image.new("RGBA", (W, surf_h), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x0, y0 + 8, x0 + card_w, y0 + card_h + 8], radius=24, fill=(0, 0, 0, 130))
    sh = sh.filter(ImageFilter.GaussianBlur(10))
    im = Image.alpha_composite(im, sh)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([x0, y0, x0 + card_w, y0 + card_h], radius=24,
                        fill=(bg_rgb[0], bg_rgb[1], bg_rgb[2], 234),
                        outline=(accent_rgb[0], accent_rgb[1], accent_rgb[2], 225), width=3)
    draw_centered_text_pil(d, kicker, f_kick, W / 2, y0 + 22, (accent_rgb[0], accent_rgb[1], accent_rgb[2], 255))
    cx = W / 2 - content_w / 2
    cy_top, cy_bot = y0 + 68, y0 + 132
    cy_mid = (cy_top + cy_bot) / 2
    lb_x0, lb_x1 = cx, cx + lw + box_pad * 2
    d.rounded_rectangle([lb_x0, cy_top, lb_x1, cy_bot], radius=14,
                        fill=(96, 62, 16, 225), outline=(240, 189, 76, 215), width=2)
    bb_l = d.textbbox((0, 0), left, font=f_main)
    d.text((lb_x0 + box_pad - bb_l[0], cy_mid - (bb_l[3] - bb_l[1]) / 2 - bb_l[1]), left,
           font=f_main, fill=(255, 250, 238, 255))
    ax0 = lb_x1 + gap
    ax1 = ax0 + arrow_w
    acol = (accent_rgb[0], accent_rgb[1], accent_rgb[2], 255)
    d.line([(ax0 + 6, cy_mid), (ax1 - 4, cy_mid)], fill=acol, width=6)
    d.line([(ax0 + 20, cy_mid - 14), (ax0 + 4, cy_mid)], fill=acol, width=6)
    d.line([(ax0 + 20, cy_mid + 14), (ax0 + 4, cy_mid)], fill=acol, width=6)
    rb_x0, rb_x1 = ax1 + gap, ax1 + gap + rw + box_pad * 2
    d.rounded_rectangle([rb_x0, cy_top, rb_x1, cy_bot], radius=14,
                        fill=(92, 27, 27, 210), outline=(240, 189, 76, 175), width=2)
    bb_r = d.textbbox((0, 0), right, font=f_main)
    d.text((rb_x0 + box_pad - bb_r[0], cy_mid - (bb_r[3] - bb_r[1]) / 2 - bb_r[1]), right,
           font=f_main, fill=(255, 244, 214, 255))
    return np.array(im, dtype=np.uint8)


def make_caption_rgba(lines, band_h=420, y_bottom=165):
    """Black bold text in soft translucent white rounded pill (always composited last)."""
    im = Image.new("RGBA", (W, band_h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT_BOLD, 48)
    line_h = 62
    widths = [d.textbbox((0, 0), ln, font=f)[2] - d.textbbox((0, 0), ln, font=f)[0] for ln in lines]
    if max(widths) > 900:
        sz = max(36, int(48 * 900 / max(widths)))
        f = ImageFont.truetype(FONT_BOLD, sz)
        line_h = int(sz * 1.28)
        widths = [d.textbbox((0, 0), ln, font=f)[2] - d.textbbox((0, 0), ln, font=f)[0] for ln in lines]
    pad_x, pad_y = 38, 22
    box_w = min(980, max(widths) + pad_x * 2)
    box_h = len(lines) * line_h + pad_y * 2 - 4
    x0 = (W - box_w) // 2
    y0 = band_h - y_bottom - box_h
    sh = Image.new("RGBA", (W, band_h), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x0, y0 + 5, x0 + box_w, y0 + box_h + 5], radius=22, fill=(0, 0, 0, 72))
    sh = sh.filter(ImageFilter.GaussianBlur(7))
    im = Image.alpha_composite(im, sh)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([x0, y0, x0 + box_w, y0 + box_h], radius=22,
                        fill=(255, 255, 255, 218), outline=(255, 255, 255, 240), width=2)
    for idx, ln in enumerate(lines):
        bb = d.textbbox((0, 0), ln, font=f)
        tw = bb[2] - bb[0]
        ty = y0 + pad_y + idx * line_h - bb[1] + 4
        d.text((W / 2 - tw / 2 - bb[0], ty), ln, font=f, fill=(14, 14, 18, 255))
    return np.array(im, dtype=np.uint8)


def make_watermark_patch(cfg: dict):
    """Small constant highlighted watermark pinned bottom-left. Returns (rgba_patch, x, y)."""
    text = cfg.get("text", "")
    if not text:
        return None
    font_path = cfg.get("font") or FONT_BENGALI
    font = ImageFont.truetype(font_path, int(cfg.get("size", 34)))
    probe = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    bb = probe.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    left = int(cfg.get("left", 22))
    bottom = int(cfg.get("bottom", 24))
    opacity = float(cfg.get("opacity", 1.0))
    style = cfg.get("style", "glass_gold")
    if style == "glow":
        pad = 30
        patch = Image.new("RGBA", (tw + pad * 2 + 12, th + pad * 2 + 18), (0, 0, 0, 0))
        sh = Image.new("RGBA", patch.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((pad - bb[0], pad - bb[1]), text, font=font,
                                fill=(0, 0, 0, 230), stroke_width=5, stroke_fill=(0, 0, 0, 230))
        sh = sh.filter(ImageFilter.GaussianBlur(7))
        patch.alpha_composite(sh)
        d = ImageDraw.Draw(patch)
        d.text((pad - bb[0], pad - bb[1]), text, font=font,
               fill=tuple(cfg.get("text_rgb", (255, 238, 196))) + (250,),
               stroke_width=1, stroke_fill=(60, 28, 14, 220))
        patch_x, patch_y = left - pad, H - bottom - th - pad
    else:
        pad_x, pad_y = 18, 12
        bar = 8 if style == "glass_gold" else 0
        pw, ph = tw + pad_x * 2 + bar, th + pad_y * 2 + 2
        m = 20
        base = Image.new("RGBA", (pw + m * 2, ph + m * 2), (0, 0, 0, 0))
        sh = Image.new("RGBA", base.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([m, m + 5, m + pw, m + ph + 5], radius=16, fill=(0, 0, 0, 95))
        sh = sh.filter(ImageFilter.GaussianBlur(8))
        base.alpha_composite(sh)
        d = ImageDraw.Draw(base)
        if style == "glass_white":
            bg = (14, 10, 10, 148)
            border = (255, 255, 255, 165)
            tc = tuple(cfg.get("text_rgb", (255, 255, 255))) + (245,)
        else:
            bg = (14, 10, 10, 162)
            border = (245, 205, 120, 200)
            tc = tuple(cfg.get("text_rgb", (255, 240, 204))) + (255,)
        d.rounded_rectangle([m, m, m + pw, m + ph], radius=16, fill=bg, outline=border, width=2)
        if style == "glass_gold":
            d.rounded_rectangle([m + 11, m + 13, m + 15, m + ph - 13], radius=2, fill=(240, 189, 76, 235))
        d.text((m + pad_x + bar - bb[0], m + pad_y - bb[1] + 1), text, font=font, fill=tc)
        patch = base
        patch_x, patch_y = left - m, H - bottom - ph - m
    if opacity < 0.999:
        arr = np.array(patch)
        arr[..., 3] = (arr[..., 3].astype(np.float32) * opacity).astype(np.uint8)
        patch = Image.fromarray(arr, "RGBA")
    return np.array(patch, dtype=np.uint8), int(patch_x), int(patch_y)


def make_framed_photo(path, mode="cover", fx=0.5, fy=0.5, card_bg=(32, 16, 20), title="", subtitle="",
                      pill_color=(92, 27, 27)):
    """Rock-steady 1080x1920 photo frame. mode='cover' full bleed or 'framed' centered gold-bordered card."""
    src = Image.open(path).convert("RGB")
    if mode == "cover":
        base = pil_cover(src, W, H, fx, fy)
        base = add_edge_vignette(base)
    else:
        bg = pil_cover(src, W, H, fx, fy).filter(ImageFilter.GaussianBlur(36))
        bg_arr = np.array(bg, dtype=np.float32) * 0.42
        for c, k in enumerate((0.95, 0.90, 0.90)):
            bg_arr[..., c] = bg_arr[..., c] * k + card_bg[c] * 0.24
        base = Image.fromarray(np.clip(bg_arr, 0, 255).astype(np.uint8), "RGB")
        cw, ch = 960, int(round(960 * src.height / src.width))
        if ch > 880:
            ch = 880
            cw = int(round(880 * src.width / src.height))
        fg = src.resize((cw, ch), Image.Resampling.LANCZOS)
        x0 = (W - cw) // 2
        y0 = 490 + (820 - ch) // 2
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([x0 - 6, y0 + 14, x0 + cw + 6, y0 + ch + 22], radius=34, fill=(0, 0, 0, 145))
        sh = sh.filter(ImageFilter.GaussianBlur(18))
        base = Image.alpha_composite(base.convert("RGBA"), sh)
        mask = Image.new("L", (cw, ch), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, cw, ch], radius=28, fill=255)
        base.paste(fg, (x0, y0), mask)
        bd = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(bd).rounded_rectangle([x0 - 2, y0 - 2, x0 + cw + 2, y0 + ch + 2], radius=30,
                                             outline=(240, 189, 76, 225), width=4)
        base = Image.alpha_composite(base.convert("RGBA"), bd).convert("RGB")
    if title or subtitle:
        ov = make_top_card_rgba(subtitle, title, pill_rgb=pill_color, max_w=940, y_top=96)
        arr = np.array(base, dtype=np.uint8)
        alpha_blend_rgb(arr, ov, 0, 1.0)
        base = Image.fromarray(arr, "RGB")
    return base


# ─────────────────────────── 2D ANIMATION SCENES (PyCairo pure vectors) ───────────────────────────

def draw_pool_bg(ctx, t):
    pat = cairo.LinearGradient(0, 0, 0, H)
    pat.add_color_stop_rgb(0.0, 0.06, 0.27, 0.41)
    pat.add_color_stop_rgb(0.42, 0.10, 0.47, 0.62)
    pat.add_color_stop_rgb(1.0, 0.05, 0.28, 0.40)
    ctx.set_source(pat)
    ctx.paint()
    for i in range(5):
        y_base = 520 + i * 240
        ctx.move_to(0, H)
        for x in range(0, W + 40, 40):
            yw = y_base + math.sin(x * 0.0085 + t * (1.2 + i * 0.18) + i * 1.3) * 26
            ctx.line_to(x, yw)
        ctx.line_to(W, H)
        ctx.close_path()
        ctx.set_source_rgba(0.45, 0.85, 0.96, 0.08 + i * 0.015)
        ctx.fill()
    for j in range(3):
        y_l = 960 + j * 145
        ctx.set_line_width(4.5 - j)
        ctx.set_source_rgba(1, 1, 1, 0.18 - j * 0.04)
        for seg in range(4):
            xs = ((seg * 340 + t * (45 + j * 12)) % (W + 260)) - 180
            ctx.move_to(xs, y_l + math.sin(t * 2.2 + seg) * 7)
            ctx.curve_to(xs + 45, y_l - 8, xs + 95, y_l + 8, xs + 140, y_l)
            ctx.stroke()


def draw_armband(ctx, cx, cy, scale=1.0, alpha=1.0, angle=0.0, tint=(0.98, 0.62, 0.14)):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(angle)
    ctx.scale(scale, scale)
    rounded_rect(ctx, -98, -110, 196, 232, 68)
    ctx.set_source_rgba(0, 0, 0, 0.22 * alpha)
    ctx.fill()
    grad = cairo.LinearGradient(-95, -120, 95, 110)
    grad.add_color_stop_rgba(0.0, min(1, tint[0] + 0.12), min(1, tint[1] + 0.22), min(1, tint[2] + 0.18), alpha)
    grad.add_color_stop_rgba(0.55, tint[0], tint[1], tint[2], alpha)
    grad.add_color_stop_rgba(1.0, tint[0] * 0.76, tint[1] * 0.68, tint[2] * 0.65, alpha)
    rounded_rect(ctx, -95, -118, 190, 224, 68)
    ctx.set_source(grad)
    ctx.fill_preserve()
    ctx.set_line_width(6)
    ctx.set_source_rgba(1, 1, 1, 0.65 * alpha)
    ctx.stroke()
    ctx.set_source_rgba(0.06, 0.30, 0.44, 0.92 * alpha)
    ctx.save()
    ctx.translate(0, -4)
    ctx.scale(1.0, 1.35)
    ctx.arc(0, 0, 38, 0, 2 * math.pi)
    ctx.restore()
    ctx.fill_preserve()
    ctx.set_line_width(5)
    ctx.set_source_rgba(1, 1, 1, 0.45 * alpha)
    ctx.stroke()
    ctx.save()
    ctx.translate(-44, -68)
    ctx.rotate(-0.45)
    ctx.scale(1.0, 0.45)
    ctx.arc(0, 0, 34, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgba(1, 1, 1, 0.42 * alpha)
    ctx.fill()
    ctx.arc(54, -92, 10, 0, 2 * math.pi)
    ctx.set_source_rgba(1, 1, 1, 0.85 * alpha)
    ctx.fill()
    ctx.arc(54, -92, 5, 0, 2 * math.pi)
    ctx.set_source_rgba(0.95, 0.45, 0.12, alpha)
    ctx.fill()
    ctx.set_line_width(3)
    ctx.set_source_rgba(1, 1, 1, 0.30 * alpha)
    ctx.move_to(-90, 24)
    ctx.line_to(-40, 24)
    ctx.stroke()
    ctx.move_to(40, 24)
    ctx.line_to(90, 24)
    ctx.stroke()
    ctx.restore()


def draw_cairo_pill(ctx, text, cx, cy, font_size=38, bg_rgba=(1, 1, 1, 0.92), fg_rgba=(0.08, 0.12, 0.18, 1),
                    border_rgba=None, pad_x=34, pad_y=16):
    ctx.select_font_face(CAIRO_FAMILY, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(font_size)
    ext = ctx.text_extents(text)
    pw = ext.width + pad_x * 2
    ph = ext.height + pad_y * 2 + 8
    rounded_rect(ctx, cx - pw / 2, cy - ph / 2, pw, ph, ph / 2)
    ctx.set_source_rgba(*bg_rgba)
    ctx.fill_preserve()
    if border_rgba:
        ctx.set_line_width(3.5)
        ctx.set_source_rgba(*border_rgba)
        ctx.stroke()
    else:
        ctx.new_path()
    ctx.set_source_rgba(*fg_rgba)
    ctx.move_to(cx - ext.width / 2 - ext.x_bearing, cy + ext.height / 2 - 4)
    ctx.show_text(text)


def render_anim_armbands(t_local, dur):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    draw_pool_bg(ctx, t_local)
    u = ease_out(t_local / 0.6)
    bob1 = math.sin(t_local * 2.5) * 18
    bob2 = math.sin(t_local * 2.5 + 1.1) * 18
    ctx.save()
    ctx.translate(W / 2, 920)
    ctx.set_dash([18, 16])
    ctx.set_line_width(4)
    ctx.set_source_rgba(1, 0.92, 0.65, 0.42 * u)
    ctx.arc(0, 0, 345, 0, 2 * math.pi)
    ctx.stroke()
    ctx.restore()
    s = 0.65 + 0.55 * u
    draw_armband(ctx, W / 2 - 205, 925 + bob1, scale=s, alpha=u, angle=-0.10 + math.sin(t_local * 1.6) * 0.04,
                 tint=(0.98, 0.58, 0.14))
    draw_armband(ctx, W / 2 + 205, 925 + bob2, scale=s, alpha=u, angle=0.10 - math.sin(t_local * 1.6) * 0.04,
                 tint=(0.98, 0.78, 0.14))
    au = ease_out((t_local - 0.55) / 0.5)
    if au > 0:
        for ax in (W / 2 - 205, W / 2 + 205):
            ay = 690 - math.sin(t_local * 3.0) * 12
            ctx.set_source_rgba(1, 0.95, 0.68, 0.92 * au)
            ctx.set_line_width(8)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.move_to(ax, ay + 46)
            ctx.line_to(ax, ay - 26)
            ctx.stroke()
            ctx.move_to(ax - 22, ay - 2)
            ctx.line_to(ax, ay - 26)
            ctx.line_to(ax + 22, ay - 2)
            ctx.stroke()
    lu = ease_out((t_local - 0.35) / 0.5)
    if lu > 0:
        draw_cairo_pill(ctx, "TEMPORARY TRAINING SUPPORT", W / 2, 1215 + (1 - lu) * 20, font_size=33,
                        bg_rgba=(0.05, 0.20, 0.30, 0.88 * lu), fg_rgba=(1, 0.86, 0.42, lu),
                        border_rgba=(1, 0.82, 0.36, 0.85 * lu))
    arr = surface_to_rgba(surf)[..., :3].copy()
    ov = make_top_card_rgba("SWIMMING ANALOGY", "Inflated Armbands", pill_rgb=(14, 68, 96),
                            accent_rgb=(245, 194, 78), y_top=96)
    return alpha_blend_rgb(arr, ov, 0, ease_out(t_local / 0.35))


def render_anim_free_swim(t_local, dur):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    draw_pool_bg(ctx, t_local + 3.0)
    p = ease_io(clamp((t_local - 0.25) / 1.9))
    ab_alpha = clamp(1.0 - p * 1.15)
    if ab_alpha > 0.02:
        draw_armband(ctx, W / 2 - 205 - p * 160, 910 - p * 290, scale=1.05 - p * 0.35, alpha=ab_alpha,
                     angle=-0.12 - p * 0.4, tint=(0.98, 0.58, 0.14))
        draw_armband(ctx, W / 2 + 205 + p * 160, 910 - p * 290, scale=1.05 - p * 0.35, alpha=ab_alpha,
                     angle=0.12 + p * 0.4, tint=(0.98, 0.78, 0.14))
    su = ease_out((t_local - 0.7) / 0.7)
    if su > 0:
        for k in range(4):
            yy = 965 + (k - 1.5) * 62
            off = t_local * 150
            ctx.set_line_width(9 - k * 1.5)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.set_source_rgba(0.75, 0.96, 1.0, (0.85 - k * 0.18) * su)
            xs = 130 + ((off + k * 120) % 220)
            ctx.move_to(xs, yy)
            ctx.curve_to(xs + 140, yy - 26, xs + 320, yy + 26, xs + 480, yy)
            ctx.stroke()
    cu = ease_out((t_local - 1.15) / 0.55)
    if cu > 0:
        rad = 112 * (0.65 + 0.35 * cu)
        ctx.arc(W / 2, 825, rad + 18, 0, 2 * math.pi)
        ctx.set_source_rgba(0.18, 0.68, 0.46, 0.25 * cu)
        ctx.fill()
        ctx.arc(W / 2, 825, rad, 0, 2 * math.pi)
        ctx.set_source_rgba(0.17, 0.68, 0.46, 0.96 * cu)
        ctx.fill_preserve()
        ctx.set_line_width(8)
        ctx.set_source_rgba(1, 1, 1, 0.9 * cu)
        ctx.stroke()
        ctx.set_line_width(18)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_source_rgba(1, 1, 1, cu)
        ctx.move_to(W / 2 - 48, 825 + 6)
        ctx.line_to(W / 2 - 12, 825 + 42)
        ctx.line_to(W / 2 + 52, 825 - 38)
        ctx.stroke()
        draw_cairo_pill(ctx, "NO SUPPORT NEEDED", W / 2, 1185 + (1 - cu) * 22, font_size=38,
                        bg_rgba=(0.05, 0.20, 0.30, 0.90 * cu), fg_rgba=(1, 1, 1, cu),
                        border_rgba=(0.18, 0.80, 0.54, 0.95 * cu))
    arr = surface_to_rgba(surf)[..., :3].copy()
    ov = make_top_card_rgba("WHEN YOU LEARN TO SWIM", "Skill Is Now Your Own", pill_rgb=(14, 68, 96),
                            accent_rgb=(98, 224, 174), y_top=96)
    return alpha_blend_rgb(arr, ov, 0, ease_out(t_local / 0.35))


def render_anim_heart_lotus(t_local, dur):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    pat = cairo.RadialGradient(W / 2, 880, 60, W / 2, 880, 1080)
    pat.add_color_stop_rgb(0.0, 0.38, 0.14, 0.20)
    pat.add_color_stop_rgb(0.55, 0.20, 0.08, 0.15)
    pat.add_color_stop_rgb(1.0, 0.09, 0.05, 0.12)
    ctx.set_source(pat)
    ctx.paint()
    cx, cy = W / 2, 880
    u = ease_out(t_local / 0.8)
    pulse = 1.0 + 0.045 * math.sin(t_local * 3.0)
    for i in range(3):
        rr = (180 + i * 115 + (t_local * 42) % 115) * (0.7 + 0.3 * u)
        ctx.arc(cx, cy, rr, 0, 2 * math.pi)
        ctx.set_line_width(3)
        ctx.set_source_rgba(0.96, 0.78, 0.35, max(0, 0.26 * (1 - rr / 560)) * u)
        ctx.stroke()
    aura = cairo.RadialGradient(cx, cy, 20, cx, cy, 320 * pulse)
    aura.add_color_stop_rgba(0.0, 1.0, 0.85, 0.42, 0.42 * u)
    aura.add_color_stop_rgba(0.55, 0.94, 0.46, 0.38, 0.16 * u)
    aura.add_color_stop_rgba(1.0, 0.94, 0.46, 0.38, 0.0)
    ctx.set_source(aura)
    ctx.arc(cx, cy, 320 * pulse, 0, 2 * math.pi)
    ctx.fill()
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(t_local * 0.18)
    for k in range(12):
        ctx.save()
        ctx.rotate(k * 2 * math.pi / 12)
        ctx.move_to(0, -255)
        ctx.curve_to(48, -200, 48, -125, 0, -90)
        ctx.curve_to(-48, -125, -48, -200, 0, -255)
        ctx.close_path()
        ctx.set_line_width(2.5)
        ctx.set_source_rgba(0.96, 0.78, 0.35, 0.26 * u)
        ctx.stroke()
        ctx.restore()
    ctx.restore()
    hs = max(0.01, pulse * 1.15 * u)
    ctx.save()
    ctx.translate(cx, cy + 25)
    ctx.scale(hs, hs)
    ctx.move_to(0, 155)
    ctx.curve_to(-210, 20, -225, -145, -105, -175)
    ctx.curve_to(-35, -192, -8, -140, 0, -110)
    ctx.curve_to(8, -140, 35, -192, 105, -175)
    ctx.curve_to(225, -145, 210, 20, 0, 155)
    ctx.close_path()
    hg = cairo.LinearGradient(0, -175, 0, 155)
    hg.add_color_stop_rgba(0.0, 0.98, 0.74, 0.32, 0.22 * u)
    hg.add_color_stop_rgba(1.0, 0.85, 0.30, 0.28, 0.30 * u)
    ctx.set_source(hg)
    ctx.fill_preserve()
    ctx.set_line_width(7)
    ctx.set_source_rgba(0.98, 0.82, 0.42, 0.92 * u)
    ctx.stroke()
    ctx.restore()
    bloom = ease_out(clamp((t_local - 0.25) / 1.1))
    bs = max(0.01, bloom * 1.15)
    ctx.save()
    ctx.translate(cx, cy + 48)
    ctx.scale(bs, bs)
    for k in range(8):
        ang = (k - 3.5) * 0.38 * bloom
        ctx.save()
        ctx.rotate(ang)
        ctx.move_to(0, 26)
        ctx.curve_to(38, -22, 34, -95, 0, -124)
        ctx.curve_to(-34, -95, -38, -22, 0, 26)
        ctx.close_path()
        pg = cairo.LinearGradient(0, -124, 0, 26)
        pg.add_color_stop_rgba(0.0, 1.0, 0.92, 0.94, 0.95)
        pg.add_color_stop_rgba(0.65, 0.95, 0.50, 0.65, 0.95)
        pg.add_color_stop_rgba(1.0, 0.78, 0.24, 0.42, 0.95)
        ctx.set_source(pg)
        ctx.fill_preserve()
        ctx.set_line_width(2.5)
        ctx.set_source_rgba(1, 0.92, 0.68, 0.85)
        ctx.stroke()
        ctx.restore()
    ctx.arc(0, 8, 22, 0, 2 * math.pi)
    ctx.set_source_rgba(0.99, 0.82, 0.28, 1)
    ctx.fill_preserve()
    ctx.set_line_width(3)
    ctx.set_source_rgba(0.65, 0.35, 0.08, 0.8)
    ctx.stroke()
    ctx.restore()
    lu = ease_out((t_local - 0.55) / 0.55)
    if lu > 0:
        draw_cairo_pill(ctx, "AWAKEN WHAT IS ALREADY WITHIN", W / 2, 1235 + (1 - lu) * 20, font_size=33,
                        bg_rgba=(0.24, 0.08, 0.14, 0.90 * lu), fg_rgba=(1, 0.88, 0.48, lu),
                        border_rgba=(0.95, 0.74, 0.32, 0.90 * lu))
    arr = surface_to_rgba(surf)[..., :3].copy()
    ov = make_top_card_rgba("THE JĪVA'S NATURE", "Bhakti Lives in the Heart", pill_rgb=(74, 24, 34),
                            accent_rgb=(245, 198, 86), y_top=96)
    return alpha_blend_rgb(arr, ov, 0, ease_out(t_local / 0.35))


def render_anim_no_tubes(t_local, dur):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    draw_pool_bg(ctx, t_local + 6.0)
    cx, cy = W / 2, 875
    u = ease_out(t_local / 0.55)
    bob = math.sin(t_local * 2.2) * 10
    tu = max(0.01, u)
    ctx.save()
    ctx.translate(cx, cy + bob)
    ctx.scale(tu, tu)
    ctx.arc(0, 14, 212, 0, 2 * math.pi)
    ctx.set_source_rgba(0, 0, 0, 0.28)
    ctx.fill()
    ctx.save()
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    ctx.arc(0, 0, 210, 0, 2 * math.pi)
    ctx.new_sub_path()
    ctx.arc(0, 0, 96, 0, 2 * math.pi)
    tg = cairo.RadialGradient(-60, -60, 40, 0, 0, 220)
    tg.add_color_stop_rgb(0.0, 0.34, 0.72, 0.98)
    tg.add_color_stop_rgb(0.65, 0.14, 0.45, 0.84)
    tg.add_color_stop_rgb(1.0, 0.08, 0.24, 0.56)
    ctx.set_source(tg)
    ctx.fill()
    ctx.restore()
    ctx.save()
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    ctx.arc(0, 0, 210, 0, 2 * math.pi)
    ctx.new_sub_path()
    ctx.arc(0, 0, 96, 0, 2 * math.pi)
    ctx.clip()
    for a in (0, math.pi / 2, math.pi, 3 * math.pi / 2):
        ctx.save()
        ctx.rotate(a + 0.35)
        ctx.rectangle(-34, -220, 68, 130)
        ctx.set_source_rgba(1, 1, 1, 0.85)
        ctx.fill()
        ctx.restore()
    ctx.restore()
    ctx.set_line_width(7)
    ctx.set_source_rgba(1, 1, 1, 0.7)
    ctx.arc(0, 0, 210, 0, 2 * math.pi)
    ctx.stroke()
    ctx.new_sub_path()
    ctx.arc(0, 0, 96, 0, 2 * math.pi)
    ctx.stroke()
    ctx.restore()
    xp = ease_out(clamp((t_local - 0.45) / 0.50))
    if xp > 0:
        ctx.save()
        ctx.translate(cx, cy + bob)
        ctx.set_line_width(24)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_source_rgba(0.88, 0.22, 0.20, 0.96)
        ctx.new_path()
        ctx.arc(0, 0, 232, -math.pi / 2, -math.pi / 2 + 2 * math.pi * xp)
        ctx.stroke()
        sp = ease_out(clamp((t_local - 0.75) / 0.35))
        if sp > 0:
            x1, y1 = -164, -164
            ctx.move_to(x1, y1)
            ctx.line_to(x1 + 328 * sp, y1 + 328 * sp)
            ctx.stroke()
        ctx.restore()
    lu = ease_out((t_local - 1.1) / 0.5)
    if lu > 0:
        draw_cairo_pill(ctx, "SWIMMING COMES FROM YOUR ABILITY", W / 2, 1225 + (1 - lu) * 18, font_size=32,
                        bg_rgba=(0.05, 0.20, 0.30, 0.90 * lu), fg_rgba=(1, 0.88, 0.42, lu),
                        border_rgba=(1, 0.82, 0.36, 0.90 * lu))
    arr = surface_to_rgba(surf)[..., :3].copy()
    ov = make_top_card_rgba("NOT EXTERNAL SUPPORT", "Not the Rubber Tubes", pill_rgb=(120, 28, 28),
                            accent_rgb=(255, 204, 102), y_top=96, icon="cross")
    return alpha_blend_rgb(arr, ov, 0, ease_out(t_local / 0.35))


ANIM_REGISTRY = {
    "armbands": render_anim_armbands,
    "free_swim": render_anim_free_swim,
    "heart_lotus": render_anim_heart_lotus,
    "no_tubes": render_anim_no_tubes,
}


# ─────────────────────────── SPEC LOADING & COMPOSITING ───────────────────────────

def load_spec(spec_path: str | Path | None, caption_path: str | Path | None = None):
    """Return dict with photos, anims, keypoints, progress_bar. Relative asset paths resolve against spec dir."""
    empty = {"photos": [], "anims": [], "keypoints": [], "progress_bar": False, "meta": {}}
    if not spec_path:
        return empty
    p = Path(spec_path).resolve()
    spec = json.loads(p.read_text(encoding="utf-8"))
    base = p.parent

    def c3(v, default):
        if not v:
            return default
        return (int(v[0]), int(v[1]), int(v[2]))

    photos = []
    for item in spec.get("photos", []):
        f = Path(item["file"])
        if not f.is_absolute():
            f = base / f
        pill = c3(item.get("pill"), (92, 27, 27))
        kicker = item.get("kicker", "")
        title = item.get("title", "")
        if item.get("prebaked", False):
            arr = np.array(Image.open(f).convert("RGB"), dtype=np.uint8)
        else:
            fx, fy = item.get("focus", [0.5, 0.5])
            im = make_framed_photo(f, mode=item.get("mode", "cover"), fx=float(fx), fy=float(fy),
                                   title=title, subtitle=kicker, pill_color=pill)
            arr = np.array(im, dtype=np.uint8)
        photos.append((float(item["start"]), float(item["end"]), arr))

    anims = []
    for item in spec.get("animations", []):
        kind = item.get("kind")
        if kind not in ANIM_REGISTRY:
            raise ValueError(f"unknown animation kind: {kind}")
        anims.append((float(item["start"]), float(item["end"]), ANIM_REGISTRY[kind]))

    keypoints = []
    for item in spec.get("keypoints", []):
        pill = c3(item.get("pill"), (74, 22, 26))
        accent = c3(item.get("accent"), (245, 198, 86))
        if item.get("type") == "equation":
            arr = make_equation_card_rgba(item["left"], item["right"], kicker=item.get("kicker", "KEY CONCEPT"),
                                          y_top=40, bg_rgb=pill, accent_rgb=accent)
        else:
            arr = make_top_card_rgba(item.get("kicker", ""), item.get("title", ""), pill_rgb=pill,
                                     accent_rgb=accent, y_top=40, icon=item.get("icon"))
        keypoints.append((float(item["start"]), float(item["end"]), arr, int(item.get("y", 1270))))

    max_end = max([x[0] for x in [(ph[1],) for ph in photos] + [(a[1],) for a in anims] + [(k[1],) for k in keypoints]] or [0])
    duration = max(spec.get("duration", 0), max_end + 0.5)
    watermark = make_watermark_patch(spec["watermark"]) if spec.get("watermark") else None
    return {"photos": photos, "anims": anims, "keypoints": keypoints, "watermark": watermark,
            "progress_bar": bool(spec.get("progress_bar", True)), "meta": spec.get("meta", {}),
            "asset_dir": base, "duration": duration}


def probe_video(video: str) -> dict:
    e = subprocess.run([ffmpeg_exe(), "-i", str(video)], capture_output=True, text=True).stderr
    m = re.search(r"Stream #0:0.*?(\d{2,5})x(\d{2,5})", e)
    if not m:
        raise RuntimeError("could not probe video dimensions")
    w, h = int(m.group(1)), int(m.group(2))
    sar = re.search(r"SAR (\d+):(\d+)", e)
    sn, sd = (int(sar.group(1)), int(sar.group(2))) if sar else (1, 1)
    dur_m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", e)
    dur = int(dur_m.group(1)) * 3600 + int(dur_m.group(2)) * 60 + float(dur_m.group(3)) if dur_m else 0.0
    return {"w": w, "h": h, "sar": (sn, sd), "duration": dur}


def source_filter(info: dict, tw: int = W, th: int = H, fps: int = FPS) -> str:
    """Square-pixel cover filter correcting anamorphic SAR (e.g. 1080x1080 SAR 45:73 -> 1184x1920 crop center)."""
    w, h = info["w"], info["h"]
    sn, sd = info["sar"]
    src_aspect = (w * sn) / (h * sd)
    tgt_aspect = tw / th
    if src_aspect >= tgt_aspect:
        nh = th
        nw = int(round(nh * src_aspect))
        x, y = (nw - tw) // 2, 0
    else:
        nw = tw
        nh = int(round(nw / src_aspect))
        x, y = 0, (nh - th) // 2
    return f"scale={nw}:{nh}:flags=lanczos,crop={tw}:{th}:{x}:{y},setsar=1,fps={fps}"


def render_full(video: str, chunks: list[dict], spec: dict, out_path: str,
                tw: int = W, th: int = H, fps: int = FPS, progress: bool = True) -> None:
    info = probe_video(video)
    flt = source_filter(info, tw, th, fps)
    duration = info["duration"] or spec.get("duration") or (chunks[-1]["end"] if chunks else 0)
    photos = spec.get("photos", [])
    anims = spec.get("anims", [])
    keypoints = spec.get("keypoints", [])
    watermark = spec.get("watermark")
    cap_imgs = [(c["start"], c["end"], make_caption_rgba(c["lines"]), c["lines"]) for c in chunks]
    bar_rgb = np.array([242, 193, 78], dtype=np.uint8)
    use_bar = bool(spec.get("progress_bar", False))
    fade_d = float(spec.get("meta", {}).get("fade", 0.28))
    cap_top = th - 420

    dec_cmd = [ffmpeg_exe(), "-loglevel", "error", "-i", str(video), "-vf", flt,
               "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    enc_cmd = [ffmpeg_exe(), "-y", "-loglevel", "error",
               "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{tw}x{th}", "-r", str(fps), "-i", "-",
               "-i", str(video), "-map", "0:v", "-map", "1:a",
               "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-profile:v", "high", "-level", "4.2",
               "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
               "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
               "-movflags", "+faststart", "-shortest", str(out_path)]
    dec = subprocess.Popen(dec_cmd, stdout=subprocess.PIPE)
    enc = subprocess.Popen(enc_cmd, stdin=subprocess.PIPE)
    fbytes = tw * th * 3
    fidx = 0
    t0 = time.time()
    try:
        while True:
            raw = dec.stdout.read(fbytes)
            if len(raw) < fbytes:
                break
            t = fidx / fps
            frame = np.frombuffer(raw, dtype=np.uint8).reshape((th, tw, 3)).copy()
            in_cutaway = False
            for s, e, p_arr in photos:
                if s <= t < e:
                    alpha = min(1.0, ease_out((t - s) / fade_d), ease_out((e - t) / fade_d))
                    if alpha >= 0.995:
                        frame = p_arr.copy()
                    else:
                        frame = np.clip(frame.astype(np.float32) * (1 - alpha) + p_arr.astype(np.float32) * alpha, 0, 255).astype(np.uint8)
                    in_cutaway = True
                    break
            if not in_cutaway:
                for s, e, fn in anims:
                    if s <= t < e:
                        alpha = min(1.0, ease_out((t - s) / fade_d), ease_out((e - t) / fade_d))
                        a_arr = fn(t - s, e - s)
                        if alpha >= 0.995:
                            frame = a_arr
                        else:
                            frame = np.clip(frame.astype(np.float32) * (1 - alpha) + a_arr.astype(np.float32) * alpha, 0, 255).astype(np.uint8)
                        in_cutaway = True
                        break
            if not in_cutaway:
                for s, e, ov_arr, y_off in keypoints:
                    if s <= t < e:
                        alpha = min(1.0, ease_out((t - s) / 0.26), ease_out((e - t) / 0.24))
                        alpha_blend_rgb(frame, ov_arr, y_off, alpha)
                        break
            if use_bar and duration > 0:
                bw = int(round(tw * clamp(t / duration)))
                if bw > 0:
                    frame[0:6, :bw] = bar_rgb
            # captions ALWAYS last layer
            for s, e, c_arr, _ in cap_imgs:
                if s <= t < e:
                    alpha = min(1.0, ease_out((t - s) / 0.12), ease_out((e - t) / 0.12))
                    alpha_blend_rgb(frame, c_arr, cap_top, alpha)
                    break
            if watermark:
                wm_patch, wm_x, wm_y = watermark
                alpha_blend_rgb(frame, wm_patch, wm_y, 1.0, x_offset=wm_x)
            enc.stdin.write(frame.tobytes())
            fidx += 1
            if fidx % 450 == 0:
                print(f"    frame {fidx} ({t:.1f}s) elapsed {time.time() - t0:.1f}s", flush=True)
    finally:
        dec.stdout.close()
        dec.wait()
        enc.stdin.close()
        rc = enc.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg encode failed (rc={rc})")
    print(f"Rendered {fidx} frames in {time.time() - t0:.1f}s -> {out_path}")


def render_proof(video: str, chunks: list[dict], spec: dict, out_png: str, at_sec: float = 5.0) -> str:
    """Save visual proof sheet of all spec cutaways/cards on a speaker frame."""
    info = probe_video(video)
    flt = source_filter(info, W, H, FPS)
    png = str(Path("/tmp/opencode") / "caption_proof_speaker.png")
    Path("/tmp/opencode").mkdir(parents=True, exist_ok=True)
    subprocess.run([ffmpeg_exe(), "-y", "-loglevel", "error", "-ss", str(at_sec), "-i", str(video),
                    "-vf", flt, "-frames:v", "1", png], check=True)
    spk = np.array(Image.open(png).convert("RGB"), dtype=np.uint8)
    sample_lines = chunks[0]["lines"] if chunks else ["Sample caption line", "with sādhana & bhakti."]
    wm = spec.get("watermark")

    def add_wm(fr):
        if wm:
            wm_patch, wm_x, wm_y = wm
            alpha_blend_rgb(fr, wm_patch, wm_y, 1.0, x_offset=wm_x)
        return fr

    thumbs = []
    for s, e, arr in spec.get("photos", []):
        fr = arr.copy()
        alpha_blend_rgb(fr, make_caption_rgba(sample_lines), H - 420, 1.0)
        add_wm(fr)
        thumbs.append((f"photo {s:.1f}-{e:.1f}s", Image.fromarray(fr)))
    for s, e, fn in spec.get("anims", []):
        dur = e - s
        arr = fn(dur * 0.68, dur)
        alpha_blend_rgb(arr, make_caption_rgba(sample_lines), H - 420, 1.0)
        add_wm(arr)
        thumbs.append((f"anim {s:.1f}-{e:.1f}s", Image.fromarray(arr)))
    for s, e, ov, y_off in spec.get("keypoints", []):
        fr = spk.copy()
        alpha_blend_rgb(fr, ov, y_off, 1.0)
        alpha_blend_rgb(fr, make_caption_rgba(sample_lines), H - 420, 1.0)
        add_wm(fr)
        thumbs.append((f"card {s:.1f}-{e:.1f}s", Image.fromarray(fr)))
    if not thumbs:
        fr = spk.copy()
        alpha_blend_rgb(fr, make_caption_rgba(sample_lines), H - 420, 1.0)
        add_wm(fr)
        thumbs.append(("speaker", Image.fromarray(fr)))
    cols, tw, th = 4, 270, 480
    rows = (len(thumbs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * th), (18, 18, 20))
    dr = ImageDraw.Draw(sheet)
    for i, (label, im) in enumerate(thumbs):
        r, c = divmod(i, cols)
        sheet.paste(im.resize((tw, th), Image.Resampling.LANCZOS), (c * tw, r * th))
        dr.rectangle([c * tw, r * th, c * tw + tw, r * th + 26], fill=(0, 0, 0))
        dr.text((c * tw + 6, r * th + 5), label, fill=(255, 220, 90))
    sheet.save(out_png)
    return out_png


def write_word_json(words: list[dict], path: str) -> str:
    Path(path).write_text(json.dumps(words, ensure_ascii=False, indent=1), encoding="utf-8")
    return path
