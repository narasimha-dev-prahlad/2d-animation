# Astrology Element Prompts Guide (`assets/astro_custom/`)

Copy-paste-ready AI image-generation prompts (Nano Banana, Imagen, Midjourney, Flux, Leonardo) designed specifically to harmonize with the **pure flat-2D zero-bloom `crisp_astro` editorial style** of `scripts/techcm/astro_elements.py` and `scripts/techcm/astro_slides.py`.

> **Clarification — 9 Navagrahas vs 12 Rashis:**
> Traditional Vedic astrology (*Jyotisha*) has **9 Grahas (Navagraha)**: Surya, Chandra, Mangal, Budha, Guru, Shukra, Shani, Rahu, and Ketu. The number **12** refers to the **12 Rashis (Zodiac signs)** and **12 Bhavas (Houses)**. To make sure you have everything you asked for, this guide includes:
> - All **9 Navagraha planetary orbs** (+ 3 optional modern outer planets — Uranus, Neptune, Pluto — for 12 total planet orbs if ever needed).
> - All **9 Navagraha divine portraits**.
> - **13 Vedic deity & cosmic figures** (including **Yamraj**, **Shani Dev**, and **Chitragupta**).
> - All **12 Rashi golden emblem medallions**.
> - **9 Navaratna gemstones**, **7 Rudraksha beads**, **8 sacred props**, **2 transparent frames**, and **6 backdrops**.

> **Channel note on procedural code vs user-supplied artwork:**
> Our Python engine (`techcm`) never draws deity figures procedurally. Any deity or divine portrait images you generate from this guide are loaded cleanly as **optional user-supplied image slots** via `ae.draw_arch_portrait(...)` or `ae.draw_medallion_image(...)` — if a file is missing, the slide automatically falls back to crisp geometric 2D vector art.

---

## 1. Drop-In Folder Structure

Save generated PNG/WEBP/JPG files under these exact names so `astro_elements.py` finds them automatically with zero code edits:

```text
assets/astro_custom/
├── planets/       # 1:1 square — planet orbs (surya_orb.png ... ketu_orb.png)
├── deities/       # 3:4 portrait — Navagraha & deity portraits (shani_dev.png, yamraj.png, ...)
├── rashis/        # 1:1 square — 12 zodiac medallions (mesha.png ... meena.png)
├── gems/          # 1:1 square — 9 Navaratna gems & Rudraksha (pukhraj.png, rudraksha_5.png, ...)
├── props/         # 1:1 square — yantras, kalash, diya, conch, damru, scroll, etc.
├── frames/        # 3:4 or 1:1 — ornate gold borders (transparent PNG preferred)
└── backgrounds/   # 9:16 vertical — cosmic/temple backdrops (1080×1920 or 1440×2560)
```

*Tip: You can also keep film-specific overrides inside `<work-folder>/custom/` — `find_astro_image()` checks `<work-folder>/custom/` first, then `assets/astro_custom/`.*

---

## 2. Global Style DNA & Negative Prompt

Paste this **Style Suffix** at the end of every prompt so every asset shares the exact same cohesive visual language:

**Style Suffix (2D Editorial Sacred Art — Recommended for `crisp_astro`):**
> `premium Indian editorial 2D vector-inspired digital illustration, crisp clean gold linework, rich jewel-tone flat shading with subtle cel gradients, centered composition with generous safe padding around subject, isolated on solid deep obsidian-navy background #050814 (easy clean cutout), razor-sharp edges, museum-poster dignity, no glow smear`

**Alternative Style Suffix (Transparent PNG Cutout):**
> `isolated centered on pure transparent background, crisp clean outer silhouette, no drop shadow outside border, premium Indian editorial 2D digital illustration, fine antique-gold linework, jewel-tone palette`

**Universal Negative Prompt:**
> `text, letters, typography, captions, watermark, logo, signature, blurry, muddy lighting, oversaturated neon bloom, cartoon chibi, goofy expression, modern clothing, sunglasses, extra fingers, extra arms beyond traditional iconography, distorted face, cropped head, cropped crown, low resolution, jpeg artifacts, busy background clutter`

---

## 3. Navagraha Planetary Orbs (1:1 Square — `assets/astro_custom/planets/`)

Save as `1024×1024` (or `2048×2048`). Use `Style Suffix`.

