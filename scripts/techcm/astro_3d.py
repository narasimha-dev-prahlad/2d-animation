"""Shared ray-shaded 3D sphere sprites and perspective-projected 3D props for 2D hybrid astrology films.

Import as:
    from techcm import astro_3d as a3

Uses numpy for cached ray-shaded planets (split back/front Saturn rings + shadow) and pycairo
for fast perspective 3D props (armillary rings, Gemini pillars, crystal, coins, bars, diya, eclipse,
house, heart, shield). Zero edits to other engine files; zero external downloads.
"""
from math import cos, sin, pi, sqrt
import numpy as np
from .core import cairo

TAU = 2.0 * pi
_CACHE = {}
_BUFS = []


def _hex(c):
    c = c.lstrip("#")
    return (int(c[0:2], 16) / 255.0, int(c[2:4], 16) / 255.0, int(c[4:6], 16) / 255.0)


def _src(ctx, c, a=1.0):
    r, g, b = _hex(c)
    ctx.set_source_rgba(r, g, b, a)


def _array_to_surface(rgba):
    h, w, _ = rgba.shape
    a = np.clip(rgba[..., 3:4], 0.0, 1.0)
    rgb = np.clip(rgba[..., :3], 0.0, 1.0) * a
    bgra = np.empty((h, w, 4), dtype=np.uint8)
    bgra[..., 0] = (rgb[..., 2] * 255.0).astype(np.uint8)
    bgra[..., 1] = (rgb[..., 1] * 255.0).astype(np.uint8)
    bgra[..., 2] = (rgb[..., 0] * 255.0).astype(np.uint8)
    bgra[..., 3] = (a[..., 0] * 255.0).astype(np.uint8)
    buf = bytearray(np.ascontiguousarray(bgra).tobytes())
    surf = cairo.ImageSurface.create_for_data(buf, cairo.FORMAT_ARGB32, w, h, w * 4)
    _BUFS.append(buf)
    return surf


def _fbm(x, y, octaves=3):
    val = np.zeros_like(x)
    amp, freq = 0.5, 1.0
    for i in range(octaves):
        val += amp * (np.sin(x * freq + i * 1.7) * np.cos(y * freq * 1.3 - i * 0.9)
                      + 0.5 * np.sin((x * 0.7 + y * 1.1) * freq + i * 2.3))
        freq *= 2.05
        amp *= 0.48
    return val


