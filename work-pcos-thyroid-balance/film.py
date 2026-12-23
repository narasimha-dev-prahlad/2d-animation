"""PCOS & Thyroid Hormonal Balance (2-minute Editorial 2D Shorts)
Channel: DR. S MAHA PATRA (Homeopathy)
Video text: Roman Hinglish (zero Devanagari, American English loanwords).
Voiceover: ElevenLabs Ishika M Hindi female voice (voice.mp3) with real audio lip-sync.

Run:
  ../.venv/bin/python film.py storyboard
  ../.venv/bin/python film.py all --jobs 10 --profile youtube --out final.mp4
"""
import sys
from math import sin, cos, pi
from pathlib import Path

SKILL = Path(r"/home/lnp/PROJECTS/2d-animation")
sys.path.insert(0, str(SKILL / "scripts"))
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from techcm import *
from techcm import clinic as cl
from techcm import lipsync as lip
import techcm.core as C
import assets_pcos as ap

T = Timing.load(HERE / "timing.json")
LS = lip.LipSync.load(HERE / "lipsync.json")
WINS = lip.windows_from_timing(HERE / "timing.json")

CRISP_FINISH = dict(grain=0.012, vignette=0.16, bloom=0.02, sat=1.10, contrast=1.06, warmth=0.03)
film = Film(preset="shorts", finish=CRISP_FINISH, fade_in=0.35, fade_out=0.65)
P = cl.PAL
CP = ap.CPAL
END = T[-1].end + 1.8
FY = 1540


def dr_mouth(Tf):
    return LS.at(Tf, WINS)


# ================================================================== S01: Modern Clinic Hook (teal coat + office woman)
@film.scene(0, T[1].start, name="s01 clinic hook", trans="fade", td=0.4)
def s01(ctx, t, S):
    Tf = S.T
    cam = Cam([(0, 540, 960, 1.0, 0), (T[1].start, 540, 985, 1.04, 0, "io")], hand=0)
    cam.apply(ctx, t)
    ap.modern_clinic_desk(ctx, Tf, floor_y=FY)
    ap.dr_variant(ctx, 255, FY + 8, 0.85, Tf, outfit="teal_coat", mood="happy",
                  pose="explain", pose_l="clipboard", face=1, look=(0.25, 0), mouth=dr_mouth(Tf))
    ap.patient_office_woman(ctx, 835, FY + 8, 0.85, Tf, mood="worried", pose="report",
                            face=-1, blazer="#2A6577", top="#F6ECE1", pants="#242C37")
    ctx.identity_matrix()
    cl.ui_header_card(ctx, Tf, 0.05, 540, 215, 930, 210, "PCOS + THYROID", "HORMONAL BALANCE", CP["gold"])
    cl.ui_pill(ctx, "IRREGULAR PERIODS", 285, 412, 30, P["navy_deep"], CP["rose"], seg(Tf, 0.25, 0.55), CP["rose"])
    cl.ui_pill(ctx, "THYROID HIGH", 795, 412, 30, P["navy_deep"], CP["coral"], seg(Tf, 1.6, 1.95), CP["coral"])


# ================================================================== S02: Ignored Stress at Home (ethnic woman sitting)
@film.scene(T[1].start, T[2].start, name="s02 ignored stress", trans="push", td=0.42)
def s02(ctx, t, S):
    Tf = S.T
    ap.home_living_sofa(ctx, Tf, floor_y=1470)
    ap.patient_ethnic_woman(ctx, 540, 1472, 0.90, Tf, mood="tired", pose="rest",
                            face=1, kurta="#C9735B", dupatta="#F5DFB0", pants="#FAF3E6", sit=True)
    cl.ui_header_card(ctx, Tf, T[1].start + 0.06, 540, 225, 920, 210, "SIRF STRESS?", "MAHINO IGNORE MAT KARO", CP["rose"])
    cl.ui_pill(ctx, "BODY SIGNALS SAMAJHO", 540, 422, 32, P["navy_deep"], CP["gold"], seg(t, 0.6, 0.95), CP["gold"])


