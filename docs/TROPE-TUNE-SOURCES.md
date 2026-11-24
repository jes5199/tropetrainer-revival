# Trope-tune sources that might carry copyright

The named sources behind TropeTrainer's **cantillation melody styles** (`data/encodings/tropedef.xml`,
`tropedef megillot.xml`, `tropedef Tehillim.xml`), for pursuing clearance under the build-on-permission
stance (`docs/CONTENT-PROVENANCE.md`). 67 styles, ~46 distinct names.

**The core legal nuance:** the *underlying tunes* are **traditional** (folk/liturgical, centuries old
⇒ public domain). The copyright question is only about a **specific transcription/arrangement** — and
whether transcribing a traditional melody even clears the originality bar is itself unsettled. So this
is a *risk-ranked* list of whose transcription each style is credited to, **not** an assertion that
each is protected. Kinnor credited these in the style `DESCRIPTION`s and tracked per-style
`Composer`/`ComposerCopyright` fields in the app — so Kinnor treated them as clearable and almost
certainly had **contributor agreements**; check first whether the revival inherits those.

---

## Tier 1 — Published, named scholarly works (highest clear-it-first priority)

These are credited to **specific published books**, which are unambiguously copyrighted (the *book*;
the melodies in it are traditional).

| Source | Style(s) | Work / basis | Clearance |
|---|---|---|---|
| **Dr. Joshua Jacobson** | `Ashkenazic - Jacobson` (megillot) | *"Chanting the Hebrew Bible"* (2002, JPS) / *"Cantillation of the Hebrew Bible"*; taught at Hebrew College, Boston | Living author — clear with Jacobson / JPS |
| **Solomon (S.) Rosowsky** | `Ashkenazic - Rosowsky`, `Rosowsky (High Silluq)`, `Rosowsky/JTS` (megillot) | *"The Cantillation of the Bible: The Five Books of Moses"* (1957); app ships both the **book** version and the **"taught to his students"** oral version | Estate / publisher (d. 1962 — likely still in copyright) |
| **Abraham Wolf Binder** | `Binder`, `Avery/Binder`, `Binder/Avery (Reform Standard)`, High Holiday, several `Mod` variants | His published Reform-standard transcriptions (d. 1966) | Estate |
| **A.Z. Idelsohn** | `Sephardic - Moroccan - (Idelsohn)`, `Syrian - Halab (Aleppo)` "as recorded by A.Z. Idelsohn" | *Thesaurus of Hebrew-Oriental Melodies* (1914–1932); d. 1938 | Older — earliest volumes likely PD (US pre-1929); confirm per volume |
| **Moses Gaster** | `Sephardic - Moses Gaster (Spanish-Portuguese)` | His Spanish-Portuguese transcriptions (d. 1939) | Older — likely PD-ish; confirm |

## Tier 2 — Named living/recent cantors ("as taught by…", contributed to Kinnor)

Credited to individual hazzanim/cantors as their taught/annotated version — most likely covered by
**Kinnor's original contributor agreements**; re-clear with each (or their estate for z"l) if the
revival doesn't inherit them.

| Source | Style(s) / role |
|---|---|
| **Lawrence Avery** | `Avery/Binder`, `Binder/Avery` variants (Reform standard, "as Avery taught it") |
| **Cantor/Hazzan Spiro** | `Spiro`, `Spiro High Holiday`, `Spiro/Weber High Sof Pasuk`; megillot (Eichah melody, "as he annotated") |
| **(cantor) Weber** | `Spiro/Weber` (joint) |
| **Hazzan D. Goldenberg** | `Goldenberg` (Lithuanian) |
| **Hazzan Roger Weisberg** | `Weisberg` (Binder-like variant) |
| **Portnoy** & **Wolff** | `Wolff/Portnoy` (Reform standard) |
| **Hazzan David Propis** | `Propis` |
| **Hazzan Jeremy Lipton** | a Polish-Lithuanian standard variant |
| **Hazzan Neil Schwartz** (JTS '80) | a Rosowsky/Binder-based High-Holiday compilation (also co-author of Simanei Nusach) |
| **Cantor David Landau** (via **Hazzan Henry Rosenblum**, based on Rosowsky) | `Landau` |
| **Cantor Thom King** | `King` |
| **Hazzan Zemel** | a variant on Avery |
| **Rabbi Mordechai Shusterman** z"l | `Chabad` (as he chanted it) |
| **the Lubavitcher Rebbe** | `Chabad` (as he chanted) |
| **Yitzchak Revach** z"l | `Moroccan - Casablanca` (as chanted in Casablanca) |
| **H. Mayerowitsch** & **G. Prince** | `British` (arrangement — the UK standard) |

## Tier 3 — Named but undocumented, or regional/traditional (lower risk)

Style names carry a surname but no description of a published source — likely teacher attributions or
regional labels; treat as traditional unless a specific publication turns up.

- **Grob**, **Kreinces**, **Schleifer**, **Urstein** (`Ashkenazic - <name>` — no source detail in the data)
- Regional/traditional, no named author: `Common Melody`, `Hungarian`, `Chabad` (High Holiday),
  `Moroccan`, `Syrian - Halab`, `Yerushalmi`, `Sephardic - Syrian` (Tehillim) — traditional ⇒ PD.

---

## Pursuit notes
- **Start with Tier 1** (concrete published works): Jacobson (living), the Rosowsky and Binder estates.
  These are the ones most likely to be protected and most likely to be asked about.
- **Tier 2** is probably already covered by Kinnor's contributor agreements — **confirm the revival
  holds them** before re-contacting ~15 individuals.
- **If any style can't be cleared**, it can simply be **dropped** from the shipped build (the engine is
  style-agnostic — it reads whichever `tropedef` styles are present), or replaced with a cleanly
  traditional/PD style (`Common Melody`, etc.).
- **This list is complete, not pending a database.** The `TROPEDEF` elements carry only
  `NAME`/`DESCRIPTION`/`KEY`/`PITCHBEND`/`ASSIMILATE_*`/`ENCODING`/`TYPE` — **no** per-style
  Composer/Copyright attributes — and no `Designer.db` ships in the content. The `Composer`/
  `ComposerCopyright`/`AuthorCopyright` strings in the binary are **empty input fields in the app's
  score editor**, not a populated rights ledger. So the DESCRIPTIONs above are the whole attribution
  record for the biblical trope tunes.

## Prayer (tefillah) melodies — a separate, low-risk surface

The Deluxe prayer melodies (`data/prayers/`) are distinct from the biblical trope tunes and look
clean: **all 1,922 are `Nusach="Ashkenaz"`** (traditional liturgical nusach ⇒ public domain), with
**no composer/copyright field populated** on any `<Song>`. Notably, Kinnor stamped each with explicit
permission flags — **`AllowAudioRecording="TRUE"` and `AllowMusicPrinting="TRUE"` on all 1,454** that
carry them — i.e. Kinnor itself treated the prayer melodies as unrestricted to record and print. Low
clearance risk; no named rights-holders to pursue.

_Compiled by `tropetrainer-revival` from the `tropedef*.xml` style names + descriptions. Not legal
advice; see `docs/CONTENT-PROVENANCE.md`._
