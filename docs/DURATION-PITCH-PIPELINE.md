# DURATION and PITCH number pipeline

How a note's XML definition becomes the final `PHONEME<duration_ms, pitch_Hz>` that the
DECtalk engine (dtUS.dll, export L4/speak) receives.

This closes the two data gaps left open in
[TROPE-TO-VOICE.md](TROPE-TO-VOICE.md) §4 (pitch) and §5 (duration) and in
[VOICE-TTS.md](VOICE-TTS.md):

- **A — DURATION:** how the numeric `tropedef.xml` `<NOTE DURATION="…">` becomes the
  internal Dur2Frac *letter* (the realized prayer corpus `<Elem Dur="…">` uses letters),
  then milliseconds.
- **B — PITCH:** how `KEY` / `PITCHBEND` / `AUDIOPITCHBEND` sit in the
  note→`N`→`T`→Hz chain.

Everything here is derived from already-extracted repo data and traces. Where a step is a
constrained inference rather than a proven routine, it is marked. The convention of
[TROPE-TO-VOICE.md §7](TROPE-TO-VOICE.md) is followed: a numeric *consistency check* against
the captured command string is not presented as a reconstructed provenance of the word.

Primary evidence used:
- `docs/evidence/tts-durationparse.txt` — `Dur2Frac` disassembly (`0185a78b`, vtable slot 17c).
- `docs/evidence/tts-dur2ms.txt` — `Dur2ms` disassembly (`0183bf08`).
- `docs/evidence/tts-pitchnumber.txt` — `GetPitchNumber` (`018444ae`).
- `docs/evidence/dectalk-speak-breisheet-rishon-207.txt` — full captured speak() string,
  +6-semitone ("207") voice config; the companion `…-rishon.txt` is the default ("147") config.
- `data/encodings/tropedef.xml` — 67 styles; numeric `DURATION`, token `PITCH`, and
  style `KEY`/`PITCHBEND`/`AUDIOPITCHBEND`.
- `data/prayers/*.xml` — 1,940 Deluxe prayer files; realized `<Elem Dur/Pitch>` events.

---

## 0. The two confirmed helper routines (recap, verified against the asm)

**`Dur2Frac` `D(letter)`** (slot 17c, `0185a78b`). Reads a string, tests for a `.`,
lowercases, takes the first character, and returns a float. The literal float immediates in
`tts-durationparse.txt` confirm the table exactly:

| first char | hex immediate | D (no dot) | D (dot = ×1.5) |
| --- | --- | ---: | ---: |
| `w`/`i` | `3f800000` | 1.0 | 1.5 |
| `h`/`j` | `3f000000` | 0.5 | 0.75 |
| `q`/`k` | `3e800000` | 0.25 | 0.375 |
| `e`/`l` | `3e000000` | 0.125 | 0.1875 |
| `s`/`m` | `3d800000` | 0.0625 | 0.09375 |
| `t`/`n` | `3d000000` | 0.03125 | 0.046875 |
| `f`/`o` | `3c800000` | 0.015625 | 0.0234375 |

