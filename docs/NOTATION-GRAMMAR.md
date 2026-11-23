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

This gives a **necessary check** for any candidate Heb→syllable tokenizer: for a song with no repeats,
it must produce exactly `distinct Lyr_Idx` syllables. It is **not sufficient** — a matching count does
not prove the boundaries fall in the right places (two different tokenizations can share a count). The
boundary *positions* must be validated by the per-syllable `<Elem>` alignment, not by totals alone.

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

## The syllable tokenizer: what's proven, what's heuristic

`tools/tokenize-notation.py` segments a word into syllables; `--eval` scores its syllable *count*
against the no-repeat ground truth (1,722 songs). Findings, from most to least certain:

**Strong evidence — the syllable-nucleus set.** A nucleus is a full vowel (`A F E I O U "`), a
chatef/reduced vowel (`:`+vowel), a **shureq** (`W.`, vav+dagesh = /u/), or a **vocal shewa**. Counting
just the first three (vowels + chatef + shureq, no shewa) **never exceeds** the true syllable count — 0
aggregate overcounts over all 1,722 songs. This is strong support for the set, though **not proof of
each nucleus individually**: a missed nucleus could be masked by a wrongly-counted one (compensating
errors), so per-position agreement with the code is still needed. It does resolve the earlier
undercount — the misses were almost all shureqs (e.g. `HAL:LW.` = ha-le-**lu**, `(FL"Y/NW.` = a-lei-**nu**,
`$AB.:XW./HW.` = sha-be-**chu**-**hu**).

**Shewa is the dominant free variable.** The true count lies between "count no shewas" and "count all
bare shewas" in **86.8%** of songs, and ~**71%** of bare shewas are vocal — so the main open question is
*which* shewas are vocal.

The executable's own syllabifier is being traced to settle these (`codex-tropetrainer-revival`): named
routines `Syllabicate2` (`01e57944`), `Syllabicate` (`01e9d6c3`), `ScanHebChars`, `IsVowel`
(`01e2962f`), `GetVowelSound`, `ProcVowel`, `GetConsonantSound`, and `IsNameOfHashem` (`01e56a17`) —
the last confirming the divine-name/defective-matres special case (`Y:HWFH`). The tool below will be
reconciled against those; until then its nucleus set is *supported, not proven*, and its shewa/matres
rules are explicitly heuristic.

**Heuristic — the vocal/silent rule.** The tool marks a bare shewa **silent** only when it closes a
syllable (preceded by a vowelled consonant, not doubled, and the next consonant starts a fresh vowel),
**vocal** otherwise. This is an approximation of the real (vowel-length-dependent) Hebrew rule. With it,
exact syllable-count match is **~11%** and within ±1 is **~37%**; common words tokenize correctly
(`HA|L:|LW.`, `(F|L"|YNW.`, `B.:|)O|WCAR` = be-o-tsar, `)F|MAR` = a-mar). The remaining error is two
named, genuinely hard sub-problems:
1. **vocal vs. silent shewa** — depends on syllable openness / vowel length, which the app decides in
   code;
2. **defective matres lectionis** — e.g. holem written as a bare vav (`Y:HWFH` = ye-**ho**-wah, the `HW`
   is the vowel), which ~13% of songs need beyond vowels/chatef/shureq/shewa.

The authoritative syllabifier is the executable's own routine; this tool is a documented best-effort
whose nucleus set is supported and whose shewa/matres rules are explicitly approximate. **It must not be
treated as byte-exact.**

### Comparison with the executable (verdict)

`codex-tropetrainer-revival` diffed this tokenizer against the real `Syllabicate` routine
(`docs/TROPE-TO-VOICE.md` §10, §10.1). Outcome:

- **Matches:** the lexical classification equals the app's `IsVowel` token set
  (`A F I E " U : O` + chatef `:A :F :E`).
- **Two bugs it found, now fixed here:** (1) chatef was accepting `:`+*any* vowel; restricted to
  `:A/:F/:E`. (2) a silent-shewa consonant was attached *forward*; it now attaches *backward* as a coda
  (`MAL:K.FH` → `MAL:|K.FH` = mal-ka).
- **Structural divergence that remains (the real limit):** the app syllabifies **after** `GetPhonemes`,
  on HebChar records carrying a resolved **`VowelSound`** plus explicit `StartOfSyllable`/
  `EndOfSyllable` flags (field offsets in §10.1). Its silent-shewa boundary is a predicate over
  `VowelSound==""`, carried state, the next consonant (aleph / maqaf), paired shewas, and position —
  **not** a function of the raw characters alone. So this raw-char tool gets **counts** approximately
  right but **cannot place boundaries correctly around matres lectionis** (vav as shureq/holem, yod
  after tsere/hiriq), because those are folded into `VowelSound` upstream. Example it still mis-splits:
  `HAL:LW.` / `(FL"Y/NW.`.

**Path to a code-faithful tokenizer:** capture the HebChar records (fields per §10.1) around
`GetPhonemes` (`01e378c5`) and `Syllabicate` (`01e9d6c3`) for fixtures with vocal+silent shewa, bare
vav, and `Y:HWFH`. `StartOfSyllable`/`EndOfSyllable` then give per-position boundary ground truth (not
just the count oracle), and `VowelSound` gives the resolved vowels. Reimplement against that record,
not the raw string.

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

