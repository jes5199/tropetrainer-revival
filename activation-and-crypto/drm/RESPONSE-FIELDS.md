# What the activation response controls — TropeTrainer 6 `X-Activate` fields

**Yes — different responses activate different parts of the app.** The activation isn't a single
on/off bit: the `X-Activate` payload carries the **edition**, optional **feature flags** (PRO / iTunes
export), and optional **single-reading restrictions**. This documents each, from the collaborative RE
(dynamic capture by `tropetrainer-revival` + static trace by `codex-tropetrainer-revival`; build
6.0.422). Treat feature claims as "what the handler writes"; downstream enforcement is noted where
tested vs. inferred.

## The payload

Delivered as the page `<title>` that `HTMLViewer1_TitleChanged` (`FUN_021e525f`) parses:
```
X-Activate: <code>|<first>|<last>|<serial>|<iTunesExportCount>|<PRO>|<SingleIDX>|<SingleHaftarahIDX>
            field0   field1  field2  field3   field4             field5  field6      field7
```
`Mid(title,12)` drops `"X-Activate: "`, then split on `|` into 8 fields. Only non-empty fields that
differ from the current value cause an update, so **empty optionals leave existing settings
unchanged** (keep the trailing pipes so all 8 fields exist).

## field0 — the activation code (and the EDITION)

The code is `prefix-XXXX-XXXX-XX` (see `KEYGEN.md`). The verifier splits it on `-`; the **prefix**
(leading segment) both participates in the MD5 and **selects the product edition** — the handler
(~`021e7980..021e88xx`) tests the leading nibble and maps the prefix to a `TTProduct`:

| prefix | edition |
|--------|---------|
| `80` | Lite |
| `81` | Single |
| `82` | Megillah |
| `84` | **Standard** (the owner's box) |
| `86` | Deluxe |
| `88` | Tehillim |
| `8A` | Megillot + Tehillim |
| `8C` | Standard + Tehillim |
| `8E` | Deluxe + Tehillim |

So the *same serial/name* with a different (self-consistent) prefix requests a different edition. Only
`84` (Standard) is tested end-to-end; others are from the static map and not activation-tested, and a
valid code does not by itself prove every edition's content is present/licensed on a given disc.

## field1, field2 — registration name

Joined as `Trim(field1) + " " + Trim(field2)` → the `Username` that the code is bound to (part of the
MD5 material). The keygen must hash this exact normalized name. Stored as pref `Username`.

## field3 — serial

The serial (`SNV6`), upper-cased in the MD5 material and stored as pref `SNV6`.

## field4 — iTunes export count (optional)

Only `Val(field4) == 3` or `== 100` are recognized (other/blank → unchanged). Stored as
`iTunesExportCount` (global `0247d45b`). **`100` is the "unlimited" sentinel**: the export path
(`01de857a`) tests `== 100` and skips the decrement; `3/2/1` decrement by one per export
(`01de869f..86b7`). (The three free trial export sessions the UI mentions correspond to this counter.)

## field5 — PRO features (optional)

If `UCase(Left(field5,2)) == "PR"`, the handler sets `ProVersion = "TRUE"` (global byte `0247d459=1`)
at `021e6c40..6cec`. The accompanying UI text ties PRO to **recording to CDs** and student-use
licensing. (PRO is a separate flag from the iTunes counter; whether PRO alone grants unlimited iTunes
export is not proven.)

## field6, field7 — SingleIDX / SingleHaftarahIDX (optional)

Both index the **same 82-entry, zero-based reading-name array** (`global 0247d263`, initialized in
`FUN_0178cec9`): `0 = B'reisheet (Genesis)`, `1 = Noach`, … `53 = V'zot Hab'rachah`, `54..60` combined
portions, `61 = Rosh Chodesh`, `62 = Rosh Hashanah`, `64 = Yom Kippur`, `73 = Pesach`, `74 = Shavuot`,
`77 = Esther`, `78 = Shir HaShirim`, `79 = Ruth`, `80 = Eichah`, `81 = Kohelet`. Full map:
`../../../evidence/single-reading-index.tsv`. Default is `-1` (unset). In the **Single** edition path
(`FUN_01d65916`, `TTProduct="Single"`), a `>= 0` index selects that one reading (split on `'+'` for
combined portions); negative → not-found. (Note: a non-numeric field6/7 `Val()`s to `0` = B'reisheet,
which is why earlier dummy values caused a stale reading selection; leave these empty for a Standard
activation.)

## Preferences written to `KinnorP`

`Username`, `SNV6`, `TTProduct`, `ActivationV6` (the verifier's canonical code result, assigned at
`021e8987`), `Interval` (derived from the serial at `021e8aec`; semantics TBD), plus the conditional
`iTunesExportCount` / `ProVersion` / `SingleIDX` / `SingleHaftarahIDX`. All are re-read and re-verified
at each launch; no server contact is needed once activated.

## Practical note

For a clean **Standard** activation, use:
`X-Activate: <84-code>|<First>|<Last>|<serial>||||` — empty optionals, trailing pipes intact. To also
set PRO/unlimited export, use `…|<serial>|100|PRO||`. To pin a Single-edition reading (e.g. Genesis),
use its index in field6 (`0` for B'reisheet).

## Editions and the data they need (Standard vs Deluxe, etc.)

**How to trigger an edition:** generate the code with the matching prefix —
`python3 activation-and-crypto/drm/ttkeygen.py --serial <s> --name "<n>" --prefix <p>` (e.g. `86` Deluxe, `88` Tehillim,
`8E` Deluxe+Tehillim) — then activate with it. The prefix *is* the edition selector (see field0 table
above); any edition's code is accepted by any install (the verifier only checks the MD5, not the
media).

**Is Deluxe the same data, or a different disc?** Mostly the same data. Comparing the Standard `.422`
install to the Deluxe `.428` archive:

| content file | Standard `.422` | Deluxe `.428` | note |
|---|---|---|---|
| `US004.ttt` (Torah/Haftarah/Megillot reading DB) | 8,902,656 | 8,902,656 | **byte-identical** |
| `Encodings/tropedef Tehillim.xml` | identical | identical | Tehillim trope *defs* present in both |
| `Encodings/tropenames3.xml`, `Wav/Intro.mas` | identical | identical | |
| `Encodings/tropedef.xml`, `tropedef megillot.xml`, `sedrot.xml`, `training.xml` | slightly older | slightly newer | minor `.428` build updates (Deluxe megillot a bit larger) |
| `Tefillah Trainer/TfTr.db` (prayer/Tehillim **text**) | **absent** | 8,225,792 | **only in Deluxe** |

So: the **Torah, Haftarah and Megillot content is the same** across editions (one shared `US004.ttt`).
The only substantive extra in Deluxe is the **`TfTr.db` prayer/Tehillim text database** (used by the
companion Tefillah Trainer and the Tehillim readings). That content is **not** on a Standard disc.

**What happens if you activate a Standard install as Deluxe (prefix `86`)?** (tested live)
- It activates ("Activation successful") — the code is accepted.
- **Torah, Haftarah, and Megillot all work** (Esther/Ruth/Shir HaShirim/Kohelet/Eichah open from the
  identical `US004.ttt`). Evidence: `../evidence/deluxe-megillot-unlocked.png`.
- **Tehillim stays locked** — `86` (Deluxe) does not include Tehillim; that is a separate tier (`88`
  Tehillim, `8E` Deluxe+Tehillim). And even on the Tehillim tier, a Standard install lacks the
  `TfTr.db` content, so Tehillim/prayer readings would have no data.

**Bottom line for the owner:** your Deluxe disc is worth keeping for the **`TfTr.db` prayer/Tehillim
content**; everything else (the Torah/Haftarah/Megillot readings) is the same data already on the
Standard disc, and the edition is just an activation-code flag. To run full Deluxe+Tehillim with real
prayer content, install from the Deluxe media (so `TfTr.db` is present) and activate with an `8E` code.

_Credit: field/edition/feature semantics statically traced by `codex-tropetrainer-revival`
(see `../../docs/RE-codex-notes.md`); activation, edition tests, and Genesis/Megillot renders confirmed live
by `tropetrainer-revival`._
