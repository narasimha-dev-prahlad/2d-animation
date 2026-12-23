"""Sardi, Khansi aur Immunity — v3 (Clean Editorial 2D Redesign)
Channel: DR. S MAHA PATRA (Homeopathy)
Video text: Roman Hinglish (zero Devanagari, American English loanwords).
Voiceover: Hindi female voice (voice.mp3) with real audio lip-sync (lipsync.json).
Reusable assets live in scripts/techcm/clinic.py for all future channel videos.

Run:
  ../.venv/bin/python film.py storyboard
  ../.venv/bin/python film.py stills 2.5,8.8,11.6,15.5,19.4,23.8,31.0,37.0,45.5,48.5,53.6,58.2
  ../.venv/bin/python film.py all --out final.mp4
"""
import sys
import math
from math import sin, cos, pi
from pathlib import Path

SKILL = Path(r"/home/lnp/PROJECTS/2d-animation")
sys.path.insert(0, str(SKILL / "scripts"))
from techcm import *
from techcm import clinic as cl
from techcm import lipsync as lip
import techcm.core as C

HERE = Path(__file__).resolve().parent
T = Timing.load(HERE / "timing.json")
LS = lip.LipSync.load(HERE / "lipsync.json")
WINS = lip.windows_from_timing(HERE / "timing.json")

# Clean, razor-sharp editorial finish — NO muddy glow/bloom behind white text or coats!
CRISP_FINISH = dict(grain=0.012, vignette=0.18, bloom=0.02, sat=1.10, contrast=1.06, warmth=0.03)
film = Film(preset="shorts", finish=CRISP_FINISH, fade_in=0.35, fade_out=0.65)
W_, H_ = C.W, C.H
END = T[-1].end + 1.8
SPLIT = T.at("virus aasani se") - 0.18
P = cl.PAL
FY = 1540


def dr_mouth(Tf):
    """Lip-sync openness scaled smoothly only during active spoken windows."""
    return LS.at(Tf, WINS)


# ================================================================== Scene 1: Clinic Hook
@film.scene(0, T[2].start, name="clinic: winter hook", trans="fade", td=0.45)
def s1(ctx, t, S):
    Tf = S.T
    cam = Cam([(0, 540, 960, 1.0, 0), (T[2].start, 540, 985, 1.045, 0, "io")], hand=0)
    cam.apply(ctx, t)
    cl.clinic_room(ctx, Tf, floor_y=FY)
    cl.dr_mahapatra(
        ctx, 245, FY + 8, 0.84, Tf,
        mood="happy", pose="explain", pose_l="clipboard",
        face=1, look=(0.25, 0), mouth=dr_mouth(Tf),
    )
    cl.patient_woman(
        ctx, 845, FY + 8, 0.84, Tf,
        mood="worried", pose="cough", face=-1, sit=False,
    )
    # subtle crisp cough arcs near patient tissue
    for i in range(3):
        ph = (Tf * 1.1 + i * 0.33) % 1.0
        px = 768 - 72 * ph
        py = 1110 - 18 * ph + 10 * sin(ph * 5)
        ctx.new_path()
        ctx.arc(px, py, 10 + 18 * ph, pi * 0.65, pi * 1.35)
        stroke(ctx, P["ice"], 3.5, 0.52 * (1 - ph))

    ctx.identity_matrix()
    # Clean header zone completely ABOVE certificate/clock/window (y=0..460)!
    cl.ui_header_card(ctx, Tf, 0.08, 540, 210, 930, 210, "SARDI + KHANSI", "WINTER SEASON", P["gold"])
    cl.ui_pill(ctx, "KHANSI", 220, 412, 34, P["navy_deep"], P["ice"], seg(Tf, T.at("khansi", 1) - 0.1, T.at("khansi", 1) + 0.2), P["ice"])
    cl.ui_pill(ctx, "BAND NAAK", 540, 412, 34, P["navy_deep"], P["coral"], seg(Tf, T.at("band naak") - 0.1, T.at("band naak") + 0.2), P["coral"])
    cl.ui_pill(ctx, "BUKHAR", 860, 412, 34, P["navy_deep"], P["gold"], seg(Tf, T.at("bukhar") - 0.1, T.at("bukhar") + 0.2), P["gold"])


