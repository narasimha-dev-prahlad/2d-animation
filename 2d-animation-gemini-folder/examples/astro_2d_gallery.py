"""Visual contact-sheet gallery for all 32 pre-made 2D astrology slide templates.

Run:
    .venv/bin/python examples/astro_2d_gallery.py --out /tmp/astro_2d_gallery
"""
import argparse
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from techcm import astro_elements as ae, astro_slides as asl
from techcm.core import CANVAS_PRESETS, layer, set_canvas

SAMPLE_SLIDES = [
    dict(kind="hook_wheel", pal="aqua_jade", seed=1, title="VEDA ASTRO 2D", sub="PRE-MADE SLIDE GALLERY", rashi="mithuna", headline="32 TEMPLATES", badge="CRISP ZERO-BLOOM 2D"),
    dict(kind="planet_transit", pal="obsidian_silver", seed=2, title="SHANI GOCHAR", sub="SATURN TRANSIT", planet="shani", accent="#93C5FD", headline="KARMIC SHIFT", note="DISCIPLINE & STRUCTURE", badge="10TH HOUSE ACTIVE"),
    dict(kind="dual_planet", pal="crimson_slate", seed=3, title="RAHU - KETU AXIS", sub="SHADOW PLANETS", planets=("rahu", "ketu"), labels=("RAHU · 8TH", "KETU · 2ND"), headline="STAY ALERT", badge="AVOID SHORTCUTS"),
    dict(kind="big_date", pal="jade_champagne", seed=4, title="MAJOR TRANSIT DATE", sub="MARK YOUR CALENDAR", date_big="3 JUN", year="2027", planet="guru", accent="#A3E635", badge="GOLDEN WINDOW OPENS"),
    dict(kind="kundli_focus", pal="aqua_jade", seed=5, title="NORTH INDIAN KUNDLI", sub="DIAMOND BIRTH CHART", lagna="mithuna", planets={1: ["Bu"], 2: ["Gu"], 10: ["Sa"]}, hl=[2, 10], planet="guru", chart_title="MITHUN LAGNA", badge="2ND & 10TH ACTIVE"),
    dict(kind="south_kundli", pal="royal_temple", seed=6, title="SOUTH INDIAN KUNDLI", sub="FIXED-SIGN 4X4 GRID", lagna="mesha", planets={1: ["Su", "Ma"], 4: ["Gu"], 7: ["Sa"]}, hl=[1, 4], chart_title="RASHI D1", badge="CLOCKWISE SIGN ORDER"),
    dict(kind="drishti_focus", pal="amber_bronze", seed=7, title="GRAHA DRISHTI", sub="PARASHARI ASPECT RAYS", lagna=1, from_house=1, planet="guru", badge="GURU: 5TH · 7TH · 9TH"),
    dict(kind="sudarshana", pal="cosmic", seed=8, title="SUDARSHANA CHAKRA", sub="LAGNA · MOON · SUN", lagna=1, moon=4, sun=9, active_house=1, badge="TRIPLE PERSPECTIVE WHEEL"),
    dict(kind="nakshatra", pal="lotus_plum", seed=9, title="27 NAKSHATRAS", sub="LUNAR MANSION MANDALA", active=3, badge="ROHINI · CHANDRA LORD"),
    dict(kind="sade_sati", pal="obsidian_silver", seed=10, title="SHANI SADE SATI", sub="7.5 YEAR CYCLE", phase=2, badge="PHASE 2 · PEAK JANMA SHANI"),
    dict(kind="dasha", pal="sunrise_saffron", seed=11, title="VIMSHOTTARI DASHA", sub="120-YEAR TIMELINE", now_frac=0.58, badge="ACTIVE MAHADASHA"),
    dict(kind="panchang", pal="sunrise_saffron", seed=12, title="AAJ KA PANCHANG", sub="5 LIMBS + MUHURAT", badge="CHECK ABHIJIT WINDOW"),
    dict(kind="gun_milan", pal="lotus_plum", seed=13, title="GUN MILAN", sub="ASHTAKOOTA 36 POINTS", scores=[1, 2, 3, 3, 4, 5, 6, 4], badge="28 / 36 · VERY GOOD MATCH"),
    dict(kind="ashtakavarga", pal="jade_champagne", seed=14, title="ASHTAKAVARGA", sub="SARVA BINDU HEATMAP", badge="28+ STRONG · <25 EFFORT"),
    dict(kind="dignity", pal="amber_bronze", seed=15, title="PLANET DIGNITY", sub="UCHCHA VS NEECHA", planet="guru", level=0.92, sign_label="CANCER (EXALTED)", badge="DEEP EXALTATION AT 5°"),
    dict(kind="retrograde", pal="crimson_slate", seed=16, title="BUDH VAKRI", sub="RETROGRADE S-LOOP", planet="budha", progress=0.52, badge="RE-CHECK CONTRACTS"),
    dict(kind="kaal_sarp", pal="crimson_slate", seed=17, title="KAAL SARP AXIS", sub="RAHU-KETU HEMISPHERE", rahu_house=1, badge="ALL PLANETS ONE SIDE"),
    dict(kind="moon_phases", pal="obsidian_silver", seed=18, title="LUNAR PHASES", sub="TITHI PROGRESSION", badge="SHUKLA & KRISHNA PAKSHA"),
    dict(kind="choghadiya", pal="jade_champagne", seed=27, title="CHOGHADIYA CLOCK", sub="DAILY MUHURAT WHEEL", active=0, badge="AMRIT WINDOW ACTIVE"),
    dict(kind="yoga_combo", pal="amber_bronze", seed=28, title="GAJAKESARI YOGA", sub="SHUBH CONJUNCTION", lagna=1, houses=(1, 4), planets={1: ["Ch"], 4: ["Gu"]}, yoga_name="GAJAKESARI YOGA", badge="WISDOM & PROSPERITY"),
    dict(kind="mangal_dosha", pal="crimson_slate", seed=29, title="MANGAL DOSHA CHECK", sub="1ST · 4TH · 7TH · 8TH · 12TH", lagna=1, active_house=7, cancelled=False),
    dict(kind="rashi_match", pal="lotus_plum", seed=30, title="RASHI COMPATIBILITY", sub="ZODIAC DUEL", rashi_a="mesha", rashi_b="tula", pct=84, headline="MESHA × TULA", badge="STRONG ATTRACTION"),
    dict(kind="tattva_balance", pal="aqua_jade", seed=31, title="4 TATTVA BALANCE", sub="ELEMENTAL ENERGY", badge="VAYU ELEMENT DOMINANT"),
    dict(kind="energy_radar", pal="cosmic", seed=32, title="COSMIC RADAR 2027", sub="6 LIFE AREAS", badge="PEAK: LUCK & CAREER"),
    dict(kind="mantra_remedy", pal="royal_temple", seed=19, title="MANTRA JAAP", sub="108 BEAD COUNTER", counter=True, count=108, total=108, mantra="OM SHAM SHANICHARAYA NAMAH", badge="EVERY SATURDAY"),
    dict(kind="ratna_guide", pal="amber_bronze", seed=20, title="NAVARATNA GUIDE", sub="YELLOW SAPPHIRE", gem="pukhraj", badge="CONSULT JYOTISH FIRST"),
    dict(kind="grid_2x2", pal="aqua_jade", seed=21, title="LIFE HIGHLIGHTS", sub="36 FLAT ICONS AVAILABLE", items=[("CAREER", "GROWTH", "brief", "#22D3EE"), ("WEALTH", "SAVINGS", "vault", "#FDE047"), ("HOME", "PROPERTY", "home", "#34D399"), ("WISDOM", "STUDY", "book", "#F472B6")], badge="4 AREAS ACTIVE"),
    dict(kind="meters", pal="jade_champagne", seed=22, title="BHAGYA METERS", sub="2027 OUTLOOK", items=[("CAREER", 90), ("WEALTH", 84), ("HEALTH", 76), ("PEACE", 88)], badge="OVERALL POSITIVE YEAR"),
    dict(kind="months_peak", pal="jade_champagne", seed=23, title="PEAK MONTHS", sub="BEST WINDOW", active={5, 6, 7, 8}, headline="JUN – SEP", note="HIGH MOMENTUM", badge="MARK THESE DATES"),
    dict(kind="timeline_v", pal="sunrise_saffron", seed=24, title="KEY DATES ROADMAP", sub="VERTICAL TIMELINE", events=[("25 JAN", "GURU ENTERS 2ND", "#FBBF24"), ("3 JUN", "SHANI 11TH GAINS", "#A3E635"), ("2 AUG", "SOLAR ECLIPSE", "#FB7185"), ("26 NOV", "GURU 4TH HOME", "#22D3EE")], badge="SAVE THIS ROADMAP"),
    dict(kind="portrait_feature", pal="royal_temple", seed=25, title="CUSTOM ART SLOT", sub="TEMPLE ARCH FRAME", image="shani_dev", planet="shani", label="SHANI DEV", note="DROP PNG IN ASSETS/ASTRO_CUSTOM/DEITIES/", badge="AUTO FALLBACK ACTIVE"),
    dict(kind="finale_cta", pal="aqua_jade", seed=26, title="VEDA ASTRO", sub="THANK YOU FOR WATCHING", rashi="mithuna", headline="SAVE & SHARE"),
]


