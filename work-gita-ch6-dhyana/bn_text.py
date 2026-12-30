"""Bengali (and mixed Bengali + Latin) text as crisp RGBA Cairo surfaces.

Shaped by Pillow + RAQM at 2x density; Latin words such as "WhatsApp" fall back
to Noto Sans Bold so no tofu boxes ever appear. All sizes/positions are logical
1080x1920 units. Use blit() while the Cairo context is in logical coordinates.
"""
from functools import lru_cache
import numpy as np
import cairo
from PIL import Image, ImageDraw, ImageFont, ImageFilter, features

DENSITY = 2
NOTO = "/usr/share/fonts/truetype/noto/"
SERIF_B = NOTO + "NotoSerifBengali-Bold.ttf"
SANS_B = NOTO + "NotoSansBengali-Bold.ttf"
SANS_R = NOTO + "NotoSansBengali-Regular.ttf"
LATIN_B = NOTO + "NotoSans-Bold.ttf"
LATIN_R = NOTO + "NotoSans-Regular.ttf"

assert features.check("raqm"), "Pillow RAQM required for Bengali shaping"


def _pil_color(c):
    c = tuple(c)
    if len(c) == 3:
        c = c + (255,)
    if max(c[:3]) <= 1.0:
        return (int(round(c[0] * 255)), int(round(c[1] * 255)), int(round(c[2] * 255)),
                int(round(c[3] * 255 if c[3] <= 1.0 else c[3])))
    return (int(c[0]), int(c[1]), int(c[2]), int(c[3]))


def _font(path, size_logical):
    return ImageFont.truetype(path, max(8, int(round(size_logical * DENSITY))),
                              layout_engine=ImageFont.Layout.RAQM)


def _is_latin(ch):
    return (ch.isascii() and ch.isalnum()) or ch in "@#%&+._/\\'-"


def _split_runs(s):
    """Split into (run, is_latin) runs; spaces stay with the current run."""
    runs, cur, cur_lat = [], "", None
    for ch in s:
        lat = cur_lat if ch.isspace() and cur_lat is not None else _is_latin(ch)
        if cur_lat is None:
            cur_lat = lat; cur = ch
        elif lat == cur_lat:
            cur += ch
        else:
            runs.append((cur, cur_lat)); cur = ch; cur_lat = lat
    if cur:
        runs.append((cur, cur_lat))
    return runs


def _line_runs(line, f_bn, f_lat):
    return [(run, f_lat if lat else f_bn) for run, lat in _split_runs(line)]


def _line_width(draw, line, f_bn, f_lat):
    return sum(draw.textlength(run, font=f) for run, f in _line_runs(line, f_bn, f_lat))


def _wrap_mixed(draw, text, f_bn, f_lat, max_w_px):
    out = []
    for para in str(text).split("\n"):
        cur = ""
        for word in para.split():
            trial = (cur + " " + word).strip()
            if _line_width(draw, trial, f_bn, f_lat) <= max_w_px:
                cur = trial
                continue
            if cur:
                out.append(cur); cur = ""
            if _line_width(draw, word, f_bn, f_lat) <= max_w_px:
                cur = word
            else:
                piece = ""
                for ch in word:
                    if _line_width(draw, piece + ch, f_bn, f_lat) > max_w_px and piece:
                        out.append(piece); piece = ch
                    else:
                        piece += ch
                cur = piece
        if cur:
            out.append(cur)
    return out or [""]


def _draw_line(draw, x, baseline, line, f_bn, f_lat, fill, **kw):
    for run, f in _line_runs(line, f_bn, f_lat):
        draw.text((x, baseline), run, font=f, fill=fill, anchor="ls", **kw)
        x += draw.textlength(run, font=f)


def _to_surface(img):
    """Pillow RGBA -> premultiplied Cairo ARGB32 surface (copies pixels into surface memory)."""
    arr = np.asarray(img, dtype=np.float32)
    a = arr[..., 3] / 255.0
    q = np.empty(arr.shape, dtype=np.uint8)
    q[..., 0] = np.clip(arr[..., 2] * a, 0, 255).round().astype(np.uint8)  # B
    q[..., 1] = np.clip(arr[..., 1] * a, 0, 255).round().astype(np.uint8)  # G
    q[..., 2] = np.clip(arr[..., 0] * a, 0, 255).round().astype(np.uint8)  # R
    q[..., 3] = arr[..., 3].round().astype(np.uint8)
    h, w = q.shape[:2]
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    buf = np.ndarray((h, w, 4), dtype=np.uint8, buffer=surf.get_data())
    buf[:] = q
    surf.mark_dirty()
    return surf


