---
title: "Plan — US Bitcoin + Warsh Fed Short"
status: draft
date: 2026-12-25
project: 2d-animation
spec: docs/plans/us-bitcoin-warsh-fed-prd.md
---

# Plan — US Bitcoin + Warsh Fed Short

## 1. Timing map (from `work-us-bitcoin-warsh/timing.json`)

| Unit | Start | End | Text |
|---|---|---|---|
| T[0] | 0.00 | 4.26 | Bitcoin opened twenty twenty-six near eighty-eight thousand dollars. |
| T[1] | 4.26 | 7.35 | It peaked above ninety-seven thousand in January. |
| T[2] | 7.35 | 13.03 | This week, it trades near fifty thousand, down more than forty percent this year. |
| T[3] | 13.03 | 20.71 | On December fifth, it touched forty thousand seven hundred eighty-two dollars... |
| T[4] | 20.71 | 22.60 | Three forces hit at once. |
| T[5] | 22.60 | 26.69 | A quantum scare: the NSA urged post-quantum encryption. |
| T[6] | 26.69 | 27.87 | A tech rout. |
| T[7] | 27.87 | 36.40 | And forced selling: over three point six billion dollars... |
| T[8] | 36.40 | 39.56 | Four days later, the Fed hiked rates again. |
| T[9] | 39.56 | 42.71 | President Trump picked Kevin Warsh to cut interest rates. |
| T[10] | 42.71 | 44.36 | Warsh just raised them, unanimously. |
| T[11] | 44.36 | 52.06 | On December ninth, the Fed lifted its benchmark a quarter point... |
| T[12] | 52.06 | 54.33 | The vote was twelve to zero. |
| T[13] | 54.33 | 59.23 | Officials projected two more hikes in twenty twenty-seven... |
| T[14] | 59.23 | 61.44 | Trump did not wait quietly. |
| T[15] | 61.44 | 66.08 | An aide emailed Fed governors before the meeting, demanding a giant cut. |
| T[16] | 66.08 | 70.72 | After the vote, Trump accused the Fed of trying to kill the economy. |
| T[17] | 70.72 | 75.06 | This week, he called the Fed a bigger problem than China. |
| T[18] | 75.06 | 76.29 | Warsh brushed it off. |
| T[19] | 76.29 | 79.44 | Independent does not mean isolated, he said. |
| T[20] | 79.44 | 82.97 | Inflation is too high, and it is our job to bring it down. |
| T[21] | 82.97 | 87.11 | November core PCE hit three point four percent, a three-year high. |
| T[22] | 87.11 | 89.47 | For you, borrowing costs stay higher for longer. |
| T[23] | 89.47 | 91.11 | Savings yields can rise. |
| T[24] | 91.11 | 93.39 | And easy money is not coming back. |

Voiceover 93.39 s; END = 94.79 s.

## 2. Scenes (14)

| # | Range | Style | Beat |
|---|---|---|---|
| 1 | 0 – 7.35 | Board cork_warm | From $97K to $50K; circle $97,000; stamp LOST YEAR |
| 2 | 7.35 – 13.03 | Stickman study_desk | NEAR $50,000; DOWN 40%+ |
| 3 | 13.03 – 20.71 | Board dossier_navy | DEC 5 LOW $40,782; stamp YEAR LOW |
| 4 | 20.71 – 27.87 | Stickman living_room | THREE FORCES; QUANTUM SCARE → TECH ROUT |
| 5 | 27.87 – 36.40 | Water sunset | LIQUIDATED $3.62B; 497,530 TRADERS |
| 6 | 36.40 – 39.56 | Board dossier_navy | STORY 2 THE FED; Four Days Later |
| 7 | 39.56 – 44.36 | Stickman office_cubicle | TRUMP'S PICK: WARSH; RAISED RATES UNANIMOUSLY |
| 8 | 44.36 – 52.06 | Empire schematic map | 4.00%–4.25%; A QUARTER-POINT HIKE |
| 9 | 52.06 – 59.23 | Board paper_bright | VOTE 12 to 0; 2027 PROJECTION ~4.6% |
| 10 | 59.23 – 66.08 | Stickman study_desk | AIDE EMAILED FED GOVS; GIANT CUT |
| 11 | 66.08 – 75.06 | Board slate_teal | Kill the economy; Bigger Problem Than China |
| 12 | 75.06 – 79.44 | Stickman office_cubicle | INDEPENDENT DOES NOT MEAN ISOLATED — WARSH |
| 13 | 79.44 – 87.11 | Stickman study_desk | INFLATION IS TOO HIGH; CORE PCE 3.4% |
| 14 | 87.11 – END | Board cork_warm | Easy Money Is Not Coming Back; stamp 2027 |

## 3. Production steps

1. Copy supplied MP3 (keep original filename) to `voice.mp3`; align with `scripts/align.py`.
2. Build `film.py` per scenes above; `Film(preset="shorts", finish="golden_hour", fade_in=.4, fade_out=.8)`.
3. Storyboard/stills QA; render `all --out final.mp4`; inspect `qc_sheet.jpg`.
4. Thumbnail: resize user image 756x1344 → 1080x1920 `thumbnail.jpg`.
5. `srt`, `chapters`, description; grep Devanagari + British spellings; ffprobe 1080x1920.
6. Upload to YouTube MCP and schedule (private + publish_at 17:00Z = 22:30 IST); set custom thumbnail; read back.

## 4. Sources

See `work-us-bitcoin-warsh/sources.md`.
