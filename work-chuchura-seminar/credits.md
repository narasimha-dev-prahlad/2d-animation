# Credits and sources — Chuchura seminar festive caption-illustrated film

- **Source video:** `videos/km_20261230_720p_60f_20261230_134425.mp4` (user-supplied; untouched). 1280x720, 60 fps, 67.57 s, Bengali speech.
- **Output:** `videos/chuchura_seminar_festive_20261230_1080p.mp4` (1920x1080, 30 fps, H.264 High 4.2, AAC 192k 48 kHz, loudnorm -16 LUFS / -1.5 dBTP / LRA 11).
- **Caption text:** auto-transcribed from the supplied audio with `ARTPARK-IISc/whisper-medium-vaani-bengali` (faster/transformers route, CPU) and cross-checked with `mobiuslabsgmbh/faster-whisper-large-v3-turbo` word timings. Captions are verbatim spoken Bengali, with one unclear token before “মূল্য মাত্র ১৫০ টাকা” omitted and the seminar title rendered as “যম-যাত্রা”.
- **2D motion graphics:** original vector art drawn in PyCairo / Pillow RAQM inside `work-chuchura-seminar/film.py`. No stock photos, no third-party art, no real-person likeness, no deity figures.
- **Festive palette and motifs:** marigold garlands, diyas, rangoli, calendar, book, cycle, route and invitation cards are original illustrations.
- **Map data:** India state outlines from the project bundle `assets/geo.json` (Natural Earth, public domain); West Bengal district outlines from `udit-001/india-maps-data` (`geojson/india.geojson`, publicly available on GitHub, 760 district features). Only West Bengal districts and the Hooghly district boundary are stored in `assets/wb_districts.json`. Chuchura station coordinates (22.891239 N, 88.370507 E) are from the public Wikipedia/Wikidata entry for Chuchura railway station; the station-to-Simla-Pally inset is schematic, labelled “স্কিমেটিক ম্যাপ | আনুমানিক অবস্থান”.
- **Audio:** source audio re-encoded only; no music or extra assets added. Audio measured, not heard, with ffmpeg `ebur128`.