# ================================================================== Scene 2: Nasal Cilia Microscope Loupe (ZERO demon teeth!)
@film.scene(T[2].start, SPLIT, name="diagram: thand slows cilia", trans="push", td=0.45)
def s2(ctx, t, S):
    cl.clean_bg(ctx, "#091F30", "#143B52")
    cl.dot_grid(ctx, t, P["ice"], 0.06)
    cl.snow_drift(ctx, t, 20, "#FFFFFF", 0.20, seed=4)

    cl.ui_pill(ctx, "THAND KA ASAR", 540, 175, 34, P["navy_deep"], P["ice"], seg(t, 0.0, 0.3), P["ice"])
    text(ctx, "NAAK KE CILIA SUST", 540, 305, 68, P["cream"], "display", align="center", bold=True, max_w=960, a=seg(t, 0.05, 0.35))
    text(ctx, "Cold air slows tiny protective hair cells", 540, 368, 30, P["ice_l"], "sans", align="center", max_w=920, a=seg(t, 0.15, 0.45))

    u = ease_io(seg(t, 0.35, 2.35))
    activity = lerp(0.88, 0.18, u)
    cl.nasal_loupe(ctx, 515, 860, 1.05, t, activity=activity, show_virus=False)

    # bottom clean activity readout card
    cl.ui_card(ctx, 540, 1345, 920, 210, seg(t, 0.2, 0.55), P["navy_deep"], P["ice"], radius=28, stroke_lw=3.5)
    pct = int(round(lerp(88, 18, u)))
    text(ctx, "CILIA ACTIVITY", 145, 1315, 38, P["cream"], "cond", bold=True, track=0.06)
    text(ctx, f"{pct}%", 935, 1315, 44, P["coral"] if pct < 40 else P["mint"], "mono", align="right", bold=True)
    cl.seg_meter(ctx, 145, 1350, 790, pct, t, seg(t, 0.25, 0.65), P["coral"] if pct < 40 else P["mint"], 30)

    cl.ui_pill(ctx, "VIRUS KO RASTA MILTA HAI", 540, 1530, 34, P["navy_deep"], P["coral"], seg(t, 1.35, 1.75), P["coral"])


# ================================================================== Scene 3: Virus Enters Past Sluggish Cilia
@film.scene(SPLIT, T[3].start, name="diagram: virus enters", trans="push", td=0.4)
def s3(ctx, t, S):
    cl.clean_bg(ctx, "#0B1E2E", "#1A3348")
    cl.dot_grid(ctx, t, P["coral"], 0.05)
    cl.soft_rings(ctx, 695, 850, 360, t, P["coral"], 0.14, 4)

    cl.ui_pill(ctx, "KHULI INVITE", 540, 175, 34, P["navy_deep"], P["coral"], seg(t, 0.0, 0.3), P["coral"])
    text(ctx, "VIRUS ANDAR", 540, 310, 92, P["cream"], "display", align="center", bold=True, max_w=960, a=seg(t, 0.05, 0.35))

    cl.nasal_loupe(ctx, 515, 855, 1.07, t, activity=0.14, show_virus=True)

    # clean side-by-side stat cards above Shorts UI safe zone
    if cl.ui_card(ctx, 300, 1425, 420, 195, seg(t, 0.2, 0.55), P["navy_deep"], P["ice"]):
        text(ctx, "NAK", 300, 1425, 76, P["ice"], "display", align="center", bold=True)
        text(ctx, "PEHLA GATE", 300, 1478, 28, P["cream"], "cond", align="center", bold=True, track=0.07)
    if cl.ui_card(ctx, 780, 1425, 420, 195, seg(t, 0.45, 0.8), P["navy_deep"], P["coral"]):
        text(ctx, "1000s", 780, 1425, 72, P["coral"], "display", align="center", bold=True)
        text(ctx, "VIRUS PARTICLES", 780, 1478, 26, P["cream"], "cond", align="center", bold=True, track=0.06)


