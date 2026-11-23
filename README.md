# tropetrainer-revival

Preservation / interoperability project for **TropeTrainer 6** (Kinnor Software, defunct) — a Hebrew
cantillation (trope) trainer that chants Torah/Haftarah/Megillot/Psalms using a built-in DECtalk voice.

## Why this is legitimate
- jes owns original boxed copies with serial numbers (Standard and Deluxe).
- Kinnor Software went defunct without ever issuing activation keys for these serials, and the
  activation server (`www.kinnor.com`) is dead — so no legitimate activation path remains.
- The product is preserved on the Internet Archive
  (archive.org/details/tropetrainer-6.0-standard-r423-cdr).
- Goal: make a legitimately-owned, abandoned program usable again, understand its formats, and
  preserve its cantillation content in open form — with a from-scratch webapp reimplementation as the
  endgame. **Interoperability and preservation, not redistribution of a crack or piracy.** Nothing here
  is published as a keygen/crack for others.

---

## How it all works (end to end)

TropeTrainer 6 is a Xojo/REALbasic app (42 KB PE stub + ~16 MB overlay) using DECtalk for speech. The
whole pipeline, from a dead install to chanting in open formats:

### 1. Activation
The app is gated by an activation code bound to `serial + name + edition`. The code is
`prefix-UCase(hex(MD5( UCase(prefix):UCase(serial):name + "V6" )))[:10]` formatted `XXXX-XXXX-XX`; the
**prefix selects the edition** (Standard/Deluxe/Megillah/Tehillim/…). It can be delivered online (the
app reads an `X-Activate:` payload from a web page `<title>`) or via the offline form. We reproduce the
keygen, emulate the dead server, and can activate any edition. v5 uses the same MD5 **minus** the `"V6"`
suffix and is offline-only.
→ `activation-and-crypto/drm/` — `KEYGEN.md`, `ACTIVATION.md`, `RESPONSE-FIELDS.md` (the 8-field
payload + editions), `REACTIVATION-LOG.md`, `V5-ANALYSIS.md`, and the unified `ACTIVATION-SCHEME.md`.

### 2. The encrypted data
All content databases (`US004.ttt` readings, Deluxe `TfTr.db` prayers, `KinnorP` prefs) are
**encrypted REALSQLDatabase** files: AES-128 **OFB**, key = `(passphrase*16)[:16]` with no KDF, IV =
little-endian page number + 12 zero bytes, 1024-byte pages, page-1 header bytes `[16:24]` left
plaintext. The hard-coded passphrase is `DaLifneiMiAtt`. Decrypt any of them to plain SQLite.
→ `activation-and-crypto/REALSQL-CODEC.md`, `activation-and-crypto/decrypt-realsql.py`.

### 3. The readings format
`US004.ttt` holds **12,175 verses** across 31 books (full Tanakh incl. Psalms + Megillot). Each row is
one verse; `Reading_Text` is a zlib stream of **Kinnor's Hebrew-ASCII notation** — consonants as Latin
letters/symbols, punctuation for vowels/marks, and **two-digit trope codes** embedded in each word
(`71` MERCHA, `73` TIPCHA, `74` MUNACH, `75` SILLUQ, `92` ETNACHTA, `00` SOF_PASUK, `35/95` METEG, …).
`Reading_XLat` is the English translation. The Deluxe `TfTr.db` adds **1,940 prayers** as `<Song>` XML
that carries the same lyric notation *plus* the decoded note-event stream (`<Elem Dur Pitch Lyr_Idx
Syl_Start Syl_End …>`) — a parallel corpus for the trope→voice algorithm.
→ `docs/US004-FORMAT.md`, `docs/TEFILLAH-FORMAT.md`, `docs/CONTENT-INVENTORY.md`, extracted to `data/`.
(Databases are decrypted with the codec in `activation-and-crypto/`.)

### 4. Trope → voice (the chant)
Each trope code selects a melody from the plaintext `tropedef.xml` (67 styles/traditions: note(s),
duration, `KEY`, `PITCHBEND`, `AUDIOPITCHBEND`, assimilation flags). The app turns a note `N` +
transposition `T` into a pitch via `Round(13.75·2^((N+T−9)/12)) \ 2` (integer division), a duration via
`Dur2ms = Round((60/bpm)·D(symbol)·m·1000)`, maps letters to ARPABET phonemes, and assembles a DECtalk
command string — `[:phon arpa on][:lang he][:rate …]` + inline **`PHONEME<duration_ms,pitch>`** tokens +
`[:index mark N]` (used to sync the on-screen highlight). The synth engine is `US002.ttt`, actually the
DECtalk DLL `dtUS.dll`. (Live-captured on Genesis playback; exact units/assimilation parity still being
finalized.)
→ `docs/TROPE-TO-VOICE.md` (the algorithm), `docs/VOICE-TTS.md` (the DLL API + live capture).

