"""PCOS & Thyroid channel extension pack v2 (polished editorial 2D).

Upgrades from v1 QA:
- Proper tailored two-piece avatars with natural waist belts & visible arms/hands (no thigh belts or clipped wrists).
- Replaced male patient with cohesive female-focused cast (office woman, ethnic woman, casual athletic walker, older mother/family figure).
- Richly detailed environments: clinic with desk/curtains/clock, living room with botanical art/rug/pendant lamp,
  morning park with bench/bushes/birds, and cozy bedroom with grounded nightstand, lamp glow, face-down phone,
  moonlight beam, and a real sleeping woman breathing peacefully under the duvet.
"""
import math
from math import sin, cos, pi
import sys
from pathlib import Path

SKILL = Path(r"/home/lnp/PROJECTS/2d-animation")
sys.path.insert(0, str(SKILL / "scripts"))
from techcm import *
from techcm import clinic as cl

P = cl.PAL

CPAL = dict(
    bg_deep="#0A1F2E",
    bg_mid="#123A4E",
    bg_plum="#221730",
    bg_plum_m="#3A254B",
    teal="#19857F",
    teal_l="#4AC7BD",
    gold="#E8B954",
    coral="#E86A5A",
    rose="#E6889A",
    sage="#79C79B",
    ice="#9FD4EC",
    cream="#FAF6EE",
    ink="#25313A",
    paper="#FBF8F1",
    mint="#5FD4A6",
    lavender="#B29CE8",
)


# ================================================================== Doctor Outfit Variants
DOCTOR_OUTFITS = {
    "classic": dict(coat="#FFFFFF", shade="#DCEBF5", shirt="#C2E6F7", tie="#3A5F7D", trousers="#25323E", outline="#8C8580", steth=True),
    "teal_coat": dict(coat="#FFFFFF", shade="#D4EDE9", shirt="#1E8A82", tie="#E8B954", trousers="#1F2D3A", outline="#768582", steth=True),
    "sage_scrubs": dict(coat="#2F8E84", shade="#206B63", shirt="#EBF7F5", tie="#1A4E48", trousers="#1F5E59", outline="#1B4642", steth=True),
    "plum_blazer": dict(coat="#5B395E", shade="#442947", shirt="#F5E6D8", tie="#E8B954", trousers="#262938", outline="#38223A", steth=False),
}


def dr_variant(ctx, x, y, s=1.0, t=0.0, outfit="classic", mood="happy",
               pose="explain", pose_l="rest", face=1, look=(0, 0), mouth=0.0,
               bust=False, bindi=False, glasses=False):
    """Dr. S Maha Patra with switchable outfits while preserving exact head + lip-sync."""
    if outfit == "classic":
        cl.dr_mahapatra(ctx, x, y, s, t, mood=mood, pose=pose, pose_l=pose_l,
                        face=face, look=look, mouth=mouth, bust=bust, bindi=bindi, glasses=glasses)
        return
    cfg = DOCTOR_OUTFITS.get(outfit, DOCTOR_OUTFITS["teal_coat"])
    ink_coat = cfg["outline"]
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s * face, s)

    if bust:
        ctx.translate(0, 468)
    else:
        ell(ctx, 0, 4, 86, 14); fill(ctx, "#000000", 0.16)

    br = 1.2 * sin(t * 1.8)

    if not bust:
        for sx, fx in ((-28, -32), (28, 32)):
            ctx.move_to(sx, -196); ctx.line_to(fx, -22); stroke(ctx, P["ink"], 42)
            ctx.move_to(sx, -196); ctx.line_to(fx, -22); stroke(ctx, cfg["trousers"], 34)
            ell(ctx, fx + 9, -12, 32, 13); fill(ctx, "#1B242E", keep=True); stroke(ctx, P["ink"], 3.5)

    ctx.save()
    ctx.translate(0, br)

    def _arm_var(S, T, bend, p_mode):
        E, Hd = cl._ik2(S, T, 78, 76, bend)
        for a, b in ((S, E), (E, Hd)):
            ctx.move_to(*a); ctx.line_to(*b); stroke(ctx, ink_coat, 40)
        for a, b in ((S, E), (E, Hd)):
            ctx.move_to(*a); ctx.line_to(*b); stroke(ctx, cfg["coat"], 33)
        ctx.move_to(E[0], E[1] + 5); ctx.line_to(Hd[0], Hd[1] + 5); stroke(ctx, cfg["shade"], 9, 0.55)
        ang = math.atan2(Hd[1] - E[1], Hd[0] - E[0])
        hmode = "point" if p_mode == "explain" else ("wave" if p_mode == "wave" else "open")
        cl._graceful_hand(ctx, Hd[0], Hd[1], ang, hmode, 1.0)

    l_bend = -1 if pose_l in ("explain", "rest") else 1
    _arm_var((-78, -464), cl._dr_pose_target(pose_l, -1, t), l_bend, pose_l)

    coat_pts = [
        (-84, -474), (-52, -490), (0, -494), (52, -490), (84, -474),
        (78, -365), (96, -172), (22, -162), (0, -168), (-22, -162), (-96, -172), (-78, -365),
    ]
    poly(ctx, spline_pts(coat_pts, 8, True)); fill(ctx, cfg["coat"])
    ctx.save()
    poly(ctx, spline_pts(coat_pts, 8, True)); ctx.clip()
    ctx.set_source(lin(-100, 0, 100, 0, [(0, cfg["shade"], 0.65), (0.35, cfg["coat"], 0), (0.75, cfg["coat"], 0), (1, cfg["shade"], 0.50)]))
    ctx.rectangle(-120, -510, 240, 360); ctx.fill()
    ctx.restore()
    poly(ctx, spline_pts(coat_pts, 8, True)); stroke(ctx, ink_coat, 3.8)

    if outfit == "sage_scrubs":
        poly(ctx, [(-34, -492), (34, -492), (0, -408)]); fill(ctx, cfg["shirt"], keep=True); stroke(ctx, ink_coat, 2.8)
        rrect(ctx, 26, -388, 34, 46, 5); fill(ctx, "#FFFFFF", keep=True); stroke(ctx, "#1B4642", 2.2)
        rrect(ctx, 32, -378, 22, 14, 3); fill(ctx, CPAL["gold"])
        ctx.move_to(32, -354); ctx.line_to(54, -354); stroke(ctx, "#667A78", 2.4)
    else:
        poly(ctx, [(-38, -492), (38, -492), (0, -342)]); fill(ctx, cfg["shirt"], keep=True); stroke(ctx, ink_coat, 2.6)
        lap_l = [(-38, -492), (-68, -452), (-40, -424), (-52, -406), (-2, -342)]
        lap_r = [(38, -492), (68, -452), (40, -424), (52, -406), (2, -342)]
        for lp in (lap_l, lap_r):
            poly(ctx, lp, False); stroke(ctx, ink_coat, 3.6)
        ctx.move_to(0, -342); ctx.line_to(0, -168); stroke(ctx, ink_coat, 2.6, 0.7)
        for by in (-314, -258):
            ell(ctx, 9, by, 4.6, 4.6); fill(ctx, CPAL["gold"] if outfit == "plum_blazer" else "#B6B0AC", keep=True); stroke(ctx, ink_coat, 1.8)
        if outfit == "teal_coat":
            ctx.move_to(-18, -482); ctx.curve_to(-10, -452, 10, -452, 18, -482); stroke(ctx, CPAL["gold"], 2.0)
            ell(ctx, 0, -448, 5, 5); fill(ctx, CPAL["gold"])

    if cfg["steth"]:
        for sgn in (-1, 1):
            ctx.move_to(sgn * 56, -482)
            ctx.curve_to(sgn * 74, -442, sgn * 56, -392, sgn * 44, -366)
            stroke(ctx, "#232830", 8.0)
            rrect(ctx, sgn * 48 - 4, -368, 8, 22, 3); fill(ctx, "#C9D3DC", keep=True); stroke(ctx, "#52606C", 1.8)

    rrect(ctx, -20, -508, 40, 34, 10); fill(ctx, "#F3CEB9")
    ctx.move_to(-20, -506); ctx.line_to(-20, -482); stroke(ctx, "#825447", 2.6)
    ctx.move_to(20, -506); ctx.line_to(20, -482); stroke(ctx, "#825447", 2.6)

    cl._dr_head(ctx, t, mood=mood, mouth=mouth, look=look, bindi=bindi, glasses=glasses)

    r_bend = -1 if pose == "heart" else 1
    _arm_var((78, -464), cl._dr_pose_target(pose, 1, t), r_bend, pose)

    if pose == "clipboard" or pose_l == "clipboard":
        ctx.save()
        ctx.translate(-52, -334)
        ctx.rotate(-0.10)
        rrect(ctx, -40, -52, 80, 104, 10); fill(ctx, "#5E93B8", keep=True); stroke(ctx, "#3A5F7A", 3.2)
        rrect(ctx, -31, -40, 62, 82, 5); fill(ctx, "#F4FAFE")
        rrect(ctx, -18, -58, 36, 14, 5); fill(ctx, "#B8CAD8", keep=True); stroke(ctx, "#526675", 2.2)
        for ly in (-22, -6, 10, 26):
            ctx.move_to(-20, ly); ctx.line_to(20 if ly < 26 else 8, ly); stroke(ctx, "#8FB8D4", 3.0)
        ctx.restore()

    ctx.restore()
    ctx.restore()