def planet_surface(kind, size=420):
    """Cached ray-shaded 3D planet ImageSurface (supports all 9 Navagraha slugs)."""
    key = (kind, size)
    if key in _CACHE:
        return _CACHE[key]

    w = h = size
    r_sphere = 0.25 if kind == "shani" else (0.31 if kind == "budha" else 0.34)
    yy, xx = np.mgrid[-0.5:0.5:complex(h), -0.5:0.5:complex(w)].astype(np.float32)
    dist = np.sqrt(xx * xx + yy * yy)

    lx, ly, lz = -0.52, -0.56, 0.64
    ln = sqrt(lx * lx + ly * ly + lz * lz)
    lx, ly, lz = lx / ln, ly / ln, lz / ln

    out = np.zeros((h, w, 4), dtype=np.float32)
    aura_cols = {
        "shani": (0.45, 0.78, 0.98), "guru": (0.99, 0.74, 0.24),
        "budha": (0.18, 0.88, 0.76), "rahu": (0.95, 0.32, 0.52),
        "ketu": (0.96, 0.58, 0.18), "mangal": (0.98, 0.38, 0.26),
        "surya": (1.0, 0.84, 0.38), "chandra": (0.82, 0.88, 0.98),
        "shukra": (0.98, 0.62, 0.82),
    }
    ac = np.array(aura_cols.get(kind, (0.3, 0.85, 0.85)), dtype=np.float32)
    glow_rad = r_sphere * 1.48
    glow = np.exp(-np.maximum(0.0, dist - r_sphere * 0.88) ** 2 / ((r_sphere * 0.32) ** 2))
    glow *= np.clip(1.0 - dist / (glow_rad * 1.15), 0.0, 1.0)
    glow_strength = 0.52 if kind in ("guru", "budha", "surya", "sun") else 0.42
    out[..., :3] += ac * (glow[..., None] * glow_strength)
    out[..., 3] = np.clip(out[..., 3] + glow * glow_strength * 0.75, 0.0, 1.0)

    def _compose_ring(front_pass):
        if kind != "shani":
            return
        roll = -0.32
        cr, sr = cos(roll), sin(roll)
        rx, ry = xx * cr - yy * sr, xx * sr + yy * cr
        tilt = 0.32
        mask_side = (ry >= 0.0) if front_pass else (ry < 0.0)
        rr = np.sqrt(rx * rx + (ry / tilt) ** 2)
        in_ring = mask_side & (rr >= r_sphere * 1.24) & (rr <= r_sphere * 1.98)
        if not np.any(in_ring):
            return
        u = (rr - r_sphere * 1.24) / (r_sphere * 0.74)
        band = np.clip(0.58 + 0.28 * np.sin(u * 38.0) + 0.16 * np.sin(u * 13.0)
                       - 0.42 * np.exp(-((u - 0.62) / 0.045) ** 2), 0.08, 1.0)
        edge_fade = np.clip(u * 8.0, 0.0, 1.0) * np.clip((1.0 - u) * 7.0, 0.0, 1.0)
        ra = band * edge_fade * 0.88
        shadow = np.ones_like(rr)
        if not front_pass:
            sh = np.exp(-((rx - r_sphere * 0.28) / (r_sphere * 0.68)) ** 2)
            shadow = 1.0 - 0.68 * sh * np.clip(-ry / (r_sphere * 0.25), 0.0, 1.0)
        c_inner = np.array([0.99, 0.86, 0.56], dtype=np.float32)
        c_outer = np.array([0.42, 0.82, 0.90], dtype=np.float32)
        col = c_inner * (1.0 - u[..., None] * 0.55) + c_outer * (u[..., None] * 0.55)
        col *= (0.72 + 0.42 * np.sin(u[..., None] * 22.0) * 0.25) * shadow[..., None]
        a_m = np.where(in_ring, ra, 0.0)[..., None]
        out[..., :3] = out[..., :3] * (1.0 - a_m) + col * a_m
        out[..., 3] = np.clip(out[..., 3] + a_m[..., 0] * (1.0 - out[..., 3]), 0.0, 1.0)

    _compose_ring(front_pass=False)

    inside = dist <= r_sphere
    aa = np.clip((r_sphere - dist) / (1.0 / w * 1.6), 0.0, 1.0)
    nz_sq = np.maximum(0.0, r_sphere * r_sphere - xx * xx - yy * yy)
    nx = np.where(inside, xx / r_sphere, 0.0)
    ny = np.where(inside, yy / r_sphere, 0.0)
    nz = np.where(inside, np.sqrt(nz_sq) / r_sphere, 0.0)

    lat = np.arcsin(np.clip(ny, -1.0, 1.0))
    lon = np.arctan2(nx, np.maximum(nz, 1e-4))
    turb = _fbm(lon * 3.0, lat * 6.0, 3)

    if kind == "shani":
        bands = 0.5 + 0.5 * np.sin(lat * 18.0 + turb * 0.65)
        albedo = np.array([0.88, 0.78, 0.54]) * bands[..., None] + np.array([0.46, 0.64, 0.76]) * (1.0 - bands[..., None])
        ambient, spec_k, spec_p = 0.22, 0.28, 18.0
    elif kind == "guru":
        bands = 0.5 + 0.5 * np.sin(lat * 14.0 + turb * 1.1)
        swirl = np.exp(-(((lon - 0.36) / 0.28) ** 2 + ((lat - 0.22) / 0.14) ** 2))
        albedo = np.array([0.99, 0.84, 0.48]) * bands[..., None] + np.array([0.74, 0.40, 0.14]) * (1.0 - bands[..., None])
        albedo = albedo * (1.0 - swirl[..., None] * 0.65) + np.array([0.95, 0.38, 0.22]) * (swirl[..., None] * 0.65)
        ambient, spec_k, spec_p = 0.24, 0.32, 22.0
    elif kind == "budha":
        v = np.clip(0.5 + 0.5 * np.sin(lon * 9.0 + turb * 2.2) * np.cos(lat * 9.0 - turb * 1.8), 0.0, 1.0)
        albedo = np.array([0.14, 0.86, 0.78]) * v[..., None] + np.array([0.05, 0.36, 0.44]) * (1.0 - v[..., None])
        albedo += np.array([0.78, 1.0, 0.94]) * (np.clip(v - 0.72, 0.0, 1.0)[..., None] * 0.9)
        ambient, spec_k, spec_p = 0.28, 0.65, 36.0
    elif kind == "rahu":
        v = np.clip(0.5 + 0.5 * turb, 0.0, 1.0)
        albedo = np.array([0.16, 0.06, 0.14]) * (1.0 - v[..., None] * 0.5) + np.array([0.48, 0.12, 0.32]) * (v[..., None] * 0.5)
        ambient, spec_k, spec_p = 0.32, 0.40, 24.0
    elif kind == "ketu":
        v = np.clip(0.5 + 0.5 * turb, 0.0, 1.0)
        albedo = np.array([0.22, 0.10, 0.06]) * (1.0 - v[..., None] * 0.5) + np.array([0.62, 0.30, 0.12]) * (v[..., None] * 0.5)
        ambient, spec_k, spec_p = 0.30, 0.38, 22.0
    elif kind == "mangal":
        v = np.clip(0.5 + 0.5 * np.sin(lat * 8.0 + turb * 1.9), 0.0, 1.0)
        albedo = np.array([0.92, 0.32, 0.20]) * v[..., None] + np.array([0.52, 0.14, 0.10]) * (1.0 - v[..., None])
        ambient, spec_k, spec_p = 0.22, 0.24, 16.0
    elif kind == "chandra":
        v = np.clip(0.5 + 0.5 * np.sin(lon * 7.0 + turb * 2.0) * np.cos(lat * 7.0 - turb * 1.5), 0.0, 1.0)
        albedo = np.array([0.94, 0.96, 1.0]) * v[..., None] + np.array([0.56, 0.62, 0.72]) * (1.0 - v[..., None])
        ambient, spec_k, spec_p = 0.32, 0.20, 14.0
    elif kind == "shukra":
        v = np.clip(0.5 + 0.5 * np.sin(lat * 10.0 + turb * 1.3), 0.0, 1.0)
        albedo = np.array([0.99, 0.84, 0.92]) * v[..., None] + np.array([0.82, 0.36, 0.62]) * (1.0 - v[..., None])
        ambient, spec_k, spec_p = 0.28, 0.45, 24.0
    else:  # surya / sun
        v = np.clip(0.5 + 0.5 * turb, 0.0, 1.0)
        albedo = np.array([1.0, 0.86, 0.34]) * (0.85 + 0.35 * v[..., None])
        ambient, spec_k, spec_p = 0.90, 0.10, 8.0

    ndotl = np.maximum(0.0, nx * lx + ny * ly + nz * lz)
    hx, hy, hz = lx, ly, lz + 1.0
    hn = sqrt(hx * hx + hy * hy + hz * hz)
    spec = (np.maximum(0.0, (nx * hx + ny * hy + nz * hz) / hn) ** spec_p) * spec_k
    fresnel = (1.0 - np.clip(nz, 0.0, 1.0)) ** 2.6
    lit = albedo * (ambient + (1.0 - ambient) * ndotl[..., None] * 1.05) + spec[..., None] * np.array([1.0, 0.97, 0.90])
    rim_k = 0.85 if kind in ("rahu", "ketu", "budha") else 0.52
    lit = np.clip(lit + ac * (fresnel[..., None] * rim_k), 0.0, 1.0)

    a_s = aa[..., None]
    out[..., :3] = out[..., :3] * (1.0 - a_s) + lit * a_s
    out[..., 3] = np.clip(out[..., 3] + a_s[..., 0] * (1.0 - out[..., 3]), 0.0, 1.0)
    _compose_ring(front_pass=True)

    surf = _array_to_surface(out)
    _CACHE[key] = surf
    return surf