| Filename | Copy-Paste Prompt                                                                                                                                                                          |
|---|---|
| `surya_orb.png` | Radiant golden Vedic Sun planet emblem with stylized symmetrical flame-ray corona, antique copper and saffron inner bands, subtle carved gold astrolabe rings around it, centered 1:1 orb. |
| `chandra_orb.png` | Luminous pearl-silver full Moon orb with delicate pale-blue craters, crescent lotus-halo ring, subtle frosted starlight sheen, centered 1:1 orb. |
| `mangal_orb.png` | Fiery terracotta-crimson Mars planet orb with dramatic rust-red dust bands, warm copper edge highlight, thin sharp golden orbital ring, centered 1:1 orb. |
| `budha_orb.png` | Vibrant emerald-teal Mercury planet orb with jade atmospheric swirls, polished bronze-gold orbital ring, delicate turquoise highlights, centered 1:1 orb. |
| `guru_orb.png` | Majestic saffron-gold Jupiter planet orb with cream and deep-amber horizontal cloud bands, royal red storm oval, crisp brass orbital circle, centered 1:1 orb. |
| `shukra_orb.png` | Elegant rose-pearl and diamond-white Venus planet orb with soft blush-pink and ivory cloud swirls, delicate silver orbital halo, centered 1:1 orb. |
| `shani_orb.png` | Commanding deep steel-blue and charcoal Saturn planet orb with wide crisp split antique-gold and ice-cyan rings angled diagonally, dignified dramatic contrast, centered 1:1 orb. |
| `rahu_orb.png` | Mysterious smoky obsidian-indigo shadow planet orb encircled by an eclipse crescent rim in violet and muted crimson, subtle coiled serpent motif ring, centered 1:1 orb. |
| `ketu_orb.png` | Mystical ash-bronze and copper shadow planet orb with a glowing golden comet-tail arc fading around it and a faint triangular yantra ring, centered 1:1 orb.                               |

*Optional modern outer planets (only if you want 12 planetary orbs):*

| Filename | Copy-Paste Prompt |
|---|---|
| `arun_uranus_orb.png` | Pale aquamarine ice-giant planet orb with vertical faint silver ring, minimalist crisp editorial shading, centered 1:1 orb. |
| `varun_neptune_orb.png` | Deep sapphire-ultramarine ice-giant orb with cobalt wind streaks and clean gold orbital line, centered 1:1 orb. |
| `yam_pluto_orb.png` | Muted slate-plum and pale-amber dwarf planet orb with icy geometric surface plains and subtle bronze rim, centered 1:1 orb. |
|                         | doooonnnnneeeee                                                                                                             |

---

## 4. Navagraha Divine Portraits (3:4 Vertical — `assets/astro_custom/deities/`)

Save as `1080×1440` (fits `ae.draw_arch_portrait` cleanly with generous head clearance inside the pointed arch!). Respectful classical Indian iconography — paste the `Style Suffix` and `Negative Prompt`.

| Filename          | Copy-Paste Prompt                                                                                                                                                                                                                                                                                                                                                                               |
| ----------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `surya_dev.png`   | Dignified Lord Surya Dev seated majestically in a golden single-wheel solar chariot aesthetic, glowing gold crown and armor, holding two blooming red lotuses, radiant sun-disc halo framed by subtle amber rays behind head, deep red and antique gold silk robes, three-quarter front portrait, ample headroom above crown.                                                                   |
| `chandra_dev.png` | Serene Lord Chandra Dev wearing luminous pearl-white and silver royal silk attire, silver crescent moon resting behind crown, holding a white lotus and soft glowing nectar vessel, gentle calm expression, cool silver-indigo aura disc behind head, three-quarter portrait with headroom.                                                                                                     |
| `mangal_dev.png`  | Powerful Lord Mangal Dev in vermilion-red and burnished copper armor, jeweled gold crown, holding a gleaming brass trishul and golden gada mace, courageous composed expression, subtle fiery crimson geometric halo, three-quarter portrait with headroom.                                                                                                                                     |
| `budha_dev.png`   | Intelligent youthful Lord Budha Dev draped in emerald-green and champagne-gold silk, intricate golden crown, holding a classic curved sword, small shield, and ancient palm-leaf manuscript, sharp serene gaze, emerald-gold mandala halo, three-quarter portrait with headroom.                                                                                                                |
| `guru_dev.png`    | Wise serene Brihaspati (Guru Dev), noble elder Vedic sage with flowing silver-white beard, saffron-gold and ivory robes, traditional tilak, holding a rudraksha japamala rosary and sacred scripture scroll, warm golden-amber geometric halo, dignified portrait with headroom.                                                                                                                |
| `shukra_dev.png`  | Graceful radiant Shukra Dev dressed in lustrous white, soft rose-pink, and silver silk, delicate diamond-studded gold crown, holding a golden staff and sacred kamandalu vessel, calm refined expression, lotus-pearl halo, three-quarter portrait with headroom.                                                                                                                               |
| `shani_dev.png`   | Commanding dignified Lord Shani Dev, deep obsidian-navy complexion, royal midnight-blue and iron-black silk robes with crisp antique-gold trim, ornate steel-and-gold crown, holding a brass bow, arrow, and iron-tipped staff, dark crow silhouette perched subtly at lower shoulder, deep sapphire-silver circular halo behind head, calm stern expression of karmic justice, ample headroom. |
| `rahu_dev.png`    | Intense mystical Rahu depicted as a fierce cosmic celestial guardian torso rising from smoky indigo-violet mist and eclipse flames, antique dark-bronze crown, subtle crescent solar-eclipse halo behind head, holding a curved sword and shield, rich deep-plum and copper color scheme, dramatic dignified composition.                                                                       |
| `ketu_dev.png`    | Mystical ascetic Ketu with smoky ash-grey and burnt-copper tones, wearing saffron-ochre ascetic shawl and minimal brass crown, holding a raised triangular sacred banner flag and short sword, spiritual third-eye glow, serpent-tail geometry swirling cleanly behind lower torso, calm detached gaze, ample headroom.                                                                         |

