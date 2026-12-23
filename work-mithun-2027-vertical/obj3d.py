"""True 3D ray-shaded sphere sprites and perspective-projected 3D vector props for Mithun 2027.

Local helper module only; zero edits to techcm engine files.
Uses numpy for cached ray-shaded planets/eclipse and pycairo for animated 3D geometry.
"""
from math import cos, sin, pi, sqrt
import numpy as np
import cairo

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
    """Convert float32 [H, W, 4] RGBA (0..1) into a premultiplied Cairo ARGB32 ImageSurface."""
    h, w, _ = rgba.shape
    a = np.clip(rgba[..., 3:4], 0.0, 1.0)
    rgb = np.clip(rgba[..., :3], 0.0, 1.0) * a
    bgra = np.empty((h, w, 4), dtype=np.uint8)
    bgra[..., 0] = (rgb[..., 2] * 255.0).astype(np.uint8)
    bgra[..., 1] = (rgb[..., 1] * 255.0).astype(np.uint8)
    bgra[..., 2] = (rgb[..., 0] * 255.0).astype(np.uint8)
    bgra[..., 3] = (a[..., 0] * 255.0).astype(np.uint8)
    data = np.ascontiguousarray(bgra).tobytes()
    # Keep buffer alive inside surface by passing bytearray
    buf = bytearray(data)
    surf = cairo.ImageSurface.create_for_data(buf, cairo.FORMAT_ARGB32, w, h, w * 4)
    _BUFS.append(buf)
    return surf


def _fbm(x, y, octaves=3):
    """Fast deterministic smooth wave turbulence on numpy grids."""
    val = np.zeros_like(x)
    amp = 0.5
    freq = 1.0
    for i in range(octaves):
        val += amp * (np.sin(x * freq + i * 1.7) * np.cos(y * freq * 1.3 - i * 0.9)
                      + 0.5 * np.sin((x * 0.7 + y * 1.1) * freq + i * 2.3))
        freq *= 2.05
        amp *= 0.48
    return val