def draw_planet_3d(ctx, kind, cx, cy, size, t=0.0, u=1.0, bob=10.0, tilt_amp=0.04):
    """Draw a cached 3D ray-shaded planet with smooth levitation & breathing scale."""
    if u <= 0.01:
        return
    sp = planet_surface(kind, 420)
    sc = (size / 420.0) * (0.65 + 0.35 * min(1.0, u * 1.2))
    h_idx = sum(map(ord, kind))
    dy = sin(t * 1.4 + (h_idx % 7)) * bob
    ang = sin(t * 0.75 + (h_idx % 5)) * tilt_amp
    ctx.save()
    ctx.translate(cx, cy + dy); ctx.rotate(ang); ctx.scale(sc, sc)
    ctx.set_source_surface(sp, -210, -210); ctx.paint_with_alpha(min(1.0, u))
    ctx.restore()


def _rot3(p, rx, ry, rz):
    x, y, z = p
    cx, sx = cos(rx), sin(rx); y, z = y * cx - z * sx, y * sx + z * cx
    cy, sy = cos(ry), sin(ry); x, z = x * cy + z * sy, -x * sy + z * cy
    cz, sz = cos(rz), sin(rz); x, y = x * cz - y * sz, x * sz + y * cz
    return x, y, z


def _proj(p, f=4.2):
    x, y, z = p
    k = f / max(0.8, f - z)
    return x * k, y * k, z


def draw_armillary_3d(ctx, cx, cy, r, t, u=1.0, col_gold="#FCD34D", col_aqua="#22D3EE"):
    """True 3D rotating golden armillary rings with depth-sorted back/front arcs."""
    if u <= 0.01:
        return
    rings = [
        (0.55 + t * 0.25, t * 0.38, 0.15, 1.00, col_gold, 6.0),
        (1.15 - t * 0.18, 0.85 + t * 0.32, -0.35, 0.84, col_aqua, 4.5),
        (-0.35 + t * 0.12, -t * 0.45, 0.90, 0.68, col_gold, 3.8),
    ]
    segs = 64
    back_paths, front_paths, nodes = [], [], []
    for ri, (rx, ry, rz, rad, col, lw) in enumerate(rings):
        pts = [_proj(_rot3((rad * cos((i / segs) * TAU), rad * sin((i / segs) * TAU), 0.0), rx, ry, rz))
               for i in range(segs + 1)]
        for i in range(segs):
            zm = 0.5 * (pts[i][2] + pts[i + 1][2])
            (front_paths if zm >= 0 else back_paths).append((zm, pts[i], pts[i + 1], col, lw))
        na = t * (0.9 + ri * 0.35) + ri * 2.1
        np_ = _proj(_rot3((rad * cos(na), rad * sin(na), 0.0), rx, ry, rz))
        nodes.append((np_[2], np_[0], np_[1], col_aqua if ri % 2 else col_gold))
    ctx.save(); ctx.translate(cx, cy); sc = 0.82 + 0.18 * u; ctx.scale(sc, sc)
    for zm, p0, p1, col, lw in back_paths:
        ctx.move_to(p0[0] * r, p0[1] * r); ctx.line_to(p1[0] * r, p1[1] * r)
        _src(ctx, col, max(0.18, min(0.55, 0.42 + zm * 0.25)) * u); ctx.set_line_width(lw * 0.7); ctx.stroke()
    gr = cairo.RadialGradient(0, 0, 0, 0, 0, r * 0.65)
    gr.add_color_stop_rgba(0, *_hex(col_aqua), 0.22 * u); gr.add_color_stop_rgba(0.6, *_hex(col_gold), 0.08 * u)
    gr.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.set_source(gr); ctx.arc(0, 0, r * 0.65, 0, TAU); ctx.fill()
    for zm, p0, p1, col, lw in front_paths:
        ctx.move_to(p0[0] * r, p0[1] * r); ctx.line_to(p1[0] * r, p1[1] * r)
        _src(ctx, col, max(0.62, min(1.0, 0.78 + zm * 0.28)) * u); ctx.set_line_width(lw * 1.15); ctx.stroke()
    for zm, x, y, col in sorted(nodes, key=lambda q: q[0]):
        br = (11.0 if zm >= 0 else 7.5) * (r / 280.0)
        gr2 = cairo.RadialGradient(x * r, y * r, 0, x * r, y * r, br * 2.8)
        gr2.add_color_stop_rgba(0, 1, 1, 1, (0.95 if zm >= 0 else 0.5) * u)
        gr2.add_color_stop_rgba(0.4, *_hex(col), (0.85 if zm >= 0 else 0.35) * u)
        gr2.add_color_stop_rgba(1, *_hex(col), 0)
        ctx.set_source(gr2); ctx.arc(x * r, y * r, br * 2.8, 0, TAU); ctx.fill()
    ctx.restore()