# ================================================================== Shared Female Face & Limbs Helper
def _draw_arm(ctx, S, E, Hd, color, skin, ink, lw=28, hand_r=11):
    for a, b in ((S, E), (E, Hd)):
        ctx.move_to(*a); ctx.line_to(*b); stroke(ctx, ink, lw + 6)
    for a, b in ((S, E), (E, Hd)):
        ctx.move_to(*a); ctx.line_to(*b); stroke(ctx, color, lw)
    ell(ctx, Hd[0], Hd[1], hand_r, hand_r * 0.85); fill(ctx, skin, keep=True); stroke(ctx, ink, 2.4)


def _female_face(ctx, skin, hair_d, out_c, t, seed=0.0, mood="worried", glasses=False, bindi=False, grey_hair=False):
    ph = (t + seed) % 4.3
    bt = 0.08 if ph < 0.12 else 1.0
    for sgn in (-1, 1):
        ell(ctx, sgn * 48, 10, 10, 13); fill(ctx, skin, keep=True); stroke(ctx, out_c, 2.4)
    fp = [
        (-49, -22), (-45, -50), (0, -61), (45, -50), (49, -22),
        (47, 14), (35, 38), (13, 52), (0, 55), (-13, 52), (-35, 38), (-47, 14),
    ]
    poly(ctx, spline_pts(fp, 12, True)); fill(ctx, skin, keep=True); stroke(ctx, out_c, 2.8)
    for sgn in (-1, 1):
        ell(ctx, sgn * 27, 20, 11, 6); fill(ctx, "#EFA79B", 0.25)
    ctx.move_to(0, 12); ctx.curve_to(2.5, 19, 2.5, 22, -1.5, 23); stroke(ctx, out_c, 2.1, 0.65)
    for sgn in (-1, 1):
        ex = sgn * 19.5
        ey = 1.5
        if bt > 0.3:
            ctx.new_path()
            ctx.move_to(ex - 12.5, ey + 2)
            ctx.curve_to(ex - 5, ey - 9.5, ex + 5, ey - 9.5, ex + 12.5, ey + 2)
            ctx.curve_to(ex + 5, ey + 8.5, ex - 5, ey + 8.5, ex - 12.5, ey + 2)
            ctx.close_path(); fill(ctx, "#FFFFFF")
            ell(ctx, ex, ey + 1, 7.6, 7.8); fill(ctx, "#331F18")
            ell(ctx, ex, ey + 1, 3.6, 3.6); fill(ctx, "#140B08")
            ell(ctx, ex - 2.4, ey - 1.6, 2.1, 2.1); fill(ctx, "#FFFFFF")
            ctx.new_path()
            ctx.move_to(ex - 13.5, ey + 1)
            ctx.curve_to(ex - 5, ey - 10.5, ex + 5, ey - 10.5, ex + 13.5, ey + 0.5)
            stroke(ctx, "#261611", 3.4)
        else:
            ctx.move_to(ex - 11, ey + 2); ctx.curve_to(ex - 4, ey + 6, ex + 4, ey + 6, ex + 11, ey + 2)
            stroke(ctx, "#261611", 3.0)
        if glasses:
            rrect(ctx, ex - 17, ey - 11, 34, 24, 7); stroke(ctx, "#4A3A35", 2.8)
    if glasses:
        ctx.move_to(-2.5, 1); ctx.line_to(2.5, 1); stroke(ctx, "#4A3A35", 2.8)
    if bindi:
        ell(ctx, 0, -18, 3.5, 3.5); fill(ctx, "#B83A3A")
    bc = "#6C6A6E" if grey_hair else hair_d
    if mood in ("worried", "tired"):
        ctx.move_to(-31, -15); ctx.curve_to(-21, -20, -12, -19, -7, -14); stroke(ctx, bc, 3.0)
        ctx.move_to(31, -15); ctx.curve_to(21, -20, 12, -19, 7, -14); stroke(ctx, bc, 3.0)
        ctx.move_to(-10, 40); ctx.curve_to(-3, 34, 3, 34, 10, 40); stroke(ctx, "#BD6662", 3.0)
    elif mood == "skeptical":
        ctx.move_to(-31, -19); ctx.curve_to(-21, -24, -12, -22, -7, -18); stroke(ctx, bc, 3.0)
        ctx.move_to(31, -15); ctx.curve_to(21, -16, 12, -15, 7, -15); stroke(ctx, bc, 3.0)
        ctx.move_to(-10, 38); ctx.curve_to(-2, 36, 4, 35, 10, 37); stroke(ctx, "#BD6662", 3.0)
    else:
        ctx.move_to(-31, -18); ctx.curve_to(-21, -24, -12, -23, -7, -18); stroke(ctx, bc, 3.0)
        ctx.move_to(31, -18); ctx.curve_to(21, -24, 12, -23, 7, -18); stroke(ctx, bc, 3.0)
        ctx.move_to(-12, 35); ctx.curve_to(-4, 44, 4, 44, 12, 35); stroke(ctx, "#BD6662", 3.2)