@lru_cache(maxsize=20)
def text_surface(text, max_w=900, size=52, font_path=SANS_B, fg=(255, 248, 230, 255),
                 align="center", max_lines=3, shadow=0.55, line_spacing=1.28,
                 stroke=None, stroke_w=0, min_size=28, pad=8):
    """Transparent RGBA surface holding shaped text with an optional soft dark shadow.

    Returns (surface, width_logical, height_logical). Actual pixels are 2x.
    """
    text = str(text).replace("•", "—").replace("◆", "")
    fg = _pil_color(fg)
    if stroke is not None:
        stroke = _pil_color(stroke)
    max_w_px = int(max_w * DENSITY)
    dummy = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    sz = size
    while True:
        f_bn = _font(font_path, sz)
        f_lat = _font(LATIN_B, sz * 0.94)
        lines = _wrap_mixed(dummy, text, f_bn, f_lat, max_w_px - pad * 2 * DENSITY)
        if len(lines) <= max_lines or sz <= min_size:
            break
        sz -= 1
    lh = sz * line_spacing * DENSITY
    asc = max(f_bn.getmetrics()[0], f_lat.getmetrics()[0])
    desc = max(f_bn.getmetrics()[1], f_lat.getmetrics()[1])
    widths = [_line_width(dummy, l, f_bn, f_lat) for l in lines]
    tw = int(max(widths)) if widths else 1
    th = int(asc + desc + (len(lines) - 1) * lh + sz * 0.10 * DENSITY)
    m = int(pad * DENSITY + (18 * DENSITY if shadow else 0))
    Wp, Hp = tw + 2 * m, th + 2 * m
    base = Image.new("RGBA", (Wp, Hp), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", (Wp, Hp), (0, 0, 0, 0))
        ds = ImageDraw.Draw(sh)
        for i, ln in enumerate(lines):
            x = m + (tw - widths[i]) / 2 if align == "center" else m
            _draw_line(ds, x, m + asc + i * lh + sz * 0.10 * DENSITY, ln, f_bn, f_lat, (0, 0, 0, int(255 * shadow)))
        sh = sh.filter(ImageFilter.GaussianBlur(4.5 * DENSITY))
        base.alpha_composite(sh)
    d = ImageDraw.Draw(base)
    for i, ln in enumerate(lines):
        x = m + (tw - widths[i]) / 2 if align == "center" else m
        baseline = m + asc + i * lh
        kw = {}
        if stroke and stroke_w:
            kw = dict(stroke_width=int(stroke_w * DENSITY), stroke_fill=stroke)
        _draw_line(d, x, baseline, ln, f_bn, f_lat, fg, **kw)
    return _to_surface(base), Wp / DENSITY, Hp / DENSITY


@lru_cache(maxsize=10)
def caption_surface(text, max_w=960, size=40, max_lines=2):
    """Frosted white rounded pill with small bold black Bengali text, shaped by RAQM."""
    text = str(text).replace("•", "—")
    fg = (16, 14, 18, 255)
    pad_x, pad_y = 34, 20
    max_text_px = int((max_w - pad_x * 2) * DENSITY)
    dummy = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    sz = size
    while True:
        f_bn = _font(SANS_B, sz)
        f_lat = _font(LATIN_B, sz * 0.94)
        lines = _wrap_mixed(dummy, text, f_bn, f_lat, max_text_px)
        if len(lines) <= max_lines or sz <= 28:
            break
        sz -= 1
    lh = sz * 1.42 * DENSITY
    asc = max(f_bn.getmetrics()[0], f_lat.getmetrics()[0])
    desc = max(f_bn.getmetrics()[1], f_lat.getmetrics()[1])
    widths = [_line_width(dummy, l, f_bn, f_lat) for l in lines]
    pw = int(min(max_w * DENSITY, max(widths) + pad_x * 2 * DENSITY))
    ph = int(len(lines) * lh + pad_y * 2 * DENSITY)
    m = int(18 * DENSITY)
    Wp, Hp = pw + 2 * m, ph + 2 * m
    base = Image.new("RGBA", (Wp, Hp), (0, 0, 0, 0))
    sh = Image.new("RGBA", (Wp, Hp), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([m, m + 5 * DENSITY, m + pw, m + ph + 5 * DENSITY],
                                         radius=26 * DENSITY, fill=(0, 0, 0, 130))
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7 * DENSITY)))
    d = ImageDraw.Draw(base)
    d.rounded_rectangle([m, m, m + pw, m + ph], radius=26 * DENSITY,
                        fill=(255, 250, 242, 224), outline=(255, 224, 150, 235), width=int(2.2 * DENSITY))
    block_h = asc + desc + (len(lines) - 1) * lh
    top = m + (ph - block_h) / 2
    for i, ln in enumerate(lines):
        x = m + (pw - widths[i]) / 2
        _draw_line(d, x, top + asc + i * lh, ln, f_bn, f_lat, fg)
    return _to_surface(base), Wp / DENSITY, Hp / DENSITY


def blit(ctx, surf, x, y, anchor="tl", alpha=1.0, scale=1.0):
    """Blit a 2x-density surface in logical coordinates (caller context scaled 2x for 4K).

    anchor: tl (top-left), tc (top-center), c (center), bc (bottom-center), br (bottom-right).
    """
    sw, sh = surf.get_width() / DENSITY, surf.get_height() / DENSITY
    if anchor == "tc":
        x -= sw / 2
    elif anchor == "c":
        x -= sw / 2; y -= sh / 2
    elif anchor == "bc":
        x -= sw / 2; y -= sh
    elif anchor == "br":
        x -= sw; y -= sh
    elif anchor == "tr":
        x -= sw
    ctx.save()
    ctx.translate(x, y)
    k = scale / DENSITY
    ctx.scale(k, k)
    ctx.set_source_surface(surf, 0, 0)
    ctx.get_source().set_filter(cairo.FILTER_BILINEAR)
    ctx.paint_with_alpha(max(0.0, min(1.0, alpha)))
    ctx.restore()


def text_size(surf):
    return surf.get_width() / DENSITY, surf.get_height() / DENSITY