def draw_gemini_3d(ctx, cx, cy, s, t, u=1.0, col_gold="#FCD34D", col_aqua="#22D3EE"):
    """3D extruded metallic Gemini (Mithun) twin-pillars emblem."""
    if u <= 0.01:
        return
    ry, rx, depth = 0.28 * sin(t * 0.9), -0.08 + 0.06 * cos(t * 0.65), 0.16

    def box(x0, y0, x1, y1, col_front, col_side):
        corners = [(x0, y0, depth), (x1, y0, depth), (x1, y1, depth), (x0, y1, depth),
                   (x0, y0, -depth), (x1, y0, -depth), (x1, y1, -depth), (x0, y1, -depth)]
        p = [_proj(_rot3(c, rx, ry, 0.0), 4.0) for c in corners]
        for idxs, col, shade in (((4, 5, 6, 7), col_side, 0.55), ((0, 4, 7, 3), col_side, 0.72),
                                 ((1, 5, 6, 2), col_side, 0.65), ((0, 1, 5, 4), col_gold, 0.92),
                                 ((3, 2, 6, 7), col_side, 0.50), ((0, 1, 2, 3), col_front, 1.00)):
            if idxs == (4, 5, 6, 7) and sum(p[i][2] for i in idxs) / 4.0 > 0:
                continue
            ctx.new_path()
            for k, ii in enumerate(idxs):
                ctx.move_to(p[ii][0] * s, p[ii][1] * s) if k == 0 else ctx.line_to(p[ii][0] * s, p[ii][1] * s)
            ctx.close_path()
            r, g, b = _hex(col); ctx.set_source_rgba(r * shade, g * shade, b * shade, u * 0.96); ctx.fill_preserve()
            _src(ctx, "#FFFBEB", 0.35 * u * shade); ctx.set_line_width(2.0); ctx.stroke()

    ctx.save(); ctx.translate(cx, cy)
    gr = cairo.RadialGradient(0, 0, 10, 0, 0, s * 1.45)
    gr.add_color_stop_rgba(0, *_hex(col_aqua), 0.35 * u); gr.add_color_stop_rgba(0.55, *_hex(col_gold), 0.16 * u)
    gr.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.set_source(gr); ctx.arc(0, 0, s * 1.45, 0, TAU); ctx.fill()
    sc = 0.72 + 0.28 * u; ctx.scale(sc, sc)
    box(-0.78, -0.82, 0.78, -0.60, col_gold, "#A16207")
    box(-0.78, 0.60, 0.78, 0.82, col_gold, "#92400E")
    box(-0.46, -0.60, -0.18, 0.60, col_aqua, "#0E7490")
    box(0.18, -0.60, 0.46, 0.60, col_aqua, "#0E7490")
    p_c = _proj(_rot3((0.0, 0.0, 0.22), rx, ry, 0.0), 4.0)
    d = 0.16 * (1.0 + 0.12 * sin(t * 3.0))
    ctx.new_path()
    ctx.move_to(p_c[0] * s, (p_c[1] - d) * s); ctx.line_to((p_c[0] + d * 0.7) * s, p_c[1] * s)
    ctx.line_to(p_c[0] * s, (p_c[1] + d) * s); ctx.line_to((p_c[0] - d * 0.7) * s, p_c[1] * s)
    ctx.close_path(); _src(ctx, "#FEF08A", u); ctx.fill(); ctx.restore()


