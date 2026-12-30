#!/usr/bin/env python3
"""Lightweight offline self-checks for the upgraded TechCM 2D animation engine.

Run:  .venv/bin/python scripts/self_check.py
"""
import shutil, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import numpy as np
from techcm import *
from techcm import astro as az, board as bd, empire as em, stick as st, water as wt
from techcm.timing import Timing, weight


def check_timing_bengali_and_srt():
    short_bn = weight("জল")
    long_bn = weight("বিজয়নগর সাম্রাজ্যের রাজধানী ছিল হাম্পি")
    assert long_bn > short_bn * 4, f"Bengali weighting failed: short={short_bn}, long={long_bn}"
    assert weight("হঠাৎ") == 3, f"Bengali khanda ta weight mismatch: {weight('হঠাৎ')}"
    hi_w = weight("विजयनगर साम्राज्य की राजधानी")
    assert hi_w > 5, f"Devanagari weighting failed: {hi_w}"
    en_w = weight("constantinople fell in fourteen fifty three")
    assert en_w > 6, f"English weighting failed: {en_w}"
    T = Timing(dict(duration=10.0, sentences=[
        dict(i=0, text="Hello world.", start=0.0, end=3.2, pause_after=0.3),
        dict(i=1, text="নমস্কার বন্ধুরা।", start=3.5, end=7.0, pause_after=0.4),
    ]))
    with tempfile.TemporaryDirectory() as td:
        p = T.export_srt(Path(td) / "captions.srt")
        txt = p.read_text(encoding="utf-8")
        assert "00:00:00,000 -->" in txt and "নমস্কার বন্ধুরা।" in txt, f"Bad SRT: {txt}"
    print("OK  timing (Bengali/Devanagari/English weights + SRT export)")


def check_canvas_and_color_grade():
    set_canvas(*CANVAS_PRESETS["shorts"])
    import techcm.core as C, techcm.empire as E, techcm.water as W_, techcm.stick as S_, techcm.film as F
    assert (C.W, C.H, E.W, E.H, W_.W, W_.H, S_.W, S_.H, F.W, F.H) == (1080, 1920) * 5, "Canvas sync failed!"
    cam = Cam()
    assert cam.bounds == (0, 0, 1080, 1920), f"Cam bounds stale: {cam.bounds}"
    ls, _ = layer()
    assert (ls.get_width(), ls.get_height()) == (1080, 1920), f"layer() stale: {(ls.get_width(), ls.get_height())}"

    # Verify color_grade actually boosts saturation and preserves dimensions
    s, ctx = layer(64, 64, alpha=False)
    src(ctx, "#806040"); ctx.paint()
    before = np.ndarray((64, 64, 4), np.uint8, s.get_data()).copy()
    color_grade(s, sat=1.4, contrast=1.05, warmth=0.06)
    after = np.ndarray((64, 64, 4), np.uint8, s.get_data()).copy()
    spread_before = int(before[32, 32, 2]) - int(before[32, 32, 0])
    spread_after = int(after[32, 32, 2]) - int(after[32, 32, 0])
    assert spread_after > spread_before, f"color_grade did not boost saturation/warmth: {spread_before} -> {spread_after}"

    # Check portrait rendering of key components doesn't crash (parchment vignette, title_card, journal, street, room)
    em.set_palette("vibrant")
    em.parchment(ctx); em.title_card(ctx, "PORTRAIT TEST", "SHORT SUB", u=1.0)
    wt.ocean_top(ctx, 1.0, pal="tropical"); wt.journal(ctx, 1.0, ["Line one", "Line two"], u=1.0)
    wt.stamp(ctx, 540, 960, "VERIFIED", 2.0, 1.0)
    st.street(ctx, 1.0, "neon_night"); st.park(ctx, 1.0, "festival"); st.room(ctx, 1.0, night=False)
    assert has_indic("হাম্পি") and has_indic("विजयनगर") and not has_indic("Hampi")

    # Restore landscape default
    set_canvas(*CANVAS_PRESETS["yt1080"])
    print("OK  canvas switching, color_grade, portrait renders & new palettes")