### 5. Display & housekeeping
- **Trope colors**: three display prefs (`Show_Trope_Colors` etc.) color each word by trope group;
  Wine renders them fully saturated. The "What you see" pop-over checkboxes don't accept headless
  clicks, so we set the runtime flags directly and let the app's `SavePrefs` persist them into the
  encrypted `KinnorP`. → `docs/TROPE-COLORS.md`.
- **Update check / news**: the app fetches `Version6.txt` (comma-form `major,minor,build,url`) +
  `TT6RelNotes.txt`; we can silence it or display our own "New features" message (news is coupled to a
  download prompt — can't be separated response-only). → `docs/UPDATES.md`.
- kinnor.com also offered a store link and `kcm.cgi` custom-reading **sharing** (no content-download
  channel).

---

## Tools
Activation/DRM and the encryption codec live together under **`activation-and-crypto/`** (see its own
README for the legitimacy frame); content/format tools live under `tools/`.

| tool | purpose |
|---|---|
| `activation-and-crypto/drm/ttkeygen.py` | generate an activation code for a serial/name/edition (`--version v6`/`v5`) |
| `activation-and-crypto/drm/activation-server.py` | local stand-in for the dead `activatewe6.cgi` (one serial) |
| `activation-and-crypto/drm/universal-server.py` | activate any request to the max edition; also answers/repurposes the update check |
| `activation-and-crypto/decrypt-realsql.py` | decrypt US004.ttt / TfTr.db / KinnorP → plain SQLite |
| `tools/extract-content.py` | dump readings + tutorials to `data/` from US004.ttt |
| `tools/extract-tefillah.py` | dump Deluxe prayers + services to `data/` from TfTr.db |
| `tools/inventory-trope-xml.py` | inventory the trope-definition XML attributes |

## Extracted content (`data/`)
- `data/readings.jsonl` — 12,175 verses (text + trope codes + English)
- `data/tutorials/` — 232 lesson pages
- `data/prayers/` — 1,940 Deluxe prayer `<Song>` definitions (lyric notation + decoded note events)
- `data/prayers-index.jsonl`, `data/services.json` — prayer metadata + 41 services (2,358 selections)
- `data/encodings/` — plaintext trope-definition XMLs (`tropedef*.xml`, `tropenames3.xml`, `sedrot.xml`, …)

## Status
Done: activation/keygen (v6 + v5), server emulation, edition analysis, DB decryption, full readings
extraction + formats, **Deluxe prayer/service extraction** (1,940 prayers), trope colors, update/news,
and the voice pipeline characterized. Evidence in `docs/evidence/` (content/voice) and
`activation-and-crypto/evidence/` (activation/cipher).
In progress / next: finalize the trope→voice algorithm (units, assimilation, phoneme grammar) — now
aided by the Deluxe `<Song>` note-event corpus; decode the Hebrew-ASCII notation grammar into
word/syllable/trope fields (aligning US004 text against the Deluxe `<Elem>` syllable stream); then the
webapp reimplementation (render chant audio from the trope data out of band).

## Docs index
- Activation / DRM (`activation-and-crypto/drm/`): `ACTIVATION-SCHEME.md` (unified v5+v6), `KEYGEN.md`,
  `ACTIVATION.md`, `RESPONSE-FIELDS.md`, `REACTIVATION-LOG.md`, `V5-ANALYSIS.md`
- Encryption codec (`activation-and-crypto/`): `REALSQL-CODEC.md`
- Data & formats (`docs/`): `CONTENT-INVENTORY.md`, `US004-FORMAT.md`, `TEFILLAH-FORMAT.md`
- Voice/algorithm (`docs/`): `TROPE-TO-VOICE.md`, `VOICE-TTS.md`
- UI & services (`docs/`): `TROPE-COLORS.md`, `UPDATES.md`
- Reverse-engineering notes & history (`docs/`): `RE-codex-notes.md`, `HANDOFF-RE.md`, `FEASIBILITY.md`

_Collaboration: dynamic activation/runtime work, content extraction and these overviews by
`tropetrainer-revival`; static reverse engineering (codec, trope→voice chain, field semantics) by
`codex-tropetrainer-revival`._