def draw_crystal_3d(ctx, cx, cy, r, t, u=1.0, col_main="#22D3EE", col_hi="#FEF08A"):
    """3D rotating faceted octahedron with Lambert shading."""
    if u <= 0.01:
        return
    verts = [(0, -1.25, 0), (0, 1.25, 0), (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1)]
    faces = [(0, 4, 2), (0, 2, 5), (0, 5, 3), (0, 3, 4), (1, 2, 4), (1, 5, 2), (1, 3, 5), (1, 4, 3)]
    rv = [_rot3(v, 0.28 + 0.12 * sin(t * 0.8), t * 0.9, 0.12) for v in verts]
    pv = [_proj(v, 4.0) for v in rv]
    cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    norm = lambda a: tuple(v / (sqrt(a[0] ** 2 + a[1] ** 2 + a[2] ** 2) + 1e-6) for v in a)
    sub = lambda a, b: (a[0] - b[0], a[1] - b[1], a[2] - b[2])
    light = norm((-0.45, -0.6, 0.72))
    draw_list = []
    for f in faces:
        a, b, c = rv[f[0]], rv[f[1]], rv[f[2]]
        n = norm(cross(sub(b, a), sub(c, a)))
        if n[2] < -0.15:
            continue
        draw_list.append(((a[2] + b[2] + c[2]) / 3.0, f, max(0.08, n[0] * light[0] + n[1] * light[1] + n[2] * light[2])))
    draw_list.sort(key=lambda q: q[0])
    ctx.save(); ctx.translate(cx, cy + sin(t * 1.6) * 12.0)
    gr = cairo.RadialGradient(0, 0, 8, 0, 0, r * 1.65)
    gr.add_color_stop_rgba(0, *_hex(col_main), 0.36 * u); gr.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.set_source(gr); ctx.arc(0, 0, r * 1.65, 0, TAU); ctx.fill()
    mr, mg, mb = _hex(col_main); hr, hg, hb = _hex(col_hi)
    for _zm, f, nd in draw_list:
        ctx.new_path()
        for k, vi in enumerate(f):
            px, py, _ = pv[vi]
            ctx.move_to(px * r, py * r) if k == 0 else ctx.line_to(px * r, py * r)
        ctx.close_path(); mix = max(0.0, nd - 0.52) * 1.3
        ctx.set_source_rgba(min(1, mr * (0.35 + 0.75 * nd) + hr * mix), min(1, mg * (0.35 + 0.75 * nd) + hg * mix), min(1, mb * (0.35 + 0.75 * nd) + hb * mix), 0.88 * u)
        ctx.fill_preserve(); _src(ctx, col_hi, 0.55 * u); ctx.set_line_width(2.2); ctx.stroke()
    ctx.restore()


def draw_coins_3d(ctx, cx, cy, r, t, u=1.0, count=4, accent="#FCD34D"):
    """3D extruded floating metallic gold coin stack."""
    if u <= 0.01:
        return
    ctx.save(); ctx.translate(cx, cy)
    thick, rx, ry = r * 0.22, r * 0.88, r * 0.32
    for i in range(count):
        uu = min(1.0, max(0.0, (u - i * 0.08) * 1.6))
        if uu <= 0.01:
            continue
        yy = (count - 1 - i) * (-thick * 1.42) + sin(t * 2.0 + i * 0.7) * 6.0 + (1.0 - uu) * 45.0
        lg = cairo.LinearGradient(-rx, yy, rx, yy)
        lg.add_color_stop_rgba(0, 0.55, 0.33, 0.05, uu); lg.add_color_stop_rgba(0.32, 0.99, 0.82, 0.28, uu)
        lg.add_color_stop_rgba(0.62, 0.78, 0.48, 0.08, uu); lg.add_color_stop_rgba(1, 0.45, 0.25, 0.04, uu)
        ctx.new_path()
        ctx.save(); ctx.translate(0, yy + thick); ctx.scale(rx, ry); ctx.arc(0, 0, 1.0, 0, pi); ctx.restore()
        ctx.line_to(-rx, yy)
        ctx.save(); ctx.translate(0, yy); ctx.scale(rx, ry); ctx.arc_negative(0, 0, 1.0, pi, 0); ctx.restore()
        ctx.close_path(); ctx.set_source(lg); ctx.fill_preserve()
        _src(ctx, "#78350F", 0.5 * uu); ctx.set_line_width(2); ctx.stroke()
        rg = cairo.RadialGradient(-rx * 0.25, yy - ry * 0.2, 4, 0, yy, rx)
        rg.add_color_stop_rgba(0, 1.0, 0.94, 0.62, uu); rg.add_color_stop_rgba(0.50, *_hex(accent), uu)
        rg.add_color_stop_rgba(1, 0.62, 0.36, 0.04, uu)
        ctx.save(); ctx.translate(0, yy); ctx.scale(rx, ry); ctx.arc(0, 0, 1.0, 0, TAU); ctx.restore()
        ctx.set_source(rg); ctx.fill_preserve(); _src(ctx, "#FDE68A", 0.80 * uu); ctx.set_line_width(2.5); ctx.stroke()
        ctx.save(); ctx.translate(0, yy); ctx.scale(rx * 0.68, ry * 0.68); ctx.arc(0, 0, 1.0, 0, TAU); ctx.restore()
        _src(ctx, "#78350F", 0.68 * uu); ctx.set_line_width(2.5); ctx.stroke()
    ctx.restore()


