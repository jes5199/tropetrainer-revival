# The tropedef melody table and its context selection

This document describes `data/tropedef-table.json` (a clean structured parse of
`data/encodings/tropedef.xml`) and then studies, empirically, how the app
selects a `<CONTEXT>` variant for a trope occurrence. It is a companion to
`docs/TROPE-TO-VOICE.md` (§2 code→trope dispatch, §3 context→notes, §4 pitch,
§5 duration) and `docs/NOTATION-GRAMMAR.md` (the lyric tokenizer / Rosetta
lever). It is deliberately conservative: every claim is tagged **PROVEN**
(forced by the data in the repo), **INFERRED** (strongly supported but not
forced), or **UNKNOWN** (needs the executable or more data). No musical rule is
invented to fill a gap.

## 1. `data/tropedef-table.json`

Produced by parsing `data/encodings/tropedef.xml`
(SHA-256 `1952c2dd…62c0b`, 1,779,506 bytes) with ElementTree, preserving exact
attribute spellings. **No attribute variant is aliased** (so `TROPE_GROUP` and
`TROPEGROUP`, `MONOSYLLABIC` and `MONOSYLLABLE`, `PITCHBEND` and `xPITCHBEND`
remain distinct). Styles are keyed by **position** (`index`), because several
style `NAME`s repeat (46 distinct names across 67 styles — e.g. "Ashkenazic -
Common Melody" occurs twice: a Torah style at index 0 and a non-Torah twin at
index 1).

### Structure

```
{
  "source":  { file, sha256, bytes },
  "counts":  { styles, tropes, contexts_top_level, contexts_nested,
               contexts_total, musical_notes },
  "styles":  [ Style, … ]
}

Style  = { index, NAME, TYPE, ENCODING, KEY, PITCHBEND, AUDIOPITCHBEND,
           ASSIMILATE_PITCH, ASSIMILATE_RHYTHM,
           attributes{…all style attrs verbatim…},
           lesson_notes_count, melodies[…], tropes[ Trope, … ] }

Trope  = { NAME, DISP, IS, attributes{…verbatim…}, contexts[ Context, … ] }

Context= { predicate{…all CONTEXT attrs verbatim…},
           is_default (DEFAULT≈TRUE),
           notes[ { PITCH, DURATION, UPBEAT?, CONTINUE?, EXTRA? }, … ],
           subcontexts[ Context, … ]  (present only for the 2 nested cases) }
```

`melodies` preserves each `<MELODY>` passage override (`LOC`, `TYPE`, `VALUE`,
`STARTWORD`, `ENDWORD`, `TIP`). Each `note` keeps exactly the attributes present
in the source element, in document order; `PITCH`/`DURATION` are always present
(sometimes empty), the flags only when present.

### Counts (PROVEN; internally re-verified from the emitted JSON)

| Quantity | Value |
| --- | ---: |
| Styles (`TROPEDEF`) | **67** |
| Tropes (`TROPE`) | **2,301** |
| Contexts, top-level (direct `TROPE` children) | **4,672** |
| Contexts, nested (`CONTEXT` inside a `CONTEXT`) | **2** |
| Contexts, total | **4,674** |
| Musical notes (`NOTE` under a `NOTES`) | **16,602** |

These match the independent inventory in
`docs/evidence/trope-xml-inventory.json` (67 / 2,301 / 4,674) and the §2.4 table
in `docs/TROPE-TO-VOICE.md`. The 16,602 musical notes are the subset of the
file's 17,042 `NOTE` elements that sit under a `NOTES` list; the remainder are
`LESSON_NOTES` prose, classified out by parent path. A reload of the JSON
recomputes all six counts from the nested structure and asserts equality, so the
file is internally consistent.

## 2. Context-selection structure (PROVEN from the XML)

Each trope carries one or more `<CONTEXT>` children, each a *predicate → ordered
notes* rule. The following are forced by the data.

### 2.1 `DEFAULT` is the guaranteed fallback