def planet_surface(kind, size=420):
    """Return a cached high-res ray-shaded 3D planet ImageSurface (with rings for Saturn/Mercury)."""
    key = (kind, size)
    if key in _CACHE:
        return _CACHE[key]

    w = h = size
    # For Saturn leave room for tilted rings
    r_sphere = 0.25 if kind == "shani" else (0.31 if kind == "budha" else 0.34)
    yy, xx = np.mgrid[-0.5:0.5:complex(h), -0.5:0.5:complex(w)].astype(np.float32)
    dist = np.sqrt(xx * xx + yy * yy)

    # Light direction (front-upper-left key light)
    lx, ly, lz = -0.52, -0.56, 0.64
    ln = sqrt(lx * lx + ly * ly + lz * lz)
    lx, ly, lz = lx / ln, ly / ln, lz / ln

    out = np.zeros((h, w, 4), dtype=np.float32)

    # --- Optional outer soft atmospheric aura ---
    aura_cols = {
        "shani": (0.45, 0.78, 0.98),
        "guru": (0.99, 0.74, 0.24),
        "budha": (0.18, 0.88, 0.76),
        "rahu": (0.95, 0.32, 0.52),
        "ketu": (0.96, 0.58, 0.18),
        "mangal": (0.98, 0.38, 0.26),
        "sun": (1.0, 0.84, 0.38),
    }
    ac = np.array(aura_cols.get(kind, (0.3, 0.85, 0.85)), dtype=np.float32)
    glow_rad = r_sphere * 1.48
    glow = np.exp(-np.maximum(0.0, dist - r_sphere * 0.88) ** 2 / ((r_sphere * 0.32) ** 2))
    glow *= np.clip(1.0 - dist / (glow_rad * 1.15), 0.0, 1.0)
    glow_strength = 0.52 if kind in ("guru", "budha", "sun") else 0.42
    out[..., :3] += ac * (glow[..., None] * glow_strength)
    out[..., 3] = np.clip(out[..., 3] + glow * glow_strength * 0.75, 0.0, 1.0)

    # --- Back ring helper (for Saturn) ---
    def _compose_ring(front_pass):
        if kind != "shani":
            return
        # Tilted ring plane around X axis by ~24 deg and slight roll -18 deg
        roll = -0.32
        cr, sr = cos(roll), sin(roll)
        rx = xx * cr - yy * sr
        ry = xx * sr + yy * cr
        tilt = 0.32  # vertical squash (sin 19 deg)
        # Plane normal after tilt: (0, -cos(t), sin(t)) -> front when ry > 0
        is_front = ry >= 0.0
        if front_pass:
            mask_side = is_front
        else:
            mask_side = ~is_front
        rr = np.sqrt(rx * rx + (ry / tilt) ** 2)
        in_ring = mask_side & (rr >= r_sphere * 1.24) & (rr <= r_sphere * 1.98)
        if not np.any(in_ring):
            return
        u = (rr - r_sphere * 1.24) / (r_sphere * 0.74)
        # Multi-band Cassini-style ring texture
        band = (0.58 + 0.28 * np.sin(u * 38.0) + 0.16 * np.sin(u * 13.0)
                - 0.42 * np.exp(-((u - 0.62) / 0.045) ** 2))
        band = np.clip(band, 0.08, 1.0)
        edge_fade = np.clip(u * 8.0, 0.0, 1.0) * np.clip((1.0 - u) * 7.0, 0.0, 1.0)
        ra = band * edge_fade * 0.88
        # Planet shadow cast onto back ring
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

    # --- Ray-shaded sphere ---
    inside = dist <= r_sphere
    aa = np.clip((r_sphere - dist) / (1.0 / w * 1.6), 0.0, 1.0)
    nz_sq = np.maximum(0.0, r_sphere * r_sphere - xx * xx - yy * yy)
    nx = np.where(inside, xx / r_sphere, 0.0)
    ny = np.where(inside, yy / r_sphere, 0.0)
    nz = np.where(inside, np.sqrt(nz_sq) / r_sphere, 0.0)

    # Spherical texture coordinates
    lat = np.arcsin(np.clip(ny, -1.0, 1.0))
    lon = np.arctan2(nx, np.maximum(nz, 1e-4))
    turb = _fbm(lon * 3.0, lat * 6.0, 3)

    if kind == "shani":
        bands = 0.5 + 0.5 * np.sin(lat * 18.0 + turb * 0.65)
        c1 = np.array([0.88, 0.78, 0.54], dtype=np.float32)
        c2 = np.array([0.46, 0.64, 0.76], dtype=np.float32)
        albedo = c1 * bands[..., None] + c2 * (1.0 - bands[..., None])
        ambient, spec_k, spec_p = 0.22, 0.28, 18.0
    elif kind == "guru":
        bands = 0.5 + 0.5 * np.sin(lat * 14.0 + turb * 1.1)
        swirl = np.exp(-(((lon - 0.36) / 0.28) ** 2 + ((lat - 0.22) / 0.14) ** 2))
        c1 = np.array([0.99, 0.84, 0.48], dtype=np.float32)
        c2 = np.array([0.74, 0.40, 0.14], dtype=np.float32)
        c_spot = np.array([0.95, 0.38, 0.22], dtype=np.float32)
        albedo = c1 * bands[..., None] + c2 * (1.0 - bands[..., None])
        albedo = albedo * (1.0 - swirl[..., None] * 0.65) + c_spot * (swirl[..., None] * 0.65)
        ambient, spec_k, spec_p = 0.24, 0.32, 22.0
    elif kind == "budha":
        # Emerald-jade metallic Mercury (Mithun ruler)
        cr = np.sin(lon * 9.0 + turb * 2.2) * np.cos(lat * 9.0 - turb * 1.8)
        v = np.clip(0.5 + 0.5 * cr, 0.0, 1.0)
        c1 = np.array([0.14, 0.86, 0.78], dtype=np.float32)
        c2 = np.array([0.05, 0.36, 0.44], dtype=np.float32)
        c_hi = np.array([0.78, 1.0, 0.94], dtype=np.float32)
        albedo = c1 * v[..., None] + c2 * (1.0 - v[..., None])
        albedo += c_hi * (np.clip(v - 0.72, 0.0, 1.0)[..., None] * 0.9)
        ambient, spec_k, spec_p = 0.28, 0.65, 36.0
    elif kind == "rahu":
        # Dark obsidian shadow orb with crimson-indigo swirl
        v = np.clip(0.5 + 0.5 * turb, 0.0, 1.0)
        c1 = np.array([0.16, 0.06, 0.14], dtype=np.float32)
        c2 = np.array([0.48, 0.12, 0.32], dtype=np.float32)
        albedo = c1 * (1.0 - v[..., None] * 0.5) + c2 * (v[..., None] * 0.5)
        ambient, spec_k, spec_p = 0.32, 0.40, 24.0
    elif kind == "ketu":
        v = np.clip(0.5 + 0.5 * turb, 0.0, 1.0)
        c1 = np.array([0.22, 0.10, 0.06], dtype=np.float32)
        c2 = np.array([0.62, 0.30, 0.12], dtype=np.float32)
        albedo = c1 * (1.0 - v[..., None] * 0.5) + c2 * (v[..., None] * 0.5)
        ambient, spec_k, spec_p = 0.30, 0.38, 22.0
    elif kind == "mangal":
        v = np.clip(0.5 + 0.5 * np.sin(lat * 8.0 + turb * 1.9), 0.0, 1.0)
        c1 = np.array([0.92, 0.32, 0.20], dtype=np.float32)
        c2 = np.array([0.52, 0.14, 0.10], dtype=np.float32)
        albedo = c1 * v[..., None] + c2 * (1.0 - v[..., None])
        ambient, spec_k, spec_p = 0.22, 0.24, 16.0
    else:  # sun
        v = np.clip(0.5 + 0.5 * turb, 0.0, 1.0)
        albedo = np.array([1.0, 0.86, 0.34], dtype=np.float32) * (0.85 + 0.35 * v[..., None])
        ambient, spec_k, spec_p = 0.90, 0.10, 8.0

    # Lambert + Blinn-Phong + Fresnel rim
    ndotl = np.maximum(0.0, nx * lx + ny * ly + nz * lz)
    hx, hy, hz = lx, ly, lz + 1.0
    hn = sqrt(hx * hx + hy * hy + hz * hz)
    ndoth = np.maximum(0.0, (nx * hx + ny * hy + nz * hz) / hn)
    spec = (ndoth ** spec_p) * spec_k
    fresnel = (1.0 - np.clip(nz, 0.0, 1.0)) ** 2.6

    lit = albedo * (ambient + (1.0 - ambient) * ndotl[..., None] * 1.05) + spec[..., None] * np.array([1.0, 0.97, 0.90])
    rim_k = 0.85 if kind in ("rahu", "ketu", "budha") else 0.52
    lit += ac * (fresnel[..., None] * rim_k)
    lit = np.clip(lit, 0.0, 1.0)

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
    dy = sin(t * 1.4 + (hash(kind) % 7)) * bob
    ang = sin(t * 0.75 + (hash(kind) % 5)) * tilt_amp
    ctx.save()
    ctx.translate(cx, cy + dy)
    ctx.rotate(ang)
    ctx.scale(sc, sc)
    ctx.set_source_surface(sp, -210, -210)
    ctx.paint_with_alpha(min(1.0, u))
    ctx.restore()