def draw_bar_chart_3d(ctx, x, y, w, h, bars, t, u=1.0):
    """Isometric 3D extruded rising bars: bars = [(label, frac, top_hex, side_hex), ...]."""
    if u <= 0.01:
        return
    n = len(bars); gap = 46; bw = (w - gap * (n - 1)) / n; dx, dy = 26, -22
    ctx.save()
    for i, (_lbl, frac, c_top, c_side) in enumerate(bars):
        uu = 1.0 - (1.0 - min(1.0, max(0.0, (u - i * 0.12) * 1.4))) ** 3
        bx = x + i * (bw + gap); bh = h * frac * uu; by = y - bh
        r, g, b = _hex(c_top)
        fg = cairo.LinearGradient(bx, by, bx, y)
        fg.add_color_stop_rgba(0, min(1, r * 1.1), min(1, g * 1.1), min(1, b * 1.1), 0.96 * uu)
        fg.add_color_stop_rgba(1, r * 0.45, g * 0.45, b * 0.45, 0.92 * uu)
        ctx.rectangle(bx, by, bw, bh); ctx.set_source(fg); ctx.fill()
        sr, sg, sb = _hex(c_side)
        ctx.new_path(); ctx.move_to(bx + bw, by); ctx.line_to(bx + bw + dx, by + dy)
        ctx.line_to(bx + bw + dx, y + dy); ctx.line_to(bx + bw, y); ctx.close_path()
        ctx.set_source_rgba(sr * 0.72, sg * 0.72, sb * 0.72, 0.92 * uu); ctx.fill()
        ctx.new_path(); ctx.move_to(bx, by); ctx.line_to(bx + dx, by + dy)
        ctx.line_to(bx + bw + dx, by + dy); ctx.line_to(bx + bw, by); ctx.close_path()
        ctx.set_source_rgba(min(1, r * 1.25), min(1, g * 1.25), min(1, b * 1.25), 0.98 * uu); ctx.fill()
        ctx.move_to(bx, by); ctx.line_to(bx + bw, by); ctx.line_to(bx + bw + dx, by + dy)
        _src(ctx, "#FFFBEB", 0.65 * uu); ctx.set_line_width(2.5); ctx.stroke()
    ctx.restore()


def draw_diya_3d(ctx, cx, cy, r, t, u=1.0):
    """3D shaded hammered-brass diya lamp with animated flame."""
    if u <= 0.01:
        return
    fl = 1.0 + 0.14 * sin(t * 7.3) + 0.07 * sin(t * 13.1)
    sway = 0.08 * sin(t * 4.7)
    ctx.save(); ctx.translate(cx, cy); sc = 0.7 + 0.3 * u; ctx.scale(sc, sc)
    gr = cairo.RadialGradient(0, -r * 0.55, 4, 0, -r * 0.45, r * 1.95)
    gr.add_color_stop_rgba(0, 1.0, 0.85, 0.40, 0.58 * u); gr.add_color_stop_rgba(0.45, 0.98, 0.52, 0.12, 0.24 * u)
    gr.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.set_source(gr); ctx.arc(0, -r * 0.45, r * 1.95, 0, TAU); ctx.fill()
    bg = cairo.LinearGradient(-r, 0, r, 0)
    bg.add_color_stop_rgba(0, 0.42, 0.20, 0.04, u); bg.add_color_stop_rgba(0.32, 0.96, 0.70, 0.22, u)
    bg.add_color_stop_rgba(0.65, 0.68, 0.36, 0.08, u); bg.add_color_stop_rgba(1, 0.32, 0.14, 0.03, u)
    ctx.new_path(); ctx.save(); ctx.scale(r, r * 0.62); ctx.arc(0, 0, 1.0, 0, pi); ctx.restore(); ctx.close_path()
    ctx.set_source(bg); ctx.fill_preserve(); _src(ctx, "#FDE68A", 0.7 * u); ctx.set_line_width(3); ctx.stroke()
    og = cairo.RadialGradient(0, -r * 0.02, 4, 0, 0, r * 0.95)
    og.add_color_stop_rgba(0, 1.0, 0.75, 0.28, u); og.add_color_stop_rgba(0.6, 0.45, 0.20, 0.05, u)
    og.add_color_stop_rgba(1, 0.28, 0.12, 0.03, u)
    ctx.save(); ctx.scale(r, r * 0.26); ctx.arc(0, 0, 1.0, 0, TAU); ctx.restore()
    ctx.set_source(og); ctx.fill_preserve(); _src(ctx, "#FCD34D", 0.9 * u); ctx.set_line_width(4); ctx.stroke()
    ctx.move_to(0, -r * 0.02); ctx.line_to(0, -r * 0.22); _src(ctx, "#291408", u); ctx.set_line_width(7); ctx.stroke()
    ctx.save(); ctx.translate(0, -r * 0.22); ctx.rotate(sway); ctx.scale(1.0, fl)
    ctx.new_path(); ctx.move_to(0, -r * 0.95)
    ctx.curve_to(r * 0.38, -r * 0.45, r * 0.36, 0, 0, r * 0.08)
    ctx.curve_to(-r * 0.36, 0, -r * 0.38, -r * 0.45, 0, -r * 0.95)
    fg = cairo.RadialGradient(0, -r * 0.25, 2, 0, -r * 0.35, r * 0.85)
    fg.add_color_stop_rgba(0, 1.0, 0.98, 0.78, u); fg.add_color_stop_rgba(0.45, 1.0, 0.62, 0.12, 0.95 * u)
    fg.add_color_stop_rgba(1, 0.95, 0.26, 0.06, 0.0)
    ctx.set_source(fg); ctx.fill()
    ctx.new_path(); ctx.move_to(0, -r * 0.56)
    ctx.curve_to(r * 0.16, -r * 0.22, r * 0.14, 0, 0, r * 0.04)
    ctx.curve_to(-r * 0.14, 0, -r * 0.16, -r * 0.22, 0, -r * 0.56)
    _src(ctx, "#FFFBEB", 0.95 * u); ctx.fill(); ctx.restore(); ctx.restore()