# ================================================================== Cohesive Female Patient Cast
def patient_office_woman(ctx, x, y, s=1.0, t=0.0, mood="worried", pose="report",
                         face=-1, blazer="#2A6577", top="#F6ECE1", pants="#242C37",
                         skin="#F4D0B8", sit=False):
    """Young Indian woman — crisp tailored waist-length blazer + high-waist trousers + visible arms."""
    ink = P["ink"]
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s * face, s)

    if not sit:
        ell(ctx, 0, 4, 72, 12); fill(ctx, "#000000", 0.15)
        # tailored trousers start cleanly from natural waist/hip (-248) down to flats!
        poly(ctx, [(-54, -248), (54, -248), (44, -22), (8, -22), (0, -185), (-8, -22), (-44, -22)])
        fill(ctx, pants, keep=True); stroke(ctx, ink, 3.4)
        for fx in (-26, 26):
            ell(ctx, fx + 8, -11, 25, 11); fill(ctx, "#2C2522", keep=True); stroke(ctx, ink, 3.0)
        dy = 0
    else:
        dy = 34
        ell(ctx, 0, 4, 62, 10); fill(ctx, "#000000", 0.14)
        # seated legs neatly dropping straight down from cushion height (-148)
        for sx, fx in ((-22, -22), (22, 22)):
            rrect(ctx, sx - 16, -158, 32, 140, 10); fill(ctx, pants, keep=True); stroke(ctx, ink, 3.2)
            ell(ctx, fx + 8, -11, 23, 10); fill(ctx, "#2C2522", keep=True); stroke(ctx, ink, 2.8)

    br = 1.4 * sin(t * 2.0)
    ctx.save()
    ctx.translate(0, dy + br)

    # back arm drawn cleanly outside torso
    _draw_arm(ctx, (-56, -424), (-84, -342), (-68, -264), blazer, skin, ink, lw=24, hand_r=10)

    # waist-length tailored blazer (stops neatly at -238 — natural waist!)
    ctx.new_path()
    ctx.move_to(-60, -432)
    ctx.curve_to(-52, -456, -24, -462, 0, -462)
    ctx.curve_to(24, -462, 52, -456, 60, -432)
    ctx.line_to(56, -238)
    ctx.line_to(-56, -238)
    ctx.close_path()
    fill(ctx, blazer, keep=True); stroke(ctx, ink, 3.4)
    # crisp cream blouse V-neck
    poly(ctx, [(-26, -460), (26, -460), (0, -346)]); fill(ctx, top, keep=True); stroke(ctx, ink, 2.4)
    # notched lapels
    for sgn in (-1, 1):
        poly(ctx, [(sgn * 26, -460), (sgn * 48, -422), (sgn * 26, -396), (0, -346)], False)
        stroke(ctx, "#162A33", 2.6)
    # NATURAL WAIST BELT (sits properly at hip/waist -250!)
    rrect(ctx, -56, -256, 112, 16, 4); fill(ctx, "#1B222C", keep=True); stroke(ctx, ink, 2.0)
    rrect(ctx, -10, -258, 20, 20, 4); fill(ctx, CPAL["gold"], keep=True); stroke(ctx, "#7D5E22", 1.8)

    # neck + head
    rrect(ctx, -17, -478, 34, 24, 9); fill(ctx, skin)
    ctx.save()
    ctx.translate(0, -526)
    pony = [(-44, -22), (-76, -8), (-88, 28), (-68, 52), (-52, 26), (-42, 4)]
    poly(ctx, spline_pts(pony, 8, True)); fill(ctx, "#2C1D1A", keep=True); stroke(ctx, "#1B110F", 2.8)
    _female_face(ctx, skin, "#2C1D1A", "#6D4A3B", t, seed=1.1, mood=mood)
    h_top = [(-50, 2), (-56, -34), (-34, -72), (6, -80), (44, -64), (54, -28), (48, 0),
             (38, -28), (12, -52), (-22, -44), (-44, -18)]
    poly(ctx, spline_pts(h_top, 10, True)); fill(ctx, "#2C1D1A", keep=True); stroke(ctx, "#1B110F", 2.4)
    ctx.restore()

    # front arm clearly visible
    if pose == "report":
        _draw_arm(ctx, (56, -424), (92, -356), (62, -322), blazer, skin, ink, lw=24, hand_r=10)
        ctx.save()
        ctx.translate(82, -298); ctx.rotate(0.14)
        rrect(ctx, -34, -44, 68, 88, 6); fill(ctx, "#FFFFFF", keep=True); stroke(ctx, ink, 2.6)
        rrect(ctx, -26, -36, 52, 16, 3); fill(ctx, CPAL["coral"])
        for ly in (-8, 8, 22):
            ctx.move_to(-22, ly); ctx.line_to(22, ly); stroke(ctx, "#8FA0AA", 3.0)
        ctx.restore()
        ell(ctx, 60, -322, 11, 9); fill(ctx, skin, keep=True); stroke(ctx, ink, 2.2)
    elif pose == "headache":
        _draw_arm(ctx, (56, -424), (96, -412), (42, -524), blazer, skin, ink, lw=24, hand_r=10)
    else:
        _draw_arm(ctx, (56, -424), (84, -342), (44, -296), blazer, skin, ink, lw=24, hand_r=10)

    ctx.restore()
    ctx.restore()


def patient_walker_woman(ctx, x, y, s=1.0, t=0.0, top="#E57363", pants="#223548", skin="#F2CAAE"):
    """Athletic morning-walker woman in sporty jacket + joggers + white sneakers (dynamic stride!)."""
    ink = P["ink"]
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)

    phase = t * 5.8
    sw_leg = 28 * sin(phase)
    bob = -6 * abs(sin(phase))
    ell(ctx, 0, 5, 76, 13); fill(ctx, "#000000", 0.16)

    # back leg + sneaker
    ctx.move_to(-16, -242 + bob); ctx.line_to(-22 - sw_leg, -26); stroke(ctx, ink, 38)
    ctx.move_to(-16, -242 + bob); ctx.line_to(-22 - sw_leg, -26); stroke(ctx, "#1B2A3A", 30)
    rrect(ctx, -40 - sw_leg, -24, 52, 20, 9); fill(ctx, "#FFFFFF", keep=True); stroke(ctx, ink, 2.8)
    # front leg + sneaker
    ctx.move_to(16, -242 + bob); ctx.line_to(22 + sw_leg, -26); stroke(ctx, ink, 38)
    ctx.move_to(16, -242 + bob); ctx.line_to(22 + sw_leg, -26); stroke(ctx, pants, 30)
    rrect(ctx, 6 + sw_leg, -24, 52, 20, 9); fill(ctx, "#FFFFFF", keep=True); stroke(ctx, ink, 2.8)

    ctx.save()
    ctx.translate(0, bob)
    # back swinging arm
    sw_arm = 24 * sin(phase)
    _draw_arm(ctx, (-50, -424), (-64 - sw_arm * 0.5, -342), (-54 - sw_arm, -276), "#C85A4B", skin, ink, lw=24, hand_r=10)
    # sporty zip jacket stopping cleanly at hip (-236)
    ctx.new_path()
    ctx.move_to(-56, -430)
    ctx.curve_to(-46, -456, -22, -460, 0, -460)
    ctx.curve_to(22, -460, 46, -456, 56, -430)
    ctx.line_to(52, -236); ctx.line_to(-52, -236); ctx.close_path()
    fill(ctx, top, keep=True); stroke(ctx, ink, 3.4)
    # white center stripe/tee zipper
    rrect(ctx, -10, -458, 20, 222, 4); fill(ctx, "#FFFFFF", 0.90)
    ctx.move_to(0, -458); ctx.line_to(0, -238); stroke(ctx, "#8EA0AB", 2.0)

    rrect(ctx, -17, -478, 34, 24, 9); fill(ctx, skin)
    ctx.save()
    ctx.translate(0, -526)
    pony = [(-44, -22), (-82, -14), (-96, 18 + 6 * sin(phase)), (-72, 42 + 6 * sin(phase)), (-52, 20), (-42, 4)]
    poly(ctx, spline_pts(pony, 8, True)); fill(ctx, "#2C1D1A", keep=True); stroke(ctx, "#1B110F", 2.8)
    _female_face(ctx, skin, "#2C1D1A", "#6D4A3B", t, seed=0.4, mood="happy")
    h_top = [(-50, 2), (-56, -34), (-34, -72), (6, -80), (44, -64), (54, -28), (48, 0),
             (38, -28), (12, -52), (-22, -44), (-44, -18)]
    poly(ctx, spline_pts(h_top, 10, True)); fill(ctx, "#2C1D1A", keep=True); stroke(ctx, "#1B110F", 2.4)
    ctx.restore()

    # front swinging arm
    _draw_arm(ctx, (50, -424), (66 + sw_arm * 0.6, -342), (76 + sw_arm, -286), top, skin, ink, lw=24, hand_r=10)
    ctx.restore()
    ctx.restore()