---

## 5. Key Vedic Deities & Karmic Figures (3:4 Vertical — `assets/astro_custom/deities/`)

Specifically includes **Yamraj**, **Chitragupta**, and major remedies/presiding deities referenced in Vedic astrology.

| Filename             | Copy-Paste Prompt                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| -------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `yamraj.png`         | Majestic dignified Lord Yamraj (Dharmaraj, Lord of Justice and Dharma), deep dark-blue-black complexion, grand antique-gold and iron crown, deep crimson and obsidian royal robes, holding a golden danda staff of justice and coiled rope noose (pasha), faint stylized silhouette of a dark buffalo behind lower pedestal, balanced stern righteous expression, circular steel-and-gold dharma wheel halo behind head, 3:4 portrait with generous headroom. |
| `chitragupta.png`    | Noble Vedic scribe Lord Chitragupta seated calmly with an open golden ledger book (Agrasandhani) and brass reed quill, wearing ivory and royal-gold silk garments, warm sandstone and deep-indigo aura halo, wise attentive expression, clean editorial 2D sacred art, 3:4 portrait with headroom.                                                                                                                                                            |
| `shiva.png`          | Serene majestic Lord Shiva in deep meditation, tranquil ash-blue complexion, crescent moon and stylized Ganga flow in matted hair locks, rudraksha malas around neck and arms, subtle brass trishul and damru resting beside shoulder, glowing icy-gold circular mandala halo, calm half-closed eyes, 3:4 portrait with headroom.                                                                                                                             |
| `vishnu.png`         | Regal compassionate Lord Vishnu in deep sky-blue complexion, tall jeweled golden mukuta crown, bright saffron-yellow pitambara silk, holding conch (shankha), spinning golden sudarshana chakra, mace, and lotus cleanly in four symmetrical arms, radiant emerald-gold halo, serene expression, 3:4 portrait with headroom.                                                                                                                                  |
| `durga.png`          | Dignified radiant Maa Durga in crimson-vermilion and antique-gold Banarasi silk sari, tall ornate golden crown, calm powerful expression, brass trishul held gracefully, glowing golden-red circular lotus mandala behind head, regal temple-art symmetry, 3:4 portrait with headroom.                                                                                                                                                                        |
| `lakshmi.png`        | Auspicious luminous Maa Lakshmi seated gracefully on a blooming pink lotus, ruby-red and gold silk sari, ornate crown, holding two pink lotuses, delicate stream of golden coins flowing calmly from blessing palm, warm champagne-gold radiant halo, serene benevolent gaze, 3:4 portrait with headroom.                                                                                                                                                     |
| `kali.png`           | Respectful classical temple-art portrait of Maa Kali, deep midnight-blue cosmic complexion, antique-gold crown and ornaments, glowing red hibiscus garland motif, golden crescent-aura halo against deep indigo-crimson sky, serene fierce protective dignity (avoid gore), balanced symmetrical framing, 3:4 portrait with headroom.<br><br><br><br>dooooonnnneeee                                                                                           |
| `ganesha.png`        | Auspicious serene Lord Ganesha seated gracefully, soft warm vermilion-terracotta tone, ornate gold crown, saffron-gold silk dhoti, holding lotus and small sweet modak plate, blessing palm raised, radiant golden circular mandala halo behind head, peaceful regal demeanor, 3:4 portrait with headroom.                                                                                                                                                    |
| `hanuman.png`        | Devoted courageous Lord Hanuman in rich saffron-sindoor and antique-gold accents, jeweled crown, holding a gleaming brass gada mace resting gracefully on shoulder, subtle mountain peak silhouette at lower edge, radiant warm amber-gold circular halo, calm resolute expression, 3:4 portrait with headroom.                                                                                                                                               |
| `brahma.png`         | Noble serene Lord Brahma in dignified traditional three-visible-head classical iconography, soft ivory-gold robes, white beard, jeweled crowns, holding sacred Vedas manuscript, lotus, and kamandalu vessel, glowing golden-amber mandala halo, calm scholarly gaze, 3:4 portrait with headroom.                                                                                                                                                             |
| `saraswati.png`      | Luminous peaceful Maa Saraswati draped in pure ivory-white and antique-gold silk, delicate gold crown, holding a classical wooden veena instrument, palm-leaf book, and crystal mala, subtle white swan silhouette at lower base, pale silver-gold circular halo, serene expression, 3:4 portrait with headroom.                                                                                                                                              |
| `kaal_bhairav.png`   | Powerful classical temple-art portrait of Kaal Bhairav, deep charcoal-indigo complexion, glowing ember-gold rim highlights, antique brass crown and trident staff, sacred dark garland motif, subtle crescent-halo mandala behind head, stern protective cosmic guardian dignity (avoid gore), 3:4 portrait with headroom.                                                                                                                                    |
| `dakshinamurthy.png` | Serene noble Lord Dakshinamurthy (Jupiter/Guru cosmic teacher form) seated calmly in chin mudra under a stylized sacred banyan canopy arc, holding a sacred manuscript and rudraksha mala, warm antique-gold and forest-teal palette, glowing wisdom halo, 3:4 portrait with headroom.                                                                                                                                                                        |