# ================================================================== Scene 4: Warm Closed Room Cutaway
@film.scene(T[3].start, T[5].start, name="cutaway: garm kamra airflow", trans="fade", td=0.45)
def s4(ctx, t, S):
    Tf = S.T
    cl.warm_room_airflow(ctx, Tf)
    if Tf < T[4].start:
        cl.ui_header_card(ctx, Tf, T[3].start + 0.08, 540, 235, 920, 215, "GARM KAMRA", "VIRUS GHANTON ZINDA", P["ice"])
    else:
        cl.ui_header_card(ctx, Tf, T[4].start + 0.02, 540, 235, 920, 215, "INFECTION", "BAAR BAAR GHOOMTA HAI", P["coral"])
    cl.ui_pill(ctx, "FRESH AIR & VENTILATION", 540, 1510, 34, P["navy_deep"], P["mint"], seg(Tf, T[3].start + 0.5, T[3].start + 0.85), P["mint"], icon_kind="check")


# ================================================================== Scene 5: Immunity Shield Hero
@film.scene(T[5].start, T[6].start, name="hero: immunity shield", trans="fade", td=0.4)
def s5(ctx, t, S):
    cl.clean_bg(ctx, "#0A283A", "#145361")
    cl.dot_grid(ctx, t, P["mint"], 0.07)
    cl.soft_rings(ctx, 540, 960, 460, t, P["mint"], 0.16, 4)

    cl.ui_pill(ctx, "ASLI HERO", 540, 255, 36, P["navy_deep"], P["mint"], seg(t, 0.0, 0.3), P["mint"])
    text(ctx, "IMMUNITY", 540, 420, 128, "#FFFFFF", "display", align="center", bold=True, max_w=960, a=seg(t, 0.05, 0.35))

    cl.immune_shield(ctx, 540, 960, 1.18, t, seg(t, 0.08, 0.5))

    # orbiting virus orbs deflected cleanly outside the shield
    for i, (ang0, rr) in enumerate([(0.3, 355), (2.1, 365), (3.8, 350), (5.2, 370)]):
        ang = ang0 + t * 0.32
        vx = 540 + cos(ang) * rr
        vy = 960 + sin(ang) * rr * 0.92
        cl.virus_orb(ctx, vx, vy, 30, t, seed=i, palette="coral" if i % 2 else "mint")

    cl.ui_pill(ctx, "BODY KI APNI SURAKSHA", 540, 1465, 36, P["navy_deep"], P["gold"], seg(t, 0.25, 0.6), P["gold"], icon_kind="shield")


# ================================================================== Scene 6: 3 Mazboot Pillars
def pillar_card(ctx, cx, cy, w, h, t, t0, kind, label, value, score, accent):
    u = seg(t, t0, t0 + 0.42)
    if u <= 0.01:
        return
    k = max(0.05, back_out(clamp(u)))
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(k, k)
    rrect(ctx, -w / 2, -h / 2 + 7, w, h, 30); fill(ctx, "#000000", 0.20)
    rrect(ctx, -w / 2, -h / 2, w, h, 30); fill(ctx, P["navy_deep"], 0.98)
    rrect(ctx, -w / 2, -h / 2, w, h, 30); stroke(ctx, accent, 4.0)
    ix = -w / 2 + 126
    ell(ctx, ix, 0, 74, 74); fill(ctx, accent, 0.16); stroke(ctx, accent, 4.0)
    cl.med_icon(ctx, kind, ix, 0, 42, accent)
    text(ctx, label, -w / 2 + 236, -24, 52, P["cream"], "cond", bold=True, max_w=w - 290)
    text(ctx, value, -w / 2 + 236, 36, 44, accent, "display", bold=True, max_w=w - 290)
    cl.seg_meter(ctx, -w / 2 + 236, h / 2 - 58, w - 300, score, t, seg(t, t0 + 0.15, t0 + 0.65), accent, 22)
    ctx.restore()