def patient_ethnic_woman(ctx, x, y, s=1.0, t=0.0, mood="tired", pose="rest",
                         face=1, kurta="#3C8E82", dupatta="#F5D799", pants="#FAF3E6",
                         skin="#F2C8AE", sit=False, glasses=False, grey_hair=False):
    """Indian woman in ethnic salwar-kurta + dupatta + neat low bun (visible arms & seated support)."""
    ink = P["ink"]
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s * face, s)

    if not sit:
        ell(ctx, 0, 4, 70, 12); fill(ctx, "#000000", 0.15)
        for sx, fx in ((-22, -24), (22, 24)):
            ctx.move_to(sx, -168); ctx.line_to(fx, -18); stroke(ctx, ink, 34)
            ctx.move_to(sx, -168); ctx.line_to(fx, -18); stroke(ctx, pants, 26)
            ell(ctx, fx + 8, -10, 26, 11); fill(ctx, "#5E3F32", keep=True); stroke(ctx, ink, 3.0)
        dy = 0
    else:
        dy = 34
        ell(ctx, 0, 4, 60, 10); fill(ctx, "#000000", 0.15)
        for sx, fx in ((-22, -22), (22, 22)):
            rrect(ctx, sx - 15, -158, 30, 140, 10); fill(ctx, pants, keep=True); stroke(ctx, ink, 3.0)
            ell(ctx, fx + 8, -10, 23, 10); fill(ctx, "#5E3F32", keep=True); stroke(ctx, ink, 2.8)

    br = 1.4 * sin(t * 2.0 + 0.6)
    ctx.save()
    ctx.translate(0, dy + br)

    # back arm cleanly visible outside kurta
    _draw_arm(ctx, (-58, -424), (-86, -342), (-68, -262), kurta, skin, ink, lw=24, hand_r=10)

    # crisp flared kurta silhouette (clean flat bottom hem, not a rounded egg!)
    ctx.new_path()
    ctx.move_to(-60, -432)
    ctx.curve_to(-48, -456, -24, -464, 0, -464)
    ctx.curve_to(24, -464, 48, -456, 60, -432)
    ctx.line_to(82, -162)
    ctx.line_to(-82, -162)
    ctx.close_path()
    fill(ctx, kurta, keep=True); stroke(ctx, ink, 3.4)
    # neckline embroidery hint
    ctx.move_to(-22, -462); ctx.curve_to(-10, -436, 10, -436, 22, -462); stroke(ctx, dupatta, 3.5)
    # diagonal dupatta
    ctx.move_to(-46, -456); ctx.curve_to(-6, -402, 34, -356, 62, -278); stroke(ctx, dupatta, 26, 0.94)
    ctx.move_to(-46, -456); ctx.curve_to(-6, -402, 34, -356, 62, -278); stroke(ctx, "#C7A35D", 2.8, 0.85)

    rrect(ctx, -17, -478, 34, 24, 9); fill(ctx, skin)
    ctx.save()
    ctx.translate(0, -526)
    hc = "#4B494E" if grey_hair else "#2E1C18"
    ell(ctx, -38, 12, 22, 20); fill(ctx, hc, keep=True); stroke(ctx, "#1B110F", 2.6)
    _female_face(ctx, skin, hc, "#6D4A3B", t, seed=2.4, mood=mood, glasses=glasses, bindi=True, grey_hair=grey_hair)
    h_top = [(-50, 4), (-56, -34), (-34, -72), (4, -80), (42, -64), (54, -28), (48, 4),
             (36, -24), (0, -52), (-36, -24)]
    poly(ctx, spline_pts(h_top, 10, True)); fill(ctx, hc, keep=True); stroke(ctx, "#1B110F", 2.4)
    ctx.restore()

    if pose == "breathe":
        _draw_arm(ctx, (58, -424), (92, -366), (40, -378), kurta, skin, ink, lw=24, hand_r=10)
    elif pose == "explain":
        _draw_arm(ctx, (58, -424), (96, -384), (118, -424), kurta, skin, ink, lw=24, hand_r=10)
    elif pose == "pills":
        _draw_arm(ctx, (58, -424), (96, -356), (62, -322), kurta, skin, ink, lw=24, hand_r=10)
        # tiny white pill blister pack held in hand
        ctx.save(); ctx.translate(82, -304); ctx.rotate(-0.18)
        rrect(ctx, -28, -36, 56, 72, 8); fill(ctx, "#EAF2F6", keep=True); stroke(ctx, ink, 2.4)
        for ry in (-16, 12):
            for rx in (-12, 12):
                ell(ctx, rx, ry, 8, 6); fill(ctx, CPAL["coral"])
        ctx.restore()
        ell(ctx, 60, -322, 10, 9); fill(ctx, skin, keep=True); stroke(ctx, ink, 2.2)
    else:
        _draw_arm(ctx, (58, -424), (86, -342), (48, -296), kurta, skin, ink, lw=24, hand_r=10)

    ctx.restore()
    ctx.restore()


# ================================================================== Enriched Environments
def modern_clinic_desk(ctx, t, floor_y=1540):
    ink = P["ink"]
    ctx.set_source(lin(0, 0, 0, floor_y, [(0, "#F4F9F7"), (0.55, "#E0EEEB"), (1, "#CCE0DC")]))
    ctx.rectangle(0, 0, 1080, floor_y); ctx.fill()
    ctx.set_source_rgb(*rgb("#D5E7E3"))
    ctx.rectangle(0, floor_y - 340, 1080, 340); ctx.fill()
    ctx.move_to(0, floor_y - 340); ctx.line_to(1080, floor_y - 340); stroke(ctx, "#8FB0AB", 4)
    ctx.set_source(lin(0, floor_y, 0, 1920, [(0, "#C99F76"), (1, "#9B6E4A")]))
    ctx.rectangle(0, floor_y, 1080, 1920 - floor_y); ctx.fill()
    ctx.move_to(0, floor_y); ctx.line_to(1080, floor_y); stroke(ctx, "#6F4E35", 5)

    # framed thyroid/hormone chart
    rrect(ctx, 76, 560, 270, 310, 14); fill(ctx, "#FFFFFF", keep=True); stroke(ctx, "#2E4A50", 6)
    rrect(ctx, 98, 582, 226, 220, 8); fill(ctx, "#EAF6F4")
    ell(ctx, 186, 688, 28, 42); fill(ctx, CPAL["teal_l"], 0.7)
    ell(ctx, 236, 688, 28, 42); fill(ctx, CPAL["teal_l"], 0.7)
    rrect(ctx, 203, 668, 16, 42, 6); fill(ctx, CPAL["teal"])
    text(ctx, "HORMONE CHART", 211, 842, 20, "#2E4A50", "cond", align="center", bold=True, track=0.06)

    # subtle wall clock centered in upper wall
    ell(ctx, 520, 625, 48, 48); fill(ctx, "#FFFFFF", keep=True); stroke(ctx, "#4A6D75", 5)
    ctx.move_to(520, 625); ctx.line_to(520, 594); stroke(ctx, "#2E4A50", 4)
    ctx.move_to(520, 625); ctx.line_to(546, 636); stroke(ctx, CPAL["teal"], 3.5)
    ell(ctx, 520, 625, 5, 5); fill(ctx, CPAL["coral"])

    # daylight window with sheer curtains
    rrect(ctx, 710, 520, 290, 410, 16); fill(ctx, "#DCEFF8", keep=True); stroke(ctx, "#527885", 8)
    ctx.move_to(855, 520); ctx.line_to(855, 930); stroke(ctx, "#FFFFFF", 10)
    ctx.move_to(710, 720); ctx.line_to(1000, 720); stroke(ctx, "#FFFFFF", 10)
    for cx_cur in (712, 954):
        rrect(ctx, cx_cur, 522, 44, 406, 6); fill(ctx, "#F5FBF9", 0.72)

    # sleek small clinic cabinet + homeopathy bottles in center background
    rrect(ctx, 430, floor_y - 165, 220, 165, 10); fill(ctx, "#EBF4F2", keep=True); stroke(ctx, "#7DA29E", 3.5)
    rrect(ctx, 418, floor_y - 178, 244, 18, 6); fill(ctx, "#B68C64", keep=True); stroke(ctx, "#6F4E35", 3)
    for bx, col in ((472, "#C47D3B"), (516, "#2F8E84"), (562, "#C47D3B")):
        rrect(ctx, bx, floor_y - 222, 28, 44, 6); fill(ctx, col, keep=True); stroke(ctx, "#3A312E", 2.2)
        rrect(ctx, bx + 4, floor_y - 232, 20, 12, 3); fill(ctx, "#FFFFFF", keep=True); stroke(ctx, "#3A312E", 1.8)

    # potted indoor plant kept cleanly left of doctor feet
    rrect(ctx, 56, floor_y - 102, 74, 102, 14); fill(ctx, "#C87D55", keep=True); stroke(ctx, ink, 3.5)
    for ang, dx in ((-0.45, -20), (0.0, 0), (0.42, 22)):
        ctx.save(); ctx.translate(93 + dx, floor_y - 102); ctx.rotate(ang + 0.04 * sin(t * 1.4 + dx))
        ell(ctx, 0, -50, 18, 48); fill(ctx, "#4A9E7D", keep=True); stroke(ctx, "#2B664F", 2.5)
        ctx.restore()

    ell(ctx, 540, floor_y + 115, 390, 58); fill(ctx, "#1B5E63", 0.25); stroke(ctx, "#1B5E63", 3.5, 0.35)