---

## 6. 12 Rashi Golden Medallions (1:1 Square — `assets/astro_custom/rashis/`)

Save as `1024×1024`. Symmetrical circular gold coin/medallion aesthetic on `#050814`.

| Filename | Copy-Paste Prompt |
|---|---|
| `mesha.png` | Circular antique-gold medallion featuring an embossed leaping ram (Aries) profile with curved spiral horns, subtle crimson-orange enamel background inside ring, delicate degree-tick border. |
| `vrishabha.png` | Circular antique-gold medallion featuring a proud bull head (Taurus) with sweeping crescent horns, emerald-jade enamel background inside ring, crisp geometric tick border. |
| `mithuna.png` | Circular antique-gold medallion featuring ornate symmetrical twin celestial pillars joined by curved arches and twin stars (Gemini), peacock-teal enamel background, crisp tick border. |
| `karka.png` | Circular antique-gold medallion featuring a refined symmetrical cosmic crab (Cancer) beneath a silver crescent moon, deep sapphire-silver enamel background, crisp tick border. |
| `simha.png` | Circular antique-gold medallion featuring a regal front-facing lion head (Leo) with starburst solar mane, burnt-orange and amber enamel background, crisp tick border. |
| `kanya.png` | Circular antique-gold medallion featuring a graceful golden wheat sheaf tied with ribbon beneath a bright evening star (Virgo), olive-emerald enamel background, crisp tick border. |
| `tula.png` | Circular antique-gold medallion featuring perfectly balanced brass apothecary scales (Libra) framed by lotus dots, rose-indigo enamel background, crisp tick border. |
| `vrishchika.png` | Circular antique-gold medallion featuring a sleek symmetrical scorpion (Scorpio) with arched tail inside a crescent halo, deep ruby-plum enamel background, crisp tick border. |
| `dhanu.png` | Circular antique-gold medallion featuring a drawn golden bow and poised arrow aimed upward diagonally (Sagittarius), saffron-violet enamel background, crisp tick border. |
| `makara.png` | Circular antique-gold medallion featuring the classical Vedic Makara sea-goat creature with sweeping curved fish tail (Capricorn), deep slate-blue enamel background, crisp tick border. |
| `kumbha.png` | Circular antique-gold medallion featuring an ornate tilted brass Kalash water pitcher pouring rhythmic wave streams (Aquarius), cyan-indigo enamel background, crisp tick border. |
| `meena.png` | Circular antique-gold medallion featuring twin graceful golden fish swimming head-to-tail in a balanced yin-yang circle (Pisces), turquoise-jade enamel background, crisp tick border. |