# ------------------------------------------------------------------ 3D perspective helpers
def _rot3(p, rx, ry, rz):
    x, y, z = p
    # X
    cx, sx = cos(rx), sin(rx)
    y, z = y * cx - z * sx, y * sx + z * cx
    # Y
    cy, sy = cos(ry), sin(ry)
    x, z = x * cy + z * sy, -x * sy + z * cy
    # Z
    cz, sz = cos(rz), sin(rz)
    x, y = x * cz - y * sz, x * sz + y * cz
    return x, y, z


def _proj(p, f=4.2):
    x, y, z = p
    k = f / max(0.8, f - z)
    return x * k, y * k, z


def draw_armillary_3d(ctx, cx, cy, r, t, u=1.0, col_gold="#FCD34D", col_aqua="#22D3EE"):
    """True 3D rotating golden armillary rings with depth-sorted back/front arcs and orbiting nodes."""
    if u <= 0.01:
        return
    rings = [
        (0.55 + t * 0.25, t * 0.38, 0.15, 1.00, col_gold, 6.0),
        (1.15 - t * 0.18, 0.85 + t * 0.32, -0.35, 0.84, col_aqua, 4.5),
        (-0.35 + t * 0.12, -t * 0.45, 0.90, 0.68, col_gold, 3.8),
    ]
    segs = 64
    back_paths, front_paths = [], []
    nodes = []
    for ri, (rx, ry, rz, rad, col, lw) in enumerate(rings):
        pts = []
        for i in range(segs + 1):
            a = (i / segs) * TAU
            p = _rot3((rad * cos(a), rad * sin(a), 0.0), rx, ry, rz)
            pts.append(_proj(p))
        for i in range(segs):
            p0, p1 = pts[i], pts[i + 1]
            zm = 0.5 * (p0[2] + p1[2])
            item = (zm, p0, p1, col, lw)
            (front_paths if zm >= 0 else back_paths).append(item)
        # Orbiting node bead
        na = t * (0.9 + ri * 0.35) + ri * 2.1
        np_ = _proj(_rot3((rad * cos(na), rad * sin(na), 0.0), rx, ry, rz))
        nodes.append((np_[2], np_[0], np_[1], col_aqua if ri % 2 else col_gold))

    ctx.save()
    ctx.translate(cx, cy)
    sc = 0.82 + 0.18 * u
    ctx.scale(sc, sc)
    # Draw back half (subtle, atmospheric depth)
    for zm, p0, p1, col, lw in back_paths:
        depth = max(0.18, min(0.55, 0.42 + zm * 0.25))
        ctx.move_to(p0[0] * r, p0[1] * r)
        ctx.line_to(p1[0] * r, p1[1] * r)
        _src(ctx, col, depth * u)
        ctx.set_line_width(lw * 0.7)
        ctx.stroke()
    # Core subtle halo
    gr = cairo.RadialGradient(0, 0, 0, 0, 0, r * 0.65)
    gr.add_color_stop_rgba(0, *_hex(col_aqua), 0.22 * u)
    gr.add_color_stop_rgba(0.6, *_hex(col_gold), 0.08 * u)
    gr.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.set_source(gr); ctx.arc(0, 0, r * 0.65, 0, TAU); ctx.fill()
    # Draw front half (bright, thicker, crisp highlight)
    for zm, p0, p1, col, lw in front_paths:
        depth = max(0.62, min(1.0, 0.78 + zm * 0.28))
        ctx.move_to(p0[0] * r, p0[1] * r)
        ctx.line_to(p1[0] * r, p1[1] * r)
        _src(ctx, col, depth * u)
        ctx.set_line_width(lw * 1.15)
        ctx.stroke()
    # Orbiting glowing beads
    for zm, x, y, col in sorted(nodes, key=lambda q: q[0]):
        br = (11.0 if zm >= 0 else 7.5) * (r / 280.0)
        gr2 = cairo.RadialGradient(x * r, y * r, 0, x * r, y * r, br * 2.8)
        gr2.add_color_stop_rgba(0, 1, 1, 1, (0.95 if zm >= 0 else 0.5) * u)
        gr2.add_color_stop_rgba(0.4, *_hex(col), (0.85 if zm >= 0 else 0.35) * u)
        gr2.add_color_stop_rgba(1, *_hex(col), 0)
        ctx.set_source(gr2); ctx.arc(x * r, y * r, br * 2.8, 0, TAU); ctx.fill()
    ctx.restore()