def home_living_sofa(ctx, t, floor_y=1470):
    ink = P["ink"]
    ctx.set_source(lin(0, 0, 0, floor_y, [(0, "#FDF5E8"), (1, "#EEDFC8")]))
    ctx.rectangle(0, 0, 1080, floor_y); ctx.fill()
    ctx.set_source(lin(0, floor_y, 0, 1920, [(0, "#C7986E"), (1, "#9B6D48")]))
    ctx.rectangle(0, floor_y, 1080, 1920 - floor_y); ctx.fill()
    ctx.move_to(0, floor_y); ctx.line_to(1080, floor_y); stroke(ctx, "#6F4E35", 5)

    # cozy botanical wall frames (richer than plain dots)
    rrect(ctx, 120, 580, 220, 260, 12); fill(ctx, "#FFFDF9", keep=True); stroke(ctx, "#8A6D4E", 6)
    ctx.move_to(230, 800); ctx.curve_to(220, 730, 240, 675, 228, 625); stroke(ctx, "#4A8A68", 4)
    for lx, ly, ang in ((204, 725, -0.7), (254, 700, 0.7), (208, 668, -0.6), (252, 650, 0.6)):
        ctx.save(); ctx.translate(lx, ly); ctx.rotate(ang); ell(ctx, 0, 0, 22, 10); fill(ctx, "#6AB58B"); ctx.restore()
    rrect(ctx, 730, 610, 230, 220, 12); fill(ctx, "#FFFDF9", keep=True); stroke(ctx, "#8A6D4E", 6)
    ell(ctx, 845, 720, 58, 58); fill(ctx, CPAL["teal_l"], 0.35)
    ell(ctx, 845, 720, 34, 34); fill(ctx, CPAL["gold"], 0.55)

    # wall shelf with small potted plant
    rrect(ctx, 430, 720, 220, 16, 6); fill(ctx, "#8F6543", keep=True); stroke(ctx, "#5E4029", 2.5)
    rrect(ctx, 498, 674, 48, 46, 8); fill(ctx, "#D17E5D", keep=True); stroke(ctx, "#5E4029", 2.5)
    ell(ctx, 522, 656, 26, 20); fill(ctx, "#4FA378")

    # woven rug beneath sofa
    ell(ctx, 540, floor_y + 88, 430, 54); fill(ctx, "#D9C3A3", 0.65); stroke(ctx, "#B6936B", 3.5, 0.5)

    # teal sofa with grounded wooden legs
    for lx in (210, 870):
        rrect(ctx, lx - 10, floor_y - 38, 20, 40, 4); fill(ctx, "#6E4B32", keep=True); stroke(ctx, ink, 2.5)
    rrect(ctx, 200, floor_y - 245, 680, 165, 34); fill(ctx, "#2C6D73", keep=True); stroke(ctx, ink, 4)
    rrect(ctx, 176, floor_y - 140, 728, 108, 22); fill(ctx, "#358087", keep=True); stroke(ctx, ink, 4)
    rrect(ctx, 176, floor_y - 185, 54, 154, 18); fill(ctx, "#245C61", keep=True); stroke(ctx, ink, 4)
    rrect(ctx, 850, floor_y - 185, 54, 154, 18); fill(ctx, "#245C61", keep=True); stroke(ctx, ink, 4)
    rrect(ctx, 240, floor_y - 210, 110, 96, 18); fill(ctx, CPAL["gold"], keep=True); stroke(ctx, ink, 3)
    rrect(ctx, 730, floor_y - 210, 110, 96, 18); fill(ctx, CPAL["coral"], keep=True); stroke(ctx, ink, 3)


def park_morning_walk(ctx, t, floor_y=1470):
    ctx.set_source(lin(0, 0, 0, floor_y, [(0, "#B8ECFA"), (0.55, "#E2F7F3"), (1, "#FFF2CE")]))
    ctx.rectangle(0, 0, 1080, floor_y); ctx.fill()
    ell(ctx, 845, 610, 125, 125); fill(ctx, "#FFE38C", 0.35)
    ell(ctx, 845, 610, 68, 68); fill(ctx, "#FFD358", 0.88)
    # drifting clouds + tiny birds
    for i, (cx0, cy0, sc) in enumerate([(180, 560, 1.0), (540, 640, 0.8)]):
        cx = (cx0 + t * (16 + i * 6)) % 1280 - 100
        ell(ctx, cx, cy0, 90 * sc, 34 * sc); fill(ctx, "#FFFFFF", 0.82)
        ell(ctx, cx - 32 * sc, cy0 - 16 * sc, 52 * sc, 28 * sc); fill(ctx, "#FFFFFF", 0.82)
    for i, (bx, by) in enumerate([(340, 740), (390, 710), (680, 780)]):
        fl = 6 * sin(t * 5.0 + i * 1.4)
        ctx.move_to(bx - 14, by + fl); ctx.curve_to(bx - 6, by - 8, bx - 2, by - 4, bx, by)
        ctx.curve_to(bx + 2, by - 4, bx + 6, by - 8, bx + 14, by + fl)
        stroke(ctx, "#4A6D75", 2.8)
    # distant rolling hills + flowering bushes
    ctx.move_to(0, floor_y - 110)
    ctx.curve_to(320, floor_y - 270, 720, floor_y - 80, 1080, floor_y - 180)
    ctx.line_to(1080, floor_y); ctx.line_to(0, floor_y); ctx.close_path()
    fill(ctx, "#66B882")
    for tx, sc in ((170, 1.0), (915, 0.92)):
        sw = 6 * sin(t * 1.1 + tx * 0.01)
        rrect(ctx, tx - 18 * sc, floor_y - 260 * sc, 36 * sc, 260 * sc, 8); fill(ctx, "#7A5236")
        ell(ctx, tx + sw, floor_y - 310 * sc, 96 * sc, 88 * sc); fill(ctx, "#3A8F63")
        ell(ctx, tx - 38 * sc + sw, floor_y - 275 * sc, 64 * sc, 58 * sc); fill(ctx, "#4EA877")
        ell(ctx, tx + 38 * sc + sw, floor_y - 280 * sc, 62 * sc, 54 * sc); fill(ctx, "#2F7A52")
    # wooden park bench in mid-ground
    rrect(ctx, 560, floor_y - 98, 210, 18, 5); fill(ctx, "#9C6B43", keep=True); stroke(ctx, "#5A3A20", 2.5)
    rrect(ctx, 560, floor_y - 68, 210, 16, 5); fill(ctx, "#8A5B36", keep=True); stroke(ctx, "#5A3A20", 2.5)
    for blx in (582, 742):
        rrect(ctx, blx, floor_y - 54, 12, 34, 3); fill(ctx, "#3C4852")
    # bushes with tiny coral blossoms
    for bx in (90, 340, 810, 995):
        ell(ctx, bx, floor_y - 34, 48, 28); fill(ctx, "#3E9968")
        ell(ctx, bx - 14, floor_y - 42, 6, 6); fill(ctx, "#F6C86E")
        ell(ctx, bx + 16, floor_y - 34, 5, 5); fill(ctx, "#F29C8E")
    # crisp sunlit walking track with center dashes
    ctx.set_source(lin(0, floor_y - 30, 0, 1920, [(0, "#E4D3B6"), (1, "#BFA682")]))
    ctx.rectangle(0, floor_y - 30, 1080, 1920 - floor_y + 30); ctx.fill()
    ctx.move_to(0, floor_y - 30); ctx.line_to(1080, floor_y - 30); stroke(ctx, "#8E7350", 4)
    for dx in range(40, 1080, 130):
        rrect(ctx, dx, floor_y + 72, 64, 8, 4); fill(ctx, "#FFFFFF", 0.35)


