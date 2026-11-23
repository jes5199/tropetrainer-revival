# TropeTrainer 6: from a reading to a DECtalk command

This is the algorithm investigation for the web reimplementation. It connects
the original XML formats, traced x86 routines, and a live Genesis command
capture. It is **not yet a complete compatibility specification**: the reading
internal text notation, context-selection precedence, full phoneme rules, and a complete
word-level capture remain unresolved. Those gaps are identified at their point
in the pipeline rather than filled with plausible musical rules.

Evidence applies to the saved v6 overlays used in [RE-codex-notes.md](RE-codex-notes.md).
Addresses are virtual addresses in that dump layout, not portable offsets for
arbitrary builds. The live capture was supplied by the Claude collaborator.
[VOICE-TTS.md](VOICE-TTS.md) covers the native DLL boundary and playback setup.
Where that earlier overview calls the pipeline fully specified or labels the
captured integer as Hz, the narrower evidence qualifications here apply.

The code dump `dump_overlay_a.bin` has SHA-256
`2f2acb53a2d7d9c4e48a89cc74af3403e7151d7a1d7bc2ee0eb7864a3fbe6667`.
Annotated evidence is retained for [GetPitchNumber](evidence/tts-pitchnumber.txt),
[Dur2ms](evidence/tts-dur2ms.txt), and
[Dur2Frac](evidence/tts-durationparse.txt). Linear disassembly may display
exception metadata as instructions; use the traced control flow, not every
line of the listing as executable code.

## 1. The pipeline and its representations

```mermaid
flowchart LR
  R[Reading data: words, syllables, trope assignments] --> C[Style and context selection]
  X[XML melody definitions and naming tradition] --> C
  C --> N[Ordered note events and phoneme-bearing elements]
  N --> P[Note parsing and transposition]
  N --> D[Duration decoding and tempo]
  N --> H[Phoneme selection and vowel handling]
  P --> F[Calc_DT_String]
  D --> F
  H --> F
  F --> S[Voice header, brackets, rest tokens, index markers]
  S --> L[US002.ttt L4: speak]
```

These are distinct formats. XML `DURATION="8"` is not eight milliseconds;
an XML pitch token is not a frequency; an internal fixed-point note number
is not the final integer written into DECtalk. A word with a multi-note trope
also needs a syllable/phoneme allocation rule before it can be synthesized.

## 2. Source data and file formats

### Reading database

`ProgramData/Kinnor Software/Trope Trainer/US004.ttt` is opened with
EncryptionKey `DaLifneiMiAtt`. The filename setter call is `01ba7a69`;
key construction and setter are `01ba7b1c..01ba7b71`.
The codec has now been reconstructed and US004 decrypted successfully, with
SQLite integrity_check returning ok. See [REALSQL-CODEC.md](../activation-and-crypto/REALSQL-CODEC.md)
and [the actual sqlite_master result](../activation-and-crypto/evidence/US004-schema.json).

The executable contains competing CREATE TABLE definitions. One `Readings`
definition includes `Reading_WordDescs`, `Reading_WordTropes`,
`Reading_WordPhonemes`, `Reading_Attribs`, `Reading_DText`, and `Reading_XLat`
blobs, alongside book/chapter/verse/index columns. Another has `Reading_Text`,
`Reading_Length`, alternate-reading fields, and translation fields. These are
schema candidates. **The actual US004 uses the second definition**, with
Reading_Text and Reading_XLat. These are zlib streams: all 78,192 nonempty
text/translation blobs across Readings and Tutorials inflated successfully.
There are 12,175 reading rows and 53,940 tutorial rows. Inflated reading text
is ASCII notation, not direct Unicode cantillation or a byte-per-word array.

Genesis 1:1 (row 3737) begins with the actual word token `B.:]5/R")$I73YT`.
The numeric trope dispatch is now confirmed for the Genesis markers below;
other punctuation/stress markers still require parsing. Full verse text and
the verified schema are in the codec document.

### Encoded Hebrew letters and numeric trope markers

The inflated reading and `tropenames3.xml` HEB_VALUE fields use the same
encoded-Hebrew notation family. For example, the naming XML spells TIPCHA
as `+IP.:]-XF73)`, MUNACH as `MUN.A74X`, MERCHA as `M"R:]-KF71)`,
ETNACHTA as `)ET:NAX:T.F92)`, and SILLUQ as `SIL.W.75Q00`.
These are accented Hebrew spellings, not DECtalk phonemes. HEB_CHAR_VALUE
is a separate hexadecimal display representation; it must not be substituted
for the source notation or interpreted as Unicode without further evidence.

The executable explicitly dispatches the following two-character codes:

| Source code | Internal name | Code comparison | Name assignment |
| --- | --- | --- | --- |
| `00` | SOF_PASUK | `02265305` | `0226534a` |
| `92` | ETNACHTA | `022653cc` | `02265414` |
| `73` | TIPCHA | `02265a7a` | `02265b10` |
| `74` | MUNACH | `02266905` | `02266a12` |
| `71` | MERCHA | `02266a94` | `02266ad7` |
| `75` | SILLUQ | `02267456` | `0226749e` |
| `35`, `95` | METEG | `02267520`, `02267555` | `022675c6` |

Thus the first Genesis word's `73` resolves to TIPCHA. The last word's `75`
and `00` are distinct markers, not a single code `7500`: the accent and verse
punctuation must both be retained. Do not generalize this into a rule that
every digit or digit run is a trope: the first word also contains `]5/`, whose
full parsing remains unresolved here.