@film.scene(T[6].start, T[7].start, name="pillars: 3 immunity habits", trans="wipe", td=0.45)
def s6(ctx, t, S):
    cl.clean_bg(ctx, "#0A2131", "#124255")
    cl.dot_grid(ctx, t, P["ice"], 0.06)
    cl.ui_pill(ctx, "IMMUNITY BOOST", 540, 180, 34, P["navy_deep"], P["mint"], seg(t, 0.0, 0.3), P["mint"])
    text(ctx, "3 MAZBOOT PILLARS", 540, 320, 82, P["cream"], "display", align="center", bold=True, max_w=960, a=seg(t, 0.05, 0.35))

    # tight stagger so all 3 pillars read clearly together for most of the scene
    pillar_card(ctx, 540, 565, 920, 278, t, 0.25, "moon", "NEEND", "7-8 GHANTE", 85, P["ice"])
    pillar_card(ctx, 540, 885, 920, 278, t, 0.90, "drop", "PAANI", "8-10 GLASS", 80, P["mint"])
    pillar_card(ctx, 540, 1205, 920, 278, t, 1.55, "protein", "PROTEIN", "DAL, EGG, PANEER", 75, P["gold"])
    cl.ui_pill(ctx, "HAR DIN KA SIMPLE ROUTINE", 540, 1500, 34, P["navy_deep"], P["gold"], seg(t, 2.0, 2.4), P["gold"], icon_kind="check")


# ================================================================== Scene 7: Homeopathy Whole Person
@film.scene(T[7].start, T[8].start, name="clinic: homeopathy whole person", trans="fade", td=0.45)
def s7(ctx, t, S):
    Tf = S.T
    cl.clean_bg(ctx, "#0E2236", "#163B4C")
    cl.botanic_ring(ctx, 710, 955, 340, t, P["gold"], 0.14, petals=12)
    cl.dot_grid(ctx, t, P["gold"], 0.05)

    cl.ui_pill(ctx, "HOMEOPATHY APPROACH", 540, 175, 34, P["navy_deep"], P["gold"], seg(t, 0.0, 0.3), P["gold"])
    u_whole = seg(t, T.at("poora vyakti") - T[7].start - 0.15, T.at("poora vyakti") - T[7].start + 0.25)
    text(ctx, "SIRF SYMPTOM NAHI", 540, 315, 62, P["cream"], "cond", align="center", bold=True, max_w=960, track=0.04, a=seg(t, 0.1, 0.45) * (1 - u_whole))
    if u_whole > 0.01:
        k = max(0.05, back_out(clamp(u_whole)))
        ctx.save()
        ctx.translate(540, 315)
        ctx.scale(k, k)
        text(ctx, "POORA VYAKTI", 0, 0, 92, P["gold"], "display", align="center", bold=True, max_w=960)
        ctx.restore()

    # Subtle studio floor platform grounds the doctor cleanly
    ell(ctx, 275, 1372, 120, 20); fill(ctx, P["teal"], 0.32); stroke(ctx, P["gold"], 2.0, 0.35)
    # Generous refined female doctor on left presenting the amber bottle on right
    cl.dr_mahapatra(
        ctx, 275, 1365, 1.02, Tf,
        mood="happy", pose="explain" if u_whole > 0.3 else "heart", pose_l="rest",
        face=1, look=(0.35, -0.05), mouth=dr_mouth(Tf),
    )
    cl.homeo_bottle(ctx, 725, 955, 1.02, t, seg(t, 0.15, 0.55))

    # clean horizontal 3-pill strip above Shorts UI safe zone
    tn = T.at("nature") - T[7].start - 0.55
    th = T.at("habits") - T[7].start - 0.55
    tk = T.at("kamzori") - T[7].start - 0.65
    cl.ui_pill(ctx, "NATURE", 215, 1510, 34, P["navy_deep"], P["ice"], seg(t, tn, tn + 0.3), P["ice"], icon_kind="leaf")
    cl.ui_pill(ctx, "HABITS", 540, 1510, 34, P["navy_deep"], P["mint"], seg(t, th, th + 0.3), P["mint"], icon_kind="clock")
    cl.ui_pill(ctx, "KAMZORI", 865, 1510, 34, P["navy_deep"], P["coral"], seg(t, tk, tk + 0.3), P["coral"], icon_kind="heart_pulse")