# ================================================================== S03: 5 Linked Signals Grid
@film.scene(T[2].start, T[3].start, name="s03 five signals", trans="push", td=0.42)
def s03(ctx, t, S):
    cl.clean_bg(ctx, CP["bg_plum"], CP["bg_plum_m"])
    cl.dot_grid(ctx, t, CP["rose"], 0.06)
    cl.ui_pill(ctx, "COMMON SIGNALS", 540, 175, 32, CP["bg_deep"], CP["rose"], seg(t, 0.0, 0.3), CP["rose"])
    text(ctx, "5 JUDE HUE SIGNALS", 540, 305, 76, CP["cream"], "display", align="center", bold=True, max_w=960, a=seg(t, 0.05, 0.35))

    items = [
        ("THAKAN", "Low energy all day", CP["ice"], 300, 560, 0.12),
        ("WEIGHT GAIN", "Sudden & stubborn", CP["coral"], 780, 560, 0.35),
        ("HAIR FALL", "Thinning & breakage", CP["gold"], 300, 860, 0.58),
        ("ACNE", "Hormonal breakouts", CP["rose"], 780, 860, 0.80),
        ("MOOD SWINGS", "Stress, anxiety, low mood", CP["lavender"], 540, 1170, 1.05),
    ]
    for title, sub, col, cx, cy, t0 in items:
        w = 880 if cx == 540 else 430
        if cl.ui_card(ctx, cx, cy, w, 240, seg(t, t0, t0 + 0.38), CP["bg_deep"], col, radius=26, stroke_lw=4):
            text(ctx, title, cx, cy - 12, 46 if w > 500 else 40, col, "display", align="center", bold=True, max_w=w - 40)
            text(ctx, sub, cx, cy + 46, 26, CP["cream"], "sans", align="center", max_w=w - 40)
    cl.ui_pill(ctx, "YEH COINCIDENCE NAHI HAI", 540, 1465, 32, CP["coral"], "#FFFFFF", seg(t, 1.6, 2.0), "#FFFFFF")


# ================================================================== S04: Family Misunderstanding (mother/elder woman + daughter)
@film.scene(T[3].start, T[4].start, name="s04 family myth", trans="fade", td=0.42)
def s04(ctx, t, S):
    Tf = S.T
    ap.home_living_sofa(ctx, Tf, floor_y=1470)
    ap.patient_ethnic_woman(ctx, 275, 1472, 0.84, Tf, mood="skeptical", pose="explain",
                            face=1, kurta="#7D3B4A", dupatta="#F2DEC1", pants="#F7EFE2",
                            glasses=True, grey_hair=True)
    ap.patient_office_woman(ctx, 760, 1472, 0.84, Tf, mood="tired", pose="headache",
                            face=-1, blazer="#6A456B", top="#F8EFE5", pants="#232B34", sit=True)
    cl.ui_header_card(ctx, Tf, T[3].start + 0.05, 540, 225, 920, 210, "SIRF AALAS?", "YA DIET KI GALTI?", CP["coral"])
    cl.ui_pill(ctx, "NAHI — HORMONAL SIGNAL HAI", 540, 422, 30, P["navy_deep"], CP["mint"], seg(t, 0.8, 1.15), CP["mint"])


# ================================================================== S05: PCOS + Thyroid Direct Connection
@film.scene(T[4].start, T[5].start, name="s05 pcos thyroid link", trans="push", td=0.42)
def s05(ctx, t, S):
    cl.clean_bg(ctx, CP["bg_deep"], CP["bg_mid"])
    cl.dot_grid(ctx, t, CP["teal_l"], 0.06)
    cl.ui_pill(ctx, "DIRECT LINK", 540, 175, 32, CP["bg_deep"], CP["teal_l"], seg(t, 0.0, 0.3), CP["teal_l"])
    text(ctx, "HORMONAL BALANCE", 540, 305, 78, CP["cream"], "display", align="center", bold=True, max_w=960, a=seg(t, 0.05, 0.35))
    ap.cycle_wheel_28(ctx, 540, 680, 190, t, irregular=True)
    ap.report_card(ctx, 540, 1215, 740, 355, t, seg(t, 0.35, 0.8), tsh="8.4", high=True)
    cl.ui_pill(ctx, "DONO BODY KO AFFECT KARTE HAIN", 540, 1495, 30, CP["bg_deep"], CP["gold"], seg(t, 0.9, 1.3), CP["gold"])