The dispatch also produces LEFT/MED/RIGHT classification strings and modifies
flags based on reading type/neighbor codes. For example, the MUNACH branch
checks TEHILLIM and a neighboring `75` before setting an output flag.
Tradition-dependent labels such as MAYELA, ZAKEF, or MUNACH LEGARMEH are a
later context/naming issue; they do not make the numeric source codes unique
keys into HEB_VALUE strings. A name's HEB_VALUE can itself contain several
accent/stress markers. Use the executable's dispatch, rather than extracting
arbitrary digits from those display spellings to manufacture a lookup table.

Further dispatch branches resolve most of the initially unknown two-digit
chunks reported by the prayer alignment harness. This is executable evidence,
not classification by the chunk's frequency or position:

| Code(s) | Assigned name | Comparison address | Assignment address |
| --- | --- | --- | --- |
| `01`, `31` | SEGOL | `02265496`, `022654cb` | `02265541` |
| `60` | OLEH | `022655c3` | `0226560b` |
| `64` | ILLUY | `0226568d` | `022656d0` |
| `65` | SHALSHELET | `02265752` | `0226579a` |
| `80` | ZAKEF_KATON | `0226581c` | `02265864` |
| `85` | ZAKEF_GADOL | `022658e6` | `0226592e` |
| `13` | DECHI | `022659b0` | `022659f8` |
| `81` | REVIA | `02265b92` | `02265bda` |
| `91` | TEVIR | `02265c5c` | `02265ca4` |
| `02`, `82` | ZARKA / TZINNORIT; see below | `02265d26`, `02265d5b` | `02265e33`, `02265ef8`, `02265f8f` |
| `03` | PASHTA | `02266065` | `022660ad` |
| `33` | DOUBLE_PASHTA | `0226612f` | `02266177` |
| `10` | YETIV | `022661f9` | `02266241` |
| `11` | MUGRASH | `022662c3` | `02266306` |
| `61` | AZLA / GERESH; see below | `02266388` | `022663e3`, `02266412` |
| `62` | GERSHAYIM | `022664b0` | `022664f8` |
| `83` | PAZER | `0226657a` | `022665c2` |
| `14`, `44` | TELISHA_GEDOLA | `02266644`, `02266679` | `022666ef` |
| `1462` | TELISHA_GEDOLA_AND_GERSHAYIM | `02266771` | `022667b9` |
| `84` | KARNEI_FARAH | `0226683b` | `02266883` |
| `72` | MERCHA_CHEFULAH | `02266b59` | `02266b9c` |
| `70` | MAPACH | `02266c1e` | `02266d15`, `02266da9`, `02266e75` |
| `94` | DARGA | `02266f4b` | `02266f8e` |
| `63` | KADMA | `02267010` | `0226711d` |
| `04`, `24` | TELISHA_KETANA | `0226719f`, `022671d4` | `02267245` |
| `93` | YERACH_BEN-YOMO | `022672c7` | `0226730a` |
| `05` | PESIK | `0226738c` | `022673d4` |

For `61`, Boolean local `-12` selects AZLA when true, GERESH when false
(`022663cb..02266412`); the originating Boolean's complete semantics are not
yet traced. For `02`/`82`, a non-Tehillim reading selects ZARKA. In Tehillim,
`82` selects TZINNORIT and the other case selects ZARKA. These branches also
set output flags and placement strings, so the name table alone is not a
complete replacement for the method. The MAPACH/KADMA branches likewise
contain Tehillim/neighbor-dependent flag logic.

**`1462` is explicitly compared as one literal string.** A frequency inventory
that splits it into `14` and `62` is useful for exploration but must not be
mistaken for the runtime grammar. This does not establish whether that compound
is passed directly from a raw digit run or constructed upstream. Code `25`
was not identified in this dispatch and remains unresolved; neither absence
here nor its frequency proves it is a vowel or stress marker.

The app has methods named `GetPhonemes` (`01e378c5`) and `ProcTrope`
(`01e995b0`), plus members across several classes named `sLyr_Phon`, `sPhon`, `iLyr_TropeGroup`,
`iTropeGroup`, `sLeftTropeName`, `iLeftTropeSyllable`, `sRightTropeName`,
`iRightTropeSyllable`, and extra-trope equivalents. This establishes a richer
internal word/syllable model than one trope ID per word; the names alone do
not define its serialization. See §11 for the distinction between HebWord,
Lyric, and Lyrics; the group IDs are not stored on HebWord.

### Melody and naming XML

The checked installed files have the following shapes:

| File | Observed structure |
| --- | --- |
| `tropedef.xml` | XML document with `TROPEDEFS` root; 67 styles, 2,301 TROPE nodes, 4,674 CONTEXT nodes |
| `tropedef megillot.xml` | XML fragment with 11 TROPEDEF styles; no single document root |
| `tropedef Tehillim.xml` | XML fragment with one TROPEDEF style; no single document root |
| `tropenames3.xml` | TROPENAMES root, 16 TRADITION nodes and 509 CHR nodes |

[The generated inventory](evidence/trope-xml-inventory.json) records hashes,
sizes, every observed tag/attribute spelling, value frequencies, and all style
attributes. Regenerate it with
`python3 tools/inventory-trope-xml.py /path/to/Encodings`. The two fragments
are wrapped in a synthetic root **only for inventory parsing**. This does not
claim that the app loads them by the same mechanism.

The main file's SHA-256 is
`1952c2dd15c5dd93625022f78e6094027fe87c7b8e3b8a47b0bd71bcf3262c0b`.
Its 17,042 NOTE nodes include lesson-note prose as well as musical notes;
classify NOTE nodes by their parent path, not their tag alone.

### TROPEDEF attributes