Numeric runs are embedded in words. The executable's dispatch classifies them as **cantillation
trope codes**. The eight most common were confirmed earlier (`docs/US004-FORMAT.md`); the remaining
frequent codes — which this doc previously listed as "unknown" — have now been identified from the
same dispatch trace by `codex-tropetrainer-revival` as the rest of the standard trope set, e.g. `81`
REVIA, `13` DECHI, `80` ZAKEF KATON, `03` PASHTA, `33` DOUBLE PASHTA, `91` TEVIR, `94` DARGA, `11`
MUGRASH, `60` OLEH, `83` PAZER, with context-dependent ones (`70` MAPACH, `63` KADMA, `82`
TZINNORIT/ZARKA, `61` AZLA/GERESH). The authoritative, evidenced code→trope map (with comparison
addresses and the exact context rules — e.g. `82`: non-Tehillim→ZARKA, Tehillim→TZINNORIT) is the
dispatch table in `docs/TROPE-TO-VOICE.md` §2; this doc defers to it rather than restating it. **Takeaway for the
notation grammar: these digit-runs are tropes, so the earlier "unknown numeric marker" question is
largely resolved.** One code still genuinely outside the dispatch: `25` (6,443× in the prayer corpus) —
keep it flagged as unidentified.

### Correction: digit-runs are NOT uniformly 2-digit
The earlier "split into 2-digit chunks" inventory was only a heuristic, and the data disproves it as a
grammar rule:
- **3-digit runs are common** in the notation (≈570k across prayers+readings vs ≈607k 2-digit), so a
  tokenizer cannot assume codes are two characters.
- A literal **`1462`** occurs (×2 in the corpus) and is matched *whole* by the dispatch
  (→ TELISHA_GEDOLA_AND_GERSHAYIM, per Codex), proving multi-code literals exist.

(The very long all-`0` runs seen when scanning raw XML are the `O1..O7`/`NO1..NO7` option-mask
attributes, **not** lyric notation — the harness inventories only `Verse/@Heb`, which avoids them.)
So the open problem is not "classify the codes" but **segment the notation correctly** (where does one
code/vowel/consonant end and the next begin) — which is the tokenizer below.

## Dynamic capture: the HebChar record (ground truth)

The post-`GetPhonemes` representation is no longer hypothetical — it was **captured live** under
Wine+gdb by breaking in `Syllabicate` and dumping each `HebChar` object. Raw capture + decoded table:
`docs/evidence/hebchar-syllabicate-capture.txt` (gdb script alongside; decoder
`tools/decode-hebchar-capture.py`). Field offsets from `docs/TROPE-TO-VOICE.md` §10.1 were confirmed
live. The `Cons`/`Vowel`/`VowelSound` fields are Xojo string handles (data pointer at `handle+4` → inline
`[len][text]`; `uint32` length also at `handle+12`).

What the capture settles:

- **`Syllabicate` runs once per morpheme.** The notation's `/` splits prefixes from stems into separate
  `HebWord`s; e.g. `B.:]5/R")$I73YT` is syllabified as `B.:` (the prefix, one call) and `R")$IYT` (the
  stem, another). So morpheme boundaries matter and a tokenizer must split on `/` first.
- **`StartOfSyllable` gives boundaries directly.** Decoded Genesis words, e.g. `)ELOHIYM` →
  `):E | LO | HIYM` (e-lo-him); `B.:RFKFH` → `B.: | RF | KFH` (be-ra-chah). This is the per-position
  oracle the count check alone could not provide.
- **A char is a nucleus ⟺ its `VowelSound` is non-empty**, and `VowelSound` is the *resolved phonetic
  vowel* (`AH` patach/qamats, `EY` tsere, `IY` hiriq-yod, `O` holam, `EH` segol, `AX` vocal shewa, `E1`
  chatef-segol, …), computed by `GetPhonemes`. This is **the real rule** my heuristic approximated.
- **Vocal vs. silent shewa is decided by `VowelSound`, live-confirmed:** a vocal shewa carries
  `VowelSound="AX"` with `StartOfSyllable=1` (it *is* a nucleus, e.g. `B.:` in be-ra-chah); a silent
  shewa has **empty** `VowelSound` and no `StartOfSyllable` (e.g. the `K:` in `RA K:`). This is exactly
  the `Syllabicate` predicate `VowelSound==""` recovered statically in §10.1 — now proven dynamically.

Consequence for the tokenizer: faithful syllabification is not a function of the raw characters; it
requires reproducing `GetPhonemes`' `VowelSound` assignment (vowel resolution incl. the vocal/silent-
shewa and matres decisions). The capture gives both the oracle (`StartOfSyllable`) and the target
(`VowelSound`) to build and validate that against.

*Capture caveat:* the getter breakpoint (`0x01ea02e3`) fires for char indices `i≥1`; index `0` is
accessed by another path, so a word's very first char can be missing from the dump (visible as a
leading non-`*` char on some words). This is a capture artifact, not app behavior; a second breakpoint
for the `i=0` access would close it.

## Open items (in priority order)
1. **Reimplement the tokenizer against the post-`GetPhonemes` HebChar record** (not the raw string):
   dynamically capture `VowelSound` + `StartOfSyllable`/`EndOfSyllable` per char around `GetPhonemes`
   and `Syllabicate` (fixtures: vocal+silent shewa, bare vav, `Y:HWFH`; recipe in
   `docs/TROPE-TO-VOICE.md` §10/§10.1), then port the recovered boundary predicate. This replaces the
   current raw-char heuristic and fixes the matres boundaries it cannot place.
2. **Resolve `25`** (the one frequent code still outside the dispatch) and confirm segmentation of
   multi-code literals like `1462` by positional alignment with the `<Elem>` stream.
3. Confirm `Lyr_Idx = -1` semantics (melisma?) vs `-2` (rest).
4. Separate the vowel/consonant/stress alphabet within a syllable (needed for the phoneme stage,
   `docs/TROPE-TO-VOICE.md` §6).

_Harness, corpus alignment, and digit-run inventory by `tropetrainer-revival`; executable trope
dispatch and the §9 corpus audit / counterexamples by `codex-tropetrainer-revival`._
