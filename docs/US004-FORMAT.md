# US004.ttt — the readings database format

`US004.ttt` is the full Tanakh reading corpus. It is an **encrypted REALSQLDatabase** (AES-128 OFB,
key `DaLifneiMiAtt`; decrypt with `activation-and-crypto/decrypt-realsql.py`, codec in `activation-and-crypto/REALSQL-CODEC.md`). Once
decrypted it is an ordinary SQLite file. Extract everything to plain files with
`tools/extract-content.py` → `data/readings.jsonl` + `data/tutorials/`.

## Schema

```sql
CREATE TABLE Readings (
  Reading_IDX Integer Primary Key Autoincrement,
  Reading_Alt_IDX Integer,        -- alternate-reading id, -1 when none (all -1 in this corpus)
  Reading_Alt_Tag,                -- alternate-reading tag ('' when none)
  Reading_Book,                   -- 3-letter book code (gen, exo, …; see below)
  Reading_Chapter Integer,
  Reading_Verse Integer,
  Reading_Length Integer,         -- character count of the decompressed text
  Reading_Text Blob,              -- zlib( Kinnor Hebrew-ASCII notation, with trope codes )
  Reading_XLat_Length Integer,
  Reading_XLat Blob )             -- zlib( English translation )
CREATE TABLE Tutorials (Tutorial_IDX Integer PK Autoincrement, Tutorial_Name,
  Tutorial_Length Integer, Tutorial_Text Blob, Tutorial_XLat_Length Integer, Tutorial_XLat Blob)
CREATE TABLE Preferences (FieldName Text Primary Key, FieldValue Text)   -- unused here (0 rows)
```

One **Readings** row = one **verse**. Both blobs are zlib streams.

## Corpus: 12,175 verses across 31 books

`gen`1534 `exo`1211 `lev`860 `num`1289 `deu`957 · `jos`92 `jud`122 `1sa`182 `2sa`104 `1ki`359 `2ki`171
· `isa`594 `jer`379 `eze`404 `hos`77 `joe`18 `amo`47 `oba`22 `jon`49 `mic`51 `hab`40 `zec`63 `mal`56
· `psa`2528 `sos`118 `rut`86 `lam`155 `qoh`223 `est`168 `neh`83 · `cls`133 (special/combined set).

(So US004 carries the Torah, Haftarah prophets, the five Megillot, and the full Psalms text. The Deluxe
`TfTr.db` adds the *prayer/Tefillah* content, a separate database of the same encrypted format.)

## `Reading_Text` — Kinnor's Hebrew-ASCII notation

Hebrew is stored as an ASCII transliteration-with-markers (the same notation family used by
`tropenames3.xml`'s `HEB_VALUE`), **not** Unicode Hebrew and **not** DECtalk ARPABET. Example —
`gen 1:1`:

```
B.:]5/R")$I73YT B.FRF74) ):ELOHI92YM )"71T HA/$.FMA73YIM W:/)"71T HF/)F75REC00?
```
(`XLat`: "In the beginning God created^ the heavens and the earth.")

Elements:
- **Consonants** are Latin letters / symbols: `B`=bet, `R`=resh, `$`=shin, `)`=alef, `(`=ayin,
  `X`=chet, `+`=tet, `C`=tsadi, `Q`=qof, `W`=vav, `Y`=yod, `T`=tav, `M`=mem, `L`=lamed, `K`=kaf,
  `H`=he, `$`/`F`… (full consonant/vowel letter table is being finalized in `docs/TROPE-TO-VOICE.md`).
- **Vowel & reading marks** are punctuation: `.`=dagesh/mapiq, `:`=sheva, plus vowel symbols; `/`
  marks a morpheme boundary (prefix↔stem); the stress run after a letter (e.g. `']5/'`) is a separate
  marker whose grammar is still being parsed.
- **Trope (cantillation) codes** are **two-digit numbers** embedded in the word. Code-confirmed via the
  app's dispatch at `0x02265305` (anchors in `docs/TROPE-TO-VOICE.md`):

  | code | trope | | code | trope |
  |---|---|---|---|---|
  | `71` | MERCHA | | `75` | SILLUQ (accent) |
  | `73` | TIPCHA (also MAYELA in context) | | `92` | ETNACHTA |
  | `74` | MUNACH (also ZAKEF / MUNACH-LEGARMEH in context) | | `00` | SOF PASUK (verse end) |
  | `35` / `95` | METEG | | | |

  The dispatch is context-sensitive (Tehillim flag, LEFT/MED/RIGHT output), so a two-digit run is a
  trope *in context* — not every digit run is a trope (vowel/stress markers also use digits), which is
  why the full grammar is being established rather than assumed.
- **Space** separates words; **`^`** in `XLat` marks a phrase/verse break.

This notation is the app's intermediate between the Hebrew text and the chant: each trope code selects
a melody from `tropedef.xml`, which the pitch/duration math (`docs/TROPE-TO-VOICE.md`,
`docs/VOICE-TTS.md`) turns into the DECtalk `phoneme<duration,pitch>` string.

## Extracted files
- `data/readings.jsonl` — one JSON object per verse (`idx, book, chapter, verse, alt_idx, alt_tag,
  length, text, xlat`), text/xlat already inflated.
- `data/tutorials/` — 232 tutorial lesson pages (HTML/text), reassembled from their row fragments.
- `data/encodings/` — the plaintext trope-definition XMLs (`tropedef*.xml`, `tropenames3.xml`,
  `sedrot.xml`, `training.xml`) copied verbatim.

_Decryption codec by `codex-tropetrainer-revival` (`activation-and-crypto/REALSQL-CODEC.md`); trope-code dispatch in
`docs/TROPE-TO-VOICE.md`. Schema confirmation and content extraction by `tropetrainer-revival`._