| Attribute | Meaning and evidence limit |
| --- | --- |
| `NAME` | Style label; preserve verbatim, including whitespace |
| `TYPE` | Reading category; main file includes Torah, Haftarah, HaftarahBlessing, TorahBlessing, HiHoliday |
| `ENCODING` | Names a tradition, e.g. ASHKENAZ-COMMON NAMES; connects style with trope naming conventions, not a text byte encoding |
| `DESCRIPTION` | Human-readable description |
| `KEY` | Musical key text, e.g. F MAJOR, A MINOR, B- MAJOR; its complete effect on note spelling/transposition is not yet traced |
| `PITCHBEND` | Integer read at `0225b671`; passed into melody processing `0227fd9d` |
| `AUDIOPITCHBEND` | Integer read at `0225b48d`, stored to `0247d32f` at `0225b4e6..4eb`; added to final audio transposition |
| `ASSIMILATE_PITCH` | Uppercased and compared with TRUE at `0225a99f..0225aa44`; passed into melody processing; exact assimilation rule pending |
| `ASSIMILATE_RHYTHM` | Same Boolean parsing at `0225aa8b..0225ab30`; passed into melody processing; exact rhythm rule pending |
| `PREFER_FLATS` | Read at `0225b540`; spelling preference by name, downstream effect not yet fully traced |
| `ADJUST_HIGH_MILEIL_LAST_NOTE` | Observed TRUE/FALSE option; exact final-note adjustment pending |
| `TRUNCATE_EXTRA_UPBEATS` | Observed TRUE option; truncation criterion/order pending |
| `xPITCHBEND` | Observed spelling; do not silently alias it to PITCHBEND without evidence |

The main file has no true ASSIMILATE_PITCH value, but does contain true
ASSIMILATE_RHYTHM values. Absence of a true case in this file does not mean
the pitch-assimilation code is absent or that other files behave identically.
PITCHBEND and AUDIOPITCHBEND must remain separate parameters.

### TROPE, CONTEXT, NOTES, and NOTE

Each style contains named TROPE nodes, usually with several CONTEXT children.
Each CONTEXT contains an ordered NOTES list. TROPE attributes are `NAME`,
optional `DISP`, and, in Tehillim, `IS`. Display/alias semantics of DISP/IS
have not been fully traced.

The union of observed CONTEXT attributes is:

| Group | Exact spellings |
| --- | --- |
| Default | `DEFAULT` |
| Neighbors | `AFTER`, `BEFORE`, `AFTER_AFTER`, `BEFORE_BEFORE` |
| Phrase membership | `TROPE_GROUP`, `TROPEGROUP` |
| Word/stress | `ON_ONE_WORD`, `MONOSYLLABIC`, `MONOSYLLABLE`, `MILEIL` |
| Reading boundaries | `END_OF_ALIYAH`, `END_OF_BOOK`, `END_OF_CHAPTER` |
| Passage exceptions | `SONG_OF_MOSES`, `IN_CREATION_DAY`, `IN_JOURNEY`, `ATTRIB` |
| Display/alias candidates | `DISP`, `IS`, `is` |

The labels suggest their predicates, and the actual XML contains concrete
neighbor/boundary variants. Matching precedence, conjunction rules, and
fallback behavior are not yet established. In particular, preserve the
different spellings rather than guessing they are aliases. Values such as
`xxxDARGA` and `xTIPCHA` occur; their apparent disabling convention remains
an inference, not a parser rule.

Musical NOTE attributes are `PITCH`, `DURATION`, `UPBEAT`, `CONTINUE`, and
`EXTRA`. PITCH/DURATION can be empty. UPBEAT is usually TRUE when present.
CONTINUE and EXTRA are rare and cannot safely be discarded. Lesson NOTE
nodes instead use `NAME` and contain prose. NOTES itself has no observed
attributes.

### Passage overrides, lesson notes, and names

MELODY nodes under MELODIES carry `LOC` (e.g. GEN1:5), `TYPE` (`TIP` or
`ATTRIB`), `VALUE`, `STARTWORD`, `ENDWORD`, and optional `TIP` text. Word
bounds include 0 and 99 in the source; their sentinel/index semantics need
verification. They are not automatically safe zero-based array bounds.
The processing code explicitly reads these fields around
`0228f546..02291782`, adding contextual attributes and messages.

LESSON_NOTES has optional NAME; its NOTE/NAME entries contain explanations.
Both COMMENT and Comment tags appear and must remain distinguishable during
inventory. TROPENAMES/TRADITION/CHR provide naming/display conventions:
CHR has NAME, VALUE, HEB_VALUE, HEB_CHAR_VALUE and numerous context-prefixed
variants (e.g. ON_ONE_WORD_BEFORE_ETNACHTA_VALUE). The inventory lists every
variant, including irregular CHAR_VALUE versus HEB_CHAR_VALUE spellings.
Do not treat this naming file as the phonetic dictionary.

## 3. From context to note events

A concrete source example is Ashkenazic - Common Melody / Torah / PASHTA:

| Context | Ordered notes (pitch, duration, flags) |
| --- | --- |
| DEFAULT=TRUE | `(g,8,UPBEAT=TRUE)`, `(C,6)`, `(a,8)` |
| SONG_OF_MOSES=ChabadSongOfMosesZakefKaton | `(g,6,UPBEAT=TRUE)`, `(C,8)` |
| AFTER=DOUBLE_PASHTA | `(a,8)` |

This proves that the trope's melody depends on context and can contain
multiple notes. The XML's own explanatory material describes doubled Pashta
as distributing melody across the two marks. It does not by itself specify
the executable's complete syllable allocation algorithm.

`0227fd9d` receives the selected XML object, PITCHBEND, a numeric parameter
initially 76 in this caller, and Boolean options including both assimilation
flags. It is a large reading/melody processing routine, not just a pitch
adder. Note attributes are read in paths around `0223289e` (DURATION) and
`02233048` (PITCH), with further reads for other branches. DURATION is parsed
numerically, modified by conditional arithmetic, and carried into the internal
events. UPBEAT is read at `0224c6ca`. These paths still need full data-flow
reconstruction before claiming exact assimilation, upbeat removal, or ties.

