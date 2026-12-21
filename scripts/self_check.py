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
    S_.reflect(ctx, lambda c: S_.person(c, 540, gy, 1.12, 1.0, "hero"), gy + 6, .15, max_h=220)
    set_canvas(*CANVAS_PRESETS["yt1080"])
    s, ctx = layer(1920, 1080, alpha=False)
    S_.street(ctx, 1.0, "golden"); S_.room(ctx, 1.0, night=True)
    print("OK  stickman (portrait defaults, face-clear hands, mood blend, step cues, props)")


if __name__ == "__main__":
    check_timing_bengali_and_srt()
    check_canvas_and_color_grade()
    check_board_load_image()
    check_film_youtube_helpers()
    check_astro_style()
    check_stickman()
    print("ALL SELF-CHECKS PASSED")
