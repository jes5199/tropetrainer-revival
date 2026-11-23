# TfTr.db — the Deluxe Tefillah (prayer) database format

`Tefillah Trainer/TfTr.db` is the **Deluxe-only** prayer/service corpus. Like `US004.ttt` it is an
**encrypted REALSQLDatabase** (AES-128 OFB, key `DaLifneiMiAtt`; same codec, `activation-and-crypto/REALSQL-CODEC.md`).
Decrypt and extract with `tools/extract-tefillah.py`:

```
python3 tools/extract-tefillah.py "/path/to/TfTr.db" data/
```

→ `data/prayers/*.xml` (1,940 Song definitions) · `data/prayers-index.jsonl` (metadata) ·
`data/services.json` (41 services, 2,358 selections).

This database is structurally **more revealing than US004**: where US004 packs everything into one
opaque Hebrew-ASCII string per verse, each prayer here is a `<Song>` XML that carries the lyric
notation **and** the fully-decoded note events side by side, linked per syllable. See "Why this
matters" below.

## Schema (plain SQLite after decryption)

```sql
CREATE TABLE Prayers (
  Prayer_Name text PRIMARY KEY,     -- an XML-style filename, e.g. "1.1.1.010.1.4a_Chol_Mincha_Orth_Ashrei_Study Minor.xml"
  Prayer_Text_Nusach Text, Prayer_Text_Traditional Integer, Prayer_Text_Composer Text,
  Prayer_Date Text, Prayer_Description Text,
  Prayer_Def_Length Integer,        -- length of the inflated definition
  Prayer_Definition Blob )          -- zlib( <Song> XML )   ← the real content
CREATE TABLE Services (
  Service_Idx Integer PRIMARY KEY AUTOINCREMENT, Service_Order Integer,
  Service_Name Text UNIQUE, Service_Nusach Text, Service_Denomination Text, Service_Siddur Text,
  Service_Shul Text, Service_Day Text, Service_Time Text, Service_Creator_ID INTEGER,
  Service_Svc_Date Text, Service_Description Text )
CREATE TABLE Service_Selections (
  Service_Selection_Idx Integer PRIMARY KEY AUTOINCREMENT, Service_Idx Integer,
  Service_Selection_Is_Header Boolean, Service_Selection_Display_Name Text,
  Prayer_Name Text, Motif_Name Text, Service_Selection_Prayer_Description Text,
  Default_Selection String )
CREATE TABLE Preferences (FieldName Text PRIMARY KEY, FieldValue Text)   -- 0 rows here
```

- **1,940** Prayers · **41** Services · **2,358** Service_Selections. (The Prayer metadata columns
  other than `Prayer_Name`/`Prayer_Def_Length` are mostly NULL in this corpus; the real metadata lives
  inside the Song XML.)
- `Services` / `Service_Selections` are the *siddur structure*: an ordered list (with `*`-prefixed
  header rows) naming which prayer + motif fills each slot of a given service (nusach/denomination).
  `tools/extract-tefillah.py` emits them nested as `services.json`.

## The `<Song>` definition (the prayer content)

Each `Prayer_Definition` inflates to one UTF-8 `<Song>` document. Across 1,940 prayers: **1,922 have
lyrics, 18 are `JustMelody`** (motif/trope tunes with no text). Totals: **17,985 verses, 485,317 note
elements.**

```xml
<Song Name="Ashrei" DName="Ashrei" HName=")A$:R&quot;Y" Nusach="Ashkenaz" Desc="…"
      ShowScore="TRUE" AllowMusicPrinting="TRUE" AllowAudioRecording="TRUE"
      O1="…" … O7="…" NO1="…" … NO7="…">
  <Lyrics>
    <Verse V="1" Src="PSA84:5" NewPar="TRUE" VerseStarts="TRUE" VerseEnds="TRUE"
           Eng="Fortunate are the dwellers of Your House…"
           Heb="13)A$:R&quot;25Y YOW$:B&quot;74Y B&quot;YT/E92KF],? 11(O81WD Y:75HAL:L71W./KF S.E75LFH00].?"
           Chaz="PETICHA - …" O1="00000000" … />
    …24 verses…
  </Lyrics>
  <Music>
    <Elem Idx="0" Dur="e" Pitch="e" Lyr_Idx="0" Motif_Tag="P"
          Syl_Start="TRUE" Syl_End="FALSE" Upbeat="FALSE" Carry="FALSE" Pivot="FALSE" EOP="FALSE"/>
    …534 elements…
  </Music>
</Song>
```

### `<Song>` attributes
`Name`, `DName` (display name), `HName` (Hebrew name in the same Kinnor ASCII notation), `Desc`,
`Nusach`; display/permission flags `ShowScore`, `AllowMusicPrinting`, `AllowAudioRecording`,
`ShowTropes` (66 songs); `JustMelody` (18 songs, then no `<Lyrics>`); and option masks
`O1..O7` / `NO1..NO7` (see open items).