# ================================================================== S06: Thyroid Butterfly Gland Slow
@film.scene(T[5].start, T[6].start, name="s06 thyroid slow", trans="push", td=0.42)
def s06(ctx, t, S):
    cl.clean_bg(ctx, "#0B2233", "#183F52")
    cl.soft_rings(ctx, 540, 770, 390, t, CP["coral"], 0.14, 3)
    cl.ui_pill(ctx, "THYROID GLAND", 540, 175, 32, CP["bg_deep"], CP["coral"], seg(t, 0.0, 0.3), CP["coral"])
    text(ctx, "METABOLISM SLOW", 540, 305, 80, CP["cream"], "display", align="center", bold=True, max_w=960, a=seg(t, 0.05, 0.35))
    ap.thyroid_butterfly(ctx, 540, 765, 1.05, t, slow=True)

    u = ease_io(seg(t, 0.4, 2.2))
    pct = int(round(lerp(78, 30, u)))
    cl.ui_card(ctx, 540, 1295, 900, 210, seg(t, 0.2, 0.55), CP["bg_deep"], CP["coral"], radius=28, stroke_lw=4)
    text(ctx, "ENERGY & METABOLISM", 145, 1265, 34, CP["cream"], "cond", bold=True, track=0.05)
    text(ctx, f"{pct}%", 935, 1265, 44, CP["coral"], "mono", align="right", bold=True)
    cl.seg_meter(ctx, 145, 1300, 790, pct, t, seg(t, 0.25, 0.65), CP["coral"], 30)
    cl.ui_pill(ctx, "BODY HEAVY LAGTI HAI", 540, 1495, 32, CP["bg_deep"], CP["ice"], seg(t, 1.1, 1.5), CP["ice"])


# ================================================================== S07: Stress + Insulin Balance Scale
@film.scene(T[6].start, T[7].start, name="s07 stress insulin scale", trans="push", td=0.42)
def s07(ctx, t, S):
    cl.clean_bg(ctx, "#102032", "#1D3B50")
    cl.dot_grid(ctx, t, CP["gold"], 0.05)
    cl.ui_pill(ctx, "ROOT TRIGGERS", 540, 175, 32, CP["bg_deep"], CP["gold"], seg(t, 0.0, 0.3), CP["gold"])
    text(ctx, "STRESS + INSULIN", 540, 305, 82, CP["cream"], "display", align="center", bold=True, max_w=960, a=seg(t, 0.05, 0.35))
    tilt = lerp(0.0, -0.24, ease_io(seg(t, 0.3, 1.9)))
    ap.hormone_balance_scale(ctx, 540, 825, 1.18, t, tilt=tilt)
    u_a = seg(t, 0.8, 1.15)
    u_b = seg(t, 1.2, 1.55)
    u_c = seg(t, 1.6, 2.0)
    if u_c > 0.05:
        ctx.move_to(295, 1278); ctx.line_to(445, 1385); stroke(ctx, CP["gold"], 3.5, 0.45 * u_c)
        ctx.move_to(785, 1278); ctx.line_to(635, 1385); stroke(ctx, CP["gold"], 3.5, 0.45 * u_c)
    cl.ui_pill(ctx, "OVARIES", 290, 1245, 32, CP["bg_deep"], CP["rose"], u_a, CP["rose"])
    cl.ui_pill(ctx, "CYCLE DISTURB", 790, 1245, 32, CP["bg_deep"], CP["coral"], u_b, CP["coral"])
    cl.ui_pill(ctx, "BALANCE TOOTTA HAI", 540, 1415, 32, CP["bg_deep"], CP["gold"], u_c, CP["gold"])


# ================================================================== S08: Myth #1 Bust
@film.scene(T[7].start, T[8].start, name="s08 myth bust", trans="wipe", td=0.42)
def s08(ctx, t, S):
    cl.clean_bg(ctx, CP["bg_deep"], "#1A3242")
    cl.ui_pill(ctx, "MYTH VS FACT", 540, 185, 34, CP["bg_deep"], CP["gold"], seg(t, 0.0, 0.3), CP["gold"])
    if cl.ui_card(ctx, 540, 625, 900, 370, seg(t, 0.1, 0.45), "#331D24", CP["coral"], radius=30, stroke_lw=5):
        cl.ui_pill(ctx, "MYTH", 540, 505, 30, CP["coral"], "#FFFFFF", 1.0, "#FFFFFF", pad_x=36)
        text(ctx, "EK TABLET YA SIRF", 540, 625, 52, CP["cream"], "display", align="center", bold=True, max_w=820)
        text(ctx, "WEIGHT LOSS = SAB THEEK?", 540, 695, 48, CP["coral"], "display", align="center", bold=True, max_w=820)

    if cl.ui_card(ctx, 540, 1110, 900, 370, seg(t, 0.85, 1.25), "#12323A", CP["mint"], radius=30, stroke_lw=5):
        cl.ui_pill(ctx, "FACT", 540, 990, 30, CP["mint"], CP["bg_deep"], 1.0, "#FFFFFF", pad_x=36)
        text(ctx, "HAR BODY ALAG HAI", 540, 1110, 54, CP["cream"], "display", align="center", bold=True, max_w=820)
        text(ctx, "HORMONE + LIFESTYLE PLAN", 540, 1180, 44, CP["mint"], "cond", align="center", bold=True, max_w=820)


