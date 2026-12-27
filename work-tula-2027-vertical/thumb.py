"""Clean 1080x1920 thumbnail for the Tula 2027 film (no slide text bleed)."""
import subprocess
import sys
from pathlib import Path

SKILL = Path(r"/home/lnp/PROJECTS/2d-animation")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(SKILL / "scripts"))
sys.path.insert(0, str(HERE))

from techcm import *
from techcm import astro as az, astro_2d as a2
from techcm.film import ffmpeg

a2.register_palettes()
az.PALETTES["tula_rose"] = dict(
    SKY_TOP="#12081F", SKY_MID="#24113A", SKY_LOW="#3A1A52",
    NEB_A="#BE185D", NEB_B="#6D28D9", NEB_C="#F59E0B",
    GOLD="#FCD34D", GOLD_LT="#FEF3C7", GOLD_DK="#B45309",
    ACCENT="#F472B6", CYAN="#A5B4FC", TEXT="#FFF1F2", MUTED="#E9C7D8",
    GOOD="#34D399", WARN="#FB7185", CARD_BG="#1E102E", CARD_LINE="#F472B6",
)


def build(out="thumbnail.jpg"):
    W_, H_ = 1080, 1920
    set_canvas(W_, H_)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W_, H_)
    ctx = cairo.Context(surf)
    t = 1.2
    az.set_palette("tula_rose")
    az.cosmos(ctx, t, pal="tula_rose", seed=3)
    az.yantra_bg(ctx, W_ / 2, 900, 430, t, a=0.09, color=az.ACCENT)
    a2.draw_mandala_2d(ctx, 540, 830, 430, t, 1.0, az.GOLD, az.CYAN)
    az.zodiac_wheel(ctx, 540, 830, 330, t, active="tula", rot_speed=0.06, u=1.0)
    az.rashi_icon(ctx, 540, 830, 118, "tula", t=t, u=1.0, glow=True)
    # dark gradient behind headline
    ctx.set_source(lin(0, 1130, 0, H_, [(0, "#000000", 0), (0.55, "#000000", 0.62), (1, "#000000", 0.86)]))
    ctx.rectangle(0, 1130, W_, H_ - 1130)
    ctx.fill()
    az.transit_banner(ctx, "TULA 2027 RASHIFAL", "VAYU TATVA · SHUKRA SWAMI", u=1.0)
    text(ctx, "TULA 2027", 540, 1480, 150, az.GOLD, "display", align="center", bold=True,
         max_w=W_ - 80, shadow=("#000000", 6, 8, 0.92))
    text(ctx, "NO SADE SATI · 2 AUG ALERT", 540, 1560, 46, "#FFFFFF", "cond", align="center",
         bold=True, track=0.08, max_w=W_ - 80, shadow=("#000000", 3, 4, 0.85))
    tmp = HERE / ".thumb_tmp.png"
    surf.write_to_png(str(tmp))
    try:
        subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-i", str(tmp), "-q:v", "2", str(HERE / out)], check=True)
    finally:
        tmp.unlink(missing_ok=True)
    print(f"thumb: {HERE / out}")


if __name__ == "__main__":
    build()