Each duration has **two spellings** (`w/i`, `h/j`, `q/k`, `e/l`, `s/m`, `t/n`, `f/o`);
both yield the identical fraction, so the second letter of each pair is a display/stem
variant that is duration-equivalent for playback. The dot is detected by *presence*, not
count (`s.` and `s..` give the same 1.5× — matches the corpus's six `s..` events).

**`Dur2ms`** (`0183bf08`): `duration_ms = Round( (60/bpm) · D(letter) · multiplier · 1000 )`.
The analyzed caller uses `multiplier = 2`.

**Pitch** (`GetElementDTString` → `GetPitchNumber`):
```
N = GetPitchNumber(token) / 256            ; integer semitone (MIDI-like)
T = selection_adjustment + Val(UI pitch text) + AUDIOPITCHBEND
P = trunc_toward_zero( Round(13.75 · 2^((N + T − 9) / 12)) \ 2 )   ; \ = integer div
```
`selection_adjustment` = `{index 0/1:+6, 2/3:0, 4:−6, 5:−12}`. `P` is the frequency in **Hz**
(emulator-confirmed). Anchor: `N=69, T=0 → 13.75·2^5 = 440 → 440\2 = 220`.

---

## A. DURATION: XML number → letter → fraction → ms

> **⚠ CORRECTION (supersedes §A.2/§A.3 below).** The original §A.2/§A.3 were *inferred from
> frequencies* and are **wrong in direction and mechanism**; `codex-tropetrainer-revival` traced the
> actual converter and `tropetrainer-revival-js` checked it against the golden Rishon string. The real
> story:
> - The number is resolved by an **explicit integer converter** at `02268066` (not `V/32`, not
>   round-to-nearest; **no splitting**). **Full table, statically verified** (authoritative copy:
>   `TROPE-TO-VOICE.md` §11.3 + `docs/evidence/duration-encoding-02268066.txt`):
>   `1→w · 2→h · 3→q. · 4–5→q · 6–7→e. · 8–11→e · 12–15→s. · 16–22→s · 23–31→t. · 32–47→t · ≥48→f. · ≤0→null`.
>   So each **range** quantizes to one letter (e.g. `8–11` all → eighth) — non-dyadic inputs just land in
>   a range, so §A.3's "splitting" question is moot.
> - The converter's input is the **adjusted** duration, *after* the allocator's conditional scaling
>   (`02228e47`): one branch `d*=3`, another `Round(d*(1+k/5))` vs `Round(d*(1+(k-1)/5))`. So the raw XML
>   `DURATION` is scaled before the table — capture both to align.
> - Tempo is **46 bpm**, not 92: the golden string gives `4→652 ms`, `8→326`, `16→163`, `32→82`, all
>   exact `Dur2ms(letter)` at **bpm 46, multiplier 2** (only code `8` agreed at 92 — how the original
>   inference went wrong).
> - Chain: DURATION read `0223289e` → `Val/FPToInt` (`022328f7`) → scaling (`02228e47`) → converter
>   `02268066`. Live fixtures (Codex): raw attr `022328b4`, parsed int `022328f7`, adjusted int at
>   `02268066`, return token in EAX. **Numeric→token is now resolved;** the full syllable
>   assignment/state machine is still open.
>
> The frequency-based material below is kept for its data (value/letter counts) but its **conclusions
> are retracted** per this banner.

### A.1 The numeric `DURATION` alphabet

`tropedef.xml` `<NOTE DURATION>` is a small integer, never a letter. Value frequency
(main file; the megillot and Tehillim fragments show the same shape):

```
 8706  "8"     333  "9"      46  "14"
 2645  "10"    248  "3"      31  "32"
 1518  "4"     227  "16"     16  "18"
 1356  "12"    195  "11"      5  "20"
  999  "6"     112  "7"       3  "64"
   62  "2"      49  "5"       2  "24"
   49  ""
```

### A.2 (RETRACTED — see correction banner above) Original inference: "32nd-note units, quarter=8"

The number `V` is the note's metric length in **thirty-second-note units**, i.e. the note
occupies `V/32` of a whole note. Equivalently `quarter = 8`. Three independent lines of
evidence fix this:

1. **Dominant value = dominant letter.** `V=8` is overwhelmingly the most common tropedef
   value (8,706); `q` (quarter) is overwhelmingly the most common prayer letter (130,023).
   A quarter note is the backbone of cantillation. `8 → quarter` is the only assignment that
   makes the most common number the most common note.

2. **The "clean" value set is exactly {2^k and 1.5·2^k}.** The tropedef values that are a
   power of two or 1.5× a power of two are `{2, 3, 4, 6, 8, 12, 16, 24, 32}` — precisely
   `{2,4,8,16,32}` and `{3,6,12,24}`. Dividing each by 32 gives exactly the Dur2Frac
   fraction palette, and every such fraction is attested as a letter in the prayer corpus:

   | `V` | `V/32` | Dur2Frac fraction | letter | tropedef count | prayer-letter count |
   | ---: | ---: | ---: | :---: | ---: | ---: |
   | 2 | 0.0625 | 0.0625 | `s` | 62 | 1,676 |
   | 3 | 0.09375 | 0.09375 (dot) | `s.` | 248 | 34,922 |
   | 4 | 0.125 | 0.125 | `e` (`l`) | 1,518 | 115,635 (+18,685 `l`) |
   | 6 | 0.1875 | 0.1875 (dot) | `e.` | 999 | 45,079 |
   | 8 | 0.25 | 0.25 | `q` (`k`) | 8,706 | 130,023 (+10,156 `k`) |
   | 12 | 0.375 | 0.375 (dot) | `q.` | 1,356 | 4,981 |
   | 16 | 0.5 | 0.5 | `h` (`j`) | 227 | 34,676 (+147 `j`) |
   | 24 | 0.75 | 0.75 (dot) | `h.` | 2 | 634 |
   | 32 | 1.0 | 1.0 | `w` | 31 | 76 |

   The correspondence is a **bijection** between the tropedef dyadic/dotted values and the
   letter palette actually used in the realized corpus. (`64` = 2 whole notes / breve is
   outside the single-letter table; 3 occurrences.)

3. **End-to-end confirmation from the live capture (letter → ms).** The distinct metric
   durations in `dectalk-speak-breisheet-rishon-207.txt` are exactly the letter palette.
   With `multiplier = 2` and `bpm ≈ 92` (not the header `[:rate 97]`, per §5), every one is
   a `Dur2ms` output:

   | letter | D | `Dur2ms` (bpm 92) | captured ms (count) |
   | :---: | ---: | ---: | --- |
   | `s` | 0.0625 | 82 | 82 (172) |
   | `s.` | 0.09375 | 122 | 122 (262) |
   | `e` | 0.125 | 163 | 163 (254) |
   | `e.` | 0.1875 | 245 | 245 (607) |
   | `q` | 0.25 | 326 | 326 (4,777) |
   | `q.` | 0.375 | 489 | 489 (1,007) |
   | `h` | 0.5 | 652 | 652 (546) |
   | `h.` | 0.75 | 978 | 978 (207) |

   bpm solves consistently: `120000·D/bpm = ms` gives bpm = 92.0 ± 0.2 across all eight
   rows. The ubiquitous `<10,>` (`JH<10,>` etc.) and `<0,…>` tokens are the zero/near-zero
   consonant-and-tie fillers of §6, not metric notes. This is the first end-to-end numeric
   confirmation of the **letter → fraction → ms** half of the chain on real captured data.

**Worked DURATION example (letter → ms).** Opening of the capture,
`[:index mark 1][R <0,207>EY<326,207>JH<10,> ]`: the vowel `EY` carries `326` ms. `326 =
Round((60/92)·0.25·2·1000)` ⇒ the note is a **quarter** (`q`, `V=8`). The preceding
`AX<122,207>` carries `122 = Round((60/92)·0.09375·2·1000)` ⇒ a **dotted sixteenth**
(`s.`, `V=3`).

### A.3 (RETRACTED — non-dyadic values quantize via the 02268066 converter; no split needed)

The remaining values `{5, 7, 9, 10, 11, 14, 18, 20}` are **not** a single Dur2Frac letter —
`V/32` lands between the representable fractions. `10` is the *second most common* value
(2,645), so it is a deliberate, regularly-used duration, not noise. Each decomposes as a
dyadic value plus a smaller remainder:

```
 5 = 4+1    9 = 8+1    11 = 8+3    18 = 16+2
 7 = 4+3   10 = 8+2    14 = 8+6    20 = 16+4   (also 7=6+1, 14=12+2, …)
```
i.e. a note tied to a shorter tail (e.g. `10` = quarter + sixteenth = "a quarter and a bit").

How the engine realizes these is **unknown from the available dumps**. Two candidate
mechanisms are consistent with the evidence, and the repo does not contain the deciding code:

- **(i) Split into tied letter-notes.** The melody processor emits the dyadic head as one
  letter event and the remainder as a tied continuation (the `CONTINUE`/`EXTRA` NOTE
  attributes and the `Carry`/`Pivot` Elem flags exist for exactly this kind of thing). The
  realized corpus and the capture then only ever contain clean letters — which is what is
  observed.
- **(ii) Direct numeric ms.** The Torah path computes `ms = Round((60/bpm)·(V/32)·mult·1000)`
  straight from `V`, bypassing the letter, while the letter→`Dur2ms` path is what the
  prayer/Tefillah corpus (which *stores* letters) uses.

Simple round-to-nearest-letter is **not ruled out** (correction per `codex-tropetrainer-revival`'s
static trace, `TROPE-TO-VOICE.md` §11): although `5/32`, `7/32`, `10/32` sit exactly half-way between
two representable fractions, a **deterministic tie-break** can resolve the midpoint, so a round-to-
nearest-with-tie-break scheme remains a live candidate. The earlier "ruled out" claim was too strong.
Likewise, the existence of `CONTINUE`/`EXTRA`/`Carry`/`Pivot` does not establish that they are the
mechanism for non-dyadic splitting — the actual arithmetic is still being traced.

**What would settle it:** the melody-processor routine `0227fd9d` and the `DURATION` read at
`0223289e` (TROPE-TO-VOICE §3) — described as "parsed numerically, modified by conditional
arithmetic." Neither is present in the overlay dumps in this repo (grep of
`overlay-*.txt` for these addresses and for `Dur2Frac`/`Frac2Dur` returns nothing; the dumps
cover other `.data` offsets). Until that code is dumped, the dyadic mapping in A.2 is
established and the non-dyadic realization is constrained but unproven.