# ================================================================== S09: Medication Safety Rule
@film.scene(T[8].start, T[9].start, name="s09 never stop meds", trans="push", td=0.42)
def s09(ctx, t, S):
    cl.clean_bg(ctx, "#1E141E", "#381F2A")
    cl.soft_rings(ctx, 540, 815, 390, t, CP["coral"], 0.16, 4)
    cl.ui_pill(ctx, "SAFETY RULE", 540, 185, 34, CP["bg_deep"], CP["coral"], seg(t, 0.0, 0.3), CP["coral"])
    text(ctx, "DAWA BAND MAT KARO", 540, 315, 76, CP["cream"], "display", align="center", bold=True, max_w=960, a=seg(t, 0.05, 0.35))
    ap.med_safety_card(ctx, 540, 815, 1.25, t)
    cl.ui_header_card(ctx, t, 0.35, 540, 1280, 910, 210, "DOCTOR SE POOCHO", "KHUD SE KABHI STOP NAHI", CP["coral"])


# ================================================================== S10: Sudden Stop Risk Clinic (sage scrubs + female patient holding pills)
@film.scene(T[9].start, T[10].start, name="s10 clinic sudden stop", trans="fade", td=0.42)
def s10(ctx, t, S):
    Tf = S.T
    ap.modern_clinic_desk(ctx, Tf, floor_y=FY)
    ap.dr_variant(ctx, 260, FY + 8, 0.85, Tf, outfit="sage_scrubs", mood="caring",
                  pose="explain", pose_l="rest", face=1, look=(0.25, 0), mouth=dr_mouth(Tf))
    ap.patient_ethnic_woman(ctx, 825, FY + 8, 0.85, Tf, mood="worried", pose="pills",
                            face=-1, kurta="#7A6298", dupatta="#F6DFB6", pants="#FAF3E6")
    cl.ui_header_card(ctx, Tf, T[9].start + 0.05, 540, 225, 920, 210, "ACHANAK CHHODA?", "REPORT BIGAD SAKTI HAI", CP["coral"])
    cl.ui_pill(ctx, "SYMPTOMS TEZI SE BADHTE HAIN", 540, 422, 30, P["navy_deep"], CP["gold"], seg(t, 0.65, 1.0), CP["gold"])


# ================================================================== S11: Homeopathy Whole Person (plum blazer)
@film.scene(T[10].start, T[11].start, name="s11 homeopathy whole", trans="fade", td=0.42)
def s11(ctx, t, S):
    Tf = S.T
    cl.clean_bg(ctx, "#0E2236", "#183B4E")
    cl.botanic_ring(ctx, 720, 960, 345, t, CP["gold"], 0.14, petals=12)
    cl.dot_grid(ctx, t, CP["gold"], 0.05)
    cl.ui_pill(ctx, "HOMEOPATHY APPROACH", 540, 175, 32, CP["bg_deep"], CP["gold"], seg(t, 0.0, 0.3), CP["gold"])
    text(ctx, "POORA VYAKTI", 540, 315, 88, CP["gold"], "display", align="center", bold=True, max_w=960, a=seg(t, 0.1, 0.45))

    ell(ctx, 275, 1372, 120, 20); fill(ctx, CP["teal"], 0.30); stroke(ctx, CP["gold"], 2.0, 0.35)
    ap.dr_variant(ctx, 275, 1365, 1.0, Tf, outfit="plum_blazer", mood="happy",
                  pose="explain", pose_l="rest", face=1, look=(0.35, -0.05), mouth=dr_mouth(Tf))
    cl.homeo_bottle(ctx, 725, 955, 1.02, t, seg(t, 0.15, 0.55), label="HOMEOPATHY", sub="INDIVIDUAL PLAN")
    cl.ui_pill(ctx, "SIRF TSH NUMBER NAHI", 540, 1500, 34, CP["bg_deep"], CP["ice"], seg(t, 0.5, 0.85), CP["ice"])


