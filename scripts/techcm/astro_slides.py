"""Pre-made zero-bloom flat-2D Vedic astrology slide templates (32 ready-to-use animated slide kinds).

Designed mobile-first for YouTube Shorts (9:16 1080x1920) with automatic landscape scaling (16:9 1920x1080).
Reads core.W, core.H live; enforces generous mobile font sizes and safe Shorts zones (clear top/bottom UI).
"""
from math import sin

from . import astro as az, astro_2d as a2, astro_elements as ae, core
from .core import ease_out, seg, text

SLIDE_TYPES = (
    "hook_wheel",
    "planet_transit",
    "dual_planet",
    "big_date",
    "kundli_focus",
    "south_kundli",
    "drishti_focus",
    "sudarshana",
    "nakshatra",
    "sade_sati",
    "dasha",
    "panchang",
    "gun_milan",
    "ashtakavarga",
    "dignity",
    "retrograde",
    "kaal_sarp",
    "moon_phases",
    "choghadiya",
    "yoga_combo",
    "mangal_dosha",
    "rashi_match",
    "tattva_balance",
    "energy_radar",
    "mantra_remedy",
    "ratna_guide",
    "grid_2x2",
    "meters",
    "months_peak",
    "timeline_v",
    "portrait_feature",
    "finale_cta",
)


def _crisp_text(ctx, s, x, y, size, color, u, max_w, role="display", align="center"):
    if u > 0.01 and s:
        text(ctx, s, x, y, size, color, role, align=align, bold=True, a=u, max_w=max_w,
             shadow=("#000000", 0, 3, 0.40))


def _bg(ctx, T_abs, pal, seed, accent=None):
    w, h = core.W, core.H
    az.set_palette(pal)
    az.cosmos(ctx, T_abs, pal=pal, seed=seed)
    az.yantra_bg(ctx, w / 2.0, h * 0.48, min(w, h) * 0.44, T_abs, a=0.08, color=accent or az.ACCENT)
    for i in range(16):
        sx = (i * 197.3 + T_abs * (8 + (i % 4) * 3)) % w
        sy = (i * 239.1 + 28 * sin(T_abs * 0.45 + i)) % h
        col = az.GOLD_LT if i % 3 == 0 else az.CYAN
        a2.spark_2d(ctx, sx, sy, 5.5 + (i % 3) * 2.5, col, 0.16 + 0.16 * (0.5 + 0.5 * sin(T_abs * 1.6 + i)))