def draw_gemini_3d(ctx, cx, cy, s, t, u=1.0, col_gold="#FCD34D", col_aqua="#22D3EE"):
    """3D extruded metallic Gemini (Mithun) twin-pillars emblem rotating gently in perspective."""
    if u <= 0.01:
        return
    ry = 0.28 * sin(t * 0.9)
    rx = -0.08 + 0.06 * cos(t * 0.65)
    depth = 0.16

    def box(x0, y0, x1, y1, col_front, col_side):
        corners = [
            (x0, y0, depth), (x1, y0, depth), (x1, y1, depth), (x0, y1, depth),
            (x0, y0, -depth), (x1, y0, -depth), (x1, y1, -depth), (x0, y1, -depth),
        ]
        p = [_proj(_rot3(c, rx, ry, 0.0), 4.0) for c in corners]
        faces = [
            ((4, 5, 6, 7), col_side, 0.55),
            ((0, 4, 7, 3), col_side, 0.72),
            ((1, 5, 6, 2), col_side, 0.65),
            ((0, 1, 5, 4), col_gold, 0.92),
            ((3, 2, 6, 7), col_side, 0.50),
            ((0, 1, 2, 3), col_front, 1.00),
        ]
        for idxs, col, shade in faces:
            zavg = sum(p[i][2] for i in idxs) / 4.0
            if idxs == (4, 5, 6, 7) and zavg > 0:
                continue
            ctx.new_path()
            for k, ii in enumerate(idxs):
                if k == 0:
                    ctx.move_to(p[ii][0] * s, p[ii][1] * s)
                else:
                    ctx.line_to(p[ii][0] * s, p[ii][1] * s)
            ctx.close_path()
            r, g, b = _hex(col)
            ctx.set_source_rgba(r * shade, g * shade, b * shade, u * 0.96)
            ctx.fill_preserve()
            _src(ctx, "#FFFBEB", 0.35 * u * shade)
            ctx.set_line_width(2.0)
            ctx.stroke()

    ctx.save()
    ctx.translate(cx, cy)
    # Ambient emerald-gold glow behind twin pillars
    gr = cairo.RadialGradient(0, 0, 10, 0, 0, s * 1.45)
    gr.add_color_stop_rgba(0, *_hex(col_aqua), 0.35 * u)
    gr.add_color_stop_rgba(0.55, *_hex(col_gold), 0.16 * u)
    gr.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.set_source(gr); ctx.arc(0, 0, s * 1.45, 0, TAU); ctx.fill()

    sc = 0.72 + 0.28 * u
    ctx.scale(sc, sc)
    # Top & bottom architrave beams
    box(-0.78, -0.82, 0.78, -0.60, col_gold, "#A16207")
    box(-0.78, 0.60, 0.78, 0.82, col_gold, "#92400E")
    # Twin pillars (Mithun)
    box(-0.46, -0.60, -0.18, 0.60, col_aqua, "#0E7490")
    box(0.18, -0.60, 0.46, 0.60, col_aqua, "#0E7490")
    # Central glowing diamond star between the twins
    p_c = _proj(_rot3((0.0, 0.0, 0.22), rx, ry, 0.0), 4.0)
    d = 0.16 * (1.0 + 0.12 * sin(t * 3.0))
    ctx.new_path()
    ctx.move_to(p_c[0] * s, (p_c[1] - d) * s)
    ctx.line_to((p_c[0] + d * 0.7) * s, p_c[1] * s)
    ctx.line_to(p_c[0] * s, (p_c[1] + d) * s)
    ctx.line_to((p_c[0] - d * 0.7) * s, p_c[1] * s)
    ctx.close_path()
    _src(ctx, "#FEF08A", u)
    ctx.fill()
    ctx.restore()


def draw_crystal_3d(ctx, cx, cy, r, t, u=1.0, col_main="#22D3EE", col_hi="#FEF08A"):
    """3D rotating faceted octahedron (Mercury intellect crystal) with Lambert shading."""
    if u <= 0.01:
        return
    verts = [(0, -1.25, 0), (0, 1.25, 0), (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1)]
    faces = [
        (0, 4, 2), (0, 2, 5), (0, 5, 3), (0, 3, 4),
        (1, 2, 4), (1, 5, 2), (1, 3, 5), (1, 4, 3),
    ]
    rv = [_rot3(v, 0.28 + 0.12 * sin(t * 0.8), t * 0.9, 0.12) for v in verts]
    pv = [_proj(v, 4.0) for v in rv]

    def cross(a, b):
        return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])

    def norm(a):
        l = sqrt(a[0] ** 2 + a[1] ** 2 + a[2] ** 2) + 1e-6
        return (a[0] / l, a[1] / l, a[2] / l)

    def sub(a, b):
        return (a[0] - b[0], a[1] - b[1], a[2] - b[2])

    light = norm((-0.45, -0.6, 0.72))
    draw_list = []
    for f in faces:
        a, b, c = rv[f[0]], rv[f[1]], rv[f[2]]
        n = norm(cross(sub(b, a), sub(c, a)))
        zm = (a[2] + b[2] + c[2]) / 3.0
        if n[2] < -0.15:
            continue
        ndotl = max(0.08, n[0] * light[0] + n[1] * light[1] + n[2] * light[2])
        draw_list.append((zm, f, ndotl))
    draw_list.sort(key=lambda q: q[0])

    ctx.save()
    ctx.translate(cx, cy + sin(t * 1.6) * 12.0)
    gr = cairo.RadialGradient(0, 0, 8, 0, 0, r * 1.65)
    gr.add_color_stop_rgba(0, *_hex(col_main), 0.36 * u)
    gr.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.set_source(gr); ctx.arc(0, 0, r * 1.65, 0, TAU); ctx.fill()

    mr, mg, mb = _hex(col_main)
    hr, hg, hb = _hex(col_hi)
    for zm, f, nd in draw_list:
        ctx.new_path()
        for k, vi in enumerate(f):
            px, py, _ = pv[vi]
            if k == 0:
                ctx.move_to(px * r, py * r)
            else:
                ctx.line_to(px * r, py * r)
        ctx.close_path()
        mix = max(0.0, nd - 0.52) * 1.3
        cr_ = mr * (0.35 + 0.75 * nd) + hr * mix
        cg_ = mg * (0.35 + 0.75 * nd) + hg * mix
        cb_ = mb * (0.35 + 0.75 * nd) + hb * mix
        ctx.set_source_rgba(min(1, cr_), min(1, cg_), min(1, cb_), 0.88 * u)
        ctx.fill_preserve()
        _src(ctx, col_hi, 0.55 * u)
        ctx.set_line_width(2.2)
        ctx.stroke()
    ctx.restore()