def render_sheets(out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    ae.register_palettes()
    set_canvas(*CANVAS_PRESETS["shorts"])
    # Render 4 high-res 4x2 contact sheets covering ALL 32 templates (540x960 per tile -> 2160x1920!)
    tw, th = 540, 960
    cols, rows = 4, 2
    for si in range(4):
        sheet, sctx = layer(cols * tw, rows * th, alpha=False)
        for j, cfg in enumerate(SAMPLE_SLIDES[si * 8:(si + 1) * 8]):
            tile, tctx = layer(1080, 1920, alpha=False)
            asl.draw_slide(cfg, tctx, 1.8, SimpleNamespace(T=2.4), dur=3.0)
            sctx.save()
            sctx.translate((j % cols) * tw, (j // cols) * th)
            sctx.scale(tw / 1080.0, th / 1920.0)
            sctx.set_source_surface(tile, 0, 0)
            sctx.paint()
            sctx.restore()
        out_p = out_dir / f"hd_sheet_{si + 1}.png"
        sheet.write_to_png(str(out_p))
        print("wrote", out_p)

    # Full-res 1080x1920 stills for the 6 brand-new slides + key font-upgraded charts
    for idx in [5, 8, 10, 12, 13, 18, 19, 20, 21, 22, 23]:
        surf, ctx = layer(1080, 1920, alpha=False)
        asl.draw_slide(SAMPLE_SLIDES[idx], ctx, 1.8, SimpleNamespace(T=2.4), dur=3.0)
        p = out_dir / f"v2_{SAMPLE_SLIDES[idx]['kind']}.png"
        surf.write_to_png(str(p))
        print("wrote", p)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="/tmp/astro_2d_gallery")
    args = ap.parse_args()
    render_sheets(Path(args.out))