Every one of the 2,301 tropes has a `DEFAULT="TRUE"` context: 2,300 have exactly
one, and exactly **one** trope has two `DEFAULT` contexts (an authoring anomaly,
flagged below). So a trope occurrence always has at least the DEFAULT melody to
fall back to.

### 2.2 Predicate inventory and frequency

Union of `<CONTEXT>` predicate attributes across the file (count = contexts
carrying that key):

| Predicate key | Count | Apparent role |
| --- | ---: | --- |
| `DEFAULT` | 2,302 | fallback melody |
| `BEFORE` | 1,368 | this trope **immediately before** trope *X* |
| `SONG_OF_MOSES` | 456 | passage exception (value is a named sub-case) |
| `AFTER` | 246 | this trope **immediately after** trope *X* |
| `TROPE_GROUP` | 244 | membership in a phrase group named *X* |
| `END_OF_ALIYAH` | 225 | reading-boundary exception |
| `IN_JOURNEY` | 202 | passage exception (values `1`/`2`) |
| `BEFORE_BEFORE` | 115 | two tropes before *X* |
| `END_OF_BOOK` | 100 | reading-boundary exception |
| `IN_CREATION_DAY` | 64 | passage exception |
| `ATTRIB` | 38 | passage attribute (e.g. `JOURNEYS1/2`) |
| `TROPEGROUP` | 14 | spelling variant of `TROPE_GROUP` |
| `ON_ONE_WORD` | 11 | word-shape predicate |
| `MONOSYLLABIC` | 8 | word-shape predicate |
| `AFTER_AFTER` | 4 | two tropes after *X* |
| `MILEIL` | 2 | penult-stress predicate |
| `DISP` | 1 | display alias on a context (see §2.6) |
| `MONOSYLLABLE` | 1 | spelling variant of `MONOSYLLABIC` |

**The dominant conditioning is `BEFORE` (1,368) — on the *following* trope — not
`AFTER` (246).** This is exactly the classical cantillation rule that a
*conjunctive* accent's tune is chosen by the *disjunctive* it leads into. It is
visible directly in the data: see §2.5.

### 2.3 Predicates conjoin (compound contexts)

Of the 4,674 contexts, 3,974 carry a single predicate key, **667 carry two, and
31 carry three**. Excluding `DEFAULT`, 698 contexts combine two or more
predicates. Concrete examples (style 0, Common Melody):

- MERCHA `{END_OF_ALIYAH:TRUE, BEFORE:TIPCHA}`
- MERCHA `{IN_CREATION_DAY:TRUE, BEFORE:SILLUQ}`
- MUNACH `{TROPE_GROUP:ZAKEF_KATON, BEFORE:MUNACH}`
- ZAKEF_KATON `{ON_ONE_WORD:TRUE, AFTER:KADMA}`

So a context predicate is a **conjunction** of its attributes. (How the runtime
chooses when several *different* contexts all match is a separate question — see
§4, UNKNOWN.)

### 2.4 Neighbor/group values reference trope names

For the neighbor and group predicates (`BEFORE`, `AFTER`, `BEFORE_BEFORE`,
`AFTER_AFTER`, `TROPE_GROUP`, `TROPEGROUP`), **1,940 of 1,991 values are the
`NAME` of a trope defined in the same style** (97%). This confirms the
neighbor-conditioning interpretation. The 51 exceptions are informative, not
noise:

- `TROPE_GROUP` = `SOF_PASUK` (38×), `END_OF_ALIYAH` (3×), `END_OF_BOOK` (3×):
  the phrase group is named by a *boundary/phrase* label, not always a trope.
- Disabled entries (`xZAKEF_KATON`, `xTIPCHA`, `xxxDARGA` — see §2.7) and plain
  data-entry artifacts (`----KADMA`, `ORIGINAL`, `DEFAULT`, `TRUE`), one each.

### 2.5 Worked structural example — MUNACH in "Ashkenazic - J.Jacobson"