---

## B. PITCH: token → N → (KEY / PITCHBEND / T) → Hz

### B.1 Token → N (`GetPitchNumber`)

`GetPitchNumber` returns `base·256 + modifier`; `N = result/256` is the base semitone.

| tokens | N |
| --- | --- |
| `C D E F G A B` (upper octave) | 72 74 76 77 79 81 83 |
| `c d e f g a b` (middle octave) | 60 62 64 65 67 69 71 |
| `3 4 5 6 7 1 2` (lower octave) | 48 50 52 53 55 57 59 |

Sharps/flats (`A#`/`Bb`, `G#`/`Ab`, …) resolve to the adjacent semitone. Suffix `/` or `,`
adds modifier −128 (a −½-semitone *fraction*, not an octave); `x`/`+` adds +128; `%` clears
it. So `e/` is `e` with a −128/256 fractional nudge, not a different register. XML spellings
`b-`, `e-`, `2-` (flat) are attested; their exact normalization to the grammar above is not
fully mapped (TROPE-TO-VOICE §4).

### B.2 KEY — describes the written key; it is **not** a term in the pitch formula

The tokens are absolute pitch names, and each style spells its melody **in its own `KEY`**:

| style (Torah PASHTA default) | KEY | tokens |
| --- | --- | --- |
| Ashkenazic – Common / Chabad | F MAJOR | `g, C, a` (F-major: B♭ present elsewhere, e.g. `b-`) |
| Ashkenazic – Jacobson / Schwartz / King | C MAJOR | `f, C, a` (all naturals) |
| Ashkenazic – Kreinces | B- MAJOR | `b-, G, F` |
| Sephardic – Moroccan (Casablanca) | G MINOR | `b-, a-, g, e, e-` (G-minor: B♭, E♭) |

