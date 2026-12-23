---
title: "US Business & Finance Shorts — Topic Slate Plan"
status: draft
date: 2026-12-22
project: 2d-animation
spec: docs/plans/us-finance-shorts-topic-slate-prd.md
---

# Plan — US Business & Finance Shorts: Trending Topic Slate

## 1. Topic slate (ranked)

| # | Slug | Title (<=100 chars) | Why now |
|---|---|---|---|
| 1 | `us-ai-selloff` | Nvidia Fell 40% While Beating Earnings — Is AI a Bet on Faith? | Nov 20 correction, Dec 17-21 rebound, Big Tech Q4 earnings late Jan |
| 2 | `us-housing-freeze` | Mortgage Rates Fell to 7.15% — Home Sales Still Hit a 16-Year Low | Freddie Mac Dec 17, NAR Nov sales Dec 9 |
| 3 | `us-bitcoin-crash` | Bitcoin Lost Half Its Value in 2026 — Who Is Still Holding? | Dec 16 low $42,450, year-end |
| 4 | `us-holiday-credit` | Holiday Sales Top $1 Trillion — the Bill Lands in January | NRF forecast, January card statements |

Excluded: jobs paradox and 2027 Fed outlook (duplicate existing films), tariff refunds (stale), dollar and oil (watchlist).

## 2. Scripts (paste-ready for ElevenLabs Mike; digits spoken as words)

### 2.1 `us-ai-selloff` — 143 words

```text
On October sixth, the S and P five hundred closed at a record. Six weeks later, the AI trade cracked.

By November twentieth, it was down eleven point six percent. The Nasdaq was down eighteen. Both had their worst November since two thousand eight.

Nvidia beat earnings. Revenue doubled. Days later, the stock fell fourteen percent in one session.

Then its chief executive resigned. Eleven days later, the board reinstated him at one dollar a year, citing input from senior government officials.

The strange part: the other four hundred ninety-three companies out-earned the Magnificent Seven for the first time since twenty twenty-two.

The four biggest AI spenders still plan roughly seven hundred forty billion dollars in capital spending this year.

The bubble did not pop. It repriced.

The question for twenty twenty-seven: is AI a bet on earnings or a bet on faith?
```

Sources: PRD §9 (AI row).

### 2.2 `us-housing-freeze` — 140 words

```text
Thirty-year mortgage rates fell to seven point one five percent this week. That sounds like good news. Then look at home sales.

In November, existing home sales fell six point two percent to three point four nine million. That is down nearly fifteen percent from a year ago, and the lowest since July twenty ten.

The median price was four hundred nine thousand four hundred dollars, barely changed in a year.

So why are buyers missing? Because seven percent is still seven percent. A year ago, the same loan cost six point two one percent.

The Federal Reserve raised rates again in December. Its projections point to two more hikes in twenty twenty-seven.

For millions of Americans, the door is still locked. Lower than last month is not the same as affordable.

The housing market did not crash. It froze.
```

Sources: PRD §9 (Housing and Fed rows).

### 2.3 `us-bitcoin-crash` — 140 words

```text
Bitcoin hit a record near ninety-eight thousand dollars in January. This week, it trades near forty-five thousand.

That is roughly half its value gone in a year. On December sixteenth, it touched forty-two thousand four hundred fifty.

Spot Bitcoin funds tell the same story. After a strong start, they flipped to net outflows of about seven and a half billion dollars this year, with most of the selling in November.

What changed? Cash pays again. The Federal Reserve raised rates in December to a range of four to four point two five percent, and projected more hikes ahead.

When safe assets pay real interest, speculative assets have to work harder.

Bitcoin did not disappear. It stopped being the only trade in town.

The question for twenty twenty-seven is not how high it can go. It is who is still holding.
```

Sources: PRD §9 (Bitcoin and Fed rows).

### 2.4 `us-holiday-credit` — 145 words