# ================================================================== S12: 5 Case Factors
@film.scene(T[11].start, T[12].start, name="s12 case factors", trans="push", td=0.42)
def s12(ctx, t, S):
    cl.clean_bg(ctx, CP["bg_deep"], CP["bg_mid"])
    cl.dot_grid(ctx, t, CP["mint"], 0.05)
    cl.ui_pill(ctx, "COMPLETE CASE TAKING", 540, 170, 32, CP["bg_deep"], CP["mint"], seg(t, 0.0, 0.3), CP["mint"])
    text(ctx, "5 CHEEZEIN DEKHTE HAIN", 540, 295, 72, CP["cream"], "display", align="center", bold=True, max_w=960, a=seg(t, 0.05, 0.35))
    factors = [
        ("CYCLE HISTORY", "Periods date, flow & pain", CP["rose"], "clock"),
        ("NEEND PATTERN", "Sound sleep ya disturbance", CP["ice"], "moon"),
        ("STRESS TRIGGER", "Work, emotional load", CP["gold"], "heart_pulse"),
        ("THAND-GARMI", "Temperature sensitivity", CP["teal_l"], "thermo"),
        ("FAMILY HISTORY", "Thyroid / PCOS pattern", CP["lavender"], "shield"),
    ]
    for i, (lbl, sub, col, ik) in enumerate(factors):
        cy = 505 + i * 205
        if cl.ui_card(ctx, 540, cy, 910, 165, seg(t, 0.1 + i * 0.18, 0.45 + i * 0.18), CP["bg_deep"], col, radius=24, stroke_lw=4):
            ell(ctx, 185, cy, 50, 50); fill(ctx, col, 0.18); stroke(ctx, col, 3.5)
            cl.med_icon(ctx, ik, 185, cy, 28, col)
            text(ctx, lbl, 265, cy - 12, 42, col, "cond", bold=True, max_w=680)
            text(ctx, sub, 265, cy + 38, 26, CP["cream"], "sans", max_w=680)


# ================================================================== S13: Habit 1 — Protein & Fiber Plate
@film.scene(T[12].start, T[14].start, name="s13 habit 1 plate", trans="wipe", td=0.42)
def s13(ctx, t, S):
    cl.clean_bg(ctx, "#0B2430", "#174A4C")
    cl.dot_grid(ctx, t, CP["sage"], 0.06)
    cl.ui_pill(ctx, "4 DAILY HABITS  •  #1", 540, 175, 32, CP["bg_deep"], CP["gold"], seg(t, 0.0, 0.3), CP["gold"])
    text(ctx, "PROTEIN + FIBER", 540, 315, 82, CP["cream"], "display", align="center", bold=True, max_w=960, a=seg(t, 0.05, 0.35))
    ap.plate_protein_fiber(ctx, 540, 865, 250, t)
    cl.ui_pill(ctx, "DAL • EGG • PANEER • SABZI", 540, 1280, 32, CP["bg_deep"], CP["sage"], seg(t, 0.9, 1.3), CP["sage"])
    cl.ui_pill(ctx, "REFINED SUGAR KAM", 540, 1415, 32, CP["coral"], "#FFFFFF", seg(t, 1.6, 2.0), "#FFFFFF")


# ================================================================== S14: Habit 2 — Morning Park Walk (athletic walker)
@film.scene(T[14].start, T[15].start, name="s14 habit 2 walk", trans="push", td=0.42)
def s14(ctx, t, S):
    Tf = S.T
    ap.park_morning_walk(ctx, Tf, floor_y=1470)
    wx = 240 + 560 * (t / max(1.0, T[15].start - T[14].start))
    ap.patient_walker_woman(ctx, wx, 1475, 0.86, Tf, top="#E57363", pants="#223548")
    cl.ui_header_card(ctx, Tf, T[14].start + 0.04, 540, 225, 920, 210, "HABIT #2", "30 MIN BRISK WALK", CP["teal"])
    cl.ui_pill(ctx, "ROZ LIGHT EXERCISE", 540, 422, 30, P["navy_deep"], CP["mint"], seg(t, 0.5, 0.85), CP["mint"])