## 4. Internal note grammar and final pitch

`GetPitchNumber` at `018444ae` returns `base * 256 + fractional_modifier`.
The final multiplication/addition is `01845c89..01845c9f`. Its note table is
case-sensitive in intent: uppercase and lowercase name different registers.

| Natural tokens | Base values |
| --- | --- |
| `C D E F G A B` | `72 74 76 77 79 81 83` |
| `c d e f g a b` | `60 62 64 65 67 69 71` |
| `3 4 5 6 7 1 2` | `48 50 52 53 55 57 59` |

The table also recognizes sharp/flat alternatives such as A#/Bb, G#/Ab,
and lowercase equivalents. Suffix `/` or `,` sets a modifier of -128;
`x` or `+` sets +128; `%` strips the suffix with zero modifier. Thus these
suffixes represent half-semitone changes in the fixed-point representation,
not octave changes. XML also contains spellings such as `b-`, `e-`, `2-`;
their normalization to the internal grammar is not yet fully mapped.
An unknown token must not be silently accepted as a known note in a new
implementation merely because the original routine has a zero-initialized
fallback.

`GetElementDTString` calls the parser at `0183f908`. For a non-rest event:

```text
N = GetPitchNumber(internal_note_token) / 256
T = selection_adjustment + Val(pitch_control_text) + AUDIOPITCHBEND
P = trunc_toward_zero(Round(13.75 * 2^((N + T - 9) / 12)) / 2)
```

The last operation is signed **integer division** by two, not a floating-point
division. The runtime makes several single-precision intermediate stores;
exact rounding parity at boundaries needs to reproduce those operations.
The selected adjustment is +6 for indices 0/1, 0 for 2/3, -6 for 4, -12 for 5.
The index is obtained through getter d0 and pitch text through getter d8;
the mapping from those indices to named UI voices remains unverified.

Evidence: fixed-point division `0183fd81`; transposition sum
`0183fc39..0183fc5b`; exponent `0183fdf0..0183fe7b`; multiplication
`0183fe8c..0183fea5`; Round `0183fedc`; integer division `0183ff21`.
Helpers `017197d1` and `0171a0c9` call RuntimePow and RuntimeRound.
The rest branch detects a zero parsed note and sets zero pitch.

This is an exponential semitone-to-frequency-shaped conversion. The observed
integer is definitively the DECtalk token argument, and the unit is now
confirmed to be **Hz**: `tropetrainer-revival-js` rendered the full captured
command string through a DECtalk-compatible engine and measured pitch args
`100/147/200` → `100.2/148.0/200.5` Hz (engine output 11,025 Hz, 16-bit mono).
So the formula yields the fundamental frequency in Hz directly.

## 5. Duration decoding and tempo

`Dur2ms` at `0183bf08` takes `(self, duration_string, bpm, multiplier)`:

```text
duration_ms = Round((60 / bpm) * D(duration_string) * multiplier * 1000)
```

`D` is vtable slot 17c, function `0185a78b`. It checks whether the string
contains a dot, lowercases it and takes its first character. Its table is:

| First character | D without dot | D with dot |
| --- | ---: | ---: |
| w or i | 1 | 1.5 |
| h or j | 0.5 | 0.75 |
| q or k | 0.25 | 0.375 |
| e or l | 0.125 | 0.1875 |
| s or m | 0.0625 | 0.09375 |
| t or n | 0.03125 | 0.046875 |
| f or o | 0.015625 | 0.0234375 |

The method metadata names D `Dur2Frac`. Its inverse `Frac2Dur` is at
`01887c69`: it maps the corresponding fractions back to the letter codes,
including dotted variants. This confirms an internal musical-duration
representation, but does not yet resolve which fraction is produced from
each XML DURATION value after the context/stress adjustments.

The analyzed caller uses multiplier 2 (`01840172..01840183`). Its bpm
argument is derived from an event field (default 72 when zero), multiplied
by global `0247d26f` and rounded. Do not assume the header's `[:rate 97]`
is this bpm: the header rate and explicit note-duration calculations are
different controls.

For an internal `e` token, bpm=72, multiplier=2, the result is 208 ms;
`e.` gives 312 ms. These are numeric examples of the traced helper, not
claims about the captured word. The preceding XML-number-to-internal-code
conversion remains an explicit gap. Feeding XML `"8"` straight into D
would not implement this table.

## 6. Phonemes and assembly

The installed `dtalk_hb.dic` examined in this pass is **eight zero bytes**.
It is not an available Hebrew-to-ARPABET lookup table. `[:lang he]` in a
command and a filename are insufficient evidence that a full dictionary is
present. `GetPhonemes` (`01e378c5`) and `ProcTrope` (`01e995b0`) are app-side
entry points for further tracing; the complete Hebrew/phoneme mapping is
not reconstructed here.

`Calc_DT_String` (`0181a9c4`, slot 124) accepts a phoneme string, integer
pitch, integer duration, several flags, and a secondary string. It has
branches for phoneme/vowel tokens including `~gr_u`, `~gr_a`, `~sp_o`,
`~iy`, `~sp_e`, `~uk_ey`, and `~ah`; it also handles variants such as OY,
US_OY, EI, US_EY, AHY, AU. This is not a universal one-character Hebrew
transliteration routine, and its language/voice alternatives cannot yet be
replaced with a single ARPABET table.

The positive-duration formatting block emits
`phoneme<duration_ms,pitch>` at `0181df19..0181e047`.
Other blocks emit `<0,pitch>` (`0181d591`, `0181daae`), so a zero duration
in the live command is not evidence of a zero-length XML note. Rest/bracket
paths emit strings such as `[_ <duration,>-]`; index markers and bracket
management are handled by `GetElementDTString` (`0183c1af`, slot 140).
This method also contains named-trope branches, not only generic note loops.

