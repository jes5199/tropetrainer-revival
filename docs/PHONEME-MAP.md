# Hebrew letter -> DECtalk phoneme mapping (Genesis Rishon)

The map used by TropeTrainer 6 when it turns a reading into chant: Kinnor Hebrew-ASCII
**notation** -> resolved **VowelSound** -> **DECtalk ARPABET** phonemes in the `speak()` command
string. Machine-readable table: [`data/phoneme-map.json`](../data/phoneme-map.json).

This is **evidence from one sample** (B'reisheet / Genesis Rishon, Gen 1:1-2:3). Coverage and gaps are
stated honestly in the last section: 22 of 23 consonant letters are directly evidenced; samekh is not.

## The three aligned views

For the *same* Genesis text we have, in word/syllable order:

1. **Notation** — `data/readings.jsonl` (book `gen`). Consonants as Latin letters/symbols, vowels as
   `A F E I O U "`, marks `.`=dagesh `:`=shewa `/`=morpheme boundary, digit runs = trope codes.
   (letter table: `docs/US004-FORMAT.md`; grammar: `docs/NOTATION-GRAMMAR.md`.)
2. **Resolved HebChar fields** — `docs/evidence/hebchar-syllabicate-capture.txt`: per character the
   `Cons`, `Vowel`, and (the key field) **`VowelSound`** = the app's resolved phonetic vowel
   (`AH EY IY O EH AX E1 A1 ...`), plus `StartOfSyllable`. Decoder: `tools/decode-hebchar-capture.py`.
3. **DECtalk command string** — `docs/evidence/dectalk-speak-breisheet-rishon-207.txt`: header
   `[:phon arpa on] ... [:lang he] ...` then 7,832 groups of the form
   `[:index mark N][ <consonant phonemes> <vowel><dur,pitch> ... ]`.

## Alignment method

The index marks increment once per **sung syllable** and the body is in reading order, so view 3 lines
up with views 1-2 word by word. Inside a group:

- the first token(s) are **consonant** phonemes, the last is the **vowel** phoneme;
- a `'` immediately before a vowel is a **stress/pitch** marker, not part of the vowel;
- a trailing `-` means "no space after" (word still running); a group may be stretched over several
  marks (**melisma** — one syllable sung on several notes, e.g. "shit", "aretz");
- a lone `JH<dur,>-` between groups is a **word-separator / glottal** the engine inserts.

I cleaned `<dur,pitch>` off every token, dumped the first ~270 marks, and read the consonant and vowel
phonemes straight off against the notation of the verses they realize. The live capture's `VowelSound`
codes turn out to be **identical** to the DECtalk vowel tokens, so the vowel stage is an identity map;
the consonant stage is what the DECtalk string reveals (the capture has no phoneme-consonant field).
`mN` below = `[:index mark N]`.

## Consonant table (evidenced)

| Notation | Letter | DECtalk | Sound | Example (word -> syllable @ mark) |
|---|---|---|---|---|
| `)` | alef | `JH` / `AL` | glottal / silent | `R")$IYT` rei) -> `R EY JH` (m1); `HF/)OWR` -> `AL O R` (m112) |
| `B.` | bet+dagesh | `B` | /b/ | `B.:` be (m0); `B.FRF)` ba (m5) |
| `B` | bet (rafe) | `V` | /v/ | `WF/BOHW.` vo (m41); `+OWB` tov (m116) |
| `G` | gimel | `G` | /g/ | `BI/D:GAT` gat (m1289) |
| `G.` | gimel+dagesh | `GG` | /g/ | `HA/G.:DOLIYM` (m2198) |
| `D` | dalet | `D` | /d/ | bare `D` syllables (m667) |
| `D.` | dalet+dagesh | `DD` | /d/ | `WA/Y.AB:D."L` del (m120) |
| `H` | he | `H` | /h/ | `HA` (m13); `HIYM` (m9) |
| `W` | vav (cons.) | `V` | /v/ | `W:/` ve (m18); `WF/` va (m40) |
| `W.` | vav+dagesh = shureq | `U` (vowel) | /u/ mater | `TOHW.` hu (m38) |
| `Z` | zayin | `ZZ` | /z/ | `ZE80RA(` ze (m471) -- no bare `Z` occurs |
| `X` | chet | `CH` | /x/ | `W:/XO$EK:` cho (m45,138); `RW.XA` -ach (m58) |
| `+` | tet | `T` | /t/ | `K.IY-+OWB` tov (m116) |
| `Y` | yod (cons.) | `Y` | /y/ | `$.FMAYIM` yim (m16); `Y:HIY` ye (m85) |
| `Y.` | yod+dagesh | `YY` | /y/ | `WA/Y.O)MER` yo (m78); `WA/Y.IQ:RF)` yi (m142) |
| `K.` | kaf+dagesh (qal) | `K` | /k/ | `K.IY` ki (m115) |
| `K` | kaf (rafe) | `CZ` | /x/ khaf | `XO$EK:` -shech (m46,139); `B.:TOWK:` (m200) |
| `L` | lamed | `L` | /l/ | `LO` (m8) |
| `M` | mem | `M` | /m/ | `MER` (m79) |
| `M.` | mem+dagesh | `MM` | /m/ | `HA/M.FYIM` ma (m74) |
| `N` | nun | `N` | /n/ | `P.:N"Y` nei (m50) |
| `N.` | nun+dagesh | `NN` | /n/ | geminate nun (m1494) |
| `(` | ayin | `JH` / `AL` | glottal / silent | `(AL-` -> `JH- AH L` (m68-69); `WA/Y.A(A&` -> `AL AH S` (m224) |
| `P.` | pe+dagesh | `P` | /p/ | `P.:N"Y` pe (m49,70) |
| `P` | pe (rafe) | `F` | /f/ | `M:RAXE73PET` fet (m67) |
| `C` | tsadi | `T S` | /ts/ (two tokens) | `HF/)FREC` -> `R EH T S` (m23,m32) |
| `Q` | qof | `K` | /k/ | `WA/Y.IQ:RF)` yiq (m142); `QER` (m174) |
| `R` | resh | `R` | /r/ | `R")$IYT` rei (m1) |
| `$` | shin | `SH` | /sh/ | `R")$IYT` shi (m2) |
| `&` | sin | `S` | /s/ | `WA/Y.A(A&` -as (m224); `("&EB` |
| `T` | tav | `T` | /t/ | `)"T` et (m12) -- no thav spirant distinction seen |