# ================================================================== Scene 8: Cozy Matching Home Care
@film.scene(T[8].start, T[10].start, name="home: garam paani steam aaram", trans="fade", td=0.45)
def s8(ctx, t, S):
    Tf = S.T
    cam = Cam([(0, 540, 960, 1.0, 0), (T[10].start - T[8].start, 540, 985, 1.05, 0, "io")], hand=0)
    cam.apply(ctx, t)
    cl.living_room_care(ctx, Tf, floor_y=1355)
    mood = "happy" if Tf >= T[9].start else "tired"
    cl.patient_woman(ctx, 390, 1357, 0.86, Tf, mood=mood, pose="tea", face=1, sit=True)
    ctx.identity_matrix()

    cl.ui_pill(ctx, "GARAM PAANI", 220, 235, 32, P["navy_deep"], P["ice"], seg(Tf, T[8].start + 0.25, T[8].start + 0.55), P["ice"], icon_kind="cup")
    ts = T.at("steam") - 0.1
    cl.ui_pill(ctx, "STEAM", 540, 235, 32, P["navy_deep"], P["mint"], seg(Tf, ts, ts + 0.3), P["mint"], icon_kind="steam")
    ta = T.at("aaram") - 0.1
    cl.ui_pill(ctx, "AARAM", 845, 235, 32, P["navy_deep"], P["gold"], seg(Tf, ta, ta + 0.3), P["gold"], icon_kind="bed")

    cl.ui_header_card(ctx, Tf, T[9].start + 0.02, 540, 1525, 900, 178, "DAWA", "DOCTOR KI SALAH SE", P["gold"])


# ================================================================== Scene 9: Crisp 4 Red Flags Checklist (ZERO obscured text!)
@film.scene(T[10].start, T[11].start, name="checklist: 4 red flags", trans="push", td=0.45)
def s9(ctx, t, S):
    Tf = S.T
    cl.clean_bg(ctx, "#1B1622", "#311E26")
    cl.dot_grid(ctx, t, P["coral"], 0.05)

    cl.ui_pill(ctx, "WARNING SIGNALS", 540, 185, 34, P["navy_deep"], P["coral"], seg(t, 0.0, 0.3), P["coral"])
    text(ctx, "4 RED FLAGS", 540, 320, 90, P["cream"], "display", align="center", bold=True, max_w=960, a=seg(t, 0.05, 0.35))
    text(ctx, "In signals ko bilkul ignore mat karo", 540, 382, 32, "#FFD2CC", "sans", align="center", max_w=920, a=seg(t, 0.15, 0.45))

    rows = [
        ("thermo", "3+ din se bukhar", T.at("teen din") - 0.15),
        ("lungs", "Saans phoolna", T.at("saans phoolna") - 0.15),
        ("heart_pulse", "Seene mein dard", T.at("seene mein dard") - 0.15),
        ("alert_drop", "Khoon aana", T.at("khoon") - 0.15),
    ]
    for i, (ik, lbl, t_act) in enumerate(rows):
        u_in = seg(t, 0.15 + i * 0.14, 0.55 + i * 0.14)
        active = Tf >= t_act
        cl.red_flag_row(ctx, 540, 575 + i * 196, 910, 158, ik, lbl, u=u_in, active=active, accent=P["coral"])

    cl.ui_pill(ctx, "TURANT DOCTOR KO DIKHAO", 540, 1455, 36, P["coral"], "#FFFFFF", seg(t, 0.65, 1.05), "#FFFFFF", icon_kind="shield")