---

## 7. Navaratna Gemstones & Rudraksha (`assets/astro_custom/gems/` — 1:1 Square)

| Filename | Copy-Paste Prompt |
|---|---|
| `manik.png` | Faceted oval Burmese ruby gemstone (Manik) glowing deep pigeon-blood crimson with crisp geometric facets and fine gold bezel rim, isolated centered 1:1. |
| `moti.png` | Perfectly round natural luminous South Sea pearl (Moti) with soft silver-ivory iridescence and delicate gold collar pin, isolated centered 1:1. |
| `moonga.png` | Smooth polished oval red coral cabochon (Moonga) in rich vermilion-orange with crisp specular rim, isolated centered 1:1. |
| `panna.png` | Emerald-cut octagonal vivid green emerald gemstone (Panna) with razor-sharp geometric facets and warm gold edge accents, isolated centered 1:1. |
| `pukhraj.png` | Cushion-cut radiant golden yellow sapphire (Pukhraj) with crisp champagne-amber facets and antique gold gleam, isolated centered 1:1. |
| `heera.png` | Brilliant-cut sparkling clear diamond (Heera) with crisp pale ice-blue and white facets on deep obsidian background, isolated centered 1:1. |
| `neelam.png` | Rectangular step-cut royal blue sapphire (Neelam) with deep cornflower-indigo facets and clean silver-white rim highlights, isolated centered 1:1. |
| `gomedh.png` | Honey-brown amber-orange oval hessonite garnet (Gomedh) with warm smoky internal facets, isolated centered 1:1. |
| `lehsunia.png` | Smooth oval chatoyant cat's eye chrysoberyl (Lehsunia) in olive-gold with one razor-sharp vertical golden light band down center, isolated centered 1:1. |
| `rudraksha_1.png` | Authentic natural single-face 1 Mukhi half-moon sacred Rudraksha bead capped in brushed antique gold, isolated centered 1:1. |
| `rudraksha_2.png` | Authentic brown textured 2 Mukhi sacred Rudraksha bead showing two crisp balanced cleft lines with fine antique gold end caps, isolated centered 1:1. |
| `rudraksha_5.png` | Authentic brown textured 5 Mukhi sacred Rudraksha bead showing five crisp natural cleft lines with delicate gold caps on top and bottom, isolated centered 1:1. |
| `rudraksha_7.png` | Authentic dark-brown 7 Mukhi sacred Rudraksha bead with seven crisp vertical cleft ridges and gold collar caps, isolated centered 1:1. |
| `rudraksha_8.png` | Authentic deep-walnut 8 Mukhi sacred Rudraksha bead showing eight distinct vertical ridges with antique gold end caps, isolated centered 1:1. |
| `rudraksha_9.png` | Authentic dark-brown 9 Mukhi sacred Rudraksha bead displaying nine fine vertical ridges and brushed gold filigree end caps, isolated centered 1:1. |
| `rudraksha_14.png` | Rare elongated dark-walnut 14 Mukhi sacred Rudraksha bead with deep detailed ridges and ornate antique gold filigree caps, isolated centered 1:1. |

---

## 8. Sacred Props, Yantras & Frames (`assets/astro_custom/props/` & `frames/`)

