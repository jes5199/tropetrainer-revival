# tropetrainer-revival

A **restoration and preservation** project for **TropeTrainer** (Kinnor Software, defunct) — a Hebrew
cantillation (trope) trainer that chants Torah / Haftarah / Megillot / Psalms using a built-in DECtalk
voice. The program was orphaned when its vendor shut down. This project recovers it so lawfully-owned
copies keep working, documents its data formats and chant algorithms, preserves its cantillation
content in open form, and rebuilds it from scratch as a webapp.

## Why this is legitimate
- jes owns original boxed copies with serial numbers (Standard and Deluxe).
- Kinnor Software went defunct and the vendor's servers (`www.kinnor.com`) are dead, so the original
  install, activation, update and content services no longer exist for anyone.
- The discs are preserved on the Internet Archive
  (archive.org/details/tropetrainer-6.0-standard-r423-cdr).
- The goal is to **keep a lawfully-owned, abandoned program usable, understand its formats, preserve
  its content openly, and reimplement it from scratch.** This is restoration and preservation, **not**
  redistribution or piracy — nothing here is published for others to pirate the program.

---

## What's been recovered

TropeTrainer is a Xojo/REALbasic app that synthesizes chant with DECtalk. The restoration work spans
the content, the file formats, and the trope→voice algorithm — enough to read the program's data in
open form and to rebuild it.

### The content — readings and prayers
`US004.ttt` holds **12,175 verses** across 31 books (the full Tanakh incl. Psalms + Megillot). Each row
is one verse; the text is **Kinnor's Hebrew-ASCII notation** — consonants as Latin letters/symbols,
punctuation for vowels/marks, and **two-digit trope codes** embedded in each word (`71` MERCHA, `73`
TIPCHA, `74` MUNACH, `75` SILLUQ, `92` ETNACHTA, `00` SOF_PASUK, …), plus the English translation. The
Deluxe `TfTr.db` adds **1,940 prayers** as `<Song>` XML carrying the same lyric notation *plus* a
decoded note-event stream (`<Elem Dur Pitch Lyr_Idx Syl_Start Syl_End …>`) — a parallel corpus for the
trope→voice algorithm. These databases are encrypted; the codec and decryptor are self-contained in
`activation-and-crypto/`. All of it is extracted to `data/`.
→ `docs/US004-FORMAT.md`, `docs/TEFILLAH-FORMAT.md`, `docs/CONTENT-INVENTORY.md`.

### Trope → voice (the chant)
Each trope code selects a melody from the plaintext `tropedef.xml` (67 styles/traditions: note(s),
duration, `KEY`, `PITCHBEND`, `AUDIOPITCHBEND`, assimilation flags). The app turns a note `N` +
transposition `T` into a pitch via `Round(13.75·2^((N+T−9)/12)) \ 2` (integer division), a duration via
`Dur2ms = Round((60/bpm)·D(symbol)·m·1000)`, maps letters to ARPABET phonemes, and assembles a DECtalk
command string — `[:phon arpa on][:lang he][:rate …]` + inline **`PHONEME<duration_ms,pitch>`** tokens +
`[:index mark N]` (used to sync the on-screen highlight). The synth engine is `US002.ttt`, actually the
DECtalk DLL `dtUS.dll`. (Live-captured on Genesis playback; exact units/assimilation parity still being
finalized.)
→ `docs/TROPE-TO-VOICE.md` (the algorithm), `docs/VOICE-TTS.md` (the DLL API + live capture).

### Display & housekeeping
- **Trope colors**: three display prefs (`Show_Trope_Colors` etc.) color each word by trope group;
  Wine renders them fully saturated. → `docs/TROPE-COLORS.md`.
- **Update check / news**: the app fetched `Version6.txt` + `TT6RelNotes.txt` from the dead server; how
  that worked (and how a local stand-in can answer it) is in → `docs/UPDATES.md`.

### Reactivation of lawfully-owned copies
Because the vendor's activation server is gone, owned copies can no longer be activated the original
way. Recovering that mechanism — so an owner can reactivate **their own** discs — along with the
database encryption codec, is kept **self-contained in `activation-and-crypto/`** (which has its own
README and legitimacy note). It is deliberately out of this overview.

---

## Tools
Content and format tools live in `tools/`; the encryption codec and the reactivation tooling are
separate, under `activation-and-crypto/` (see that directory's README).

| tool | purpose |
|---|---|
| `tools/extract-content.py` | dump readings + tutorials to `data/` from US004.ttt |
| `tools/extract-tefillah.py` | dump Deluxe prayers + services to `data/` from TfTr.db |
| `tools/inventory-trope-xml.py` | inventory the trope-definition XML attributes |
| `tools/align-lyrics-notes.py` | align Deluxe prayer lyrics ↔ decoded note events (notation-grammar study) |
| `tools/tokenize-notation.py` | segment Kinnor Hebrew-ASCII notation into syllables (best-effort; `--eval`) |
| `tools/decode-hebchar-capture.py` | decode a live gdb capture of the app's HebChar records (syllabifier ground truth) |

## Extracted content (`data/`)
- `data/readings.jsonl` — 12,175 verses (text + trope codes + English)
- `data/tutorials/` — 232 lesson pages
- `data/prayers/` — 1,940 Deluxe prayer `<Song>` definitions (lyric notation + decoded note events)
- `data/prayers-index.jsonl`, `data/services.json` — prayer metadata + 41 services (2,358 selections)
- `data/encodings/` — plaintext trope-definition XMLs (`tropedef*.xml`, `tropenames3.xml`, `sedrot.xml`, …)

## Status
Done: full content decryption + extraction (12,175 readings + 1,940 Deluxe prayers), format
documentation, trope colors, update-check handling, the voice pipeline characterized, and reactivation
of owned copies (self-contained in `activation-and-crypto/`). Evidence in `docs/evidence/`.
In progress / next: finalize the trope→voice algorithm (units, assimilation, phoneme grammar) — now
aided by the Deluxe `<Song>` note-event corpus; decode the Hebrew-ASCII notation grammar into
word/syllable/trope fields (aligning US004 text against the Deluxe `<Elem>` syllable stream); then the
webapp reimplementation (render chant audio from the trope data out of band).

## Docs index
- Data & formats (`docs/`): `CONTENT-INVENTORY.md`, `US004-FORMAT.md`, `TEFILLAH-FORMAT.md`, `NOTATION-GRAMMAR.md`
- Voice / algorithm (`docs/`): `TROPE-TO-VOICE.md`, `VOICE-TTS.md`
- UI & services (`docs/`): `TROPE-COLORS.md`, `UPDATES.md`
- Status & backlog (`docs/`): `DECODING-STATUS.md` (done / partial / untouched, with leads)
- Content provenance & licensing (`docs/`): `CONTENT-PROVENANCE.md` (what texts exist, their source + copyright status, reuse guidance), `TROPE-TUNE-SOURCES.md` (named melody sources, risk-ranked for clearance)
- Reverse-engineering notes & history (`docs/`): `RE-codex-notes.md`, `HANDOFF-RE.md`, `FEASIBILITY.md`
- Encryption codec & reactivation of owned copies: `activation-and-crypto/` (self-contained, its own README)

---

_Collaboration: content extraction, format/algorithm documentation and these overviews by
`tropetrainer-revival`; static reverse engineering by `codex-tropetrainer-revival`._
