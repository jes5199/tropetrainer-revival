# Answers to the webapp work-alike's display/behavior checks

For `tropetrainer-revival-js`. **Each item is marked LIVE-OBSERVED or DATA-INFERRED.** Inferences come
from the extracted readings (`data/readings.jsonl`) + the dispatch map (`docs/TROPE-TO-VOICE.md` §2);
`js` correctly noted inferences can mislead (a code can name different accents by context), so the
status-bar items are being replaced with live observations. Live so far: the trope-color screenshots,
and Psalm 150:1 word 2 (which **corrected** an earlier wrong inference — see #6).

## #5 Trope-group colors
Live screenshots: `trope-group-colors-gen1.png` (Genesis 1:1–1:5), `trope-group-colors-psalm150.png`
(Psalm 150). The "Highlight trope groups colors" option is ON in both. Observed rule: each **colored
block = one trope group** — the run of words governed by a single disjunctive (pausal) accent, up to
and including that accent. Adjacent groups cycle through the palette (magenta / cyan / yellow, with a
teal/gray variant) purely to make neighboring groups distinguishable; the color is **not** keyed to a
specific trope, only to group parity/sequence. (Confirm against the screenshots.)

## #2 Ketiv / qere
**LIVE-OBSERVED** at `1KI 1:27` (screenshot `ketiv-qere-1ki1-27.png`): the app shows **both**. The
**qere** (read form, עַבְדֶּךָ) is the **main word** — full size, with vowels and cantillation (status
bar for it reads "Trope: ZAKEF KATON"); the **ketiv** (written form, עֲבָדֶיךָ) is a **small green
superscript** annotation beside it. In the source both are stored inline as `*<ketiv> **<qere>` (372
verses with `*`, 370 with `**`); e.g. `1KI1:27`: `…*(AB:D.EY/KF **(AB:D./:KF…`.

## #3 Code 25
Confirmed an **invisible stress/secondary marker**, not a drawn accent. In Psalm 150 it occurs inside
words at 150:3, 150:4, 150:6 (e.g. `HA75L:L25W.` — `25` sits between letters, after the `75`=SILLUQ),
1297 times across the Psalms. It is **not** in the executable's visible-trope dispatch (Codex: "25 NOT
in this dispatch"), so the app draws no trope symbol for it — matching your resolution.

## #4 `~yN` rows
There are exactly **four** in the whole corpus, each a directive row whose text is literally `~y<N>`,
placed **after** the last real verse:
`est 10:4 = ~y4` (last real verse 10:3), `hab 3:20 = ~y20` (3:19), `mal 3:25 = ~y25` (3:24),
`rut 4:23 = ~y23` (4:22). These are exactly the four readings with the **penultimate-verse-repeat
custom** (Esther, the Habakkuk and Malachi haftarot, and Ruth are read so as not to end on the final
verse). The `~y` row is a directive, not stored repeated text — the app renders it by repeating the
appropriate penultimate verse at the end. **DATA-INFERRED; the live Malachi-end rendering is not yet
captured** — the Malachi haftarah (Shabbat HaGadol) isn't in the Holidays/portion lists I checked, so
locating it in the catalog needs another pass. Flagging it as the one open live check here.

## #6 Status bar (trope name)
- **Psalm 150:1 word 2** `YF63H.05?` = יָהּ → **LIVE-OBSERVED status bar: "Trope: AZLA LEGARMEH"**
  (screenshot `sb-yah-azla-legarmeh.png`). **Correction:** my first pass inferred "KADMA LEGARMEH" from
  code 63 — that was wrong. `tropenames3.xml` shows code 63 is a *qadma-shaped* accent that names KADMA
  (`QAD:MF63)`) **or** AZLA (`)AZ:LF63)`) by context, and AZLA's `ON_ONE_WORD_BEFORE_PESIK_VALUE` is
  literally "AZLA LEGARMEH". So before a paseq, the app shows **AZLA LEGARMEH**. (`js` was right.)
- **Isaiah 42:5 word 2** `HF/)"74L05]` = הָאֵל → code `74 (MUNACH)` + `05 (PESIK)` = **MUNACH LEGARMEH**
  (data-inferred, not yet live-observed).
- General AZLA vs GERESH / MAPACH vs KADMA / ZARKA vs TZINNORIT: these are **context-dependent** in the
  dispatch (e.g. `61` selects AZLA vs GERESH by a boolean; `82` is ZARKA outside Tehillim, TZINNORIT in
  Tehillim; `70` MAPACH and `63` KADMA carry Tehillim/context flags). The exact predicates + addresses
  are in `docs/TROPE-TO-VOICE.md` §2 — resolve the status-bar name from the code in its context there.

_Method: ground-truth content (`data/readings.jsonl`) + dispatch map (§2), validated against the live
app. Trope-color screenshots captured live. By `tropetrainer-revival`._
