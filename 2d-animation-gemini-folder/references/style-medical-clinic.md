# Medical / Homeopathy 2D Style (`techcm.clinic`)

Reusable clean editorial flat-vector 2D asset kit for **DR. S MAHA PATRA** health and homeopathy Shorts (9:16, 1080x1920@30).

Module: `scripts/techcm/clinic.py`.
Reference film: `work-sardi-khansi-v4/film.py`.

## Look & Finish

Use a crisp low-glow finish so white coats and text never bloom/blur:

```python
CRISP_FINISH = dict(grain=0.012, vignette=0.18, bloom=0.02, sat=1.10, contrast=1.06, warmth=0.03)
film = Film(preset="shorts", finish=CRISP_FINISH, fade_in=0.35, fade_out=0.65)
```

## Reusable Assets

| Helper | Purpose |
|---|---|
| `cl.dr_mahapatra(ctx, x, y, s, t, mood, pose, pose_l, mouth, bust)` | Redesigned female doctor upper half matched to channel reference (wavy chestnut shoulder-length bob, expressive sparkling brown eyes, short natural neck, light sky-blue shirt, slate-blue necktie, black stethoscope, crisp white coat, slate-blue clipboard; lower trousers/flats preserved). Use `bust=True` inside circular portrait/CTA frames. Supports real `lipsync.json` mouth openness (`mouth=LS.at(Tf, WINS)`). Poses: `explain`, `point`, `wave`, `heart`, `clipboard`, `rest`. Moods: `happy`, `caring`, `worried`. |
| `cl.patient_woman(ctx, x, y, s, t, mood, pose, face, sit)` | Matching flat-vector female patient with proportional face, short neck, wavy dark hair, and two grounded legs (`cough`, `tea`, `rest`; standing or `sit=True` on sofa). |
| `cl.clinic_room(ctx, t, floor_y=1540)` | Modern daylight Indian clinic with header safe zone (`y=0..460` clear), certificate, wall clock, apothecary shelf, winter window, wainscoting panels, consultation desk. |
| `cl.living_room_care(ctx, t, floor_y=1355)` | Cozy home-care evening living room with sofa, floor lamp, snowy window, steaming inhalation bowl. |
| `cl.warm_room_airflow(ctx, t)` | Closed warm-room cutaway with radiator heat waves and circulating virus loop. |
| `cl.nasal_loupe(ctx, ox, oy, s, t, activity, show_virus)` | Dignified human side-profile (zero facial slits/teeth artifacts) + circular microscope zoom showing epithelial cells, rhythmic swaying cilia, mucus blanket, and optional virus entry. |
| `cl.homeo_bottle(ctx, cx, cy, s, t, u, label, sub)` | Amber glass apothecary bottle with specular highlight, ribbed cap, clean label, and sugar globules. |
| `cl.immune_shield(ctx, cx, cy, s, t, u)` | Clean layered medical shield emblem with pulse rings. |
| `cl.virus_orb(ctx, x, y, r, t, seed, palette)` | Shaded stylized 2D virus icon (`coral` / `mint`). |
| `cl.red_flag_row(ctx, cx, cy, w, h, kind, label, u, active, accent)` | Uncluttered medical warning checklist row (no overlapping stamps or ovals). |
| `cl.med_icon(ctx, kind, cx, cy, r, color)` | Vector icons: `moon`, `drop`, `protein`, `thermo`, `lungs`, `heart_pulse`, `alert_drop`, `leaf`, `clock`, `shield`, `heart`, `plus`, `chat`, `check`, `steam`, `cup`, `bed`. |
| `cl.ui_header_card`, `cl.ui_pill`, `cl.ui_card`, `cl.seg_meter`, `cl.botanic_ring` | Clean low-glow UI components tuned for 9:16 Shorts safe zones (`y <= 1590`). |

## Channel Rules

- Video language: Roman Hinglish (zero Devanagari in authored text).
- Audio language: Hindi female voice with `scripts/make_lipsync.py voice.mp3 --out lipsync.json`.
- Always end with `Follow`, `Like`, and `Personal Consultation? DM Karo` CTA + clean `Sirf Jankari` disclaimer card.
- Verify stills before rendering full MP4 and inspect `qc_sheet.jpg` after rendering.