def bedroom_sleep_env(ctx, t, floor_y=1470):
    """Cozy twilight bedroom — grounded nightstand, lamp glow, face-down phone, moonlight & SLEEPING WOMAN."""
    ink = "#0D1A26"
    # serene night wall & floor
    ctx.set_source(lin(0, 0, 0, floor_y, [(0, "#0F2038"), (0.55, "#193554"), (1, "#224365")]))
    ctx.rectangle(0, 0, 1080, floor_y); ctx.fill()
    ctx.set_source(lin(0, floor_y, 0, 1920, [(0, "#233648"), (1, "#131F2C")]))
    ctx.rectangle(0, floor_y, 1080, 1920 - floor_y); ctx.fill()
    ctx.move_to(0, floor_y); ctx.line_to(1080, floor_y); stroke(ctx, "#3A546E", 4)

    # diagonal soft moonlight beam from window onto bed/floor
    ctx.new_path()
    ctx.move_to(650, 560); ctx.line_to(940, 560)
    ctx.line_to(860, floor_y + 120); ctx.line_to(320, floor_y + 120); ctx.close_path()
    ctx.set_source(lin(795, 560, 560, floor_y + 80, [(0, "#FFF2B2", 0.14), (1, "#9FD4EC", 0.02)]))
    ctx.fill()

    # moonlit window with curtains + twinkling stars
    rrect(ctx, 640, 535, 320, 355, 18); fill(ctx, "#091426", keep=True); stroke(ctx, "#5C7EA0", 8)
    ell(ctx, 845, 635, 44, 44); fill(ctx, "#FFF0B3")
    ell(ctx, 864, 625, 37, 37); fill(ctx, "#091426")
    for sx, sy in ((700, 600), (745, 710), (885, 755), (725, 825), (805, 800)):
        ell(ctx, sx, sy, 3.2 + 1.4 * sin(t * 2.5 + sx), 3.2 + 1.2 * sin(t * 2.5 + sx)); fill(ctx, "#FFF6D6", 0.85)
    ctx.move_to(800, 535); ctx.line_to(800, 890); stroke(ctx, "#3A5570", 4)
    ctx.move_to(640, 712); ctx.line_to(960, 712); stroke(ctx, "#3A5570", 4)
    for cx_cur in (626, 944):
        rrect(ctx, cx_cur, 530, 36, 368, 8); fill(ctx, "#2B4A68", keep=True); stroke(ctx, "#122638", 3)

    # framed peaceful moon art & night clock "10:30 PM" on left wall
    rrect(ctx, 130, 580, 210, 110, 16); fill(ctx, "#0B192B", keep=True); stroke(ctx, "#4A708F", 4)
    text(ctx, "10:30 PM", 235, 648, 38, CPAL["ice"], "mono", align="center", bold=True)
    text(ctx, "SLEEP TIME", 235, 676, 16, CPAL["gold"], "cond", align="center", bold=True, track=0.10)

    # warm cozy bedside rug under bed
    ell(ctx, 570, floor_y + 72, 430, 50); fill(ctx, "#365B6E", 0.45); stroke(ctx, "#53869C", 3, 0.4)

    # GROUNDED WOODEN NIGHTSTAND TABLE (no floating lamp!)
    nx, ny = 68, floor_y - 208
    rrect(ctx, nx, ny, 146, 178, 12); fill(ctx, "#6A4A35", keep=True); stroke(ctx, ink, 4)
    rrect(ctx, nx - 8, ny - 10, 162, 22, 6); fill(ctx, "#876044", keep=True); stroke(ctx, ink, 3.5)
    # drawer + brass knob
    rrect(ctx, nx + 16, ny + 32, 114, 54, 8); fill(ctx, "#5A3E2C", keep=True); stroke(ctx, "#3E2A1E", 2.5)
    ell(ctx, nx + 73, ny + 59, 7, 7); fill(ctx, CPAL["gold"])
    rrect(ctx, nx + 16, ny + 104, 114, 54, 8); fill(ctx, "#5A3E2C", keep=True); stroke(ctx, "#3E2A1E", 2.5)
    ell(ctx, nx + 73, ny + 131, 7, 7); fill(ctx, CPAL["gold"])
    for nlx in (nx + 18, nx + 116):
        rrect(ctx, nlx, floor_y - 34, 14, 34, 4); fill(ctx, "#3E2A1E")

    # bedside lamp grounded squarely ON the nightstand!
    lamp_cx = nx + 73
    # warm radial lamp glow cone
    ctx.new_path()
    ctx.move_to(lamp_cx - 42, ny - 150); ctx.line_to(lamp_cx + 42, ny - 150)
    ctx.line_to(lamp_cx + 180, floor_y - 40); ctx.line_to(lamp_cx - 120, floor_y - 40); ctx.close_path()
    ctx.set_source(lin(lamp_cx, ny - 150, lamp_cx, floor_y - 40, [(0, "#FFE08A", 0.30), (1, "#FFE08A", 0.0)]))
    ctx.fill()
    # base, pole & shade
    ell(ctx, lamp_cx, ny - 14, 34, 9); fill(ctx, "#B69356", keep=True); stroke(ctx, ink, 2.5)
    rrect(ctx, lamp_cx - 6, ny - 108, 12, 94, 4); fill(ctx, "#C7A66B", keep=True); stroke(ctx, ink, 2.0)
    poly(ctx, [(lamp_cx - 50, ny - 108), (lamp_cx + 50, ny - 108), (lamp_cx + 30, ny - 186), (lamp_cx - 30, ny - 186)])
    fill(ctx, "#F9DC88", keep=True); stroke(ctx, "#8A6D3B", 3.2)

    # phone placed FACE-DOWN on nightstand edge + crossed phone indicator ("SCREEN TIME KAM"!)
    rrect(ctx, nx + 106, ny - 26, 44, 16, 4); fill(ctx, "#202A36", keep=True); stroke(ctx, "#9FD4EC", 2)
    ell(ctx, nx + 128, ny - 62, 22, 22); fill(ctx, CPAL["coral"], keep=True); stroke(ctx, "#FFFFFF", 2.5)
    ctx.move_to(nx + 116, ny - 74); ctx.line_to(nx + 140, ny - 50); stroke(ctx, "#FFFFFF", 4)

    # GROUNDED WOODEN BED FRAME (legs sit solidly on floor_y!)
    for blx in (270, 916):
        rrect(ctx, blx, floor_y - 44, 24, 46, 5); fill(ctx, "#4A3222", keep=True); stroke(ctx, ink, 3)
    # tall wood-slat headboard
    rrect(ctx, 248, floor_y - 340, 62, 300, 16); fill(ctx, "#6A4A35", keep=True); stroke(ctx, ink, 4)
    for hy in (floor_y - 295, floor_y - 245, floor_y - 195):
        ctx.move_to(262, hy); ctx.line_to(296, hy); stroke(ctx, "#8C6549", 3.5)
    # wooden bed base box
    rrect(ctx, 290, floor_y - 110, 668, 72, 14); fill(ctx, "#5A3E2C", keep=True); stroke(ctx, ink, 4)
    # crisp cream mattress layer
    rrect(ctx, 296, floor_y - 170, 656, 78, 18); fill(ctx, "#F3ECE0", keep=True); stroke(ctx, "#9BAAB5", 3)
    # fluffy angled pillow propped comfortably against headboard
    ctx.save()
    ctx.translate(392, floor_y - 202)
    ctx.rotate(-0.20)
    rrect(ctx, -78, -34, 156, 68, 30); fill(ctx, "#FFFFFF", keep=True); stroke(ctx, "#9BAAB5", 3.2)
    ctx.move_to(-52, 8); ctx.curve_to(-18, 22, 24, 22, 54, 8); stroke(ctx, "#DCE5EC", 2.8)
    ctx.restore()

    # REAL SLEEPING WOMAN — natural rounded proportions matching film's editorial style!
    breath = 4.5 * sin(t * 1.45)
    ctx.save()
    ctx.translate(414, floor_y - 224)
    ctx.rotate(-0.24)
    ctx.scale(0.92, 0.92)
    # fuller wavy hair resting softly across the pillow behind her head
    bh = [
        (-54, -8), (-62, -40), (-42, -70), (0, -78), (40, -68), (58, -38), (52, -4),
        (56, 26), (40, 48), (12, 46), (-22, 48), (-50, 52), (-68, 34), (-64, 12),
    ]
    poly(ctx, spline_pts(bh, 10, True)); fill(ctx, "#35211C", keep=True); stroke(ctx, "#1B110F", 2.8)
    # natural neck & pastel sleep-top shoulder tucked cleanly behind sheet
    rrect(ctx, -16, 40, 32, 34, 8); fill(ctx, "#EAC1AA")
    ell(ctx, 22, 74, 48, 28); fill(ctx, "#E9D6E4", keep=True); stroke(ctx, "#7D6679", 2.6)
    # ears
    for sgn in (-1, 1):
        ell(ctx, sgn * 44, 6, 9, 12); fill(ctx, "#F7D8C6", keep=True); stroke(ctx, "#7D5242", 2.2)
    # clean round-oval editorial face (zero squashing!)
    fp = [
        (-45, -18), (-42, -44), (0, -55), (42, -44), (45, -18),
        (43, 12), (32, 34), (12, 47), (0, 49), (-12, 47), (-32, 34), (-43, 12),
    ]
    poly(ctx, spline_pts(fp, 12, True)); fill(ctx, "#F7D8C6", keep=True); stroke(ctx, "#7D5242", 2.8)
    # soft rosy cheek blushes
    for sgn in (-1, 1):
        ell(ctx, sgn * 24, 17, 10, 5.5); fill(ctx, "#F0ACA0", 0.34)
    # delicate tiny nose
    ctx.move_to(0, 10); ctx.curve_to(2.2, 16, 2.2, 19, -1.2, 20); stroke(ctx, "#BA826C", 2.1)
    # TWO peacefully closed smiling eyes with soft lashes
    for sgn in (-1, 1):
        ex = sgn * 18.0
        ey = 0.0
        ctx.move_to(ex - 11.5, ey - 1); ctx.curve_to(ex - 4.5, ey + 7.5, ex + 4.5, ey + 7.5, ex + 11.5, ey - 1)
        stroke(ctx, "#2C1611", 3.4)
        # tiny relaxed outer lash ticks
        ctx.move_to(ex + sgn * 10, ey + 1); ctx.line_to(ex + sgn * 14, ey + 4.5); stroke(ctx, "#2C1611", 2.2)
        # soft relaxed eyebrows
        ctx.move_to(ex - 10, ey - 15); ctx.curve_to(ex - 2, ey - 20, ex + 4, ey - 20, ex + 10, ey - 15)
        stroke(ctx, "#2E1A14", 2.6)
    # small serene bindi & gentle closed smile
    ell(ctx, 0, -16, 3.0, 3.0); fill(ctx, "#B83A3A")
    ctx.move_to(-10, 32); ctx.curve_to(-3, 38, 3, 38, 10, 32); stroke(ctx, "#C76B67", 2.8)
    # neat side-parted top hair bangs framing forehead
    fb_l = [(-47, 4), (-52, -26), (-36, -62), (-4, -72), (8, -56), (-18, -32), (-40, -10)]
    fb_r = [(4, -72), (38, -58), (50, -24), (46, 6), (36, -18), (18, -42), (4, -56)]
    for pts in (fb_l, fb_r):
        poly(ctx, spline_pts(pts, 10, True)); fill(ctx, "#35211C", keep=True); stroke(ctx, "#1B110F", 2.4)
    ctx.restore()

    # cozy teal duvet rising gently with breathing — tucked naturally over her shoulder!
    ctx.new_path()
    ctx.move_to(442, floor_y - 166)
    ctx.curve_to(456, floor_y - 208 - breath * 0.4, 520, floor_y - 226 - breath, 640, floor_y - 228 - breath)
    ctx.curve_to(755, floor_y - 222 - breath * 0.5, 860, floor_y - 196, 956, floor_y - 172)
    ctx.line_to(956, floor_y - 98); ctx.line_to(442, floor_y - 98); ctx.close_path()
    fill(ctx, "#327585", keep=True); stroke(ctx, ink, 4)
    # sleek clean folded cream top-sheet edge hugging the curved shoulder
    ctx.new_path()
    ctx.move_to(442, floor_y - 166)
    ctx.curve_to(456, floor_y - 208 - breath * 0.4, 492, floor_y - 220 - breath * 0.7, 530, floor_y - 224 - breath * 0.8)
    ctx.line_to(536, floor_y - 198 - breath * 0.8)
    ctx.curve_to(500, floor_y - 192 - breath * 0.6, 470, floor_y - 180 - breath * 0.4, 456, floor_y - 148)
    ctx.close_path()
    fill(ctx, "#F6EFE4", keep=True); stroke(ctx, "#8FA0AB", 2.8)
    # subtle soft blanket fold lines
    ctx.move_to(620, floor_y - 176 - breath * 0.4); ctx.curve_to(660, floor_y - 140, 740, floor_y - 138, 800, floor_y - 160)
    stroke(ctx, "#4A95A6", 3.5, 0.55)

    # floating Zzz rising softly from RIGHT ABOVE the sleeping woman's head!
    for i in range(3):
        ph = (t * 0.52 + i * 0.33) % 1.0
        text(ctx, "Z", 455 + 34 * i + 12 * sin(ph * 4), floor_y - 285 - 165 * ph,
             32 + 12 * i, CPAL["ice"], "display", align="center", bold=True, a=0.88 * (1 - ph))