The output includes voice/language settings, phoneme-mode controls, index
markers, and bracketed phoneme material. Index numbers are synchronization
identifiers; their complete mapping to word/syllable/highlight indices is
still to be established. Do not equate marker 5 with word 5 merely from
its value.

## 7. Live Genesis evidence and worked arithmetic

The collaborator captured this prefix at the native speak call during
Genesis / B'reisheet Rishon playback:

```text
[:phon arpa on] [:volume set 99] [:index start 250]  [:name paul][:dv hs 105 gf 65] [:lang he] [:comma -40] [:period -140] [:volume att 70] [:rate 97][:mode reading on] [jh-][:index mark 5][B <0,147>A…
```

The ellipsis is debugger truncation, not literal input. The prefix confirms
that these headers and the `<duration,pitch>` syntax reach the synth.
It does not contain an entire word, the selected XML context, or the runtime
N/T values.

Here is an arithmetic consistency check, **not a reconstructed B'reisheet**:

```text
Assume N + T = 62.
13.75 * 2^((62 - 9) / 12) = 293.6647679...
Round(...) = 294
294 integer-divided by 2 = 147
Zero-duration phoneme branch -> B <0,147>
```

Multiple inputs can produce that sum: e.g. N=62,T=0 or N=61,T=1. The
truncated capture does not distinguish them. A legitimate word-level worked
example must provide the actual reading word/syllables, style/context,
normalized note tokens, voice adjustment, pitch controls, tempo, and complete
output string. Until those are captured, presenting this consistency check
as the word's provenance would be inventing evidence.

## 8. Native delivery and the remaining parity work

`TropeTrainer6 Libs/US002.ttt` is a PE32 DLL (internal name dtUS.dll).
App wrapper `DT_TextToSpeechSpeak` (`01f4a2d2`) dynamically loads export L4
(RVA 1060) and calls it at `01f4a661` as `(handle, C_string, 1)`.
Immediately before the call, the C-string pointer is `[esp+4]`; at native
L4 entry it is `[esp+8]`. Startup/configuration and wave-output exports are
listed in [VOICE-TTS.md](VOICE-TTS.md). They still require a tested standalone
harness; generating plausible text does not establish successful synthesis.

Capture the full C string to a file at the native boundary, rather than using
the debugger's abbreviated printed value. Capture settings and internal
note/phoneme elements at the same time. The collaborator observed that repeat
playback can use cached wave audio without calling L4 again; choose an uncached
reading or explicitly invalidate the cache through supported app behavior.

The remaining compatibility requirements are concrete:

1. Decode the inflated ASCII reading notation into word/syllable/trope fields;
   actual schema and zlib inflation are now verified.
2. Context predicate precedence, alias handling, and passage-override indexing.
3. PITCHBEND/KEY normalization, XML duration conversion, assimilation, upbeat
   allocation/truncation, continuation/tie behavior, and stress adjustments.
4. Full phoneme production and vowel-duration allocation for each pronunciation
   setting, including behavior of the zero-duration consonant branches.
5. ~~An untruncated fixture + replay test; frequency measurement for pitch units.~~
   **Done:** full Rishon command string captured
   (`docs/evidence/dectalk-speak-breisheet-rishon.txt`); rendered by an emulator,
   pitch unit measured = Hz. Per-morpheme syllable boundaries + VowelSound also
   captured (`docs/NOTATION-GRAMMAR.md` "Dynamic capture").

This document and the exhaustive inventory are the current evidence base for
those steps. The numerical pitch and duration helpers are traced; the full
reading-to-voice algorithm is not yet proven end to end.

## 9. Prayer XML as an independent alignment corpus

The extracted Deluxe prayer corpus in `data/prayers/` supplies both lyric
notation (`Lyrics/Verse/@Heb`) and stored note events (`Music/Elem`). See
[TEFILLAH-FORMAT.md](TEFILLAH-FORMAT.md) for extraction and format ownership.
An independent audit on 2026-11-23 parsed all **1,940 files / 485,317 Elem
nodes**. The original file with whitespace before its XML declaration was
parsed after stripping leading whitespace in memory, without changing it.

This corpus bridges the lyric notation and the internal duration/pitch tokens:
Elem carries `Dur`, `Pitch`, `Lyr_Idx`, `Syl_Start`, `Syl_End`, `Upbeat`,
`Carry`, `Pivot`, `EOP`, and `Motif_Tag`. Most duration/pitch tokens are direct
examples for the traced Dur2Frac/GetPitchNumber routines. These are stored
prayer note events, however, not proof of how the Torah XML context selector
generates the equivalent events from US004.

### Preserve exceptional tokens and repeated indices

The corpus is not limited to the ordinary note alphabets. Observed exceptions:

| Attribute/value | Event count | Handling constraint |
| --- | ---: | --- |
| Dur empty | 88,031 | Preserve; do not assign a quarter note by default |
| Dur literal `""` | 66 | Two quote characters, distinct from empty |
| Dur `-` | 7 | Outside the ordinary duration table |
| Dur `s..` | 6 | Dur2Frac checks for a dot's presence, not its count; its traced path gives the same fraction as `s.` |
| Pitch literal `""` | 67 | Two quote characters, distinct from empty |
| Pitch `-` | 29,455 | Requires the event/rest/continuation branch; not a named pitched note |

For each song, count distinct **nonnegative** Lyr_Idx values and compare them
with Elem nodes having nonnegative Lyr_Idx and Syl_Start=TRUE. These quantities
match in **1,740 songs**, but differ in **200**. Including negative-index
starts in the latter count reduces the matches to 1,722 songs. Therefore
`distinct lyric indices == syllable-start count` is a useful diagnostic, not
a universal invariant or sufficient proof of a correct tokenizer.