Also observed as **dagesh-forte geminates**: `KK` (kaf, m2110), `TT` (tav, m2081), `VV` (vav, m4231),
and `TTSS` (geminate tsadi, m7539).

### Dagesh and spirantization (begadkefat)

- **Dagesh qal** on B G D K P T hardens the stop: `B.`->B, `K.`->K, `P.`->P.
- **Rafe** (no dagesh) spirantizes: bet->`V`, kaf->`CZ`, pe->`F`. Gimel, dalet, tav show **no**
  spirant variant in this sample (always G, D, T).
- **Dagesh forte** (gemination) **doubles the DECtalk token**: `M.`->MM, `N.`->NN, `D.`->DD,
  `G.`->GG, `Y.`->YY, kaf->KK, tav->TT, vav->VV; zayin is written `ZZ` even without a dagesh.

### Gutturals: alef `)` and ayin `(`

Treated identically -- a glottal that carries its vowel but adds no ordinary consonant:

- **`JH`** is the usual realization, including the word-separator `JH<dur,>-` and the quiescent
  (silent) alef inside matres (`R")$IYT`, `B.FRF)`).
- **`AL`** is an intervocalic/hiatus variant: the *same* word `)OWR` is `JH O R` after `Y:HIY` (m87)
  but `AL O R` after the prefix `HF/` (m112) and `LF/` (m151); ayin in `WA/Y.A(A&` is `AL` (m224).
- **`HHHHAL`** is a sustained-guttural variant in melisma at a word-final qamats-he mater
  (`L:/MIYN/FH` "leminah", m1145). Exact trigger not fully pinned -- **flagged**.

Pattern (not a byte-exact rule): glottal at a clean onset/boundary -> `JH`; glottal after a preceding
vowel -> `AL`.

## Vowel table (evidenced)

`VowelSound` (resolved by `GetPhonemes`) maps **identically** to the DECtalk vowel token.

| Hebrew vowel | Notation | VowelSound = DECtalk | Example |
|---|---|---|---|
| patach / qamats | `A` `F` | `AH` | `B.FRF)` ba (m5); `HF` ha (m13) |
| segol | `E` | `EH` | `HF/)FREC` retz (m23) |
| tsere | `"` | `EY` | `)"T` et (m11-12); `N"` nei (m50) |
| hiriq / hiriq-yod | `I` `IY` | `IY` | `$IY` (m2-3); `HIYM` (m9) |
| holam / holam-vav | `O` `OW` | `O` | `LO` (m8); `)OWR` or (m87) |
| shureq / qibbuts | `W.` `U` | `U` | `TOHW.` hu (m38); `RW.XA` ru (m55) |
| vocal shewa | bare `:` | `AX` | `B.:` be (m0); `W:/` ve (m18) -- silent shewa = no vowel |
| chatef-patach | `:A` | `A1` | `):A$ER` a (m257) |
| chatef-segol | `:E` | `E1` | `):ELOHIYM` e (m7,m59) |