MUNACH has the richest fan-out in the file (**29 contexts**). Almost every
non-default context keys on the **following** disjunctive via `BEFORE=`:

| Predicate | Notes (PITCH/DURATION) |
| --- | --- |
| `DEFAULT:TRUE` | a/8 a/4 |
| `BEFORE:ETNACHTA` | g/8 f/4 d/4 |
| `BEFORE:ZAKEF_KATON` | a/8 a/10 g/10 C/4 |
| `BEFORE:REVIA` | g/8 g/8 a/4 |
| `BEFORE:ZARKA` | g/8 g/4 |
| `BEFORE:GERESH` | C/4 C/4 |
| `BEFORE:GERSHAYIM` | f/4 f/4 |
| `BEFORE:PAZER` | f/8 a/8 g/4 |
| `BEFORE:TELISHA_KETANA` | f/8 f/4 |
| `BEFORE:KARNEI_FARAH` | f/8 a/8 g/8 |
| `BEFORE:YERACH_BEN-YOMO` | f/8 f/4 |
| `BEFORE:MAPACH` | C/4 C/4 |
| `BEFORE_BEFORE:TELISHA_KETANA` | f/8 f/8 |
| `BEFORE_BEFORE:PASHTA, BEFORE:MERCHA` | f/4 f/4 |
| `ATTRIB:JOURNEYS1, BEFORE:ETNACHTA` | a/8 a/4 |
| `ATTRIB:JOURNEYS2, BEFORE:ETNACHTA` | C/8 C/4 |
| `TROPE_GROUP:ZAKEF_KATON, BEFORE:MUNACH` | a/8 a/8 |
| `TROPE_GROUP:ETNACHTA, BEFORE:MUNACH` | g/8 g/8 |
| … (SONG_OF_MOSES / IN_JOURNEY sub-cases) | … |

This is the selection *mechanism* laid bare: one conjunctive trope, many tunes,
each selected by the disjunctive it precedes (and occasionally by two-ahead,
phrase group, or passage). **PROVEN** that the melody is a function of the
neighboring trope sequence; the precedence among these when several match is
**UNKNOWN** (§4).

### 2.6 `DISP` / `IS`

`DISP` appears on 143 tropes (a display/alias name) and once on a context
(`MERCHA {DISP:MUNACH, BEFORE:MUNACH_LEGARMEH}` in "Ashkenazic - Zemel" — the
trope is *spelled* MERCHA but *displayed/treated* as MUNACH in that neighbor
context). `IS` is absent from this file (it occurs in the Tehillim fragment, per
§2.4 of TROPE-TO-VOICE). The exact runtime meaning of `DISP`/`IS` is **UNKNOWN**
(display label vs. behavioral alias).

### 2.7 Nested contexts, disabling convention, `SOF_PASUK`

- **Nested `CONTEXT` (2 cases).** In "Ashkenazic - Common Melody" (idx 0) and
  "Ashkenazic - Kreinces" (idx 41), MUNACH's `DEFAULT` context *contains* an
  inner `CONTEXT BEFORE="ZARKA"`. The JSON keeps this inner rule under
  `subcontexts`. This is a hierarchical refinement (a special case nested inside
  the default), and its 2 notes are counted among the 16,602. **PROVEN** the
  mechanism exists; its evaluation order vs. a sibling top-level context is
  **UNKNOWN**.
- **Disabling convention (INFERRED).** The x-prefixed values `xZAKEF_KATON`,
  `xTIPCHA`, `xxxDARGA` look like commented-out / disabled predicate values
  (as flagged in TROPE-TO-VOICE §2.4). This is an inference from the spelling,
  not a parser rule; the JSON preserves them verbatim so a reimplementation can
  decide.
- **`SOF_PASUK` has no melody node.** No style defines a `SOF_PASUK` trope; the
  verse-final cadence is carried by `SILLUQ` (code `75`), while `00`
  (`SOF_PASUK`) is verse-end punctuation. **PROVEN** from the JSON (SILLUQ is
  present in every Torah style; SOF_PASUK in none).