Concrete counterexamples:

| Prayer filename | Distinct nonnegative indices | Nonnegative start events |
| --- | ---: | ---: |
| `1.1.1.428.3.6d_Chol_Mincha_Orth_Avinu Malkeinu Tshuva_Slicha_A.R.xml` | 839 | 863 |
| `1.1.1.460.3_Chol_Mincha_Orth_Aleinu_1st part_tune.xml` | 430 | 438 |
| `1.1.1.460.4_Chol_Mincha_Orth_Aleinu_1st 2 parts_tune.xml` | 430 | 454 |

In the first example, indices 803 through 815 each have two Syl_Start events;
additional indices also repeat. This establishes repeated realizations of an
index in the stored events, without yet explaining whether options, musical
repetition, or another mechanism selects their playback. An alignment model
must allow one lyric index to participate in multiple note runs.

Negative indices are sentinels, not Python-style indices into the lyric list.
For example, the Ashrei study-minor file's Elem Idx=9 has Lyr_Idx=-2,
Pitch=`-`, Dur=`l`, Syl_Start=FALSE, Syl_End=TRUE. A Hallel example has
Lyr_Idx=-1 with Pitch=`-`, Dur=`k`, EOP=MINOR, and both boundary flags FALSE.
Other -1 events contain pitched notes. These observations alone do not make
every negative-index event a rest or every `-` token a tie. The code path and
audio behavior still determine that distinction.

The alignment work should compare ordered index runs, flags, and selected
lyric/options alongside totals. It can then supply a real syllable-to-note
fixture for the phoneme formatter, without assuming that a single count
validates the full notation grammar.

## 10. Locating the authoritative syllabifier

The HebWord class metadata and vtable initialization at `01e22b25`–
`01e22bd1` identify the following methods in the saved v6 overlay. These
addresses use the same `015e0000` overlay base as the earlier traces.

| Method | Entry | Vtable byte offset |
| --- | --- | --- |
| ReEncode | `01e25424` | `00` |
| IsVowel | `01e2962f` | `04` |
| ScanHebChars | `01e29b1c` | `08` |
| GetPhonemes | `01e378c5` | `0c` |
| IsNameOfHashem | `01e56a17` | `10` |
| Syllabicate2 | `01e57944` | `14` |
| MarkAccentedSyllables | `01e61bc8` | `18` |
| ParseSound | `01e6b829` | `1c` |
| GetVowelSound | `01e6bbb4` | `20` |
| GetConsonantSound | `01e75544` | `24` |
| GetDisplayChars | `01e7bfee` | `28` |
| ProcConsonant | `01e90972` | `2c` |
| ProcVowel | `01e98662` | `30` |
| ProcTrope | `01e995b0` | `34` |
| IsSimilarVowel | `01e9c8ed` | `38` |
| Syllabicate | `01e9d6c3` | `3c` |

The inspected ReEncode path calls ScanHebChars at `01e2583a` when its input
string is nonempty, then MarkAccentedSyllables at `01e25876`, GetPhonemes at
`01e258ab`, **Syllabicate** at `01e258c3`, and MarkAccentedSyllables again at
`01e258d7`. Thus Syllabicate, rather than the similarly named Syllabicate2,
is the first target for reproducing this path. Phoneme processing precedes
this syllabification pass; a replacement cannot yet assume it operates on
unmodified input characters. Syllabicate receives self and two additional
32-bit arguments, taken from the locals passed by reference to GetPhonemes.
Their meanings remain unassigned.

IsVowel compares the tokens `A`, `F`, `I`, `E`, `"`, `U`, `:`, `O`, `:A`,
`:F`, and `:E`, returning true for a match. This is lexical classification,
not evidence that every shewa produces a syllable. In Syllabicate, literal
`:` comparisons occur at `01ea1d66`, `01ea3a93`, `01ea49ae`, `01ea4d4d`, and
`01ea4e54`. Candidate vav/holem branches compare `W` and `O` at
`01ea0352`/`01ea0459`, `01ea109c`/`01ea1195`, and
`01ea35ee`/`01ea36f5`. These are branch anchors, not yet a transcription of
the conditions governing vocal shewa or defective matres.

For a live fixture, stop immediately before and after the call at
`01e258c3`: the return address is `01e258c6`. At Syllabicate entry, self is
at `[esp+4]` and the two remaining arguments are at `[esp+8]` and
`[esp+12]`. Capture the same HebWord and character records before and after
GetPhonemes as well, to separate sound normalization from syllable assignment.
Use words containing shewa, bare vav, and `Y:HWFH` as separate fixtures;
IsNameOfHashem is an additional candidate for the last case, not proof of
a general bare-vav rule.

Remaining work: map HebChar fields, reconstruct the contextual predicates in
these branches, and validate ordered syllable boundaries against the prayer
Elem records. Aggregate nucleus counts, including absence of overcounts,
cannot establish each individual nucleus or rule out compensating errors.

### 10.1 Comparing the heuristic tokenizer with the executable

Review target: `tools/tokenize-notation.py` from `cc3c47a`. The findings below
distinguish a Python behavior from a recovered executable predicate. They do
not yet constitute a replacement syllabifier.

**Grouping defect in the Python implementation:** running
`python3 tools/tokenize-notation.py 'MAL:K.FH'` returns `MA | L:K.FH`. Its own
heuristic marks `L:` silent, but `syllabify` queues every intervening
non-nucleus unit into the next syllable. Only the final dangling units attach
backward. Thus its stated coda policy is not implemented for internal codas.
The executable's output for this particular fixture has not been captured.

**Character state is richer than the Unit model.** HebChar property metadata
starting at `01eb1cf1` supplies these offsets relative to the object pointer:

| Property | Signed byte offset |
| --- | ---: |
| Cons / Vowel | -4 / -8 |
| HasDagesh / HasMeteg / HasMaqaf | -9 / -10 / -11 |
| Trope / Cmd | -24 / -28 |
| StartOfSyllable / EndOfSyllable | -29 / -30 |
| PrimaryStress / SecondaryStress | -33 / -34 |
| StartOfWord | -35 |
| PreConsSound / PostConsSound | -40 / -44 |
| Transliteration / VowelSound | -48 / -60 |
| SpecialVowel / EndOfWord | -61 / -62 |

The string properties hold Xojo string handles; boolean properties are bytes.
The gap before VowelSound is real: do not infer offsets by packing this table.
These fields permit direct comparison of boundary positions before and after
Syllabicate. They also show what information a raw vowel-category model loses.

**One recovered shewa boundary branch:** on reaching `01ea479f`, the code
evaluates the following condition. `C` is the HebChars array, `i` is local
`[ebp-0x20]`, `limit` is the second non-self argument (`[ebp-0x18]`), and
`state7a` is the boolean local `[ebp-0x7a]`.

```text
!state7a
AND C[i].VowelSound == ""
AND C[i].Vowel == ":"
AND NOT (C[i+1].Cons == ")"
         AND (i == limit-1 OR C[i+1].HasMaqaf))
AND NOT (C[i].Vowel == ":" AND C[i+1].Vowel == ":"
         AND i == limit-1)
```

If true, `01ea4fe6` writes `C[i].EndOfSyllable = TRUE`, clears local
`state22`, and jumps to `01ea74ba`. The first tests are at `01ea479f`,
`01ea4890`, and `01ea49b9`; the next-aleph comparison is at `01ea4af0`;
next-HasMaqaf is read at `01ea4be0`; paired-shewa comparisons occur at
`01ea4d58` and `01ea4e5f`. `state7a` starts true (`01e9e492`) and is updated
to `!state22` at `01ea7890`–`01ea78a0`. Earlier branches can bypass this
block. Consequently this is a local **boundary** rule, not the complete
vocal/silent-shewa classifier. The latter must also reproduce the upstream
VowelSound decision in GetPhonemes and its callees.

This branch differs structurally from the heuristic: it uses the computed
sound, carried state, next aleph, maqaf, paired shewas, and a position argument.
Those dependencies must be retained before claiming byte-exact parity.

**Vav and holem:** the comparisons at `01ea0352`–`01ea058d` compute
`C[i].Cons == "W" AND C[i-1].Vowel == "O" AND C[i].Vowel == ""`,
setting local `[ebp-0x46]` accordingly at `01ea0693`/`01ea069d`, subject to
the enclosing control flow. This recognizes an unpointed vav after an
explicit holem; it does not establish a rule that any bare vav supplies a
missing nucleus. IsNameOfHashem contains literal H/W/H/Y tests, so the
`Y:HWFH` example must also be checked against that special-name path.

**Nuclei:** IsVowel's lexical set (§10) includes only `:A`, `:F`, `:E` as
explicit reduced-vowel tokens, whereas the Python parser labels colon plus
any of its seven vowels chatef. That is a classification discrepancy to
check at ScanHebChars, not yet proof of different output on valid corpus
inputs. Shureq and reduced-vowel *boundary behavior* still require a full
trace; absence of aggregate overcounts cannot prove those individual rules.

Follow-up remains: recover VowelSound assignment, all boundary-branch
priorities and state transitions, and validate individual character boundary
flags on fixtures. No heuristic replacement is justified by this partial
branch reconstruction alone.

## 11. Trope groups and context-selection precedence

### 11.1 Group capture belongs to Lyric, not HebWord

The registration metadata distinguishes these classes. All offsets below are
signed bytes relative to the Xojo object pointer; integers are 32-bit and
strings are handles, not inline text.

| HebWord member | Offset |
| --- | ---: |
| Chars | -4 |
| iWord / iVerse | -20 / -24 |
| iSylCount | -28 |
| LyrIdx | -148 |
| sLeftTropeName / iLeftTropeSyllable | -188 / -192 |
| iRightTropeSyllable | -196 |
| sExtraTropeName / iExtraTropeSyllable | -200 / -204 |
| sRightTropeName | -208 |

The left/right/extra members are registered at `01e24edf`–`01e251d4`.
HebWord has no iTropeGroup field; its offset -60 is OptionIDX.

| Lyric member | Offset |
| --- | ---: |
| sLyr_HText | -8 |
| iLyr_IDX | -12 |
| sLyr_Phon | -20 |
| iLyr_Syllable_In_Word | -32 |
| iLyr_Verse_Idx / iLyr_Word | -36 / -40 |
| sLyr_XLIT / sLyr_HDispText | -44 / -48 |
| sLyr_Book | -56 |
| iLyr_TropeGroup | -60 |
| bLyr_End_Of_TropeGroup (byte) | -61 |

Lyric.iLyr_TropeGroup is registered at `01e19345`–`01e19360`.
Lyrics.iTropeGroup is an indexed accessor over its Lyric objects:
**setter `01e1de65(self,index,value)`, getter `01e1e012(self,index)`**.
The setter checks the index against Count and writes the selected Lyric's
-60 field at `01e1df8a`. This assignment is a useful capture point:

```text
Breakpoint 01e1df8a (before the write):
  EAX = address of group field
  EDX = new group value
  Lyric object pointer = EAX + 60
  [EBP-0x10] = index into Lyrics
  [EBP-0x08] = Lyrics object
  [EBP+0x04] = return address identifying the assigning caller
```

Record the join fields above with each assignment. This captures group writes,
not a guarantee that a whole reading is finished; retain repeated assignments
and use the caller to establish pass completion. A post-grouping HebWord
breakpoint has not yet been established.

### 11.2 First matching non-default context wins