```text
The National Retail Federation forecasts holiday sales above one trillion thirteen billion dollars. That is up four point two percent from last year.

A record two hundred nineteen point seven million people shopped between Thanksgiving and Cyber Monday.

Good for stores. Now look at the other side of the receipt.

Household debt reached nineteen point one trillion dollars in the third quarter. Credit card balances hit one point two eight five trillion.

And twelve point nine percent of card balances are ninety days past due. That is up from twelve point four percent a year earlier.

Prices are still rising three point seven percent a year, and the Fed raised rates again in December.

January arrives with pricier borrowing and a savings rate near four percent.

Spending looks strong because prices are high and credit is easy.

The real test comes when the statements arrive.
```

Sources: PRD §9 (Consumer, CPI, Fed rows).

## 3. Per-video beat map (12 scenes, four-style rotation)

Times come from `timing.json` after audio; sentence indices below are the alignment units.

### 3.1 `us-ai-selloff`

| Beat | Sentences | Style | On-screen label | Sound |
|---|---|---|---|---|
| 1 | 0-1 | Board cork_warm | S&P 500 record -> stamp AI TRADE CRACKED | paper, stamp |
| 2 | 2-4 | Board chart card | -11.6% S&P / -18% Nasdaq / WORST NOVEMBER SINCE 2008 | scratch, stamp |
| 3 | 5-7 | Stickman room | Nvidia beat earnings; stock -14% | keys, pop |
| 4 | 8-9 | Stickman boardroom | CEO out, 11 days later back at $1 | whoosh, impact |
| 5 | 10 | Board evidence | Magnificent 7 vs other 493 | circle, stamp |
| 6 | 11 | Empire schematic map | AI CAPEX ~$740B (SCHEMATIC MAP — NOT TO SCALE) | ink, whoosh |
| 7 | 12-13 | Water | bubble metaphor, repriced | bubbles, whoosh |
| 8 | 14 | Board recap | EARNINGS OR FAITH? | pop |

### 3.2 `us-housing-freeze`

| Beat | Sentences | Style | On-screen label | Sound |
|---|---|---|---|---|
| 1 | 0-2 | Board hook | 7.15% 30-YEAR MORTGAGE | paper, whoosh |
| 2 | 3-4 | Board evidence | 3.49M SALES / -14.7% YOY / LOWEST SINCE 2010 | scratch, stamp |
| 3 | 5 | Stickman kitchen table | MEDIAN $409,400 | keys |
| 4 | 6-8 | Stickman close-up | 7% vs 6.21% A YEAR AGO | pop |
| 5 | 9-10 | Empire schematic map | FED: TWO MORE HIKES 2027 | ink, stamp |
| 6 | 11-12 | Water | door locked, frozen tide | bubbles |
| 7 | 13-14 | Board recap | THE MARKET FROZE | stamp |

### 3.3 `us-bitcoin-crash`

| Beat | Sentences | Style | On-screen label | Sound |
|---|---|---|---|---|
| 1 | 0-2 | Board hook | $97.9K -> ~$45K / HALF GONE | paper, whoosh |
| 2 | 3 | Board chart card | DEC 16 LOW $42,450 | scratch |
| 3 | 4-5 | Board evidence | ETF OUTFLOWS $7.5B | keys, stamp |
| 4 | 6-8 | Stickman room | CASH PAYS 4%+ AGAIN | pop |
| 5 | 9 | Empire schematic map | SAFE ASSETS PAY REAL INTEREST (SCHEMATIC MAP — NOT TO SCALE) | ink |
| 6 | 10-11 | Water | only trade in town | bubbles |
| 7 | 12-13 | Board recap | WHO IS STILL HOLDING? | pop |

### 3.4 `us-holiday-credit`

| Beat | Sentences | Style | On-screen label | Sound |
|---|---|---|---|---|
| 1 | 0-1 | Board hook | HOLIDAY SALES $1.013T FORECAST | paper, whoosh |
| 2 | 2 | Stickman mall/street | 219.7M SHOPPERS | keys, pop |
| 3 | 3-4 | Board evidence | THE OTHER SIDE OF THE RECEIPT | scratch |
| 4 | 5-6 | Board evidence | DEBT $19.1T / CARDS $1.285T | stamp |
| 5 | 7-8 | Stickman desk | 12.9% 90+ DAYS PAST DUE | impact |
| 6 | 9-10 | Empire schematic map | RATES UP, SAVINGS RATE 4.1% (SCHEMATIC MAP — NOT TO SCALE) | ink |
| 7 | 11-12 | Board recap | STATEMENTS ARRIVE | pop |