def draw_coins_3d(ctx, cx, cy, r, t, u=1.0, count=4, accent="#FCD34D"):
    """3D extruded floating metallic gold coin stack."""
    if u <= 0.01:
        return
    ctx.save()
    ctx.translate(cx, cy)
    thick = r * 0.22
    rx, ry = r * 0.88, r * 0.32
    for i in range(count):
        uu = min(1.0, max(0.0, (u - i * 0.08) * 1.6))
        if uu <= 0.01:
            continue
        bob = sin(t * 2.0 + i * 0.7) * 6.0
        yy = (count - 1 - i) * (-thick * 1.42) + bob + (1.0 - uu) * 45.0
        # Side extrusion cylinder
        lg = cairo.LinearGradient(-rx, yy, rx, yy)
        lg.add_color_stop_rgba(0, 0.55, 0.33, 0.05, uu)
        lg.add_color_stop_rgba(0.32, 0.99, 0.82, 0.28, uu)
        lg.add_color_stop_rgba(0.62, 0.78, 0.48, 0.08, uu)
        lg.add_color_stop_rgba(1, 0.45, 0.25, 0.04, uu)
        ctx.new_path()
        ctx.save(); ctx.translate(0, yy + thick); ctx.scale(rx, ry); ctx.arc(0, 0, 1.0, 0, pi); ctx.restore()
        ctx.line_to(-rx, yy)
        ctx.save(); ctx.translate(0, yy); ctx.scale(rx, ry); ctx.arc_negative(0, 0, 1.0, pi, 0); ctx.restore()
        ctx.close_path()
        ctx.set_source(lg); ctx.fill_preserve()
        _src(ctx, "#78350F", 0.5 * uu); ctx.set_line_width(2); ctx.stroke()
        # Top shiny face
        rg = cairo.RadialGradient(-rx * 0.25, yy - ry * 0.2, 4, 0, yy, rx)
        rg.add_color_stop_rgba(0, 1.0, 0.94, 0.62, uu)
        rg.add_color_stop_rgba(0.50, *_hex(accent), uu)
        rg.add_color_stop_rgba(1, 0.62, 0.36, 0.04, uu)
        ctx.save(); ctx.translate(0, yy); ctx.scale(rx, ry); ctx.arc(0, 0, 1.0, 0, TAU); ctx.restore()
        ctx.set_source(rg); ctx.fill_preserve()
        _src(ctx, "#FDE68A", 0.80 * uu); ctx.set_line_width(2.5); ctx.stroke()
        # Inner ring stamp
        ctx.save(); ctx.translate(0, yy); ctx.scale(rx * 0.68, ry * 0.68); ctx.arc(0, 0, 1.0, 0, TAU); ctx.restore()
        _src(ctx, "#78350F", 0.68 * uu); ctx.set_line_width(2.5); ctx.stroke()
    ctx.restore()