# ================================================================== S15: Habit 3 — Sleep Environment
@film.scene(T[15].start, T[16].start, name="s15 habit 3 sleep", trans="fade", td=0.42)
def s15(ctx, t, S):
    Tf = S.T
    ap.bedroom_sleep_env(ctx, Tf, floor_y=1470)
    cl.ui_header_card(ctx, Tf, T[15].start + 0.04, 540, 235, 920, 210, "HABIT #3", "7-8 GHANTE NEEND", CP["ice"])
    cl.ui_pill(ctx, "RAAT KO SCREEN TIME KAM", 540, 430, 30, P["navy_deep"], CP["gold"], seg(t, 0.55, 0.9), CP["gold"], icon_kind="moon")


# ================================================================== S16: Habit 4 — Water & Deep Breathing
@film.scene(T[16].start, T[17].start, name="s16 habit 4 breathing", trans="fade", td=0.42)
def s16(ctx, t, S):
    Tf = S.T
    cl.clean_bg(ctx, "#0A2533", "#155059")
    cl.dot_grid(ctx, t, CP["mint"], 0.06)
    cl.ui_pill(ctx, "HABIT #4", 540, 175, 32, CP["bg_deep"], CP["mint"], seg(t, 0.0, 0.3), CP["mint"])
    text(ctx, "PAANI + BREATHING", 540, 305, 78, CP["cream"], "display", align="center", bold=True, max_w=960, a=seg(t, 0.05, 0.35))
    ap.breathing_orb(ctx, 705, 865, 195, t)
    # calm yoga mat grounded beneath woman
    ell(ctx, 275, 1418, 128, 22); fill(ctx, CP["teal_l"], 0.28); stroke(ctx, CP["mint"], 3.0, 0.55)
    ap.patient_ethnic_woman(ctx, 275, 1415, 0.88, Tf, mood="happy", pose="breathe",
                            face=1, kurta="#3C8E82", dupatta="#F5D799", pants="#FAF3E6")
    # small water droplet card top-left to balance layout visually
    if cl.ui_card(ctx, 275, 680, 240, 140, seg(t, 0.25, 0.6), CP["bg_deep"], CP["ice"], radius=22, stroke_lw=3.5):
        cl.med_icon(ctx, "drop", 210, 680, 28, CP["ice"])
        text(ctx, "8-10", 300, 672, 42, CP["ice"], "display", align="center", bold=True)
        text(ctx, "GLASSES", 300, 710, 20, CP["cream"], "cond", align="center", bold=True, track=0.06)
    cl.ui_pill(ctx, "SAHI PAANI", 285, 1505, 30, CP["bg_deep"], CP["ice"], seg(t, 0.4, 0.75), CP["ice"], icon_kind="drop")
    cl.ui_pill(ctx, "STRESS CONTROL", 755, 1505, 30, CP["bg_deep"], CP["mint"], seg(t, 0.7, 1.05), CP["mint"])


# ================================================================== S17: Tracking Every 3–6 Months
@film.scene(T[17].start, T[18].start, name="s17 tracking reports", trans="push", td=0.42)
def s17(ctx, t, S):
    Tf = S.T
    ap.modern_clinic_desk(ctx, Tf, floor_y=FY)
    ap.dr_variant(ctx, 255, FY + 8, 0.85, Tf, outfit="teal_coat", mood="happy",
                  pose="explain", pose_l="clipboard", face=1, look=(0.25, 0), mouth=dr_mouth(Tf))
    ap.patient_office_woman(ctx, 835, FY + 8, 0.85, Tf, mood="happy", pose="rest",
                            face=-1, blazer="#3C7D78", top="#FAF3E6", pants="#242C37")
    cl.ui_header_card(ctx, Tf, T[17].start + 0.05, 540, 215, 930, 200, "3-6 MAHINE", "REGULAR TRACKING", CP["teal"])
    cl.ui_pill(ctx, "PERIODS DATE", 230, 412, 28, P["navy_deep"], CP["rose"], seg(t, 0.3, 0.6), CP["rose"])
    cl.ui_pill(ctx, "WEIGHT", 545, 412, 28, P["navy_deep"], CP["gold"], seg(t, 0.6, 0.9), CP["gold"])
    cl.ui_pill(ctx, "REPORTS", 845, 412, 28, P["navy_deep"], CP["mint"], seg(t, 0.9, 1.2), CP["mint"])