The context selector is `022218fb`. It obtains the named trope node through
`021ee677` at `0222264a`, then scans its children in increasing index order.
The loop index starts at zero (`02222fd0`), is compared with child count minus
one (`02222fd6` onward), and increments at `022264db`–`022264ee`.

For a non-default candidate, match starts true at `02224c99`. Supported
predicates are checked in sequence; a failure clears match and exits that
predicate sequence. For example, nonempty BEFORE differing from its supplied
neighbor clears match at `02224d3b` and jumps to `02225e6d`. On success,
`022261d1` stores the current index as the winner and `022261d7` exits the
child loop. **There is no specificity ranking or last-match replacement in
this loop.** Preserve XML child order.

A DEFAULT value comparing equal to TRUE stores the current index as fallback
at `0222495d`, then skips the non-default predicate sequence. If no non-default
context matches, the fallback child is retrieved at `02226bd4`–`02226be2`.
Consequently, when there is no match, repeated defaults resolve to the last
encountered default. No-default malformed input has not been characterized.

At the winning-index breakpoint `022261d1`, EDX is the child index,
`[EBP-0x78]` is the current context object, and `[EBP-0x80]` is its parent.
At `02227011`, the selector calls `0221dd51(selectedContext,"NOTES")`.
This helper scans **direct children**, compares XmlNode.Name with the requested
name, and returns the first match (`0221de70`, `0221de95`, `0221dea6`,
match exit `0221df4d`). Neither this helper nor this selector recursively
evaluates nested CONTEXT predicates. Flattening nested contexts into competing
siblings would therefore change this path's behavior.

The selector reads explicit attribute names including DEFAULT, BEFORE,
BEFORE_BEFORE, AFTER, AFTER_AFTER, ON_ONE_WORD, SONG_OF_MOSES, END_OF_ALIYAH,
TROPE_GROUP, TROPE_GROUP_POSITION, END_OF_CHAPTER, END_OF_BOOK, IN_CREATION_DAY,
IN_JOURNEY, START_OF_VERSE, MILEIL, ATTRIB, and MONOSYLLABIC. Treating arbitrary
XML attributes or spelling variants as equivalent predicates is not justified
by this trace. Exact operand meanings and all special-case tests still need
transcription.

Calls into this selector occur at `0229957c`, `02299aa8`, `02299bc1`,
`02299e8c`, `0229a002`, `0229a140`, `0229a2b2`, `0229a435`, `0229acf2`,
`0229b4df`, `0229b620`, `022a2eac`, `022a2fec`, `022a4490`, and `022a45d0`.
These provide capture points for the selected NOTES object in the surrounding
melody-processing paths. Syllable allocation, including redistribution of
upbeats and multi-note runs, is still a separate unresolved step; context
precedence alone does not establish it.

### 11.3 Allocation trace: numeric duration conversion established

Tracing selected NOTES into `02228e47` identifies the routine containing the
DURATION reads. This helper is called from the melody-processing path, for
example at `0229bc2b` and `0229bcf9`. Its full syllable-allocation state
machine is not yet reconstructed. One downstream conversion is now explicit
and contradicts the earlier corpus-derived claim that XML duration is always
a count of 32nd-note units with quarter=8.

At `0223289e` the helper reads a NOTE's DURATION; `022328c4` calls Val,
`022328e6` converts to integer, and `022328f7` saves it in local -0x174.
Conditional arithmetic can then change it. The resulting integer is passed
to `02268066` at `02233b2f`, `022341fe`, and other emission sites. That
converter returns one duration string using the following explicit cases:

| Integer input to 02268066 | Returned token |
| --- | --- |
| 1 | w |
| 2 | h |
| 3 | q. |
| 4–5 | q |
| 6–7 | e. |
| 8–11 | e |
| 12–15 | s. |
| 16–22 | s |
| 23–31 | t. |
| 32–47 | t |
| 48 and above (signed int32) | f. |
| 0 or negative | null/empty string handle |

In particular, **10 maps to e**, not a tied q+s. The converter does not split
an input into multiple events and does not produce milliseconds. Its nominal
values behave like note denominators (4→quarter, 8→eighth), with explicit
quantization for other inputs. The surprising upper cases are preserved:
there are separate >63 and >47 tests, both returning f.; do not replace this
with an idealized reciprocal or nearest-duration formula.

Evidence: [annotated converter](evidence/duration-encoding-02268066.txt),
entry `02268066`, return `02268ad2`. Small-input branches begin at
`02268128`; grouped 9/10/11 at `02268370`; grouped 17–22 at `02268588`;
upper thresholds at `0226899c` and `022689e5`. This is static evidence; a
live call/return capture remains useful to cross-check the active path.

This table applies to the **adjusted integer reaching the converter**. It
does not erase the preceding transformations or prove every raw DURATION
reaches it unchanged. For the read at `0223289e`, observed transformations
include a conditional multiplication by 3 (`02232bc6`–`02232c33`) and a
branch using `Round(d * (1 + k/5))`, versus
`Round(d * (1 + (k-1)/5))`, where k is local -0xc4
(`02232c39`–`02232ed4`). The flag/parameter meanings remain unresolved.

The earlier argument that deterministic behavior rules out quantization at
midpoints was invalid: deterministic tie-breaking is possible. Likewise,
CONTINUE/EXTRA/Carry/Pivot names alone do not prove a tie-splitting mechanism.
A captured output quarter at a given tempo does not identify which raw XML
duration produced it without tracing these transformations.

For a live duration fixture, capture the raw attribute string at `022328b4`,
the parsed integer at `022328f7` (EAX), and the input to `02268066`
(`[ESP+4]` at entry), then its returned Xojo string handle in EAX. Pair this
with the selected context and emitted lyric index before inferring a complete
syllable-to-note allocation.
