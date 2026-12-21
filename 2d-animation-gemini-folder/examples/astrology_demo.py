"""STYLE 5 worked example - ASTROLOGY (Vedic Rashifal & Kundli). 30 s: rotating zodiac chakra intro,
Mesha Rashi (Ram) showcase with bhagya meters, North Indian Kundli + Navagraha orbits,
Meena Rashi (Twin Fish) showcase, and finale chakra. Works in both 16:9 (yt1080) and 9:16 (shorts).
Copy via: scripts/new_film.py astrology <folder>
Run:  python3 astrology_demo.py storyboard | stills 2,8,15,21,27 | all --out astro.mp4
"""
import sys
from pathlib import Path
SKILL = Path(__file__).resolve().parent.parent          # new_film.py rewrites this line with the real skill path
sys.path.insert(0, str(SKILL / "scripts"))
from techcm import *
from techcm import astro as az, core as _C

az.set_palette("cosmic")
PRESET = "yt1080"  # change to "shorts" for 9:16 vertical YouTube Shorts / Reels
film = Film(dur=30.0, preset=PRESET, finish="vibrant_astro", fade_in=0.7, fade_out=1.0)


@film.scene(0, 6, name="zodiac_intro")
def intro(ctx, t, S):
    w_, h_ = _C.W, _C.H
    portrait = h_ > w_
    az.cosmos(ctx, t)
    wr = 375 if portrait else 345
    wy = h_ * 0.56 if portrait else h_ * 0.58
    az.yantra_bg(ctx, w_ / 2, wy, wr * 1.48, t, a=0.14)
    az.zodiac_wheel(ctx, w_ / 2, wy, wr, t, active="mesha", rot_speed=0.05, u=seg(t, 0.2, 1.4))
    az.transit_banner(ctx, "AAJ KA RASHIFAL", "12 RASHIYON KA BHAGYA CHAKRA", u=seg(t, 0.5, 1.3))


@film.scene(6, 12, name="mesha_rashi", trans="fade", td=0.5)
def mesha(ctx, t, S):
    w_, h_ = _C.W, _C.H
    portrait = h_ > w_
    az.cosmos(ctx, t, seed=11)
    az.transit_banner(ctx, "MESHA RASHI  |  ARIES", "GRAHA: MANGAL  |  AGNI TATTVA", u=seg(t, 0.1, 0.8), color="#FF4D4D")
    sub = "Aaj aapka aatmavishwas aur urja uchch star par rahegi."
    if portrait:
        az.yantra_bg(ctx, w_ / 2, 620, 420, t, a=0.12, color="#FF6B35")
        az.rashi_card(ctx, "mesha", t, u=seg(t, 0.25, 1.1), y=290, sub=sub)
        az.constellation(ctx, w_ / 2, 1140, 145, t, "mesha", u=seg(t, 0.5, 2.0))
        for i, (lbl, val) in enumerate((("CAREER & VYAPAR", 88), ("DHAN & PAISA", 76), ("PREM & SAMBANDH", 92), ("SEHAT & URJA", 81))):
            az.bhagya_meter(ctx, 110, 1340 + i * 115, w_ - 220, lbl, val, t, u=seg(t, 0.8 + i * 0.25, 2.2 + i * 0.25))
    else:
        az.yantra_bg(ctx, w_ * 0.27, h_ * 0.56, 420, t, a=0.12, color="#FF6B35")
        az.rashi_card(ctx, "mesha", t, u=seg(t, 0.25, 1.1), x=100, y=260, w=860, sub=sub)
        az.constellation(ctx, 1450, 345, 155, t, "mesha", u=seg(t, 0.5, 2.0))
        for i, (lbl, val) in enumerate((("CAREER & VYAPAR", 88), ("DHAN & PAISA", 76), ("PREM & SAMBANDH", 92), ("SEHAT & URJA", 81))):
            az.bhagya_meter(ctx, 1100, 520 + i * 105, 680, lbl, val, t, u=seg(t, 0.8 + i * 0.25, 2.2 + i * 0.25))


