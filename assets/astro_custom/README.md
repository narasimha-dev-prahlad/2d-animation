# `assets/astro_custom/` — Reusable Astrology Artwork Library

Organized from user-supplied artwork (`Gemini_Generated_Image (10).zip` and `images_astro2.zip`).
Automatically discovered by `scripts/techcm/astro_elements.py` (`find_astro_image`, `draw_planet_art_2d`, `draw_medallion_image`, `draw_arch_portrait`) with graceful 2D vector fallback when a file is absent.

## Folder Layout

```text
assets/astro_custom/
├── manifest.json                 # machine-readable index (slug, paths, dims, original zip name)
├── planets/                      # 1024x1024 transparent RGBA cutouts (watermark-free)
│   ├── surya_orb.png
│   ├── chandra_orb.png
│   ├── mangal_orb.png
│   ├── budha_orb.png
│   ├── guru_orb.png
│   ├── shukra_orb.png
│   ├── shani_orb.png
│   ├── rahu_orb.png
│   ├── ketu_orb.png
│   ├── arun_uranus_orb.png
│   ├── varun_neptune_orb.png
│   ├── yam_pluto_orb.png
│   └── originals/                # full untouched original PNGs (for framed collector cards)
├── deities/                      # 1024x1024 watermark-free full-frame portraits (for arch/medallion frames)
│   ├── surya_dev.png ... ketu_dev.png      # 9 Navagraha portraits (shani_dev = Saturn + crow ridge)
│   ├── yamraj.png, chitragupta.png         # karmic/dharma figures
│   ├── shiva.png, vishnu.png, durga.png    # major Vedic deities
│   ├── lakshmi.png, kali.png               # lakshmi = Vishnu & Lakshmi on Sheshnag (Kshirsagar)
│   └── originals/                          # untouched 2048x2048 originals from images_astro2.zip
└── props/                        # bonus transparent RGBA cutouts
    ├── royal_tiger_mandala.png   # Durga / Simha / Shakti accent artwork
    ├── royal_elephant.png        # Guru / Gajakesari Yoga / Ganesha accent artwork
    └── originals/                # full untouched originals
```

> **Deities cutout note:** All 16 deity artworks from `images_astro2.zip` are full painted scenes (temple arches, cosmic clouds, mountains, ocean/lotus), not isolated on solid black. Gemini corner watermarks were removed via exact reverse-alpha blending (`96x96` mask at `(1888, 1888)`), and full painted scenes were intentionally kept intact for crisp temple-arch (`draw_arch_portrait`) and gold medallion (`draw_medallion_image`) framing (`rembg`/`onnxruntime`/`torch` are not installed in `.venv`).

## Usage in Python

```python
from techcm import astro_elements as ae, astro_slides as asl

# Floating transparent planet cutout (falls back to flat 2D vector if missing)
ae.draw_planet_art_2d(ctx, "shani", 540, 860, 220, t, u=1.0, mode="cutout")

# Framed original artwork inside an antique-gold medallion
ae.draw_planet_art_2d(ctx, "surya", 540, 860, 220, t, u=1.0, mode="framed")

# Pure procedural 2D vector planet (legacy look)
ae.draw_planet_art_2d(ctx, "guru", 540, 860, 220, t, u=1.0, mode="vector")

# Slide template (supports planet_mode="cutout" | "framed" | "vector")
asl.draw_slide(dict(kind="planet_transit", planet="shani", planet_mode="cutout",
                    pal="obsidian_silver", title="SHANI GOCHAR", sub="SATURN TRANSIT"), ctx, t, S)

# Framed deity portrait slide (loads assets/astro_custom/deities/yamraj.png automatically)
asl.draw_slide(dict(kind="portrait_feature", image="yamraj", pal="obsidian_silver",
                    title="YAMRAJ", sub="DHARMA AUR NYAY KE DEVTA",
                    label="YAMRAJ", note="JUSTICE · KARMA · TRUTH", badge="LORD OF DHARMA"), ctx, t, S)

# Circular gold medallion portrait anywhere
ae.draw_medallion_image(ctx, "shiva", 540, 860, 240, t, u=1.0)
```