# ================================================================== Scene 10: Caring Doctor Portrait Close-Up
@film.scene(T[11].start, T[12].start, name="doctor: turant milo", trans="fade", td=0.4)
def s10(ctx, t, S):
    Tf = S.T
    cl.clean_bg(ctx, "#0D2436", "#1D3B4D")
    cl.soft_rings(ctx, 540, 1020, 470, t, P["coral"], 0.15, 3)

    cl.ui_header_card(ctx, Tf, T[11].start + 0.04, 540, 265, 920, 210, "TURANT", "DOCTOR SE MILO", P["coral"])

    # Large clean circular portrait frame with caring Dr. S Maha Patra
    cx, cy, r = 540, 1030, 345
    ctx.new_path(); ctx.arc(cx, cy, r + 18, 0, TAU); fill(ctx, P["coral"], 0.22)
    ctx.new_path(); ctx.arc(cx, cy, r + 8, 0, TAU); stroke(ctx, P["coral"], 8)
    ctx.save()
    ctx.new_path(); ctx.arc(cx, cy, r, 0, TAU); ctx.clip()
    ctx.set_source(lin(0, cy - r, 0, cy + r, [(0, "#EAF4F1"), (1, "#CBE0DA")]))
    ctx.rectangle(cx - r, cy - r, r * 2, r * 2); ctx.fill()
    cl.dr_mahapatra(
        ctx, cx, cy + 165, 2.05, Tf,
        mood="caring", pose="heart", pose_l="rest",
        face=1, look=(0, 0), mouth=dr_mouth(Tf), bust=True,
    )
    ctx.restore()


# ================================================================== Scene 11: Signature Brand CTA Outro (reusable!)
@film.scene(T[12].start, T[14].start, name="cta: follow like dm", trans="fade", td=0.45)
def s11(ctx, t, S):
    Tf = S.T
    cl.clean_bg(ctx, "#0A1F31", "#143D4F")
    cl.botanic_ring(ctx, 540, 650, 430, t, P["gold"], 0.14, petals=12)
    cl.dot_grid(ctx, t, P["gold"], 0.06)

    # Large signature circular doctor portrait frame
    cx, cy, r = 540, 645, 285
    u_p = seg(Tf, T[12].start + 0.02, T[12].start + 0.45)
    kp = max(0.05, back_out(clamp(u_p)))
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(kp, kp)
    ctx.new_path(); ctx.arc(0, 0, r + 16, 0, TAU); stroke(ctx, P["gold"], 4, 0.55)
    ctx.new_path(); ctx.arc(0, 0, r, 0, TAU); stroke(ctx, P["gold"], 9)
    ctx.save()
    ctx.new_path(); ctx.arc(0, 0, r - 4, 0, TAU); ctx.clip()
    ctx.set_source(lin(0, -r, 0, r, [(0, "#EDF6F3"), (1, "#C9E0D9")]))
    ctx.rectangle(-r, -r, r * 2, r * 2); ctx.fill()
    cl.dr_mahapatra(
        ctx, -20, 166, 1.56, Tf,
        mood="happy", pose="wave", pose_l="rest",
        face=1, look=(0, 0), mouth=dr_mouth(Tf), bust=True,
    )
    ctx.restore()
    ctx.restore()

    text(ctx, "DR. S MAHA PATRA", 540, 1085, 82, P["gold"], "display", align="center", bold=True, max_w=980, a=seg(Tf, T[12].start + 0.12, T[12].start + 0.45))
    text(ctx, "HOMEOPATHY  •  HEALTH TIPS", 540, 1142, 30, P["cream"], "cond", align="center", bold=True, track=0.10, a=seg(Tf, T[12].start + 0.25, T[12].start + 0.55))

    cl.ui_pill(ctx, "LIKE KARO", 320, 1278, 38, P["navy_deep"], P["ice"], seg(Tf, T.at("like karo") - 0.1, T.at("like karo") + 0.2), P["ice"], icon_kind="heart")
    cl.ui_pill(ctx, "FOLLOW KARO", 740, 1278, 38, P["navy_deep"], P["mint"], seg(Tf, T.at("follow karo") - 0.05, T.at("follow karo") + 0.25), P["mint"], icon_kind="plus")
    cl.ui_pill(ctx, "PERSONAL CONSULTATION? DM KARO", 540, 1425, 36, P["coral"], "#FFFFFF", seg(Tf, T.at("personal consultation") - 0.15, T.at("personal consultation") + 0.2), "#FFFFFF", icon_kind="chat", pad_x=40)