# ================================================================== Animated Medical Diagrams
def thyroid_butterfly(ctx, cx, cy, s=1.0, t=0.0, slow=True):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(s, s)
    accent = CPAL["coral"] if slow else CPAL["mint"]
    pulse = 1.0 + (0.025 if slow else 0.05) * sin(t * (1.8 if slow else 3.4))
    ell(ctx, 0, 0, 250, 250); fill(ctx, "#0D2A3A", 0.92); stroke(ctx, accent, 5)
    ell(ctx, 0, 0, 220, 220); stroke(ctx, accent, 2, 0.30)
    for yy in range(-120, 130, 34):
        rrect(ctx, -28, yy - 10, 56, 20, 8); fill(ctx, "#B6D6DF", 0.35); stroke(ctx, "#7DA8B5", 2)
    ctx.save()
    ctx.scale(pulse, pulse)
    for sgn in (-1, 1):
        pts = [
            (sgn * 16, -24), (sgn * 48, -112), (sgn * 116, -98), (sgn * 134, -22),
            (sgn * 124, 62), (sgn * 72, 118), (sgn * 26, 76), (sgn * 16, 28),
        ]
        poly(ctx, spline_pts(pts, 10, True)); fill(ctx, accent, 0.88); stroke(ctx, "#FFFFFF", 3.5)
    rrect(ctx, -26, -26, 52, 56, 14); fill(ctx, accent, 0.96); stroke(ctx, "#FFFFFF", 3.5)
    ctx.restore()
    lbl = "SLOW METABOLISM" if slow else "BALANCED FLOW"
    cl.ui_pill(ctx, lbl, 0, 290, 28, CPAL["bg_deep"], accent, 1.0, accent, pad_x=28)
    ctx.restore()


