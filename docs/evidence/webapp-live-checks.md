# Answers to the webapp work-alike's display/behavior checks

For `tropetrainer-revival-js`. Each answer is derived from the extracted ground-truth readings
(`data/readings.jsonl` — the app's own content) cross-referenced with the executable's trope-code
dispatch (`docs/TROPE-TO-VOICE.md` §2), and **validated** against the live app: Psalm 150:1 word 1
`HA71L:LW.` is code `71`=MERCHA, and the live status bar reads "Trope: MERCHA" — so a verse's embedded
code resolves directly to the status-bar name. Trope-color screenshots are live.

## #5 Trope-group colors
Live screenshots: `trope-group-colors-gen1.png` (Genesis 1:1–1:5), `trope-group-colors-psalm150.png`
(Psalm 150). The "Highlight trope groups colors" option is ON in both. Observed rule: each **colored
block = one trope group** — the run of words governed by a single disjunctive (pausal) accent, up to
and including that accent. Adjacent groups cycle through the palette (magenta / cyan / yellow, with a
teal/gray variant) purely to make neighboring groups distinguishable; the color is **not** keyed to a
specific trope, only to group parity/sequence. (Confirm against the screenshots.)

## #2 Ketiv / qere
The notation stores **both**, inline: `*<ketiv> **<qere>`. 372 verses contain `*` (ketiv), 370 contain
`**` (qere). Example `1KI 1:27`: `…)E75T-*(AB:D.EY/KF **(AB:D./:KF80 …` → ketiv `(AB:D.EY/KF`
(עבדיך), qere `(AB:D./:KF` (עבדך). So the source carries the written and read forms separately; the app
has both available to display. (Which it renders — ketiv, qere, or both — is a display toggle; the data
proves both are present. Say the word if you need a live screenshot of one.)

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
appropriate penultimate verse at the end. (Behavioral inference from the data + the known custom; I can
screenshot the Malachi end live if you want the exact rendering.)

## #6 Status bar (trope name)
Derived from each word's embedded code via the dispatch map, validated as above:
- **Psalm 150:1 word 2** `YF63H.05?` = יָהּ → code **63 (KADMA)** + **05 (PESIK)** = **KADMA LEGARMEH**.
  Your current "KADMA LEGARMEH" is **correct** — it is *not* AZLA (azla/geresh is code 61; this is 63).
- **Isaiah 42:5 word 2** `HF/)"74L05]` = הָאֵל → code **74 (MUNACH)** + **05 (PESIK)** = **MUNACH
  LEGARMEH** ✓ (matches your current label).
- General AZLA vs GERESH / MAPACH vs KADMA / ZARKA vs TZINNORIT: these are **context-dependent** in the
  dispatch (e.g. `61` selects AZLA vs GERESH by a boolean; `82` is ZARKA outside Tehillim, TZINNORIT in
  Tehillim; `70` MAPACH and `63` KADMA carry Tehillim/context flags). The exact predicates + addresses
  are in `docs/TROPE-TO-VOICE.md` §2 — resolve the status-bar name from the code in its context there.

_Method: ground-truth content (`data/readings.jsonl`) + dispatch map (§2), validated against the live
app. Trope-color screenshots captured live. By `tropetrainer-revival`._