def draw_bar_chart_3d(ctx, x, y, w, h, bars, t, u=1.0):
    """Isometric 3D extruded rising bars: bars = [(label, frac, top_hex, side_hex), ...]."""
    if u <= 0.01:
        return
    n = len(bars)
    gap = 46
    bw = (w - gap * (n - 1)) / n
    dx, dy = 26, -22  # 3D depth offset
    ctx.save()
    for i, (lbl, frac, c_top, c_side) in enumerate(bars):
        uu = min(1.0, max(0.0, (u - i * 0.12) * 1.4))
        uu = 1.0 - (1.0 - uu) ** 3
        bx = x + i * (bw + gap)
        bh = h * frac * uu
        by = y - bh
        # Front face
        r, g, b = _hex(c_top)
        fg = cairo.LinearGradient(bx, by, bx, y)
        fg.add_color_stop_rgba(0, min(1, r * 1.1), min(1, g * 1.1), min(1, b * 1.1), 0.96 * uu)
        fg.add_color_stop_rgba(1, r * 0.45, g * 0.45, b * 0.45, 0.92 * uu)
        ctx.rectangle(bx, by, bw, bh)
        ctx.set_source(fg); ctx.fill()
        # Right 3D side face
        sr, sg, sb = _hex(c_side)
        ctx.new_path()
        ctx.move_to(bx + bw, by); ctx.line_to(bx + bw + dx, by + dy)
        ctx.line_to(bx + bw + dx, y + dy); ctx.line_to(bx + bw, y); ctx.close_path()
        ctx.set_source_rgba(sr * 0.72, sg * 0.72, sb * 0.72, 0.92 * uu); ctx.fill()
        # Top 3D cap face
        ctx.new_path()
        ctx.move_to(bx, by); ctx.line_to(bx + dx, by + dy)
        ctx.line_to(bx + bw + dx, by + dy); ctx.line_to(bx + bw, by); ctx.close_path()
        ctx.set_source_rgba(min(1, r * 1.25), min(1, g * 1.25), min(1, b * 1.25), 0.98 * uu); ctx.fill()
        # Rim highlights
        ctx.move_to(bx, by); ctx.line_to(bx + bw, by); ctx.line_to(bx + bw + dx, by + dy)
        _src(ctx, "#FFFBEB", 0.65 * uu); ctx.set_line_width(2.5); ctx.stroke()
    ctx.restore()


def draw_diya_3d(ctx, cx, cy, r, t, u=1.0):
    """3D shaded hammered-brass diya lamp with oil reflection & animated multi-layer flame."""
    if u <= 0.01:
        return
    fl = 1.0 + 0.14 * sin(t * 7.3) + 0.07 * sin(t * 13.1)
    sway = 0.08 * sin(t * 4.7)
    ctx.save()
    ctx.translate(cx, cy)
    sc = 0.7 + 0.3 * u
    ctx.scale(sc, sc)
    # Warm volumetric light halo
    gr = cairo.RadialGradient(0, -r * 0.55, 4, 0, -r * 0.45, r * 1.95)
    gr.add_color_stop_rgba(0, 1.0, 0.85, 0.40, 0.58 * u)
    gr.add_color_stop_rgba(0.45, 0.98, 0.52, 0.12, 0.24 * u)
    gr.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.set_source(gr); ctx.arc(0, -r * 0.45, r * 1.95, 0, TAU); ctx.fill()

    # Brass bowl lower hemisphere
    bg = cairo.LinearGradient(-r, 0, r, 0)
    bg.add_color_stop_rgba(0, 0.42, 0.20, 0.04, u)
    bg.add_color_stop_rgba(0.32, 0.96, 0.70, 0.22, u)
    bg.add_color_stop_rgba(0.65, 0.68, 0.36, 0.08, u)
    bg.add_color_stop_rgba(1, 0.32, 0.14, 0.03, u)
    ctx.new_path()
    ctx.save(); ctx.scale(r, r * 0.62); ctx.arc(0, 0, 1.0, 0, pi); ctx.restore()
    ctx.close_path()
    ctx.set_source(bg); ctx.fill_preserve()
    _src(ctx, "#FDE68A", 0.7 * u); ctx.set_line_width(3); ctx.stroke()

    # Top oil rim oval
    og = cairo.RadialGradient(0, -r * 0.02, 4, 0, 0, r * 0.95)
    og.add_color_stop_rgba(0, 1.0, 0.75, 0.28, u)
    og.add_color_stop_rgba(0.6, 0.45, 0.20, 0.05, u)
    og.add_color_stop_rgba(1, 0.28, 0.12, 0.03, u)
    ctx.save(); ctx.scale(r, r * 0.26); ctx.arc(0, 0, 1.0, 0, TAU); ctx.restore()
    ctx.set_source(og); ctx.fill_preserve()
    _src(ctx, "#FCD34D", 0.9 * u); ctx.set_line_width(4); ctx.stroke()

    # Wick
    ctx.move_to(0, -r * 0.02); ctx.line_to(0, -r * 0.22)
    _src(ctx, "#291408", u); ctx.set_line_width(7); ctx.stroke()

    # Outer orange flame
    ctx.save()
    ctx.translate(0, -r * 0.22)
    ctx.rotate(sway)
    ctx.scale(1.0, fl)
    ctx.new_path()
    ctx.move_to(0, -r * 0.95)
    ctx.curve_to(r * 0.38, -r * 0.45, r * 0.36, 0, 0, r * 0.08)
    ctx.curve_to(-r * 0.36, 0, -r * 0.38, -r * 0.45, 0, -r * 0.95)
    fg = cairo.RadialGradient(0, -r * 0.25, 2, 0, -r * 0.35, r * 0.85)
    fg.add_color_stop_rgba(0, 1.0, 0.98, 0.78, u)
    fg.add_color_stop_rgba(0.45, 1.0, 0.62, 0.12, 0.95 * u)
    fg.add_color_stop_rgba(1, 0.95, 0.26, 0.06, 0.0)
    ctx.set_source(fg); ctx.fill()
    # Inner white-gold core
    ctx.new_path()
    ctx.move_to(0, -r * 0.56)
    ctx.curve_to(r * 0.16, -r * 0.22, r * 0.14, 0, 0, r * 0.04)
    ctx.curve_to(-r * 0.14, 0, -r * 0.16, -r * 0.22, 0, -r * 0.56)
    _src(ctx, "#FFFBEB", 0.95 * u); ctx.fill()
    ctx.restore()
    ctx.restore()