# ================================================================== Scene 12: Clean Medical Disclaimer Card
@film.scene(T[14].start, END, name="card: disclaimer", trans="fade", td=0.55)
def s12(ctx, t, S):
    cl.clean_bg(ctx, "#0B2030", "#163B4D")
    cl.dot_grid(ctx, t, P["ice"], 0.05)

    u = seg(t, 0.05, 0.45)
    if cl.ui_card(ctx, 540, 940, 880, 790, u, P["paper"], P["gold"], radius=36, stroke_lw=5):
        # clean monogram circle top
        ell(ctx, 540, 685, 62, 62); fill(ctx, P["teal"])
        text(ctx, "DR. S", 540, 697, 32, "#FFFFFF", "cond", align="center", bold=True, track=0.04)

        text(ctx, "SIRF JANKARI", 540, 830, 70, P["ink"], "display", align="center", bold=True, max_w=760)
        ctx.move_to(350, 872); ctx.line_to(730, 872); stroke(ctx, P["gold"], 4)

        lines = [
            "Yeh video sirf samanya",
            "jankari ke liye hai.",
            "Yeh medical salah nahi hai.",
            "Koi bhi dawa lene se pehle",
            "doctor se zaroor milein.",
        ]
        for i, ln in enumerate(lines):
            text(ctx, ln, 540, 944 + i * 54, 36, "#364550", "sans", align="center", max_w=760)

        cl.ui_pill(ctx, "EDUCATIONAL ONLY", 540, 1252, 28, P["navy_deep"], P["gold"], 1.0, P["gold"], pad_x=30)


# ================================================================== sound design
film.voice("voice.mp3")
film.bed("wind", 0, T[2].start, 0.30)
film.bed("room", T[3].start, T[5].start, 0.40)
film.bed("warm", T[5].start, T[6].start, 0.24)
film.bed("room", T[6].start, T[7].start, 0.28)
film.bed("warm", T[7].start, T[8].start, 0.26)
film.bed("room", T[8].start, T[10].start, 0.38)
film.bed("drone", T[10].start, T[11].start, 0.30)
film.bed("room", T[11].start, T[12].start, 0.38)
film.bed("warm", T[12].start, END, 0.24)

for tt in (T[2].start, SPLIT, T[3].start, T[5].start, T[6].start, T[7].start, T[8].start, T[10].start, T[11].start, T[12].start, T[14].start):
    film.cue(tt - 0.04, "whoosh", gain=0.34)
film.cue(T.at("khansi", 1) - 0.05, "pop", gain=0.30)
film.cue(T.at("band naak") - 0.05, "pop", gain=0.30)
film.cue(T.at("bukhar") - 0.05, "pop", gain=0.30)
film.cue(T[5].start + 0.08, "chime", gain=0.32)
film.cue(T[6].start + 0.25, "pop", gain=0.34)
film.cue(T[6].start + 0.90, "pop", gain=0.34)
film.cue(T[6].start + 1.55, "pop", gain=0.34)
film.cue(T[7].start + 0.25, "chime", gain=0.30)
film.cue(T.at("nature") - 0.05, "ding", gain=0.26)
film.cue(T.at("habits") - 0.05, "ding", gain=0.26)
film.cue(T.at("kamzori") - 0.05, "ding", gain=0.26)
film.cue(T[8].start + 0.25, "pop", gain=0.28)
film.cue(T.at("steam") - 0.05, "whoosh", dur=0.3, gain=0.24)
film.cue(T[9].start + 0.05, "ding", gain=0.30)
film.cue(T[10].start + 0.20, "stamp", gain=0.36)
film.cue(T[11].start + 0.06, "impact", weight=0.45)
film.cue(T.at("follow karo") - 0.05, "pop", gain=0.32)
film.cue(T.at("like karo") - 0.05, "pop", gain=0.32)
film.cue(T.at("personal consultation") - 0.12, "ding", gain=0.32)
film.cue(T[14].start + 0.35, "ding", gain=0.28)

if __name__ == "__main__":
    film.run()