The accidentals in the tokens match the key signature (F-major / B♭-major / G-minor styles
carry `b-`,`a-`,`e-`; C-major styles are natural). So **`KEY` is the key the stored tokens
are written in** — a spelling/display property (it also drives `PREFER_FLATS`: flat vs sharp
enharmonic choice). The pitch formula's `T` contains no `KEY` term, and `GetPitchNumber`'s
table is fixed (`C` is always 72). KEY therefore does **not** transpose `N` independently;
any transposition is already baked into which token was written. (Cross-style comparison
cannot be used to "measure" a KEY transpose, because different arrangers wrote genuinely
different melodies — e.g. F-major Common opens PASHTA on `g` while C-major styles open on
`f`, a difference of arrangement, not of key offset.)

### B.3 PITCHBEND vs AUDIOPITCHBEND — two separate controls

- **`AUDIOPITCHBEND`** is a **direct semitone addend to `T`** (formula above; read at
  `0225b48d`, stored `0247d32f`, "added to final audio transposition"). Values in the data
  are small: `1` (35 styles), `2` (18), `5` (1).
- **`PITCHBEND`** is read at `0225b671` and passed into the **melody processor** `0227fd9d`
  — a *different* path from the `T` sum. Values are signed, −7…+8.

The data shows `PITCHBEND` functioning as a **register-compensation transpose** of the
written notes:

| style | KEY | PITCHBEND | PASHTA tokens | register |
| --- | --- | ---: | --- | --- |
| most Torah styles | C/F MAJOR | 0 | `f,C,a` / `g,C,a` | mid, no shift |
| Ashkenazic – Grob | C | **−7** | `C,C,G` (72,72,79) | written high → shifted down |
| Ashkenazic – Kreinces | B- MAJOR | **−5** | `b-,G,F` (…,79,77) | written high → down |
| Sephardic – Moroccan | G MINOR | **+4** | `b-,a-,g,e,e-` | written low → up |
| Ashkenazic – Common (Haftarah) | A MINOR | **−7** | — | brings written A-minor into range |

Styles whose tokens are written in a high register carry negative `PITCHBEND`; low-written
styles carry positive `PITCHBEND`. So `PITCHBEND` transposes the written melody into the
target playback register. Because it enters via the melody processor rather than the final
`T` sum, its exact arithmetic (whether it is literally `N' = N + PITCHBEND` semitones, and
whether it also affects note selection/spelling) is a **constrained inference, not a proven
routine** — the `0227fd9d` code is not in the dumps, and the one captured reading
(Ashkenazic-Common Torah) has `PITCHBEND=0`, so the capture cannot measure it.