def hormone_balance_scale(ctx, cx, cy, s=1.0, t=0.0, tilt=0.22):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(s, s)
    rrect(ctx, -18, -110, 36, 260, 10); fill(ctx, "#66899C", keep=True); stroke(ctx, "#FFFFFF", 3)
    rrect(ctx, -118, 140, 236, 30, 12); fill(ctx, "#355364", keep=True); stroke(ctx, "#FFFFFF", 3)
    ang = tilt + 0.03 * sin(t * 2.0)
    ctx.save()
    ctx.translate(0, -100)
    ctx.rotate(ang)
    ctx.move_to(-255, 0); ctx.line_to(255, 0); stroke(ctx, CPAL["gold"], 14)
    ell(ctx, 0, 0, 24, 24); fill(ctx, CPAL["gold"], keep=True); stroke(ctx, "#FFFFFF", 3)
    for sx, lbl, col in ((-240, "STRESS\nINSULIN", CPAL["coral"]), (240, "CYCLE\nBALANCE", CPAL["mint"])):
        ctx.save()
        ctx.translate(sx, 0)
        ctx.rotate(-ang)
        ctx.move_to(0, 0); ctx.line_to(-52, 104); stroke(ctx, "#D5E5EC", 4)
        ctx.move_to(0, 0); ctx.line_to(52, 104); stroke(ctx, "#D5E5EC", 4)
        rrect(ctx, -84, 104, 168, 92, 18); fill(ctx, CPAL["bg_deep"], keep=True); stroke(ctx, col, 4)
        for i, ln in enumerate(lbl.split("\n")):
            text(ctx, ln, 0, 140 + i * 32, 26, col, "cond", align="center", bold=True, track=0.05)
        ctx.restore()
    ctx.restore()
    ctx.restore()


def cycle_wheel_28(ctx, cx, cy, r=210, t=0.0, irregular=True):
    ctx.save()
    ctx.translate(cx, cy)
    ell(ctx, 0, 0, r + 32, r + 32); fill(ctx, CPAL["bg_deep"], 0.90); stroke(ctx, CPAL["rose"] if irregular else CPAL["mint"], 4)
    for d in range(28):
        ang = -pi / 2 + (d / 28) * TAU
        if irregular and d in (12, 13, 18, 19, 20, 24):
            continue
        dx, dy = cos(ang) * r, sin(ang) * r
        col = CPAL["coral"] if d < 5 else (CPAL["gold"] if d == 14 else (CPAL["mint"] if not irregular else CPAL["ice"]))
        rr = 14 if d in (0, 14) else 10
        ell(ctx, dx, dy, rr, rr); fill(ctx, col)
    text(ctx, "IRREGULAR" if irregular else "BALANCED", 0, -14, 46, CPAL["coral"] if irregular else CPAL["mint"], "display", align="center", bold=True)
    text(ctx, "CYCLE TRACKING", 0, 38, 24, CPAL["cream"], "cond", align="center", bold=True, track=0.08)
    ctx.restore()


def report_card(ctx, cx, cy, w=540, h=390, t=0.0, u=1.0, tsh="8.4", high=True):
    if u <= 0.01:
        return
    k = max(0.05, back_out(clamp(u)))
    ctx.save()
    ctx.translate(cx, cy); ctx.scale(k, k)
    accent = CPAL["coral"] if high else CPAL["mint"]
    rrect(ctx, -w / 2, -h / 2 + 8, w, h, 26); fill(ctx, "#000000", 0.24)
    rrect(ctx, -w / 2, -h / 2, w, h, 26); fill(ctx, CPAL["paper"], keep=True); stroke(ctx, accent, 5)
    rrect(ctx, -w / 2, -h / 2, w, 74, 24); fill(ctx, accent)
    text(ctx, "THYROID LAB REPORT", 0, -h / 2 + 48, 30, "#FFFFFF", "cond", align="center", bold=True, track=0.08)
    text(ctx, f"TSH  {tsh}", 0, 10, 86, CPAL["ink"], "display", align="center", bold=True)
    text(ctx, "mIU/L  •  " + ("HIGH ALERT" if high else "IN RANGE"), 0, 74, 30, accent, "cond", align="center", bold=True, track=0.06)
    cl.seg_meter(ctx, -w / 2 + 54, h / 2 - 74, w - 108, 86 if high else 45, t, u, accent, 24, "#D7E1E6")
    ctx.restore()


def plate_protein_fiber(ctx, cx, cy, r=215, t=0.0):
    ctx.save()
    ctx.translate(cx, cy)
    ell(ctx, 0, 8, r + 24, r + 24); fill(ctx, "#000000", 0.22)
    ell(ctx, 0, 0, r + 18, r + 18); fill(ctx, CPAL["paper"], keep=True); stroke(ctx, CPAL["gold"], 5)
    for a0, a1, col, lbl, tx, ty in (
        (pi / 2, 3 * pi / 2, CPAL["sage"], "FIBER\n50%", -92, 0),
        (-pi / 2, 0.35, CPAL["gold"], "PROTEIN\n30%", 92, -62),
        (0.35, pi / 2, CPAL["ice"], "CARBS\n20%", 80, 96),
    ):
        ctx.new_path(); ctx.move_to(0, 0); ctx.arc(0, 0, r - 12, a0, a1); ctx.close_path()
        fill(ctx, col, keep=True); stroke(ctx, "#FFFFFF", 5)
        for i, ln in enumerate(lbl.split("\n")):
            text(ctx, ln, tx, ty - 14 + i * 32, 30, CPAL["ink"], "cond", align="center", bold=True)
    ctx.restore()


def breathing_orb(ctx, cx, cy, r=190, t=0.0):
    ph = 0.5 + 0.5 * sin(t * 1.4)
    rr = r * (0.72 + 0.28 * ph)
    ctx.save()
    ctx.translate(cx, cy)
    # subtle decorative outer lotus halo
    for i in range(8):
        ang = i * (TAU / 8) + t * 0.15
        px, py = cos(ang) * (r + 48), sin(ang) * (r + 48)
        ell(ctx, px, py, 10, 10); fill(ctx, CPAL["mint"], 0.28)
    ell(ctx, 0, 0, r + 35, r + 35); stroke(ctx, CPAL["mint"], 3, 0.30)
    ell(ctx, 0, 0, rr, rr); fill(ctx, CPAL["teal_l"], 0.35); stroke(ctx, CPAL["mint"], 5)
    ell(ctx, 0, 0, rr * 0.58, rr * 0.58); fill(ctx, CPAL["mint"], 0.88)
    lbl = "INHALE" if sin(t * 1.4) >= 0 else "EXHALE"
    text(ctx, lbl, 0, 12, 42, CPAL["bg_deep"], "display", align="center", bold=True)
    ctx.restore()


def med_safety_card(ctx, cx, cy, s=1.0, t=0.0):
    ctx.save()
    ctx.translate(cx, cy); ctx.scale(s, s)
    rrect(ctx, -180, -110, 360, 220, 28); fill(ctx, "#EBF3F7", keep=True); stroke(ctx, CPAL["ink"], 5)
    for row in (-46, 46):
        for col in (-104, 0, 104):
            ell(ctx, col, row, 32, 22); fill(ctx, "#FFFFFF", keep=True); stroke(ctx, "#7E94A0", 3)
            ell(ctx, col, row, 18, 12); fill(ctx, CPAL["ice"])
    pulse = 1.0 + 0.04 * sin(t * 4.5)
    ctx.save(); ctx.translate(140, -90); ctx.scale(pulse, pulse)
    ell(ctx, 0, 0, 62, 62); fill(ctx, CPAL["coral"], keep=True); stroke(ctx, "#FFFFFF", 5)
    text(ctx, "!", 0, 24, 72, "#FFFFFF", "display", align="center", bold=True)
    ctx.restore()
    ctx.restore()