def draw_eclipse_3d(ctx, cx, cy, r, t, dur, u=1.0):
    """Solar eclipse with glowing corona rays, sweeping moon shadow & diamond ring flare."""
    if u <= 0.01:
        return
    ph = max(0.0, min(1.0, t / max(dur, 0.1)))
    mx = cx + (ph - 0.50) * (r * 0.56)
    ctx.save()
    # Outer corona glow
    cg = cairo.RadialGradient(cx, cy, r * 0.8, cx, cy, r * 2.1)
    cg.add_color_stop_rgba(0, 1.0, 0.88, 0.50, 0.75 * u)
    cg.add_color_stop_rgba(0.42, 0.98, 0.42, 0.18, 0.35 * u)
    cg.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.set_source(cg); ctx.arc(cx, cy, r * 2.1, 0, TAU); ctx.fill()
    # Rotating corona spikes
    for i in range(36):
        a = i * TAU / 36.0 + t * 0.12
        l = r * (1.28 + 0.24 * (i % 3 == 0) + 0.08 * sin(t * 2.5 + i))
        ctx.move_to(cx + r * 1.02 * cos(a), cy + r * 1.02 * sin(a))
        ctx.line_to(cx + l * cos(a), cy + l * sin(a))
        _src(ctx, "#FDE68A" if i % 2 else "#FB7185", (0.55 if i % 3 == 0 else 0.28) * u)
        ctx.set_line_width(4 if i % 3 == 0 else 2)
        ctx.stroke()
    # Solar disc
    sg = cairo.RadialGradient(cx - r * 0.15, cy - r * 0.15, 10, cx, cy, r)
    sg.add_color_stop_rgba(0, 1.0, 0.96, 0.78, u)
    sg.add_color_stop_rgba(0.75, 1.0, 0.58, 0.14, u)
    sg.add_color_stop_rgba(1, 0.96, 0.26, 0.16, u)
    ctx.arc(cx, cy, r, 0, TAU); ctx.set_source(sg); ctx.fill()
    # Matte dark lunar occluder with subtle warm limb glow (no shiny plastic dot)
    mg = cairo.RadialGradient(mx, cy, r * 0.15, mx, cy, r * 0.95)
    mg.add_color_stop_rgba(0, 0.03, 0.02, 0.04, 0.99 * u)
    mg.add_color_stop_rgba(0.84, 0.05, 0.03, 0.06, 0.99 * u)
    mg.add_color_stop_rgba(1, 0.20, 0.08, 0.12, 0.99 * u)
    ctx.arc(mx, cy, r * 0.95, 0, TAU); ctx.set_source(mg); ctx.fill_preserve()
    _src(ctx, "#FDE68A", 0.78 * u); ctx.set_line_width(4.5); ctx.stroke()
    # Diamond-ring flare near upper-right limb
    dx = cx + r * 0.98 * cos(-0.55)
    dy = cy + r * 0.98 * sin(-0.55)
    dg = cairo.RadialGradient(dx, dy, 0, dx, dy, r * 0.45)
    dg.add_color_stop_rgba(0, 1, 1, 1, 0.96 * u)
    dg.add_color_stop_rgba(0.32, 1, 0.86, 0.48, 0.48 * u)
    dg.add_color_stop_rgba(1, 1, 0.58, 0.18, 0)
    ctx.set_source(dg); ctx.arc(dx, dy, r * 0.45, 0, TAU); ctx.fill()
    ctx.restore()


def draw_house_3d(ctx, cx, cy, s, t, u=1.0, col_gold="#FCD34D", col_aqua="#22D3EE"):
    """Isometric 3D glowing gold-and-teal home block (for 26 Nov property/home yog)."""
    if u <= 0.01:
        return
    ctx.save()
    ctx.translate(cx, cy + sin(t * 1.5) * 9.0)
    sc = (0.7 + 0.3 * u) * s
    ctx.scale(sc, sc)
    # Shadow disc
    ctx.save(); ctx.translate(0, 0.66); ctx.scale(1.0, 0.24)
    ctx.arc(0, 0, 1.05, 0, TAU); _src(ctx, "#000000", 0.35 * u); ctx.fill(); ctx.restore()
    # Left wall (front-lit teal-jade)
    ctx.new_path()
    ctx.move_to(0, 0.62); ctx.line_to(-0.82, 0.24); ctx.line_to(-0.82, -0.32); ctx.line_to(0, 0.06); ctx.close_path()
    _src(ctx, "#0F766E", 0.95 * u); ctx.fill_preserve()
    _src(ctx, col_gold, 0.7 * u); ctx.set_line_width(0.03); ctx.stroke()
    # Right wall (darker shaded)
    ctx.new_path()
    ctx.move_to(0, 0.62); ctx.line_to(0.82, 0.24); ctx.line_to(0.82, -0.32); ctx.line_to(0, 0.06); ctx.close_path()
    _src(ctx, "#064E3B", 0.95 * u); ctx.fill_preserve()
    _src(ctx, col_gold, 0.7 * u); ctx.set_line_width(0.03); ctx.stroke()
    # Glowing window + door
    ctx.new_path()
    ctx.move_to(-0.22, 0.52); ctx.line_to(-0.48, 0.40); ctx.line_to(-0.48, 0.04); ctx.line_to(-0.22, 0.16); ctx.close_path()
    _src(ctx, "#FDE68A", 0.92 * u); ctx.fill()
    ctx.new_path()
    ctx.move_to(0.28, 0.22); ctx.line_to(0.56, 0.09); ctx.line_to(0.56, -0.14); ctx.line_to(0.28, -0.01); ctx.close_path()
    _src(ctx, col_aqua, 0.85 * u); ctx.fill()
    # Pitched golden roof left slope
    ctx.new_path()
    ctx.move_to(0, -0.82); ctx.line_to(-0.96, -0.26); ctx.line_to(0, 0.16); ctx.close_path()
    _src(ctx, col_gold, 0.96 * u); ctx.fill_preserve()
    _src(ctx, "#FFFBEB", 0.75 * u); ctx.set_line_width(0.035); ctx.stroke()
    # Pitched golden roof right slope
    ctx.new_path()
    ctx.move_to(0, -0.82); ctx.line_to(0.96, -0.26); ctx.line_to(0, 0.16); ctx.close_path()
    _src(ctx, "#B45309", 0.96 * u); ctx.fill_preserve()
    _src(ctx, col_gold, 0.75 * u); ctx.set_line_width(0.035); ctx.stroke()
    ctx.restore()