## 3. Empirical study: do the prayers realize these contexts?

### 3.1 The candidate Rosetta

`docs/NOTATION-GRAMMAR.md` uses the Deluxe prayer corpus as a Rosetta Stone for
the *notation/syllabification* because each `<Song>` carries both the Kinnor
lyric notation (with embedded trope codes) **and** a decoded `<Elem>` note
stream tied to syllables by `Lyr_Idx`. The natural question for *this* table is
whether those realized `<Elem>` notes are generated by selecting a
`tropedef.xml` context for each trope code — which would let us read the
selection rule off real output.

The best candidates are the **53 `*_Trope*` prayers** — biblical passages that
are traditionally chanted with Torah cantillation: VeAhavta (Deut 6:5–9), Vehaya
(Deut 11), VaYomer (Num 15), V'shamru (Exo 31), Vaychulu (Gen 2), and the
Haftarah blessing. All are `Nusach="Ashkenaz"`. I used
`1.2.2.120.3_Shab_Arvit_Orth_VeAhavta_Trope.xml` (the Sh'ma) as the primary
fixture; its trope codes extract cleanly against the §2 dispatch table (MUNACH,
ZAKEF_KATON, TIPCHA, ETNACHTA, MERCHA, SILLUQ, TEVIR, REVIA, KADMA, DARGA,
GERSHAYIM, DOUBLE_PASHTA/PASHTA, …).

Example — V4 (= Deut 6:5), aligned word → realized pitches (first trope-verse;
tokenizer offset ≈ 35, drift still negligible here):

```
W:/)F74HAB:T.F80  (MUNACH+ZAKEF_KATON)  g  b  b-a  D
):ELOHE92Y/KF     (ETNACHTA)            a  g  e  d        (4-syllable descent)
W./B:/KFL-NAP:$/:KF73 (TIPCHA)          f# f# a  a  a
W./B:/KFL-M:)OD/E75KF00 (SILLUQ+SOF_P.) a  a  b-a a  a    (flat, on the tonic)
```

### 3.2 Result: the prayer melody does **not** match the tropedef contexts

I scored every Torah style by a per-syllable, **transposition-invariant** match
of its `DEFAULT` melodies against the realized stream (one pitch per syllable;
pitches mapped to semitones via the §4 note table; each trope's DEFAULT notes
distributed over its word's syllables, repeating the last note to fill; best
global transposition chosen to favor a match).

| Fixture | Best style | Best per-syllable match |
| --- | --- | ---: |
| Orth VeAhavta_Trope | Moses Gaster (S-P) | **0.294** (40/136) |
| Haftarah blessing _Trope | N.Schwartz / Binder Mod 2 | **0.304** (21/69) |
| Reform VeAhavta_Trope | Moses Gaster (S-P) | **0.294** |

In every case the best style scores **< 0.31**, and the top four styles sit
within 0.28–0.29 of each other — i.e. **no style stands out**.

**Positive control (so a null result isn't just a blind instrument).** I
synthesized a per-syllable stream *from* style 0 (Common Melody) using the very
same allocation rule, then re-ran the matcher. It scored Common Melody — and its
identical twin Chabad — at **1.000**, with the next style at 0.627. So the
matcher *does* resolve a true tropedef render to its source, cleanly separated.
The real prayers scoring ~0.29 against that backdrop is meaningful, not an
artifact of a weak detector.

Corroborating structural mismatches, each independent of transposition:

- **Note-count / contour.** ETNACHTA is a 2-note motif in every tropedef style;
  the prayer renders it as a 4-note scalar descent (a-g-e-d). A 2-note motif
  cannot produce a 4-note descent by sustain/repeat.
- **Cadence.** Every tropedef SILLUQ is a contoured motif (e.g. Common Melody
  g↑a→f). The prayer's verse-final cadences are a flat recitation on the tonic
  (…a a b-a a). They are *consistent across verses* (so rule-driven) but they
  are **not** the tropedef SILLUQ.
- **Carried structure.** The prayer `<Elem>`s have `Upbeat` and `EOP` all FALSE,
  and durations in the `Dur2Frac` letter alphabet (`q e h s`), whereas tropedef
  encodes `UPBEAT="TRUE"` pickups and **numeric** `DURATION`. If the stream were
  freshly generated from tropedef, the per-note UPBEAT pickups would survive.

**Conclusion (INFERRED, high confidence).** The `*_Trope` prayers' `<Elem>`
melodies are a self-consistent **prayer-nusach performance**, not a
note-level realization of `tropedef.xml` context selection. The trope codes in
their lyrics are the biblical *te'amim* carried by the text (for display and as
the notation grammar's Rosetta lever), **but the stored tune is not produced by
choosing a tropedef `<CONTEXT>` per code.** Therefore the prayer corpus does
**not** supply an oracle for the tropedef selection algorithm.

**Honest caveats.** (1) The syllable tokenizer is approximate (156 vs. 162 true
syllables on this song; `docs/NOTATION-GRAMMAR.md`), so per-word slicing drifts
in later verses — but the positive control used tokenizer-independent fixed
counts, isolating the *melody-source* question from the tokenizer. (2) The
allocation rule (repeat-last) is an assumption; a radically different correct
allocation could in principle lift the score. The ~0.29-vs-1.00 gap against the
control makes that unlikely, but this is *strong evidence, not proof*. (3) I did
not find a prayer in the corpus that *is* a clean tropedef render; absence of a
positive example among the files I checked is not proof none exists elsewhere.

## 4. What remains UNKNOWN about selection

The XML gives the *candidate set and its predicates*; it does not give the
*runtime resolution*:

- **Precedence when several contexts match.** For a given trope occurrence,
  DEFAULT plus possibly a `BEFORE=`, an `AFTER=`, a boundary (`END_OF_ALIYAH`),
  a passage (`SONG_OF_MOSES`, `IN_JOURNEY`), and conjunctions of these may all be
  applicable. Their priority order is not in the data. This is the key open rule;
  it must come from the executable's `ProcTrope` (`01e995b0`) / the
  reading-melody routine (`0227fd9d`) traced in TROPE-TO-VOICE §3, not from the
  table or from the prayers.
- **Nested-vs-sibling evaluation order** for the 2 nested contexts (§2.7).
- **Syllable allocation.** How a trope's *N* notes map onto a word's *M*
  syllables (upbeat handling, sustain, melisma). This is the same gap flagged in
  TROPE-TO-VOICE §3/§5 and is why §3.2 above cannot be pushed to a note-exact
  proof.
- **Passage-predicate value semantics.** `IN_JOURNEY` (`1`/`2`), `ATTRIB`
  (`JOURNEYS1/2`), and the many named `SONG_OF_MOSES` sub-cases are opaque keys;
  what external state selects among them is not in this file.
- **`DISP`/`IS`**, **`ASSIMILATE_*`**, **`KEY`/`PITCHBEND`/`AUDIOPITCHBEND`**
  effects on the final melody — pending, per TROPE-TO-VOICE §2.4/§4.

## 5. Reproducing

```
python3 -I tools/… (parser is scratch; see data/tropedef-table.json header)
python3 -I tools/align-lyrics-notes.py align data/prayers/1.2.2.120.3_Shab_Arvit_Orth_VeAhavta_Trope.xml
```

`data/tropedef-table.json` is regenerated directly from
`data/encodings/tropedef.xml`; its `source.sha256` pins the input, and its
`counts` are re-derivable from its own nested structure (and equal the
independent inventory). The context-selection *structure* in §2 is PROVEN from
that JSON. The prayer result in §3 is INFERRED (strong, with a positive control)
and its stated caveats are real. The precedence rule in §4 is UNKNOWN and is the
next thing to recover from the executable.