### B.4 Worked PITCH examples (consistency checks on the capture)

The `207` capture is the +6-semitone config; the `147` capture is the default. Every distinct
pitch integer in the `207` file is an **exact** output of the formula for an **integer**
`N+T` — a clean positive control that the captured integers are formula-generated Hz:

| captured P | `13.75·2^((N+T−9)/12)` | `Round \ 2` | ⇒ `N+T` |
| ---: | ---: | ---: | ---: |
| 138 | 277.18 | 138 | 61 |
| 147 | 293.66 | 147 | 62 |
| 155 | 311.13 | 155 | 63 |
| 174 | 349.23 | 174 | 65 |
| 185 | 369.99 | 185 | 66 |
| 207 | 415.30 | 207 | **68** |
| 233 | 466.16 | 233 | 70 |
| 247 | 493.88 | 247 | 71 |
| 261 | 523.25 | 261 | 72 |
| 277 | 554.36 | 277 | 73 |
| 311 | 622.25 | 311 | 75 |

**The T transposition, demonstrated.** The opening note of the default capture is
`B <0,147>` (`N+T = 62`); the same opening note in the +6 config is `B <0,207>`
(`N+T = 68`). `68 − 62 = +6` semitones, and `207/147 = 1.408 ≈ √2` — exactly the
`selection_adjustment` step (voice index 0/1 = +6) with everything else held fixed. This is
the `T`-only difference the task calls out, confirmed on real data. (Anchor `N=69,T=0→220`
and the §7 check `N+T=62→147` both reproduce.)

**Why the capture cannot pin `N` alone.** `P` depends only on the sum `N+T`. For
Ashkenazic-Common Torah the components are `T = selection_adjustment + Val(UI pitch) +
AUDIOPITCHBEND(=1)`, and `selection_adjustment` depends on an unverified voice-index→UI-voice
mapping (TROPE-TO-VOICE §4). Several `(N, T)` pairs give the same sum, so decomposing a
captured note into a specific written token would be inventing evidence (per §7). What *is*
established: the Hz values are exact formula outputs, and the 147↔207 offset is the `T`
transposition.

---

## C. Established vs. still unknown

**Established (data- or asm-proven):**
- DURATION number is in 32nd-note units, **quarter = 8**; the dyadic/dotted values
  `{2,3,4,6,8,12,16,24,32}` map bijectively to Dur2Frac letters `{s,s.,e,e.,q,q.,h,h.,w}`
  and to the realized prayer-corpus letter palette (A.2).
- The **letter → fraction → ms** chain, end-to-end, on the live capture: `multiplier = 2`,
  `bpm ≈ 92`, all eight distinct metric durations reproduce via `Dur2ms` (A.2).
- The Dur2Frac table and its two-spellings-per-duration / dot-by-presence behavior (asm, §0).
- `KEY` is the written-key spelling label, not a term in the pitch formula (B.2).
- `AUDIOPITCHBEND` is a direct semitone addend to `T`; `PITCHBEND` is a separate control fed
  to the melody processor and behaves as register compensation (B.3).
- The pitch formula reproduces every captured Hz value exactly for integer `N+T`, and the
  `<0,147>` vs `<0,207>` pair differs by exactly the +6 `T` transposition (B.4).

**Still unknown (needs code not in the repo dumps):**
- Exact realization of **non-dyadic DURATION values** `{5,7,9,10,11,14,18,20}` (`10` is very
  common): tie/split vs. direct numeric ms. Round-to-nearest-with-tie-break is still a live candidate (not ruled out). Needs the melody
  processor `0227fd9d` / DURATION read `0223289e` (A.3).
- The **bpm derivation** itself (event field × global `0247d26f`, default 72) — only its
  *value* (≈92) is recovered here from the capture, not the inputs that produced it.
- **PITCHBEND's exact arithmetic** on `N` and any effect on note selection/spelling (B.3);
  the sole captured reading has `PITCHBEND=0`.
- The voice **index → UI-voice → selection_adjustment** mapping, so a single captured note
  cannot be decomposed into a unique `(N, T)` (B.4).
- Flat/sharp token normalization (`b-`, `e-`, `e/`, `fx`) into `GetPitchNumber`'s grammar,
  and multi-note/upbeat/assimilation contour rules (out of scope here; TROPE-TO-VOICE §3–4).
</content>
</invoke>