def draw_slide(cfg, ctx, t, S, dur=3.0):
    """Render one config-driven animated 2D astrology slide."""
    kind = cfg.get("kind", "hook_wheel")
    if kind not in SLIDE_TYPES:
        raise KeyError(f"unknown slide kind '{kind}'. Have: {SLIDE_TYPES}")
    w, h = core.W, core.H
    portrait = h > w
    cx = w / 2.0
    pal = cfg.get("pal", "aqua_jade")
    if pal not in az.PALETTES:
        ae.register_palettes()
    accent = cfg.get("accent")
    T_abs = getattr(S, "T", t)
    _bg(ctx, T_abs, pal, cfg.get("seed", 7), accent=accent)

    u1 = ease_out(seg(t, 0.04, 0.62), 3)
    u2 = ease_out(seg(t, 0.24, 0.86), 3)
    az.transit_banner(ctx, cfg.get("title", "VEDIC ASTROLOGY"), cfg.get("sub", ""), u=u1, color=accent or az.GOLD)

    safe_mw = w - 88
    mid_y = h * (0.455 if portrait else 0.55)
    foot_y = 1485 if portrait else h - 94
    pill_w = min(w - 110, 760)
    pill_h = 92 if portrait else 74
    pill_sz = 36 if portrait else 28

    def _badge(lbl, fg="#04181E", bg=None, yy=foot_y):
        if lbl:
            ae.shimmer_pill(ctx, cx, yy, pill_w, pill_h, lbl, fg, bg or accent or az.GOLD, "#FFFBEB", t=T_abs, u=u2, sz=pill_sz)

    if kind == "hook_wheel":
        wr = 365 if portrait else 270
        a2.draw_mandala_2d(ctx, cx, mid_y, wr * 1.24, T_abs, u1, az.GOLD, az.CYAN)
        az.zodiac_wheel(ctx, cx, mid_y, wr, T_abs, active=cfg.get("rashi", "mesha"), rot_speed=0.045, u=u1)
        _crisp_text(ctx, cfg.get("headline", ""), cx, 1365 if portrait else h - 170, 76 if portrait else 52, az.GOLD_LT, u2, safe_mw)
        _badge(cfg.get("badge"))

    elif kind == "planet_transit":
        pl = cfg.get("planet", "shani")
        pmode = cfg.get("planet_mode", "cutout")
        a2.draw_mandala_2d(ctx, cx, mid_y - 24, 380 if portrait else 260, T_abs, u1 * 0.65, accent or az.GOLD, az.CYAN)
        ae.draw_planet_art_2d(ctx, pl, cx, mid_y - 24, 215 if portrait else 150, T_abs, u1, mode=pmode, border=accent or az.GOLD)
        _crisp_text(ctx, cfg.get("headline", pl.upper()), cx, 1260 if portrait else h - 175, 86 if portrait else 52, az.GOLD_LT, u2, safe_mw)
        _crisp_text(ctx, cfg.get("note", ""), cx, 1358 if portrait else h - 126, 48 if portrait else 32, az.TEXT, u2, safe_mw, role="cond")
        _badge(cfg.get("badge"))

    elif kind == "dual_planet":
        p1, p2 = cfg.get("planets", ("rahu", "ketu"))
        pmode = cfg.get("planet_mode", "cutout")
        dx = 245 if portrait else 300
        py = mid_y - 20
        a2.draw_mandala_2d(ctx, cx, py, 410 if portrait else 285, T_abs, u1 * 0.55, accent or "#FB7185", "#F59E0B")
        ae.draw_planet_art_2d(ctx, p1, cx - dx, py, 165 if portrait else 128, T_abs, u1, mode=pmode, bob=6, border=accent or "#FB7185")
        ae.draw_planet_art_2d(ctx, p2, cx + dx, py, 165 if portrait else 128, T_abs, u1, mode=pmode, bob=-6, border="#F59E0B")
        l1, l2 = cfg.get("labels", (p1.upper(), p2.upper()))
        _crisp_text(ctx, l1, cx - dx, py + (255 if portrait else 190), 48, accent or az.GOLD_LT, u2, 380, role="cond")
        _crisp_text(ctx, l2, cx + dx, py + (255 if portrait else 190), 48, "#F59E0B", u2, 380, role="cond")
        _crisp_text(ctx, cfg.get("headline", ""), cx, 1340 if portrait else h - 130, 74 if portrait else 46, az.GOLD_LT, u2, safe_mw)
        _badge(cfg.get("badge"))

    elif kind == "big_date":
        pmode = cfg.get("planet_mode", "cutout")
        a2.draw_mandala_2d(ctx, cx, mid_y - 10, 400 if portrait else 270, T_abs, u1 * 0.72, accent or az.GOLD, az.CYAN)
        _crisp_text(ctx, cfg.get("date_big", "3 JUN"), cx, mid_y - 28, 168 if portrait else 118, accent or az.GOLD_LT, u1, safe_mw)
        _crisp_text(ctx, cfg.get("year", "2027"), cx, mid_y + (120 if portrait else 96), 94 if portrait else 64, az.GOLD_LT, u2, safe_mw)
        if cfg.get("planet"):
            ae.draw_planet_art_2d(ctx, cfg["planet"], cx, 1265 if portrait else h - 190, 118 if portrait else 74, T_abs, u2, mode=pmode)
        _badge(cfg.get("badge"))

    elif kind == "kundli_focus":
        ks = 710 if portrait else 520
        ky = 830 if portrait else 585
        az.kundli(ctx, cx, ky, ks, lagna=cfg.get("lagna", 1), planets=cfg.get("planets"),
                  highlight_houses=cfg.get("hl", [1]), u=u1, title="")
        _crisp_text(ctx, cfg.get("chart_title", "LAGNA KUNDLI"), cx, ky - ks / 2.0 - 48, 44, az.GOLD_LT, u1, ks, role="cond")
        if cfg.get("planet") and portrait:
            a2.draw_planet_2d(ctx, cfg["planet"], cx, 1335, 86, T_abs, u2, bob=4)
        _badge(cfg.get("badge"), yy=foot_y if portrait else h - 86)

    elif kind == "south_kundli":
        sz = 860 if portrait else 560
        ae.south_kundli_2d(ctx, cx, mid_y + 10, sz, lagna=cfg.get("lagna", 1), planets=cfg.get("planets"),
                           highlight_rashis=cfg.get("hl", []), u=u1, title=cfg.get("chart_title", "RASHI D1"))
        _badge(cfg.get("badge"))

    elif kind == "drishti_focus":
        ks = 760 if portrait else 520
        pl = cfg.get("planet", "guru")
        ae.drishti_kundli_2d(ctx, cx, mid_y + 10, ks, lagna=cfg.get("lagna", 1), from_house=cfg.get("from_house", 1),
                             planet=pl, planets=cfg.get("planets"), u=u1, title="", t=T_abs)
        _crisp_text(ctx, f"{pl.upper()} DRISHTI", cx, mid_y + 10 - ks / 2.0 - 48, 46, az.GOLD_LT, u1, ks, role="cond")
        asp = ae.PARASHARI_ASPECTS.get(az.get_planet(pl)["slug"], (7,))
        _badge(cfg.get("badge", f"ASPECTS: {', '.join(str(a) + 'TH' for a in asp)}"))

    elif kind == "sudarshana":
        rr = 450 if portrait else 290
        ae.sudarshana_chakra_2d(ctx, cx, mid_y, rr, T_abs, lagna=cfg.get("lagna", 1), moon=cfg.get("moon", 1),
                                sun=cfg.get("sun", 1), active_house=cfg.get("active_house"), u=u1)
        _badge(cfg.get("badge"))

    elif kind == "nakshatra":
        idx = int(cfg.get("active", 0)) % 27
        rr = 458 if portrait else 305
        ae.nakshatra_wheel_2d(ctx, cx, mid_y - 18, rr, T_abs, active=idx, u=u1, show_labels=True)
        _crisp_text(ctx, cfg.get("headline", f"SPAN: {ae.nakshatra_span(idx)}"), cx, 1365 if portrait else h - 145, 48 if portrait else 34, az.GOLD_LT, u2, safe_mw, role="cond")
        _badge(cfg.get("badge"))

    elif kind == "sade_sati":
        rr = 285 if portrait else 240
        ae.sade_sati_arc_2d(ctx, cx, mid_y + 38, rr, T_abs, phase=cfg.get("phase", 2), u=u1, dhaiya=cfg.get("dhaiya"))
        _badge(cfg.get("badge"))

    elif kind == "dasha":
        dw = min(w - 86, 1480)
        dh = 260 if portrait else 190
        ae.dasha_timeline_2d(ctx, (w - dw) / 2.0, mid_y - dh / 2.0, dw, dh, periods=cfg.get("periods"),
                             now_frac=cfg.get("now_frac", 0.42), title=cfg.get("chart_title", "VIMSHOTTARI DASHA"), u=u1, t=T_abs)
        _badge(cfg.get("badge"))

    elif kind == "panchang":
        pw = min(w - 82, 1220)
        ph = 960 if portrait else 660
        ae.panchang_card_2d(ctx, (w - pw) / 2.0, mid_y - ph / 2.0 + 18, pw, ph,
                            items=cfg.get("items"), abhijit=cfg.get("abhijit", "11:45 - 12:33"),
                            rahu_kaal=cfg.get("rahu_kaal", "13:30 - 15:00"),
                            abhijit_span=cfg.get("abhijit_span", (0.48, 0.55)),
                            rahu_span=cfg.get("rahu_span", (0.625, 0.75)), u=u1)
        _badge(cfg.get("badge"))

    elif kind == "gun_milan":
        gw = min(w - 80, 1240)
        gh = 940 if portrait else 650
        ae.gun_milan_2d(ctx, (w - gw) / 2.0, mid_y - gh / 2.0 + 14, gw, gh, scores=cfg.get("scores"), u=u1, t=T_abs)
        _badge(cfg.get("badge"))

    elif kind == "ashtakavarga":
        sz = 860 if portrait else 560
        ae.ashtakavarga_2d(ctx, cx, mid_y + 10, sz, bindus=cfg.get("bindus"), lagna=cfg.get("lagna", 1),
                           u=u1, title=cfg.get("chart_title", "SARVASHTAKAVARGA"))
        _badge(cfg.get("badge"))

    elif kind == "dignity":
        pl = cfg.get("planet", "guru")
        pmode = cfg.get("planet_mode", "cutout")
        ae.draw_planet_art_2d(ctx, pl, cx, mid_y - (180 if portrait else 135), 182 if portrait else 114, T_abs, u1, mode=pmode)
        gw = min(w - 84, 1200)
        ae.dignity_gauge_2d(ctx, (w - gw) / 2.0, mid_y + (90 if portrait else 55), gw, 290,
                            planet=pl, level=cfg.get("level", 0.88), sign_label=cfg.get("sign_label"), u=u2)
        _badge(cfg.get("badge"))

    elif kind == "retrograde":
        rw = min(w - 86, 1280)
        rh = 690 if portrait else 520
        prog = cfg.get("progress")
        if prog is None:
            prog = min(1.0, max(0.0, t / max(dur, 0.1)))
        ae.retrograde_loop_2d(ctx, (w - rw) / 2.0, mid_y - rh / 2.0, rw, rh, T_abs,
                              planet=cfg.get("planet", "budha"), progress=prog, u=u1)
        _badge(cfg.get("badge"))

    elif kind == "kaal_sarp":
        rr = 420 if portrait else 280
        ae.kaal_sarp_2d(ctx, cx, mid_y, rr, T_abs, rahu_house=cfg.get("rahu_house", 1), planets=cfg.get("planets"), u=u1)
        _badge(cfg.get("badge"))

    elif kind == "moon_phases":
        phases = list(cfg.get("phases", [(0.0, "AMAVASYA"), (0.25, "SHUKLA"), (0.5, "PURNIMA"), (0.75, "KRISHNA")]))[:4]
        if portrait:
            for i, (ph, lbl) in enumerate(phases):
                px = cx + (-245 if i % 2 == 0 else 245)
                py = 650 + (i // 2) * 440
                ae.moon_phase_2d(ctx, px, py, 140, ph, T_abs, ease_out(seg(t, 0.08 + i * 0.1, 0.65 + i * 0.1), 3), label=lbl)
        else:
            step = (w - 280) / max(1, len(phases) - 1)
            for i, (ph, lbl) in enumerate(phases):
                ae.moon_phase_2d(ctx, 140 + i * step, mid_y, 120, ph, T_abs, ease_out(seg(t, 0.08 + i * 0.1, 0.65 + i * 0.1), 3), label=lbl)
        _badge(cfg.get("badge"))

    elif kind == "choghadiya":
        rr = 425 if portrait else 290
        ae.choghadiya_wheel_2d(ctx, cx, mid_y, rr, T_abs, active=cfg.get("active", 0), is_night=cfg.get("is_night", False), u=u1)
        _badge(cfg.get("badge"))

    elif kind == "yoga_combo":
        ks = 760 if portrait else 520
        ae.yoga_combo_2d(ctx, cx, mid_y + 10, ks, lagna=cfg.get("lagna", 1), houses=cfg.get("houses", (1, 4)),
                         planets=cfg.get("planets", {1: ["Ch"], 4: ["Gu"]}), yoga_name=cfg.get("yoga_name", "GAJAKESARI YOGA"), t=T_abs, u=u1)
        _badge(cfg.get("badge"))

    elif kind == "mangal_dosha":
        ks = 740 if portrait else 500
        ae.mangal_dosha_2d(ctx, cx, mid_y - 25, ks, lagna=cfg.get("lagna", 1),
                           active_house=cfg.get("active_house", 7), cancelled=cfg.get("cancelled", False), t=T_abs, u=u1)

    elif kind == "rashi_match":
        ae.rashi_match_2d(ctx, cx, mid_y + 20, rashi_a=cfg.get("rashi_a", "mesha"),
                          rashi_b=cfg.get("rashi_b", "tula"), pct=cfg.get("pct", 84), t=T_abs, u=u1)
        _crisp_text(ctx, cfg.get("headline", "COMPATIBILITY CHECK"), cx, 1330 if portrait else h - 165, 64 if portrait else 44, az.GOLD_LT, u2, safe_mw)
        _badge(cfg.get("badge"))

    elif kind == "tattva_balance":
        tw = min(w - 110, 1180)
        th = 860 if portrait else 560
        ae.tattva_balance_2d(ctx, (w - tw) / 2.0, mid_y - th / 2.0 + 20, tw, th, values=cfg.get("values"), t=T_abs, u=u1)
        _badge(cfg.get("badge"))

    elif kind == "energy_radar":
        rr = 315 if portrait else 235
        ae.energy_radar_2d(ctx, cx, mid_y + 10, rr, metrics=cfg.get("metrics"), t=T_abs, u=u1, col=accent or az.CYAN)
        _badge(cfg.get("badge"))

    elif kind == "mantra_remedy":
        if cfg.get("counter"):
            ae.mantra_counter_2d(ctx, cx, mid_y - 20, 260 if portrait else 190, T_abs,
                                 count=cfg.get("count", 108), total=cfg.get("total", 108),
                                 mantra=cfg.get("mantra", "OM NAMAH SHIVAYA"), u=u1)
        else:
            a2.draw_diya_2d(ctx, cx, 715 if portrait else 455, 175 if portrait else 118, T_abs, u1)
            ae.scroll_2d(ctx, cx, 1175 if portrait else 745, min(w - 120, 920), 320 if portrait else 250,
                         lines=cfg.get("lines", ["OM NAMAH SHIVAYA"]), title=cfg.get("scroll_title", "SHUBH MANTRA"), u=u2)
        _badge(cfg.get("badge"), fg="#201105")

    elif kind == "ratna_guide":
        gk = cfg.get("gem", "pukhraj")
        G = ae.NAVARATNA.get(gk, ae.NAVARATNA["pukhraj"])
        a2.draw_mandala_2d(ctx, cx, mid_y - 60, 360 if portrait else 240, T_abs, u1 * 0.65, G["color"], az.GOLD)
        ae.gemstone_2d(ctx, cx, mid_y - 60, 190 if portrait else 125, key=gk, t=T_abs, u=u1)
        _crisp_text(ctx, G["name"].upper(), cx, 1230 if portrait else h - 180, 68 if portrait else 44, az.GOLD_LT, u2, safe_mw)
        _crisp_text(ctx, f"{G['metal'].upper()} · {G['finger'].upper()} FINGER · {G['day'].upper()}",
                    cx, 1320 if portrait else h - 128, 36 if portrait else 26, az.TEXT, u2, safe_mw, role="cond")
        _badge(cfg.get("badge", "CONSULT JYOTISH FIRST"), bg=accent or G["color"])

    elif kind == "grid_2x2":
        items = list(cfg.get("items", []))
        if portrait:
            cw, ch, gx, gy = 456, 405, 34, 34
            x0, y0 = (w - (2 * cw + gx)) / 2.0, 455
            for i, (lbl, sub, gkind, col) in enumerate(items[:4]):
                uu = seg(t, 0.08 + i * 0.10, 0.58 + i * 0.10)
                x = x0 + (i % 2) * (cw + gx)
                y = y0 + (i // 2) * (ch + gy) + (1.0 - ease_out(uu, 3)) * 28
                a2.crisp_card(ctx, x, y, cw, ch, az.CARD_BG, col, r=26, lw=3.8, u=uu, alpha=0.95)
                ae.extra_glyph_2d(ctx, gkind, x + cw / 2.0, y + 145, 92, col, uu)
                text(ctx, lbl, x + cw / 2.0, y + 292, 48, az.TEXT, "cond", align="center", bold=True, a=uu, max_w=cw - 32)
                text(ctx, sub, x + cw / 2.0, y + 350, 34, col, "cond", align="center", bold=True, a=uu, max_w=cw - 32)
        else:
            cw, gap = 360, 36
            x0 = (w - (len(items[:4]) * cw + (len(items[:4]) - 1) * gap)) / 2.0
            for i, (lbl, sub, gkind, col) in enumerate(items[:4]):
                uu = seg(t, 0.08 + i * 0.10, 0.58 + i * 0.10)
                x = x0 + i * (cw + gap)
                a2.crisp_card(ctx, x, 360, cw, 440, az.CARD_BG, col, r=24, lw=3.5, u=uu, alpha=0.95)
                ae.extra_glyph_2d(ctx, gkind, x + cw / 2.0, 505, 86, col, uu)
                text(ctx, lbl, x + cw / 2.0, 665, 40, az.TEXT, "cond", align="center", bold=True, a=uu, max_w=cw - 32)
                text(ctx, sub, x + cw / 2.0, 724, 28, col, "cond", align="center", bold=True, a=uu, max_w=cw - 32)
        _badge(cfg.get("badge"))

    elif kind == "meters":
        items = list(cfg.get("items", [("CAREER", 86), ("WEALTH", 78), ("HEALTH", 82)]))
        mw = min(w - 150, 1180)
        mx = (w - mw) / 2.0
        step = 195 if portrait else 135
        y0 = 560 if portrait else 390
        for i, (lbl, val) in enumerate(items[:5]):
            az.bhagya_meter(ctx, mx, y0 + i * step, mw, lbl, val, T_abs, u=seg(t, 0.16 + i * 0.12, 0.90 + i * 0.12), h=38)
        _badge(cfg.get("badge"))

    elif kind == "months_peak":
        a2.month_strip(ctx, 560 if portrait else 400, u1, active=cfg.get("active", {5, 6, 7}), canvas_w=w)
        _crisp_text(ctx, cfg.get("headline", "PEAK MONTHS"), cx, 1150 if portrait else 780, 92 if portrait else 60, accent or az.GOLD_LT, u2, safe_mw)
        _crisp_text(ctx, cfg.get("note", ""), cx, 1250 if portrait else 845, 48 if portrait else 32, az.TEXT, u2, safe_mw, role="cond")
        _badge(cfg.get("badge"))

    elif kind == "timeline_v":
        ae.timeline_v_2d(ctx, 200 if portrait else 380, 440 if portrait else 330, 1360 if portrait else 860, list(cfg.get("events", [])), u=u1)
        _badge(cfg.get("badge"), yy=foot_y + (55 if portrait else 0))

    elif kind == "portrait_feature":
        fw = 700 if portrait else 460
        fh = 900 if portrait else 580
        slug = cfg.get("image") or cfg.get("planet", "")
        fb = None
        if cfg.get("planet"):
            pl_slug = cfg["planet"]
            fb = lambda c, x, y, r, tt, uu: a2.draw_planet_2d(c, pl_slug, x, y, r * (0.64 if pl_slug == "shani" else 0.82), tt, uu, bob=4)
        ae.draw_arch_portrait(ctx, slug, cx, mid_y, fw, fh, T_abs, u=u1, border=accent or az.GOLD,
                              label=cfg.get("label"), sub=cfg.get("note"), fallback=fb, search_dirs=cfg.get("search_dirs"))
        _badge(cfg.get("badge"))

    elif kind == "finale_cta":
        wr = 340 if portrait else 196
        wy = mid_y - 55 if portrait else mid_y - 138
        a2.draw_mandala_2d(ctx, cx, wy, wr * 1.24, T_abs, u1, az.GOLD, az.CYAN)
        az.zodiac_wheel(ctx, cx, wy, wr, T_abs, active=cfg.get("rashi"), rot_speed=-0.045, u=u1)
        ae.lotus_2d(ctx, cx, wy, wr * 0.34, T_abs, u2)
        _crisp_text(ctx, cfg.get("headline", "SAVE & SHARE"), cx, 1310 if portrait else 736, 82 if portrait else 46, az.GOLD_LT, u2, safe_mw)
        _crisp_text(ctx, cfg.get("note", "PARAMPARIK MARGDARSHAN · MANORANJAN KE LIYE"),
                    cx, 1392 if portrait else 800, 36 if portrait else 24, az.CYAN, u2, safe_mw, role="cond")
        # Contact CTA is mandatory on the closing slide for every astrology / numerology film.
        a2.contact_cta(ctx, cx, 1520 if portrait else 906, min(w - 80, 980), u=u2, numbers=cfg.get("contact"))


def make_scene(cfg, dur=3.0):
    """Return a Film.scene()-compatible callback for a slide config dict."""
    def _fn(ctx, t, S):
        draw_slide(cfg, ctx, t, S, dur=dur)
    return _fn