@film.scene(12, 18, name="kundli_and_gochar", trans="fade", td=0.5)
def kundli_scene(ctx, t, S):
    w_, h_ = _C.W, _C.H
    portrait = h_ > w_
    az.cosmos(ctx, t, pal="vedic_gold", seed=23)
    az.transit_banner(ctx, "GURU & SHANI GOCHAR", "KUNDLI KE 12 BHAV AUR NAVAGRAHA", u=seg(t, 0.1, 0.8))
    planets = {1: ["Su", "Gu"], 4: ["Ch"], 7: ["Sa"], 10: ["Ma", "Sk"], 11: ["Ra"]}
    if portrait:
        az.kundli(ctx, w_ / 2, 650, 560, lagna="mesha", u=seg(t, 0.2, 1.2),
                  planets=planets, highlight_houses=[1, 5, 9], title="LAGNA KUNDLI")
        az.orbit_system(ctx, w_ / 2, 1400, 440, t, highlight="guru", u=seg(t, 0.4, 1.4))
    else:
        az.kundli(ctx, 470, 625, 480, lagna="mesha", u=seg(t, 0.2, 1.2),
                  planets=planets, highlight_houses=[1, 5, 9], title="LAGNA KUNDLI")
        az.orbit_system(ctx, 1345, 600, 455, t, highlight="guru", u=seg(t, 0.4, 1.4))


@film.scene(18, 24, name="meena_rashi", trans="fade", td=0.5)
def meena(ctx, t, S):
    w_, h_ = _C.W, _C.H
    portrait = h_ > w_
    az.cosmos(ctx, t, pal="midnight", seed=37)
    az.transit_banner(ctx, "MEENA RASHI  |  PISCES", "GRAHA: GURU  |  JAL TATTVA", u=seg(t, 0.1, 0.8), color="#2DD4BF")
    sub = "Guru ki kripa se ruke hue kaam poore hone ke yog hain."
    if portrait:
        az.yantra_bg(ctx, w_ / 2, 620, 420, t, a=0.14, color="#2DD4BF")
        az.rashi_card(ctx, "meena", t, u=seg(t, 0.25, 1.1), y=290, sub=sub)
        az.constellation(ctx, w_ / 2, 1140, 145, t, "meena", u=seg(t, 0.5, 2.0))
        for i, (lbl, val) in enumerate((("BHAGYA & LUCK", 94), ("DHAN & LABH", 84), ("SHIKSHA & GYAN", 90), ("PARIVAR & SHANTI", 86))):
            az.bhagya_meter(ctx, 110, 1340 + i * 115, w_ - 220, lbl, val, t, u=seg(t, 0.8 + i * 0.25, 2.2 + i * 0.25))
    else:
        az.yantra_bg(ctx, w_ * 0.73, h_ * 0.56, 420, t, a=0.14, color="#2DD4BF")
        az.rashi_card(ctx, "meena", t, u=seg(t, 0.25, 1.1), x=960, y=260, w=860, sub=sub)
        az.constellation(ctx, 470, 345, 155, t, "meena", u=seg(t, 0.5, 2.0))
        for i, (lbl, val) in enumerate((("BHAGYA & LUCK", 94), ("DHAN & LABH", 84), ("SHIKSHA & GYAN", 90), ("PARIVAR & SHANTI", 86))):
            az.bhagya_meter(ctx, 140, 520 + i * 105, 680, lbl, val, t, u=seg(t, 0.8 + i * 0.25, 2.2 + i * 0.25))


@film.scene(24, 30, name="finale_chakra", trans="fade", td=0.6)
def finale(ctx, t, S):
    w_, h_ = _C.W, _C.H
    portrait = h_ > w_
    az.cosmos(ctx, t, pal="cosmic", seed=41)
    wr = 370 if portrait else 325
    wy = h_ * 0.48
    az.yantra_bg(ctx, w_ / 2, wy, wr * 1.48, t, a=0.16)
    az.zodiac_wheel(ctx, w_ / 2, wy, wr, t, active=None, rot_speed=-0.05, u=seg(t, 0.1, 1.0))
    az.transit_banner(ctx, "APNI RASHI COMMENT KAREIN", "ROZ RASHIFAL KE LIYE SUBSCRIBE KAREIN", u=seg(t, 0.8, 1.6), y=h_ - (160 if portrait else 120))


# ---- sound: celestial cosmic pad + gentle tanpura fifth drone + chimes on reveals
film.bed("cosmic", 0, 30, 0.45).bed("tanpura", 0, 30, 0.25)
film.cue(0.4, "chime", freq=660, gain=0.45).cue(5.9, "whoosh", dur=0.5).cue(6.2, "chime", freq=528, gain=0.45)
film.cue(11.9, "whoosh", dur=0.5).cue(12.2, "chime", freq=784, gain=0.42).cue(17.9, "whoosh", dur=0.5)
film.cue(18.2, "chime", freq=660, gain=0.45).cue(23.9, "whoosh", dur=0.5).cue(24.6, "chime", freq=880, gain=0.48)

if __name__ == "__main__":
    film.run()