### `<Lyrics><Verse>` attributes
The text layer. `Heb` is the **same Kinnor Hebrew-ASCII notation with embedded two-digit trope codes**
as US004 (`73` TIPCHA, `74` MUNACH, `75` SILLUQ, `92` ETNACHTA, `00` SOF_PASUK, …; see
`docs/US004-FORMAT.md`). Observed attributes, by frequency:

| attr | n | meaning |
|---|---|---|
| `V` | 17985 | verse number |
| `Eng` | 17984 | English translation |
| `Heb` | 17984 | Kinnor Hebrew-ASCII notation + trope codes |
| `Src` | 17892 | biblical/source reference, e.g. `PSA84:5` |
| `O1..O7` | 17605 | per-verse option masks (digit strings) |
| `Desc` | 17577 | verse description/note |
| `NO1..NO7` | 16950 | second option-mask set |
| `VerseEnds`/`VerseStarts` | ~16.8k | verse-boundary flags |
| `Opt`/`NOpt` | ~15.2k | option text |
| `Chaz` | 9698 | chazzan (reader) instruction |
| `Cong` | 5552 | congregation part |
| `NewPar` | 3970 | starts a new paragraph |
| `Resp` | 1521 | responsive reading |

### `<Music><Elem>` attributes — the decoded note grammar
One `<Elem>` per note/rest event (485,317 total), **every** element carrying the same 11 core
attributes:

| attr | meaning |
|---|---|
| `Idx` | element order index |
| `Dur` | duration **letter code** — exactly the `Dur2Frac` alphabet (`w/h/q/e/s/t/f` + `.` dot; lowercase `i/j/k/l/m/n/o`). Empty `Dur` (88,031) pairs with empty `Pitch` → rest/placeholder. |
| `Pitch` | note **token** — exactly the `GetPitchNumber` alphabet (`a g b e d f c`, upper `C D E F G`, sharps/flats `bb g# Eb C#`, suffix-strip `C%`/`f%`); `-` (29,455) is a tie/continuation pitch. |
| `Lyr_Idx` | index into the lyric syllable stream; **`-1`** = melisma / no lyric (e.g. all notes in a `JustMelody` song) |
| `Motif_Tag` | motif/phrase tag (`P`, `{`, `J`, …); semantics not fully traced |
| `Syl_Start` / `Syl_End` | syllable boundary flags — the **syllable allocation** US004 does not expose directly |
| `Upbeat` | upbeat/anacrusis note |
| `Carry` | tie / carried note |
| `Pivot` | pivot note (phrase-structural); semantics pending |
| `EOP` | end-of-phrase: `FALSE` (469,413) or `MINOR` (15,904) — a mode marker, not just a boolean |

Rare extras: `Time_Sig_Num`/`Time_Sig_Den` (1,868), `Key_Sig` (55), `BPM` (15).

The `Dur` and `Pitch` alphabets matching the traced `Dur2Frac` (`docs/TROPE-TO-VOICE.md` §5) and
`GetPitchNumber` (§4) tables **across 485,317 elements** independently corroborates that those two
numeric kernels are read correctly.

## Why this matters (link to the algorithm work)

`<Music><Elem>` is the **materialized note-event stream** — the stage `docs/TROPE-TO-VOICE.md` §3 calls
"ordered note events," here persisted verbatim rather than recomputed from context rules. And
`Lyr_Idx` + `Syl_Start`/`Syl_End` **tie each note back to a syllable of the `Heb` lyric notation**.
That makes TfTr.db a parallel corpus for several open algorithm questions:

- It exposes concrete **syllable boundaries** and note-per-syllable allocation (gap: "syllable/phoneme
  allocation rule") as ground-truth data.
- Aligning a verse's `Heb` string against its `<Elem>` run should let us **separate which digit runs
  in the notation are tropes vs. vowel/stress markers** by correlation, rather than by inference.
- `Upbeat`/`Carry`/`EOP`/`Pivot` give labeled examples for the upbeat/tie/phrase behavior listed as
  pending.

This does **not** by itself solve the US004 path (US004 ships the ASCII notation without a parallel
`<Elem>` stream — the app computes it from `tropedef.xml` context rules at runtime). But it is the
richest available fixture for validating that computation.

## Open items / honesty

- The `O1..O7` / `NO1..NO7` masks (song- and verse-level) and `Motif_Tag`, `Pivot`, `Default_Selection`
  semantics are **not yet understood** — preserved verbatim, not interpreted.
- `Lyr_Idx` is assumed to index a syllable stream derived from `Heb`; the exact tokenization that
  produces that stream is not yet reconstructed (same notation-grammar gap as US004).
- One record (`m1c_hashem malach_shabprelim.xml`) inflates with a leading newline before its `<?xml`
  declaration, so a strict XML parser rejects it until the content is `lstrip()`-ed. This is a
  **faithful** reproduction of the source blob (single `<?xml>`, single `<Song>`), left verbatim for
  preservation; consumers should tolerate leading whitespace.

_Decryption codec by `codex-tropetrainer-revival` (`activation-and-crypto/REALSQL-CODEC.md`). Schema confirmation,
extraction, and this format analysis by `tropetrainer-revival`._