| Filename | Copy-Paste Prompt |
|---|---|
| `props/sri_yantra.png` | Razor-sharp symmetrical golden engraved Sri Yantra geometric diagram with interlocking triangles and lotus petal rings on deep obsidian square plate, centered 1:1. |
| `props/shani_yantra.png` | Engraved antique steel-and-gold square Shani Yantra sacred geometric plate framed by fine blue-silver border, clean minimal lines, centered 1:1. |
| `props/kalash.png` | Ornate antique-brass Vedic Kalash pot topped with fresh emerald mango leaves and brown coconut wrapped in vermilion sacred thread, crisp 2D editorial illustration, 1:1. |
| `props/diya_aarti.png` | Traditional carved brass Indian oil lamp (Diya) with a crisp layered saffron-yellow flame and subtle concentric golden line halo, 2D editorial illustration, 1:1. |
| `props/shankha.png` | Ornate ivory-white sacred conch shell (Shankha) inlaid with delicate antique-gold filigree bands, crisp flat 2D editorial illustration, 1:1. |
| `props/damru_trishul.png` | Symmetrical gleaming antique-brass Trishul trident tied with a small wooden Damru drum and crimson ribbon, centered minimal 2D illustration, 1:1. |
| `props/peepal_tree.png` | Stylized sacred Peepal tree silhouette in deep emerald and antique gold leaves with a single glowing brass oil lamp at its base, 2D editorial poster art, 1:1. |
| `props/palm_scroll.png` | Unrolled antique Vedic palm-leaf manuscript bundle tied with saffron silk cord and golden tassel, clean crisp 2D illustration, 1:1. |
| `frames/temple_arch_gold.png` | Empty ornate scalloped Indian temple-arch frame in crisp flat antique-gold linework with corner lotus flourishes, completely empty transparent interior and transparent exterior (PNG), 3:4 vertical. |
| `frames/medallion_gold.png` | Empty circular antique-gold zodiac medallion ring with fine degree ticks and four cardinal diamond flourishes, completely empty transparent center and transparent exterior (PNG), 1:1 square. |

---

## 9. Atmospheric Vertical Backdrops (9:16 — `assets/astro_custom/backgrounds/`)

Save as `1080×1920`. Subtle low-contrast center so foreground charts, cards, and text stay razor sharp!

| Filename | Copy-Paste Prompt |
|---|---|
| `cosmic_indigo.png` | Deep calm midnight-indigo celestial night sky with ultra-subtle violet nebula washes, delicate distant pinpoint stars, faint antique-gold geometric astrolabe watermark in center, dark quiet lower third, 9:16 vertical, no foreground objects. |
| `temple_night.png` | Minimalist architectural silhouettes of distant North Indian temple spires framed along the far left and right edges under a deep maroon-obsidian starry sky, warm faint saffron glow along bottom horizon, clean open dark center for text overlays, 9:16 vertical. |
| `shani_storm.png` | Moody refined deep obsidian-slate and royal navy night clouds with faint distant silver moonlight glow behind a calm dark center, subtle antique-silver stardust, zero lightning glare, 9:16 vertical. |
| `sunrise_ghat.png` | Minimalist dawn sky over calm sacred river water transitioning smoothly from deep burnt-indigo top to warm amber-saffron horizon, quiet symmetrical empty center for Panchang overlays, 9:16 vertical. |
| `eclipse_corona.png` | Subtle dark matte-black eclipse disc aura radiating ultra-delicate antique-gold corona filaments across a quiet obsidian-plum sky, ample clean margin for foreground typography, 9:16 vertical. |
| `lotus_sanctuary.png` | Deep royal plum and wine-indigo night backdrop with faint geometric lotus-petal linework etched along the outer margins and completely quiet clean center, 9:16 vertical. |

---

## 10. Plug-and-Play Python Usage

Once you save any PNG (e.g. `assets/astro_custom/deities/shani_dev.png` or `assets/astro_custom/deities/yamraj.png`), use it directly in any film with zero boilerplate:

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path("/home/lnp/PROJECTS/2d-animation/scripts")))
from techcm import Film, astro as az, astro_elements as ae, astro_slides as asl

ae.register_palettes()
film = Film(preset="shorts", finish="crisp_astro")

# Option A: Pre-made temple-arch slide (auto-falls back to 2D planet if file isn't saved yet!)
film.scene(0, 4, asl.make_scene(dict(
    kind="portrait_feature",
    pal="obsidian_silver",
    title="SHANI DEV",
    sub="KARMA AUR NYAY KE DEVTA",
    image="shani_dev",          # finds assets/astro_custom/deities/shani_dev.png automatically
    planet="shani",             # vector fallback if PNG is absent
    label="SHANI DEV",
    note="DISCIPLINE · PATIENCE · JUSTICE",
    badge="SATURN · WEST DIRECTION",
)), name="shani_portrait")

# Option B: Direct circular gold medallion anywhere on any slide
def custom_beat(ctx, t, S):
    az.set_palette("royal_temple")
    az.cosmos(ctx, S.T, pal="royal_temple", seed=9)
    ae.draw_medallion_image(ctx, "yamraj", 540, 820, 290, S.T, u=1.0, border=az.GOLD)
```
