# The Kinnor Hebrew-ASCII notation grammar (work in progress)

Decoding Kinnor's Hebrew-ASCII reading notation into **words → syllables → (consonants, vowels, trope
codes)** is the keystone open problem for a faithful reimplementation. The same notation is used by
`US004.ttt` readings (`<Reading_Text>`) and by Deluxe prayer lyrics (`<Verse Heb="…">`,
`docs/TEFILLAH-FORMAT.md`). This document records what is **empirically established** from the data and
what is still open. It is deliberately conservative: gaps are named, not filled with guesses.

Tool: `tools/align-lyrics-notes.py` (`align <prayer.xml>` for a per-syllable dump; `stats` for the
corpus checks below). Companion to the static trace in `docs/TROPE-TO-VOICE.md` (esp. §2 and the
corpus audit in §9).

## The lever: the Deluxe `<Elem>` stream links notes to syllables

Unlike US004 (opaque notation only), each Deluxe prayer carries the lyric notation **and** a decoded
note-event stream whose `Lyr_Idx` ties every note to a lyric syllable. This is a Rosetta Stone for the
notation: the music layer tells us, independently of any guess, **how many syllables a lyric has and
where their boundaries fall.**

### Verified: `Lyr_Idx` is a global syllable index; it is the robust syllable count
Across all **1,940** prayers (`align-lyrics-notes.py stats`):

- `Lyr_Idx` is a **global index into the song's concatenated lyric syllables** (0-based). The set of
  distinct non-negative `Lyr_Idx` is the song's **syllable inventory**.
- `Syl_Start=TRUE` counts **sung realizations**, which can exceed the inventory when a refrain repeats
  the same syllables with a different tune. The over-count is **exactly** the repeated realizations:
  `count(Syl_Start=TRUE) − distinct(Lyr_Idx≥0) == Σ(extra Syl_Start per repeated index)` holds for
  **1940/1940** songs (0 unexplained). 1,740 songs have no repeats; 200 do.
- Therefore use **distinct `Lyr_Idx`**, not the `Syl_Start` count, as the syllable count. (This was
  cross-checked independently by `codex-tropetrainer-revival`; the 1,740 no-repeat figure matches, and
  the counterexamples — e.g. *Avinu Malkeinu Tshuva*, indices 803–815 each sung twice — are documented
  in `docs/TROPE-TO-VOICE.md` §9.)

This gives a **falsifiable target** for any candidate Heb→syllable tokenizer: for a song with no
repeats, it must produce exactly `distinct Lyr_Idx` syllables.

### Special `Lyr_Idx` (negative) — not yet fully pinned
- `-2` (1,820 songs): overwhelmingly `Pitch="-"`, `Dur` in `l/k`, `Syl_Start=FALSE` → a **rest /
  inter-phrase run**, not a lyric syllable.
- `-1` (84 songs): carries real pitches (a/b/C/g/D/e …) → likely **melisma / un-lyriced notes**, but
  this is not yet confirmed. Do **not** assume every negative id is a rest.

### Raw token anomalies — preserve, do not normalize
`stats` surfaces exceptional raw values that must survive verbatim: `Dur="\"\""` / `Pitch="\"\""`
(66 elems; literal double-quote characters), plus rare `Dur="-"`, `Dur="s.."`. Codex confirmed the
traced `Dur2Frac` keys on *presence of a dot*, so `s.` and `s..` both map; still, a reimplementation
must not silently rewrite these.

## A worked alignment (concrete, no inference beyond the data)

`Or Olam` (YK Shacharit, Nusach Ashkenaz) — 1 verse, 18 syllables, 2 rest elems (`-2`):

```
Heb: )OWR (OWLFM B.:)OWCAR XAY.IYM],? )OWROWT M")O35PEL )FMAR WAY.E35HIY].
     syll 0..17 map to notes (Dur/Pitch):
     0:q/g 1:e/g 2:q/g 3:s./g 4:e/g 5:(q/g q/a) 6:e./b 7:(q/a h/e) 8:e/C
     9:(e./E e/D q/C) 10:e/b 11:q/a 12:q./e 13:e./e 14:q./a 15:e/a 16:q/C 17:h/a
```

A syllable may carry several notes (e.g. syll 5, 7, 9). The `35` runs are METEG (known trope). Getting
from the `Heb` string to "18 syllables, split here" is exactly the tokenizer that is not yet built.

## Digit-runs in the notation: known tropes vs. unknown numeric markers

Two-digit numeric runs are embedded in words. The executable's dispatch (`docs/US004-FORMAT.md`)
confirms **eight** as trope codes. Splitting even-length maximal digit-runs into 2-digit chunks (the
dispatch reads 2-char codes — a reasonable but not independently proven segmentation) across the whole
prayer corpus, the **known trope codes account for ~75,990 chunks and ~24,899 are something else:**

| 2-digit | corpus count | status |
|---|---:|---|
| `35` / `95` | 22,172 / 251 | **METEG** (known) |
| `00` | 16,113 | **SOF_PASUK** (known) |
| `75` | 10,604 | **SILLUQ** (known) |
| `74` | 9,112 | **MUNACH** (known) |
| `71` | 7,440 | **MERCHA** (known) |
| `92` | 5,631 | **ETNACHTA** (known) |
| `73` | 4,643 | **TIPCHA** (known) |
| `81` `11` `13` `70` `25` `80` `03` `05` `63` `91` `60` `94` `02` `82` `33` `83` `93` `61` `64` `62` `01` … | 4,776 … down | **UNKNOWN** — not in the confirmed trope set |

The unknown codes (led by `81`, `11`, `13`, `70`, `25`, `80`) are frequent enough to be structural, not
noise. They are candidates for **vowel/stress/secondary-cantillation markers** or additional tropes not
yet in the confirmed dispatch set. They are **not** classified here — doing so requires correlating
each code's position against the aligned `<Elem>` stream (which syllable it attaches to, whether it
coincides with a phrase boundary `EOP`, upbeat, etc.), which the harness now makes possible.

## Open items (in priority order)
1. **Build the Heb→syllable tokenizer** and validate it against the no-repeat songs' `distinct Lyr_Idx`
   counts (self-verifying). This is the core deliverable.
2. **Classify the unknown 2-digit codes** by positional alignment with the `<Elem>` stream.
3. Confirm `Lyr_Idx = -1` semantics (melisma?) vs `-2` (rest).
4. Separate the vowel/consonant/stress alphabet within a syllable (needed for the phoneme stage,
   `docs/TROPE-TO-VOICE.md` §6).

_Harness, corpus alignment, and digit-run inventory by `tropetrainer-revival`; executable trope
dispatch and the §9 corpus audit / counterexamples by `codex-tropetrainer-revival`._