# ================================================================== S18: 5 Red Flags Checklist
@film.scene(T[18].start, T[19].start, name="s18 five red flags", trans="push", td=0.42)
def s18(ctx, t, S):
    Tf = S.T
    cl.clean_bg(ctx, "#1B1522", "#341C26")
    cl.dot_grid(ctx, t, CP["coral"], 0.05)
    cl.ui_pill(ctx, "WARNING SIGNALS", 540, 165, 32, CP["bg_deep"], CP["coral"], seg(t, 0.0, 0.3), CP["coral"])
    text(ctx, "5 RED FLAGS", 540, 290, 86, CP["cream"], "display", align="center", bold=True, max_w=960, a=seg(t, 0.05, 0.35))
    rows = [
        ("alert_drop", "Heavy bleeding", 0.15),
        ("heart_pulse", "Tez pelvic pain", 0.55),
        ("thermo", "Gale mein sujan", 1.15),
        ("lungs", "Achanak dhadkan tez", 1.75),
        ("shield", "Rapid weight loss", 2.35),
    ]
    for i, (ik, lbl, dt) in enumerate(rows):
        cl.red_flag_row(ctx, 540, 495 + i * 172, 910, 140, ik, lbl,
                        u=seg(t, dt, dt + 0.38), active=(t >= dt + 0.1), accent=CP["coral"])
    cl.ui_pill(ctx, "INHE BILKUL IGNORE MAT KARO", 540, 1445, 32, CP["coral"], "#FFFFFF", seg(t, 1.2, 1.6), "#FFFFFF")


# ================================================================== S19: Urgent Doctor Portrait
@film.scene(T[19].start, T[20].start, name="s19 doctor urgent", trans="fade", td=0.4)
def s19(ctx, t, S):
    Tf = S.T
    cl.clean_bg(ctx, "#0D2436", "#1D3B4D")
    cl.soft_rings(ctx, 540, 1020, 470, t, CP["coral"], 0.15, 3)
    cl.ui_header_card(ctx, Tf, T[19].start + 0.04, 540, 260, 920, 210, "TURANT MILO", "SAHI JAANCH KARWAO", CP["coral"])
    cx, cy, r = 540, 1025, 345
    ctx.new_path(); ctx.arc(cx, cy, r + 18, 0, TAU); fill(ctx, CP["coral"], 0.22)
    ctx.new_path(); ctx.arc(cx, cy, r + 8, 0, TAU); stroke(ctx, CP["coral"], 8)
    ctx.save()
    ctx.new_path(); ctx.arc(cx, cy, r, 0, TAU); ctx.clip()
    ctx.set_source(lin(0, cy - r, 0, cy + r, [(0, "#EAF4F1"), (1, "#CBE0DA")]))
    ctx.rectangle(cx - r, cy - r, r * 2, r * 2); ctx.fill()
    ap.dr_variant(ctx, cx, cy + 165, 2.05, Tf, outfit="classic", mood="caring",
                  pose="heart", pose_l="rest", face=1, look=(0, 0), mouth=dr_mouth(Tf), bust=True)
    ctx.restore()


