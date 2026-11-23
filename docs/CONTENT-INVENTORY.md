# Content inventory — TropeTrainer 6

Every piece of **content/data** the program ships (as opposed to code libraries), what format it is,
whether it's encrypted, and the plan to extract it. Content root on disk is
`C:\ProgramData\Kinnor Software\Trope Trainer\` (plus the Deluxe-only Tefillah Trainer tree). Sizes are
from the Standard .422 install unless noted; Deluxe .428 differences are called out.

Legitimacy: owner's own install/discs; extraction is for preservation + a from-scratch reimplementation,
not redistribution.

## 1. Reading databases (the core content)

| file | size | format | encryption | holds |
|---|---|---|---|---|
| `Trope Trainer/US004.ttt` | 8,902,656 | REALSQLDatabase (SQLite) | **encrypted**, key `DaLifneiMiAtt` (entropy 8.00) | Torah/Haftarah/Megillot readings: per-word Hebrew text + vowels + trope assignment + music/timing |
| `Tefillah Trainer/TfTr.db` | 8,225,792 | REALSQLDatabase (SQLite) | **encrypted**, same format (entropy 8.00) | **Deluxe-only** prayer/service corpus: 1,940 prayers, 41 services |

Both decrypt with `DaLifneiMiAtt` via `REALSQLDatabase.dll` (the engine ships with the app). `US004.ttt`
is byte-identical between Standard and Deluxe. **Status: both decrypted and extracted** — US004 →
`data/readings.jsonl` (`docs/US004-FORMAT.md`); TfTr.db → `data/prayers/` + `data/services.json`
(`docs/TEFILLAH-FORMAT.md`). The Deluxe prayer `<Song>` XML additionally exposes the decoded
note-event stream (`<Elem Dur Pitch Lyr_Idx Syl_Start Syl_End …>`), a parallel corpus for the
trope→voice algorithm.

## 2. Trope / reading definitions — `Trope Trainer/Encodings/` (all plaintext XML, extractable now)

| file | size | entries | what it defines |
|---|---|---|---|
| `tropedef.xml` | 1,779,506 | 67 `<TROPEDEF>` | **the melodies**: per cantillation tradition (Ashkenazic Common, etc.), each trope's note(s)/pitch, duration, `KEY`, `PITCHBEND`, `AUDIOPITCHBEND`, `ASSIMILATE_PITCH/RHYTHM`, `ENCODING`. This is the trope→music source feeding the DECtalk pitch math. |
| `tropedef megillot.xml` | 434,294 (Deluxe 476,943) | — | megillot (Esther/Ruth/etc.) trope melodies |
| `tropedef Tehillim.xml` | 19,861 | — | Tehillim (Psalms) trope melodies |
| `tropenames3.xml` | 60,749 | — | trope **name dictionary** across traditions: each trope's name, `HEB_VALUE`, `HEB_CHAR_VALUE`, per-tradition `<CHR>` mappings |
| `sedrot.xml` | 233,463 | 95 `<READING>`, 1295 `<OPTION>` | the **reading catalog**: reading name → biblical verse ranges + aliyah structure (e.g. `KOHEN="GEN1:1-1:3"`, `R1="ISA42:5-42:7"`, `TYPE=Torah/Haftarah/Esther…`) |
| `training.xml` | 34,310 | — | tutorial/lesson structure (references `.RTF`/`.TXT` lesson files) |
| `custom sedrot.xml` | 36 | — | user custom readings (empty by default) |

`sedrot.xml` + `US004.ttt` are complementary: `sedrot.xml` says *which verses* a reading covers;
`US004.ttt` holds the *actual text + trope* for those verses. **Status: copy/parse directly.**

## 3. Audio

| file | size | format | notes |
|---|---|---|---|
| `Trope Trainer/Wav/Intro.mas` | 521,346 | **RIFF/WAVE** (plain WAV, `.mas` ext) | intro narration/music; playable as-is |
| `Trope Trainer/Wav/WavReadMe.txt` | 59 | text | "needed for iTunes exports" — `Wav/` is the iTunes export staging folder |

Chanting audio is **not** stored as files — it's synthesized at playback by DECtalk (see §5 and
`docs/VOICE-TTS.md`).

## 4. Fonts & settings (Deluxe media)

| file | size | format | notes |
|---|---|---|---|
| `Fonts and Registy/kinnor14.reg` | 659,114 | Windows .reg | Hebrew display fonts + registry settings installed by the Deluxe installer |

(Display/activation preferences at runtime live in the encrypted `KinnorP` — see `docs/TROPE-COLORS.md`.)

## 5. Voice engine & pronunciation (code-ish, but content-relevant)

| file | size | format | notes |
|---|---|---|---|
| `TropeTrainer6 Libs/US002.ttt` | 597,096 | PE32 DLL = **`dtUS.dll`** | the DECtalk US English synth engine (see `docs/VOICE-TTS.md`) |
| `TropeTrainer6/dtalk_hb.dic` | 8 | zero stub | Hebrew pronunciation dict is an 8-byte **all-zero placeholder** — Hebrew is handled by inline ARPABET phonemes + `[:lang he]`, not this file |

## Extraction plan (working through it methodically)
1. **US004.ttt** → decrypt with `DaLifneiMiAtt`, dump `sqlite_master`, document the schema, export one
   reading record end-to-end (text + trope). *(in progress — this is the current task)*
2. **Encodings/*.xml** → parse into clean structured data (trope→music table, trope-name table, reading
   catalog). Mostly direct.
3. **TfTr.db** → ✅ done: decrypted with the same codec, 1,940 prayers + 41 services extracted
   (`tools/extract-tefillah.py`, `docs/TEFILLAH-FORMAT.md`).
4. **Intro.mas** → already WAV; keep as-is.
5. Cross-link: `sedrot.xml` ranges ↔ `US004.ttt` text ↔ `tropedef.xml` melodies ↔ DECtalk (the
   algorithm doc, `docs/TROPE-TO-VOICE.md`).

_Inventory by `tropetrainer-revival`; DB key, voice-engine identity and the trope→voice chain traced by
`codex-tropetrainer-revival` (`docs/RE-codex-notes.md`)._