def draw_eclipse_3d(ctx, cx, cy, r, t, dur, u=1.0):
    """Solar eclipse with corona rays, matte dark lunar occluder & diamond-ring flare."""
    if u <= 0.01:
        return
    ph = max(0.0, min(1.0, t / max(dur, 0.1)))
    mx = cx + (ph - 0.50) * (r * 0.56)
    ctx.save()
    cg = cairo.RadialGradient(cx, cy, r * 0.8, cx, cy, r * 2.1)
    cg.add_color_stop_rgba(0, 1.0, 0.88, 0.50, 0.75 * u); cg.add_color_stop_rgba(0.42, 0.98, 0.42, 0.18, 0.35 * u)
    cg.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.set_source(cg); ctx.arc(cx, cy, r * 2.1, 0, TAU); ctx.fill()
    for i in range(36):
        a = i * TAU / 36.0 + t * 0.12
        l = r * (1.28 + 0.24 * (i % 3 == 0) + 0.08 * sin(t * 2.5 + i))
        ctx.move_to(cx + r * 1.02 * cos(a), cy + r * 1.02 * sin(a))
        ctx.line_to(cx + l * cos(a), cy + l * sin(a))
        _src(ctx, "#FDE68A" if i % 2 else "#FB7185", (0.55 if i % 3 == 0 else 0.28) * u)
        ctx.set_line_width(4 if i % 3 == 0 else 2); ctx.stroke()
    sg = cairo.RadialGradient(cx - r * 0.15, cy - r * 0.15, 10, cx, cy, r)
    sg.add_color_stop_rgba(0, 1.0, 0.96, 0.78, u); sg.add_color_stop_rgba(0.75, 1.0, 0.58, 0.14, u)
    sg.add_color_stop_rgba(1, 0.96, 0.26, 0.16, u)
    ctx.arc(cx, cy, r, 0, TAU); ctx.set_source(sg); ctx.fill()
    mg = cairo.RadialGradient(mx, cy, r * 0.15, mx, cy, r * 0.95)
    mg.add_color_stop_rgba(0, 0.03, 0.02, 0.04, 0.99 * u); mg.add_color_stop_rgba(0.84, 0.05, 0.03, 0.06, 0.99 * u)
    mg.add_color_stop_rgba(1, 0.20, 0.08, 0.12, 0.99 * u)
    ctx.arc(mx, cy, r * 0.95, 0, TAU); ctx.set_source(mg); ctx.fill_preserve()
    _src(ctx, "#FDE68A", 0.78 * u); ctx.set_line_width(4.5); ctx.stroke()
    dx, dy = cx + r * 0.98 * cos(-0.55), cy + r * 0.98 * sin(-0.55)
    dg = cairo.RadialGradient(dx, dy, 0, dx, dy, r * 0.45)
    dg.add_color_stop_rgba(0, 1, 1, 1, 0.96 * u); dg.add_color_stop_rgba(0.32, 1, 0.86, 0.48, 0.48 * u)
    dg.add_color_stop_rgba(1, 1, 0.58, 0.18, 0)
    ctx.set_source(dg); ctx.arc(dx, dy, r * 0.45, 0, TAU); ctx.fill(); ctx.restore()


def draw_house_3d(ctx, cx, cy, s, t, u=1.0, col_gold="#FCD34D", col_aqua="#22D3EE"):
    """Isometric 3D glowing gold-and-teal home block."""
    if u <= 0.01:
        return
    ctx.save(); ctx.translate(cx, cy + sin(t * 1.5) * 9.0); sc = (0.7 + 0.3 * u) * s; ctx.scale(sc, sc)
    ctx.save(); ctx.translate(0, 0.66); ctx.scale(1.0, 0.24)
    ctx.arc(0, 0, 1.05, 0, TAU); _src(ctx, "#000000", 0.35 * u); ctx.fill(); ctx.restore()
    ctx.new_path(); ctx.move_to(0, 0.62); ctx.line_to(-0.82, 0.24); ctx.line_to(-0.82, -0.32); ctx.line_to(0, 0.06); ctx.close_path()
    _src(ctx, "#0F766E", 0.95 * u); ctx.fill_preserve(); _src(ctx, col_gold, 0.7 * u); ctx.set_line_width(0.03); ctx.stroke()
    ctx.new_path(); ctx.move_to(0, 0.62); ctx.line_to(0.82, 0.24); ctx.line_to(0.82, -0.32); ctx.line_to(0, 0.06); ctx.close_path()
    _src(ctx, "#064E3B", 0.95 * u); ctx.fill_preserve(); _src(ctx, col_gold, 0.7 * u); ctx.set_line_width(0.03); ctx.stroke()
    ctx.new_path(); ctx.move_to(-0.22, 0.52); ctx.line_to(-0.48, 0.40); ctx.line_to(-0.48, 0.04); ctx.line_to(-0.22, 0.16); ctx.close_path()
    _src(ctx, "#FDE68A", 0.92 * u); ctx.fill()
    ctx.new_path(); ctx.move_to(0.28, 0.22); ctx.line_to(0.56, 0.09); ctx.line_to(0.56, -0.14); ctx.line_to(0.28, -0.01); ctx.close_path()
    _src(ctx, col_aqua, 0.85 * u); ctx.fill()
    ctx.new_path(); ctx.move_to(0, -0.82); ctx.line_to(-0.96, -0.26); ctx.line_to(0, 0.16); ctx.close_path()
    _src(ctx, col_gold, 0.96 * u); ctx.fill_preserve(); _src(ctx, "#FFFBEB", 0.75 * u); ctx.set_line_width(0.035); ctx.stroke()
    ctx.new_path(); ctx.move_to(0, -0.82); ctx.line_to(0.96, -0.26); ctx.line_to(0, 0.16); ctx.close_path()
    _src(ctx, "#B45309", 0.96 * u); ctx.fill_preserve(); _src(ctx, col_gold, 0.75 * u); ctx.set_line_width(0.035); ctx.stroke()
    ctx.restore()