# ================================================================== S20: Brand CTA Outro
@film.scene(T[20].start, T[22].start, name="s20 brand cta", trans="fade", td=0.45)
def s20(ctx, t, S):
    Tf = S.T
    cl.clean_bg(ctx, "#0A1F31", "#143D4F")
    cl.botanic_ring(ctx, 540, 625, 430, t, CP["gold"], 0.14, petals=12)
    cl.dot_grid(ctx, t, CP["gold"], 0.06)
    cx, cy, r = 540, 625, 280
    kp = max(0.05, back_out(clamp(seg(t, 0.02, 0.45))))
    ctx.save()
    ctx.translate(cx, cy); ctx.scale(kp, kp)
    ctx.new_path(); ctx.arc(0, 0, r + 16, 0, TAU); stroke(ctx, CP["gold"], 4, 0.55)
    ctx.new_path(); ctx.arc(0, 0, r, 0, TAU); stroke(ctx, CP["gold"], 9)
    ctx.save()
    ctx.new_path(); ctx.arc(0, 0, r - 4, 0, TAU); ctx.clip()
    ctx.set_source(lin(0, -r, 0, r, [(0, "#EDF6F3"), (1, "#C9E0D9")]))
    ctx.rectangle(-r, -r, r * 2, r * 2); ctx.fill()
    ap.dr_variant(ctx, -20, 166, 1.56, Tf, outfit="classic", mood="happy",
                  pose="wave", pose_l="rest", face=1, look=(0, 0), mouth=dr_mouth(Tf), bust=True)
    ctx.restore()
    ctx.restore()

    text(ctx, "DR. S MAHA PATRA", 540, 1055, 82, CP["gold"], "display", align="center", bold=True, max_w=980, a=seg(t, 0.12, 0.45))
    text(ctx, "HOMEOPATHY  •  HEALTH TIPS", 540, 1112, 30, CP["cream"], "cond", align="center", bold=True, track=0.10, a=seg(t, 0.25, 0.55))

    cl.ui_pill(ctx, "LIKE", 240, 1255, 36, CP["bg_deep"], CP["ice"], seg(t, 0.6, 0.9), CP["ice"], icon_kind="heart")
    cl.ui_pill(ctx, "SHARE", 540, 1255, 36, CP["bg_deep"], CP["gold"], seg(t, 0.9, 1.2), CP["gold"], icon_kind="plus")
    cl.ui_pill(ctx, "FOLLOW", 840, 1255, 36, CP["bg_deep"], CP["mint"], seg(t, 0.3, 0.6), CP["mint"], icon_kind="check")
    cl.ui_pill(ctx, "PERSONAL CONSULTATION? DM KARO", 540, 1410, 34, CP["coral"], "#FFFFFF", seg(t, 1.4, 1.8), "#FFFFFF", icon_kind="chat", pad_x=38)


# ================================================================== S21: Clean Disclaimer Card
@film.scene(T[22].start, END, name="s21 disclaimer", trans="fade", td=0.5)
def s21(ctx, t, S):
    cl.clean_bg(ctx, "#0B2030", "#163B4D")
    cl.dot_grid(ctx, t, CP["ice"], 0.05)
    if cl.ui_card(ctx, 540, 940, 880, 790, seg(t, 0.05, 0.45), CP["paper"], CP["gold"], radius=36, stroke_lw=5):
        ell(ctx, 540, 685, 62, 62); fill(ctx, CP["teal"])
        text(ctx, "DR. S", 540, 697, 32, "#FFFFFF", "cond", align="center", bold=True, track=0.04)
        text(ctx, "SIRF JANKARI", 540, 830, 70, CP["ink"], "display", align="center", bold=True, max_w=760)
        ctx.move_to(350, 872); ctx.line_to(730, 872); stroke(ctx, CP["gold"], 4)
        lines = [
            "Yeh video sirf samanya",
            "jankari ke liye hai.",
            "Yeh medical salah nahi hai.",
            "Koi bhi dawa lene se pehle",
            "doctor se zaroor milein.",
        ]
        for i, ln in enumerate(lines):
            text(ctx, ln, 540, 944 + i * 54, 36, "#364550", "sans", align="center", max_w=760)
        cl.ui_pill(ctx, "EDUCATIONAL ONLY", 540, 1252, 28, P["navy_deep"], CP["gold"], 1.0, CP["gold"], pad_x=30)


# ================================================================== Audio Design
film.voice("voice.mp3")
film.bed("room", 0, T[2].start, 0.34)
film.bed("warm", T[2].start, T[5].start, 0.24)
film.bed("room", T[5].start, T[8].start, 0.26)
film.bed("drone", T[8].start, T[10].start, 0.24)
film.bed("warm", T[10].start, T[14].start, 0.24)
film.bed("room", T[14].start, T[18].start, 0.30)
film.bed("drone", T[18].start, T[19].start, 0.30)
film.bed("warm", T[19].start, END, 0.24)

for idx in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15, 16, 17, 18, 19, 20, 22):
    film.cue(T[idx].start - 0.04, "whoosh", gain=0.30)
film.cue(T[2].start + 0.2, "pop", gain=0.26)
film.cue(T[7].start + 0.2, "stamp", gain=0.32)
film.cue(T[8].start + 0.15, "impact", weight=0.45)
film.cue(T[10].start + 0.2, "chime", gain=0.30)
film.cue(T[18].start + 0.2, "stamp", gain=0.34)
film.cue(T[20].start + 0.3, "ding", gain=0.30)
film.cue(T[22].start + 0.3, "ding", gain=0.26)

if __name__ == "__main__":
    film.run()