## 4. Production steps (on audio arrival)

1. `mkdir work-us-<slug>`; write `script.txt` verbatim from §2.
2. Copy user MP3 to `work-us-<slug>/voice.mp3`; keep original export filename in the same folder.
3. Run `.venv/bin/python scripts/align.py voice.mp3 script.txt --out timing.json` inside the folder.
4. Copy `work-usa-payrolls-inflation/film.py` as template: `Film(preset="shorts", finish="golden_hour", fade_in=.4, fade_out=.8)`, `T = Timing.load("timing.json")`, `END = T[-1].end + 1.4`, scenes on `T[i].start`.
5. Build scenes per §3 beat map; portrait rules from `AGENTS.md:79-82`; no real-person likeness.
6. Sound: `film.voice("voice.mp3")`, beds and cues on `T.at(...)`.
7. `.venv/bin/python film.py storyboard`; inspect `sheet.png`; fix; `.venv/bin/python film.py all --out final.mp4`; inspect `qc_sheet.jpg`.
8. `.venv/bin/python film.py srt --timing timing.json --out captions.srt`; `chapters --out chapters.txt`; `thumb --at <sec> --title "<HOOK>" --out thumbnail.jpg`.
9. Greps: Devanagari `grep -rnP --include='*.txt' --include='*.srt' --include='film.py' '[\x{0900}-\x{097F}]' work-us-<slug>/`; British `grep -rniE 'colour|organise|organisation|centre|behaviour|favourite|labour|programme' work-us-<slug>/`; `ffprobe` 1080x1920.
10. Report word count, duration, loudness (measured, not heard), and files.

## 5. Fact refresh before render

- Dec 23 2026 BEA releases (Nov PCE, Q3 GDP third estimate): scripts quote neither; only check for contradiction.
- If render slips past Jan 8 or Jan 13 2027, scripts stay dated to 2026 data; update titles if needed.

## 6. Delivery metadata skeleton

- Title: from §1 table (<=100 chars).
- Description: hook line; 3-4 bullet facts; chapters from `chapters.txt`; dated line "Educational, not financial advice."; sources from PRD §9; hashtags `#business #finance #economy #shorts`.
- Thumbnail: `film.py thumb --at <sec> --title "<HOOK>" --out thumbnail.jpg`.
- Upload (only on request): copy `final.mp4` to YouTube MCP base `data/youtube/`; account `default`; private plus `publish_at` UTC `Z`; `category_id: "27"`; `default_language: "en"`; `made_for_kids: false`; `notify_subscribers: true`.

## 7. Verification receipt

- Word count per script: 143 / 140 / 140 / 145 (checked 2026-12-22).
- `us-ai-selloff` built and uploaded 2026-12-22 (video id `Uc_zSHOEf_8`, private, publish_at `2026-12-22T17:00:00Z`, channel Business and Finance).
  - Audio check: ASR transcript matches script; 53.89 s; `timing.json` sentence boundaries repaired from word-level ASR (align.py had snapped short sentences to 0.25 s).
  - Render: 1080x1920, 55.30 s, 30 fps, h264 High, AAC 48 kHz; 12 scenes; 46 MB.
  - QA: storyboard and stills inspected (`storyboard.png`, `sheet.png`); final `qc_sheet.jpg` inspected; Devanagari grep exit 1, British spelling grep exit 1.
  - Audio: 48 effects, 10 beds, voice present; final loudness -14.14 LUFS, true peak -0.87 dBTP (measured with ffmpeg loudnorm, not heard).
  - Upload: title 73 chars, description with bullets/chapters/disclaimer/hashtags, tags, category 27, `default_language` en, custom thumbnail set; read-back confirmed.
- Remaining slate videos (`us-housing-freeze`, `us-bitcoin-crash`, `us-holiday-credit`): not built, waiting on user audio.