def check_board_load_image():
    with tempfile.TemporaryDirectory() as td:
        img_path = Path(td) / "sample.png"
        s, ctx = layer(120, 80, alpha=False); src(ctx, "#C93028"); ctx.paint()
        s.write_to_png(str(img_path))
        # Ensure load_image succeeds even when shutil.which("ffmpeg") returns None (uses film.ffmpeg())
        orig_which = shutil.which
        try:
            shutil.which = lambda _: None
            loaded = bd.load_image(img_path, 200, 150)
            assert (loaded.get_width(), loaded.get_height()) == (200, 150)
        finally:
            shutil.which = orig_which
    print("OK  board.load_image ffmpeg fallback")


def check_film_youtube_helpers():
    with tempfile.TemporaryDirectory() as td:
        f = Film(dur=4.0, finish="vibrant_empire", workdir=td, preset="yt1080")
        @f.scene(0.0, 2.0, name="opening_hook")
        def s1(ctx, t, S):
            em.set_palette("vibrant")
            em.parchment(ctx); em.title_card(ctx, "HELLO YOUTUBE", "TEST", u=1.0)
        @f.scene(2.0, 4.0, name="park_finale", trans="fade", td=0.4)
        def s2(ctx, t, S):
            st.park(ctx, t, "golden")
        th = f.thumb(at=1.0, title="BIG HOOK", sub="SUBTITLE", out="thumbnail.jpg")
        assert th.exists() and th.stat().st_size > 1000
        ch = f.chapters(out="chapters.txt")
        ctext = ch.read_text(encoding="utf-8")
        assert "00:00 Opening Hook" in ctext and "00:02 Park Finale" in ctext
        # Chapters >= 3600s format as H:MM:SS and deduplicate identical timestamps
        f2 = Film(dur=3700.0, workdir=td)
        f2.scene(0.0, 0.2, lambda c, t, S: None, name="a")
        f2.scene(0.2, 3600.0, lambda c, t, S: None, name="b")
        f2.scene(3600.0, 3700.0, lambda c, t, S: None, name="hour_mark")
        ct2 = f2.chapters(out="chapters2.txt").read_text(encoding="utf-8")
        assert "1:00:00 Hour Mark" in ct2 and sum(l.startswith("00:00 ") for l in ct2.splitlines()) == 1, f"Bad chapters: {ct2}"
        # Silent WAV loudnorm regression check (ffmpeg emits '-inf')
        import wave
        sil = Path(td) / "silent.wav"
        with wave.open(str(sil), "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(44100); w.writeframes(b"\x00" * 44100 * 4)
        af = f._loudnorm_filter(sil)
        assert "measured_I=" not in af and "loudnorm=I=-14" in af, f"Expected fallback loudnorm on silence, got: {af}"
        # Stamp DEST_OUT isolation check: stamp over solid green background must keep green intact (no black hole)
        surf, ctx = layer(400, 300, alpha=False); src(ctx, "#00B050"); ctx.paint()
        wt.stamp(ctx, 200, 150, "TEST", 2.0, 1.0, c="#D0312D", size=80)
        px = np.ndarray((300, 400, 4), np.uint8, surf.get_data())
        assert px[..., 1].min() > 20, "stamp DEST_OUT punched hole through background!"
    print("OK  film thumb/chapters & water.stamp DEST_OUT isolation")


def check_astro_style():
    from techcm import audio
    set_canvas(*CANVAS_PRESETS["yt1080"])
    import techcm.astro as A_
    assert (A_.W, A_.H) == (1920, 1080), f"Astro canvas sync failed: {(A_.W, A_.H)}"
    assert len(az.RASHIS) == 12, "Expected 12 Rashis"
    assert az.get_rashi("mesh")["slug"] == "mesha" and az.get_rashi("मीन")["slug"] == "meena"
    assert az.get_rashi("aries")["num"] == 1 and az.get_rashi(12)["slug"] == "meena"

    # Render all 12 Rashi icons, wheel, kundli, orbits, constellation, card, meter
    s, ctx = layer(1920, 1080, alpha=False)
    for pal in ("cosmic", "vedic_gold", "midnight"):
        az.set_palette(pal)
        az.cosmos(ctx, 1.5, stars=40)
    az.set_palette("cosmic")
    az.yantra_bg(ctx, 960, 540, 420, 1.5)
    az.zodiac_wheel(ctx, 960, 540, 320, 1.5, active="mesha")
    for idx, r_ in enumerate(az.RASHIS):
        az.rashi_icon(ctx, 160 + (idx % 6) * 280, 260 + (idx // 6) * 420, 90, r_, t=1.2, u=1.0)
        az.constellation(ctx, 960, 540, 120, 1.2, r_["slug"], u=1.0)
    az.kundli(ctx, 480, 540, 440, lagna="mesha", planets={1: ["Su", "Gu"], 7: ["Sa"]}, highlight_houses=[1, 5, 9], title="LAGNA")
    az.orbit_system(ctx, 1340, 540, 360, 1.5, highlight="guru")
    az.rashi_card(ctx, "mesha", 1.5, u=1.0, sub="Test prediction")
    az.bhagya_meter(ctx, 100, 900, 500, "CAREER", 88, 1.5, u=1.0)
    az.planet_badge(ctx, 1700, 200, 70, "shani", 1.5, u=1.0)
    az.transit_banner(ctx, "AAJ KA RASHIFAL", "TEST", u=1.0)

    # Portrait (Shorts) canvas sync & render check
    set_canvas(*CANVAS_PRESETS["shorts"])
    assert (A_.W, A_.H) == (1080, 1920), f"Astro shorts canvas sync failed: {(A_.W, A_.H)}"
    sp, pctx = layer(1080, 1920, alpha=False)
    az.cosmos(pctx, 1.0, stars=30)
    az.zodiac_wheel(pctx, 540, 620, 340, 1.0, active="meena")
    az.rashi_card(pctx, "meena", 1.0, u=1.0, sub="Shubh din")
    az.transit_banner(pctx, "MEENA RASHI", "SHORTS", u=1.0)
    set_canvas(*CANVAS_PRESETS["yt1080"])

    # Audio chime + cosmic/tanpura beds check
    assert "chime" in audio.RECIPES and "cosmic" in audio.BEDS and "tanpura" in audio.BEDS
    ch_sig = audio.RECIPES["chime"](dur=0.5)
    cos_sig = audio.bed_tile("cosmic")
    tan_sig = audio.bed_tile("tanpura")
    assert len(ch_sig) > 0 and len(cos_sig) > 0 and len(tan_sig) > 0
    print("OK  astro style (12 Rashis, Kundli, wheel, orbits, shorts, cosmic audio)")


def check_stickman():
    # Portrait defaults must track H, face-clear hands, mood blend, step cues, new props.
    set_canvas(*CANVAS_PRESETS["shorts"])
    import techcm.stick as S_
    assert S_.HANDS["wave"][0] >= 60 and S_.HANDS["up"][0] >= 40, "raised hands must clear the face"
    for k in ("reach", "offer", "hold_up", "wave_low"): assert k in S_.HANDS, f"missing hand {k}"
    mid = S_.mood_at("sad", "happy", .5)
    assert abs(mid[0] - (S_.MOODS["sad"][0] + S_.MOODS["happy"][0]) / 2) < 1e-9, "mood_at blend wrong"
    w = S_.walk(0, 0, 4, 100, 500, 4)
    cues = S_.step_cues(w, "grass")
    assert len(cues) == 4 and cues[0][1]["surface"] == "grass" and cues[0][0] == w["plants"][0] - .03
    s, ctx = layer(1080, 1920, alpha=False)
    S_.street(ctx, 1.0, "golden"); S_.park(ctx, 1.0, "festival"); S_.room(ctx, 1.0, night=True)
    gy = int(1920 * .79)
    for mood in S_.MOODS:
        for hand in ("wave", "up", "call", "chin", "head", "cover", "reach", "offer"):
            S_.person(ctx, 300, gy, 1.12, 1.0, "hero", 1, mood, dict(r=hand), rim="#FFD49A")
    S_.person(ctx, 300, gy, 1.12, 1.0, "hero", 1, S_.mood_at("sad", "happy", .5), dict(r="hold_up"), hold=lambda c, x, y: S_.umbrella(c, x, y, 1.0))
    S_.person(ctx, 700, gy, .8, 1.0, "kid", -1, "happy", dict(r="offer"), hold=lambda c, x, y: S_.wallet(c, x, y, open_=True))
    S_.balloon(ctx, 540, gy - 200, 1.0)
    S_.umbrella(ctx, 540, gy - 200, 1.0, open_u=.5)
    S_.umbrella(ctx, 540, gy - 200, 1.0, open_u=0.0)
    S_.person(ctx, 540, gy, 1.12, 1.0, "hero", 1, "happy", dict(r=S_.hand_pose("down", "hold_up", .5)), mouth=.6)
    S_.screen_glow(ctx, 540, 800, 220, "#9FE3FF", .3, 1.0)
    assert S_.look_at(0, 0, 200, -100) == (clamp(200 / 260, -1, 1), clamp(-100 / 260, -1, 1))
    wm = S_.walk_multi(1.5, [(0, 2, 100, 300, 4), (2, 4, 300, 500, 4)])
    assert wm["moving"] and len(wm["plants"]) == 8
    assert S_.walk_multi(5, [(0, 2, 100, 300, 4), (2, 4, 300, 500, 4)])["x"] == 500
    gap = S_.walk_multi(3, [(0, 2, 100, 300, 4), (4, 6, 300, 500, 4)])
    assert gap["x"] == 300 and not gap["moving"], "walk_multi must hold at previous leg end during a gap"
    S_.reflect(ctx, lambda c: S_.person(c, 540, gy, 1.12, 1.0, "hero"), gy + 6, .15, max_h=220)
    import techcm.stick_scenes as SC_
    for nm in SC_.scene_names():
        kw = {"night": True} if SC_.info(nm)["kind"] == "interior" else {"time": "golden"}
        SC_.draw(nm, ctx, 1.0, **kw); inf = SC_.info(nm)
        assert inf["anchors"] and inf["beds"]
    for nm in SC_.ACTIONS:
        a = SC_.ACTIONS[nm](1.0) if nm not in ("pace", "pickup") else (SC_.ACTIONS[nm](1.0, 0, 4, 100, 300) if nm == "pace" else SC_.ACTIONS[nm](1.0, .5))
        assert isinstance(a, dict)
    set_canvas(*CANVAS_PRESETS["yt1080"])
    s, ctx = layer(1920, 1080, alpha=False)
    S_.street(ctx, 1.0, "golden"); S_.room(ctx, 1.0, night=True)
    print("OK  stickman (portrait defaults, face-clear hands, mood blend, step cues, props, scenes, actions)")


def check_lipsync():
    import wave, json
    from techcm import lipsync as LS_
    sr = 16000; n = sr * 2
    x = np.zeros(n)
    x[int(.2 * sr):int(.7 * sr)] = .5 * np.sin(2 * np.pi * 220 * np.arange(int(.5 * sr)) / sr)
    x[int(1.0 * sr):int(2.0 * sr)] = .5 * np.sin(2 * np.pi * 220 * np.arange(int(1.0 * sr)) / sr)
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "tone.wav"
        with wave.open(str(p), "wb") as wf:
            wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes((x * 32767).astype(np.int16).tobytes())
        d = LS_.build(p)
        assert d["frame_count"] == 60 and len(d["mouth"]) == 60, f"lipsync frames: {d['frame_count']}"
        assert max(d["mouth"][:5]) == 0.0 and max(d["mouth"][23:29]) == 0.0, "silence should close mouth"
        assert min(d["mouth"][14:18]) > .9 and min(d["mouth"][40:52]) > .9, "tone should open mouth"
        assert 0 < d["mouth"][5] < 1, "attack edge should be partial"
        jp = Path(td) / "lipsync.json"; jp.write_text(json.dumps(d))
        ls = LS_.LipSync.load(jp)
        assert ls.at(.4) > .9 and ls.at(.1) == 0.0 and ls.at(.25, window=[(.2, .7)]) < 1
        assert ls.at(-.1) == 0.0 and ls.at(ls.duration) == 0.0, "out-of-range times must close mouth"
        assert LS_.speaker_curve(.45, [(.2, .7)]) == 1.0 and LS_.speaker_curve(1.2, [(.2, .7)]) == 0.0
        assert LS_.speaker_curve(.5, [(.2, .7)], ramp=0) == 1.0, "ramp=0 must not divide by zero"
        p2 = Path(td) / "loud.wav"; lx = (.5 * np.sin(2 * np.pi * 220 * np.arange(sr) / sr))
        with wave.open(str(p2), "wb") as wf:
            wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes((lx * 32767).astype(np.int16).tobytes())
        ld = LS_.build(p2); assert max(ld["mouth"]) > .5 and ld["mouth"][0] > .5 and ld["mouth"][-1] > .5, "constant loud audio must not collapse or fade at edges"
    print("OK  lipsync (RMS envelope, gating, JSON load, speaker windows)")


def check_astro_asset_kits():
    from techcm import astro_2d as a2, astro_3d as a3
    assert "crisp_astro" in FINISH and FINISH["crisp_astro"]["bloom"] == 0.0, "crisp_astro finish missing or non-zero bloom"
    added = a2.register_palettes()
    for p in ("aqua_jade", "amber_bronze", "crimson_slate", "jade_champagne"):
        assert p in az.PALETTES and p in added, f"missing extra astro palette {p}"
    set_canvas(*CANVAS_PRESETS["shorts"])
    _s, ctx = layer(1080, 1920, alpha=False)
    az.set_palette("aqua_jade")
    a2.progress_bar(ctx, 10.0, 100.0)
    a2.draw_mandala_2d(ctx, 540, 860, 320, 1.0, 1.0)
    a2.draw_gemini_2d(ctx, 540, 860, 100, 1.0, 1.0)
    for pl in ("shani", "guru", "budha", "rahu", "ketu", "mangal", "surya", "chandra", "shukra"):
        a2.draw_planet_2d(ctx, pl, 540, 860, 80, 1.0, 1.0)
    a2.draw_shield_2d(ctx, 540, 860, 90, 1.0, 1.0)
    a2.draw_bars_2d(ctx, 180, 1200, 720, 400, [("A", 0.5, "#22D3EE", "#0E7490"), ("B", 0.9, "#FDE047", "#A16207")], 1.0)
    a2.draw_coins_2d(ctx, 540, 1000, 80, 1.0, 1.0)
    a2.draw_gem_2d(ctx, 540, 860, 90, 1.0, 1.0)
    a2.draw_house_2d(ctx, 540, 860, 120, 1.0, 1.0)
    a2.draw_eclipse_2d(ctx, 540, 860, 110, 1.0, 3.0, 1.0)
    a2.draw_heart_2d(ctx, 540, 860, 90, 1.0, 1.0)
    a2.draw_diya_2d(ctx, 540, 860, 90, 1.0, 1.0)
    a2.crisp_card(ctx, 100, 100, 300, 200, u=1.0)
    a2.pill(ctx, 540, 1400, 500, 80, "TEST", "#FFF", "#041F26", "#22D3EE", 1.0)
    a2.month_strip(ctx, 500, 1.0, active={5, 6})
    a2.card_grid_2x2(ctx, [("A", "B", "jar", "#FBBF24"), ("C", "D", "rupee", "#A3E635")], 500, 1.0)
    a2.tile_row(ctx, 500, 800, 220, "T", "S", "leaf", "#A3E635", 1.0)
    # 3D hybrid sprites + perspective props
    for pl in ("shani", "guru", "budha", "rahu", "ketu", "mangal", "surya", "chandra", "shukra"):
        sp = a3.planet_surface(pl, 128)
        assert sp.get_width() == 128 and sp.get_height() == 128
    a3.draw_planet_3d(ctx, "shani", 540, 860, 200, 1.0, 1.0)
    a3.draw_armillary_3d(ctx, 540, 860, 220, 1.0, 1.0)
    a3.draw_gemini_3d(ctx, 540, 860, 100, 1.0, 1.0)
    a3.draw_crystal_3d(ctx, 540, 860, 90, 1.0, 1.0)
    a3.draw_coins_3d(ctx, 540, 960, 80, 1.0, 1.0)
    a3.draw_bar_chart_3d(ctx, 180, 1200, 720, 400, [("A", 0.6, "#22D3EE", "#0E7490")], 1.0, 1.0)
    a3.draw_diya_3d(ctx, 540, 860, 90, 1.0, 1.0)
    a3.draw_eclipse_3d(ctx, 540, 860, 110, 1.0, 3.0, 1.0)
    a3.draw_house_3d(ctx, 540, 860, 120, 1.0, 1.0)
    a3.draw_heart_3d(ctx, 540, 860, 90, 1.0, 1.0)
    a3.draw_shield_3d(ctx, 540, 860, 90, 1.0, 1.0)
    set_canvas(*CANVAS_PRESETS["yt1080"])
    print("OK  astro_2d & astro_3d asset kits + crisp_astro finish + extra palettes")


def check_astro_elements_and_slides():
    from types import SimpleNamespace
    from techcm import astro_elements as ae, astro_slides as asl
    pals = ae.register_palettes()
    for p in ("royal_temple", "obsidian_silver", "sunrise_saffron", "lotus_plum",
              "aqua_jade", "amber_bronze", "crimson_slate", "jade_champagne"):
        assert p in pals and p in az.PALETTES, f"missing palette {p}"
    # Verified BPHS Jyotish data integrity
    assert len(ae.NAKSHATRAS) == 27, f"expected 27 nakshatras, got {len(ae.NAKSHATRAS)}"
    assert sum(y for _, y in ae.VIMSHOTTARI_YEARS) == 120, "Vimshottari years must sum to 120"
    assert sum(mx for _, mx, _ in ae.ASHTAKOOTA) == 36, "Ashtakoota must sum to 36"
    assert len(ae.NAVARATNA) == 9 and len(ae.GRAHA_META) == 9, "expected 9 gems and 9 grahas"
    assert ae.PARASHARI_ASPECTS["mangal"] == (4, 7, 8)
    assert ae.PARASHARI_ASPECTS["guru"] == (5, 7, 9)
    assert ae.PARASHARI_ASPECTS["shani"] == (3, 7, 10)
    assert ae.DIGNITIES["mangal"][0] == "Capricorn" and ae.DIGNITIES["shani"][0] == "Libra"
    assert ae.nakshatra_span(0) == "Mesha 0°00'-13°20'", ae.nakshatra_span(0)
    assert ae.nakshatra_span(2) == "Mesha 26°40'-Vrishabha 10°00'", ae.nakshatra_span(2)

    # Custom artwork slot loader + security/alpha checks + graceful vector fallback
    with tempfile.TemporaryDirectory() as td:
        img_p = Path(td) / "test_shani.png"
        s0, c0 = layer(128, 128, alpha=True)  # transparent RGBA PNG
        c0.set_source_rgba(0.11, 0.30, 0.85, 0.8); c0.arc(64, 64, 40, 0, 6.28318); c0.fill()
        s0.write_to_png(str(img_p))
        assert ae.find_astro_image("test_shani", search_dirs=[Path(td)]) == img_p.resolve()
        assert ae.find_astro_image("../test_shani", search_dirs=[Path(td)]) is None, "traversal must be blocked"
        assert ae.find_astro_image(str(img_p)) is None, "explicit path must be blocked by default"
        assert ae.find_astro_image(str(img_p), allow_explicit_path=True) == img_p
        loaded = ae.load_astro_image(img_p, 96, 96, fit="contain")
        assert loaded.get_format() == cairo.FORMAT_ARGB32, f"expected ARGB32 alpha, got {loaded.get_format()}"
        px = np.ndarray((96, 96, 4), np.uint8, loaded.get_data())
        assert px[0, 0, 3] == 0, f"expected transparent corner pixel, got alpha={px[0, 0, 3]}"
        bad_txt = Path(td) / "bad.txt"; bad_txt.write_text("nope")
        assert ae.find_astro_image("bad.txt", search_dirs=[Path(td)]) is None
        assert ae.find_astro_image("definitely_missing_xyz", search_dirs=[Path(td)]) is None
        _s, ctx = layer(1080, 1920, alpha=False)
        set_canvas(*CANVAS_PRESETS["shorts"])
        assert ae.draw_medallion_image(ctx, "test_shani", 540, 800, 180, search_dirs=[Path(td)]) is True
        assert ae.draw_medallion_image(ctx, "definitely_missing_xyz", 540, 800, 180, search_dirs=[Path(td)]) is False
        assert ae.draw_arch_portrait(ctx, "test_shani", 540, 900, 400, 520, label="SHANI", search_dirs=[Path(td)]) is True
        assert ae.draw_arch_portrait(ctx, "definitely_missing_xyz", 540, 900, 400, 520, label="FALLBACK", search_dirs=[Path(td)]) is False
        # Edge-case guards (from independent review)
        ae.extra_glyph_2d(ctx, "coin", 100, 100, 0, "#FFF", 1.0)
        ae.drishti_kundli_2d(ctx, 540, 900, 500, from_house=0, planet="guru", u=1.0)
        ae.gun_milan_2d(ctx, 80, 400, 920, 800, scores=[5] * 10, u=1.0)
        ae.retrograde_loop_2d(ctx, 80, 400, 920, 600, 1.0, labels=("ONLY",), u=1.0)
        assert len(asl.SLIDE_TYPES) == 32, f"expected 32 slide types, got {len(asl.SLIDE_TYPES)}"
        # Verify all 12 planet orb cutouts & originals load cleanly via draw_planet_art_2d
        for pl_slug in ("surya", "chandra", "mangal", "budha", "guru", "shukra", "shani", "rahu", "ketu", "arun", "varun", "yam"):
            assert ae.draw_planet_art_2d(ctx, pl_slug, 540, 800, 140, 1.0, 1.0, mode="cutout") is True, f"missing cutout for {pl_slug}"
            assert ae.draw_planet_art_2d(ctx, pl_slug, 540, 800, 140, 1.0, 1.0, mode="framed") is True, f"missing original for {pl_slug}"
        assert ae.draw_planet_art_2d(ctx, "guru", 540, 800, 140, 1.0, 1.0, mode="vector") is False
        # Verify all 16 deity portraits load cleanly via arch portrait & medallion
        for d_slug in ("surya_dev", "chandra_dev", "mangal_dev", "budha_dev", "guru_dev", "shukra_dev", "shani_dev", "rahu_dev", "ketu_dev", "yamraj", "chitragupta", "shiva", "vishnu", "durga", "lakshmi", "kali"):
            assert ae.draw_arch_portrait(ctx, d_slug, 540, 900, 400, 520, label=d_slug.upper()) is True, f"missing deity portrait {d_slug}"
            assert ae.draw_medallion_image(ctx, d_slug, 540, 800, 180) is True, f"missing deity medallion {d_slug}"

    # Full HD cap: 4K/1440p banned
    assert "yt1440" not in CANVAS_PRESETS
    try:
        set_canvas(2160, 3840)
        raise AssertionError("4K should be rejected")
    except ValueError as e:
        assert "Full HD" in str(e)
    # Render all components + all 26 pre-made slide templates in portrait and landscape
    S = SimpleNamespace(T=2.2)
    for preset in ("shorts", "yt1080"):
        set_canvas(*CANVAS_PRESETS[preset])
        _s, ctx = layer(*CANVAS_PRESETS[preset], alpha=False)
        az.set_palette("royal_temple")
        ae.kalash_2d(ctx, 200, 300, 80, 1.0, 1.0)
        ae.rudraksha_2d(ctx, 400, 300, 70, mukhi=7, t=1.0, u=1.0)
        ae.lotus_2d(ctx, 600, 300, 70, 1.0, 1.0)
        ae.timeline_h_2d(ctx, 120, 920, 500, [(0.0, "JAN", "START", "#22D3EE"), (0.5, "JUN", "PEAK", "#FDE047"), (1.0, "DEC", "END", "#34D399")], 1.0)
        for g in ("coin", "brief", "moon", "lock", "home", "car", "heart", "cap", "cart", "sweet",
                  "book", "clock", "globe", "shield", "vault", "calendar", "lotus", "mountain", "scale", "crown", "up", "jar"):
            ae.extra_glyph_2d(ctx, g, 300, 300, 48, "#FDE047", 1.0)
        for kind in asl.SLIDE_TYPES:
            asl.draw_slide(dict(kind=kind, pal="aqua_jade", title=kind.upper(), sub="SELF CHECK", badge="OK"), ctx, 1.8, S, dur=3.0)
    set_canvas(*CANVAS_PRESETS["yt1080"])
    print(f"OK  astro_elements & astro_slides (BPHS registries, image slots, {len(asl.SLIDE_TYPES)} slide templates in shorts+yt1080)")


if __name__ == "__main__":
    check_timing_bengali_and_srt()
    check_canvas_and_color_grade()
    check_board_load_image()
    check_film_youtube_helpers()
    check_astro_style()
    check_astro_asset_kits()
    check_astro_elements_and_slides()
    check_stickman()
    check_lipsync()
    print("ALL SELF-CHECKS PASSED")