def draw_heart_3d(ctx, cx, cy, r, t, u=1.0, col="#FB7185"):
    """Beveled glowing 3D-lit heart emblem for Love Life test beat."""
    if u <= 0.01:
        return
    pulse = 1.0 + 0.05 * sin(t * 4.2)
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(pulse * (0.7 + 0.3 * u), pulse * (0.7 + 0.3 * u))
    gr = cairo.RadialGradient(0, 0, 8, 0, 0, r * 1.45)
    gr.add_color_stop_rgba(0, *_hex(col), 0.35 * u)
    gr.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.set_source(gr); ctx.arc(0, 0, r * 1.45, 0, TAU); ctx.fill()

    def path():
        ctx.new_path()
        ctx.move_to(0, r * 0.72)
        ctx.curve_to(-r * 1.15, r * 0.05, -r * 0.72, -r * 0.85, 0, -r * 0.28)
        ctx.curve_to(r * 0.72, -r * 0.85, r * 1.15, r * 0.05, 0, r * 0.72)
        ctx.close_path()

    # Drop thickness layer
    ctx.save(); ctx.translate(10, 14); path(); _src(ctx, "#4C0519", 0.85 * u); ctx.fill(); ctx.restore()
    # Shaded body
    path()
    hg = cairo.RadialGradient(-r * 0.28, -r * 0.28, r * 0.05, 0, 0, r * 1.05)
    hg.add_color_stop_rgba(0, 1.0, 0.82, 0.86, u)
    hg.add_color_stop_rgba(0.35, *_hex(col), u)
    hg.add_color_stop_rgba(1, 0.50, 0.06, 0.20, u)
    ctx.set_source(hg); ctx.fill_preserve()
    _src(ctx, "#FDE68A", 0.8 * u); ctx.set_line_width(4); ctx.stroke()
    ctx.restore()


def draw_shield_3d(ctx, cx, cy, r, t, u=1.0, col="#34D399"):
    """Beveled 3D-lit shield emblem with checkmark (No Sade Sati / No Dhaiya)."""
    if u <= 0.01:
        return
    ctx.save()
    ctx.translate(cx, cy + sin(t * 1.7) * 7.0)
    sc = 0.7 + 0.3 * u
    ctx.scale(sc, sc)
    gr = cairo.RadialGradient(0, 0, 8, 0, 0, r * 1.45)
    gr.add_color_stop_rgba(0, *_hex(col), 0.35 * u)
    gr.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.set_source(gr); ctx.arc(0, 0, r * 1.45, 0, TAU); ctx.fill()

    def path():
        ctx.new_path()
        ctx.move_to(0, -r * 0.92)
        ctx.line_to(r * 0.74, -r * 0.62)
        ctx.line_to(r * 0.64, r * 0.28)
        ctx.line_to(0, r * 0.96)
        ctx.line_to(-r * 0.64, r * 0.28)
        ctx.line_to(-r * 0.74, -r * 0.62)
        ctx.close_path()

    # Extruded dark rim
    ctx.save(); ctx.translate(10, 12); path(); _src(ctx, "#042F2E", 0.85 * u); ctx.fill(); ctx.restore()
    path()
    sg = cairo.LinearGradient(-r * 0.7, -r * 0.8, r * 0.7, r * 0.8)
    sg.add_color_stop_rgba(0, 0.72, 0.98, 0.88, u)
    sg.add_color_stop_rgba(0.42, *_hex(col), u)
    sg.add_color_stop_rgba(1, 0.04, 0.35, 0.28, u)
    ctx.set_source(sg); ctx.fill_preserve()
    _src(ctx, "#FDE68A", 0.92 * u); ctx.set_line_width(6); ctx.stroke()
    # Inner bevel checkmark
    ctx.new_path()
    ctx.move_to(-r * 0.30, 0.02 * r)
    ctx.line_to(-r * 0.04, 0.28 * r)
    ctx.line_to(r * 0.36, -0.24 * r)
    _src(ctx, "#FFFBEB", u); ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()
    ctx.restore()