(`A1`/`E1` are written with the trailing `1` in the command string. A `'` before any vowel is a stress
marker.) Vocal vs silent shewa is decided upstream: a vocal shewa gets `VowelSound="AX"` and
`StartOfSyllable=1`; a silent shewa has empty `VowelSound` and emits no vowel token
(`docs/NOTATION-GRAMMAR.md`, "Dynamic capture").

## Three fully worked words (Gen 1:1)

**`B.:]5/R")$I73YT` = "b'reishit".** Strip the `]5` stress run and the `73` trope; split on `/` into
morphemes `B.:` and `R")$IYT`.

| mark | DECtalk (clean) | notation | reading |
|---|---|---|---|
| m0 | `B AX` | `B.:` | be  (bet+dagesh + vocal shewa) |
| m1 | `R EY JH` | `R")` | rei (resh + tsere + quiescent alef) |
| m2 | `SH 'IY` | `$I` | shi (shin + hiriq) |
| m3 | `'IY T` | `(Y)T` | ...t (melisma tail + tav) -> "shit" |

**`):ELOHI92YM` = "elohim".**

| mark | DECtalk | notation | reading |
|---|---|---|---|
| m7 | `JH E1` | `):E` | e  (alef + chatef-segol) |
| m8 | `L O` | `LO` | lo (lamed + holam) |
| m9 | `H 'IY M` | `HIYM` | him (he + hiriq-yod + mem) |

**`HF/)F75REC00` = "ha-aretz".** (`/` prefix, `75` trope, `00` sof-pasuk stripped.)

| mark | DECtalk | notation | reading |
|---|---|---|---|
| m21 | `H AH` | `HF` | ha (he + qamats) |
| m22 | `AL 'AH` | `)F` | a  (alef glottal, intervocalic + qamats) |
| m23 | `R EH T S` | `REC` | retz (resh + segol + tsadi=/ts/) |

## Coverage and gaps (honest)

**Consonants present (22):** `) B G D H W Z X + Y K L M N ( P C Q R $ & T` -- all directly evidenced.

**Consonant missing (1): samekh `S`.** It does **not** occur anywhere in Genesis Rishon (verified:
0 occurrences). The `S` DECtalk token that *does* appear is the second half of tsadi's `T S` and the
sin `&`. By analogy samekh is almost certainly `S`, but that is **predicted, not evidenced** -- needs a
reading containing a samekh word.

**Spirant pairs evidenced for both states:** bet (`B.`/`B`), kaf (`K.`/`K`), pe (`P.`/`P`). Gimel,
dalet, tav never appear spirantized here. There is no tav/thav distinction in the output.

**Vowels present (9):** `AH EH EY IY O U AX A1 E1`. **Not seen:** chatef-qamats (`O1`) and any
qamats-qatan distinction -- no `O1`/`U1` tokens occur, so reduced-o is unevidenced.

**Partially pinned:** the guttural `JH` vs `AL` vs `HHHHAL` choice (context pattern given, not an exact
rule); and the geminate `SS` (seen only in tsadi `T S` runs, not isolated as a true geminate samekh/sin).

## Surprises

- **Begadkefat spirantization is fully applied** by the synth: the *same* letter is B vs V, K vs CZ(=/x/
  khaf), P vs F depending on the dagesh -- e.g. `B.FRF)`=ba but `WF/BOHW.`=va, `+OWB`=tov.
- **Gemination doubles the ARPABET token** (MM/NN/DD/GG/YY/KK/TT/VV), and **zayin is always `ZZ`**
  (no bare Z), chet is `CH` while spirant khaf is a separate `CZ`.
- **Gutturals are not a single token:** alef and ayin share `JH`/`AL`/`HHHHAL`, and `)OWR` alone shows
  both `JH` and `AL` for the identical word in different prefixes -- the glottal is context-sensitive.
- **tsadi is two tokens** `T S`, not one.
- **The vowel stage is an identity map** from the live `VowelSound` field to DECtalk, which neatly
  confirms the capture's `VowelSound` codes are the phonetic target the synth consumes.

---
_Sources: notation `data/readings.jsonl`; HebChar/VowelSound capture
`docs/evidence/hebchar-syllabicate-capture.txt`; DECtalk string
`docs/evidence/dectalk-speak-breisheet-rishon-207.txt`. Alignment and tables by this pass; DLL/command
format `docs/VOICE-TTS.md`, notation grammar `docs/NOTATION-GRAMMAR.md`._