def draw_heart_3d(ctx, cx, cy, r, t, u=1.0, col="#FB7185"):
    """Beveled glowing 3D-lit heart emblem."""
    if u <= 0.01:
        return
    pulse = 1.0 + 0.05 * sin(t * 4.2)
    ctx.save(); ctx.translate(cx, cy); ctx.scale(pulse * (0.7 + 0.3 * u), pulse * (0.7 + 0.3 * u))
    gr = cairo.RadialGradient(0, 0, 8, 0, 0, r * 1.45)
    gr.add_color_stop_rgba(0, *_hex(col), 0.35 * u); gr.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.set_source(gr); ctx.arc(0, 0, r * 1.45, 0, TAU); ctx.fill()

    def path():
        ctx.new_path(); ctx.move_to(0, r * 0.72)
        ctx.curve_to(-r * 1.15, r * 0.05, -r * 0.72, -r * 0.85, 0, -r * 0.28)
        ctx.curve_to(r * 0.72, -r * 0.85, r * 1.15, r * 0.05, 0, r * 0.72); ctx.close_path()

    ctx.save(); ctx.translate(10, 14); path(); _src(ctx, "#4C0519", 0.85 * u); ctx.fill(); ctx.restore()
    path()
    hg = cairo.RadialGradient(-r * 0.28, -r * 0.28, r * 0.05, 0, 0, r * 1.05)
    hg.add_color_stop_rgba(0, 1.0, 0.82, 0.86, u); hg.add_color_stop_rgba(0.35, *_hex(col), u)
    hg.add_color_stop_rgba(1, 0.50, 0.06, 0.20, u)
    ctx.set_source(hg); ctx.fill_preserve(); _src(ctx, "#FDE68A", 0.8 * u); ctx.set_line_width(4); ctx.stroke()
    ctx.restore()


def draw_shield_3d(ctx, cx, cy, r, t, u=1.0, col="#34D399"):
    """Beveled 3D-lit shield emblem with checkmark."""
    if u <= 0.01:
        return
    ctx.save(); ctx.translate(cx, cy + sin(t * 1.7) * 7.0); sc = 0.7 + 0.3 * u; ctx.scale(sc, sc)
    gr = cairo.RadialGradient(0, 0, 8, 0, 0, r * 1.45)
    gr.add_color_stop_rgba(0, *_hex(col), 0.35 * u); gr.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.set_source(gr); ctx.arc(0, 0, r * 1.45, 0, TAU); ctx.fill()

    def path():
        ctx.new_path(); ctx.move_to(0, -r * 0.92); ctx.line_to(r * 0.74, -r * 0.62)
        ctx.line_to(r * 0.64, r * 0.28); ctx.line_to(0, r * 0.96)
        ctx.line_to(-r * 0.64, r * 0.28); ctx.line_to(-r * 0.74, -r * 0.62); ctx.close_path()

    ctx.save(); ctx.translate(10, 12); path(); _src(ctx, "#042F2E", 0.85 * u); ctx.fill(); ctx.restore()
    path()
    sg = cairo.LinearGradient(-r * 0.7, -r * 0.8, r * 0.7, r * 0.8)
    sg.add_color_stop_rgba(0, 0.72, 0.98, 0.88, u); sg.add_color_stop_rgba(0.42, *_hex(col), u)
    sg.add_color_stop_rgba(1, 0.04, 0.35, 0.28, u)
    ctx.set_source(sg); ctx.fill_preserve(); _src(ctx, "#FDE68A", 0.92 * u); ctx.set_line_width(6); ctx.stroke()
    ctx.new_path(); ctx.move_to(-r * 0.30, 0.02 * r); ctx.line_to(-r * 0.04, 0.28 * r); ctx.line_to(r * 0.36, -0.24 * r)
    _src(ctx, "#FFFBEB", u); ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke(); ctx.restore()
