# Content provenance & licensing

What texts, data, and media exist in TropeTrainer 6; which **pre-existed** (and under what rights) vs.
which are **Kinnor's own**; and — both in general and as **Kinnor distributed them** — their
copyright/licensing status. For the open reimplementation: what can be reused, what must be replaced,
and what needs clearance.

> **Not legal advice.** This is a provenance survey by `tropetrainer-revival`, from (a) the app's own
> **About** screen (the credits Kinnor shipped), (b) **digging through the extracted files** (not
> assuming the About is complete — it isn't), and (c) web confirmation of third-party works. Confirm
> with a lawyer / the rights-holders before redistributing or commercializing anything.

---

## Build stance: proceeding on the assumption of obtaining permission

**Decision (jes):** build the reimplementation assuming we can clear the rights to all the third-party
content, i.e. **reuse the original extracted data directly** (Kinnor's BHS-based Hebrew, the
English translation, the trope melodies, the prayers, the Simanei Nusach symbols) rather than swapping
in public-domain substitutes. This simplifies the build; the trade-off is that shipping/publishing
**must wait on the clearances below**. (Internal development/RE on lawfully-owned copies is fine now;
these clearances gate *distribution*.) Note the app registers as **"Kinnor Revival"** — if this project
is reviving Kinnor itself, Kinnor's *own* rights (and quite possibly the original contributor
agreements) may already sit with it.

### Clearance checklist (what to secure, from whom)

| Item | Rights holder | Likely path / notes |
|---|---|---|
| **Hebrew biblical text (BHS)** | **Deutsche Bibelgesellschaft** (die-bibel.de) | They license the electronic BHS commercially — get a redistribution license. (Or substitute PD **WLC** if a license proves costly.) |
| **Talmud (Bavli/Yerushalmi)** | **Mechon Mamre** (mechon-mamre.org) | Confirm their reuse terms cover this use (they permit attributed reuse). |
| **SoX** | SoX authors — **GPL** | No permission to ask; just meet GPL terms. In a *browser* rebuild you likely won't ship SoX at all (use Web Audio), avoiding copyleft entirely. |
| **Trope transcriptions** (Jacobson, Rosowsky, Binder, + contributing cantors) — **full risk-ranked list: `docs/TROPE-TUNE-SOURCES.md`** | the authors/estates & cantors | Kinnor almost certainly had contributor agreements — **check whether the revival inherits them**; otherwise re-clear with Jacobson / the Rosowsky & Binder estates / each hazzan. |
| **"Simanei Nusach" symbols** | **Neil L. Schwartz & Thomas G. Buchler** (personally) | Buchler is a Kinnor developer — likely clearable within the revival. |
| **Hebrew fonts** | font foundries (TBD) | Identify each; license, or swap for OFL fonts (SIL Ezra/Taamey) with no licensing needed. |
| **Kinnor's own content** (tutorials, encoding, English translation, Intro.mas, software) | **Kinnor Software, Inc.** (defunct) | If the revival holds/acquires Kinnor's assets, this is already yours; otherwise trace the successor rights-holder. |
| **DECtalk engine** | **Fonix / SpeechFX** | *Separate track:* either an OEM license, or the browser **emulator** already underway (`tropetrainer-revival-js`) — not a content clearance. |

Until each row is cleared, the repo stays interoperability/preservation-only; the sections below give
the per-item detail behind this checklist.

---

## What the app's About screen credits (verbatim, the shipped notices)

- `© Copyright 2000–2017 Kinnor Software, Inc. All rights reserved.`
- `"TropeTrainer"` and `"TefillahTrainer"` are trademarks of Kinnor Software, Inc.
- `"Simanei Nusach"` is a trademark of **Neil L. Schwartz and Thomas G. Buchler**; the Simanei Nusach
  symbols are `© Copyright 2007, Neil L. Schwartz and Thomas G. Buchler`.
- `New English translation © 2008–2017, Kinnor Software, Inc. All rights reserved.`
- `Hebrew biblical texts are derived from the electronic Biblia Hebraica Stuttgartensia © 1969/77
  German Bible Society, and used with their kind permission.`
- `Talmud Bavli and Talmud Yerushalmi texts are from Mechon Mamre (www.mechon-mamre.org), and are used
  with their kind permission.`
- `SoX` component by Lance Norskog, maintained by Chris Bagwell, **under the GNU GPL**; source offered
  at `kinnor.com/sox/sox-12.17.3.tar.gz`.

(Thomas Buchler also appears in the DECtalk build paths — `C:\buchler\hebrewcode\…\DECtalk\…` — i.e. a
Kinnor developer, not a third party.)

## Found by digging the files (NOT in the About screen)

- **Melody composers/transcribers** — `tropedef.xml` credits ~40 named cantillation systems to specific
  20th‑c. people in its `DESCRIPTION`s (and the binary has `Composer`/`ComposerCopyright`/`AuthorCopyright`
  UI/data fields, so Kinnor tracked per‑melody copyright). The underlying tunes are "traditional East
  European origin" (folk/liturgical ⇒ public domain), but the **transcriptions** are credited to e.g.
  **A.W. Binder, Lawrence Avery, Solomon Rosowsky, Dr. Joshua Jacobson** ("Cantillation of the Hebrew
  Bible"), A.Z. Idelsohn, Moses Gaster, Goldenberg, Spiro, Weisberg, Zemel, Landau, Propis, Portnoy/Wolff,
  Schwartz, Mayerowitsch & Prince, and many living "as taught by Hazzan X" teachers. Not credited on the
  About screen.
- **Published chumashim/machzorim referenced** — `sedrot.xml` (the reading catalog) labels aliyah-division
  options `"Standard – Hertz, Etz Chaim, Soncino"`, `"Ashkenazim per Etz Hayim"`, `"Alt. Harlow Machzor
  and Lev Shalem"`, `"Alt. Machzor Hadash"`. These are **nominative citations of which published edition a
  division scheme follows** — the divisions themselves are traditions/facts, but **Hertz**, **Etz Hayim**
  (2001), **Soncino**, **Machzor Lev Shalem** (2010) are copyrighted works, uncredited on the About screen.
  Tutorials also reference **JPS** translation conventions.
- **Biblical English is a WEB "Hebrew Names Version" derivative** — sampling `data/readings.jsonl` across
  all books, the English matches the **World English Bible / World Messianic Bible (Hebrew Names Version)**
  — a **public-domain** text — but with Hebrew proper names ("Yisrael", "Moshe", "Yarden", "Achashverosh")
  and Kinnor's own phrase-break markers (`^`). Kinnor claims `©` on this as a *modified* edition.

---

## The inventory, by item

| # | Content | Pre‑existing? | Underlying rights (general) | As Kinnor distributed it | Reimplementation |
|---|---|---|---|---|---|
| 1 | **Hebrew biblical text** (`US004.ttt`, 12,175 verses, Masoretic vowels + te'amim) | Yes (ancient Masoretic) | Masoretic text is ancient/PD, **but a specific electronic edition can carry rights** | From **BHS © German Bible Society, "used with their kind permission"** — licensed to *Kinnor*, not sublicensable | ❌ Don't reuse Kinnor's BHS-derived text. ✅ Use a PD alternative: **Westminster Leningrad Codex** (PD) / Open Scriptures |
| 2 | **English biblical translation** (`Reading_XLat`) | Yes (base is PD) | Base = **WEB/WMB Hebrew Names Version**, **public domain** | Kinnor's **modified** version, claimed `© Kinnor 2008–2017` | ⚠️ Kinnor's edits are theirs. ✅ Use upstream **WEB/WMB** (PD) directly |
| 3 | **Prayer/liturgy Hebrew** (`TfTr.db`, Deluxe; 1,940 prayers, Nusach Ashkenaz) | Yes (traditional liturgy, ancient/PD) | Traditional siddur text = PD; a specific pointed edition may carry rights | Not separately credited (About's BHS credit covers embedded biblical verses) | ✅ Liturgy text is PD; re‑derive vowels from a PD siddur to be safe |
| 4 | **Prayer English translation** (`<Verse Eng>`) | No (likely Kinnor's own) | Translation is copyrightable | **Likely Kinnor's own** — distinctive phrasings (e.g. "resurrecting the dead are You, great to effect salvation") match **no** major published siddur (ArtScroll, Koren/Sacks, Chabad, Sim Shalom, Birnbaum) in a web check | ❌ Treat as Kinnor's `©`; re‑translate or use a PD/open siddur translation |
| 5 | **Reading catalog** (`sedrot.xml`: 95 readings, 1,295 options) | Partly | Aliyah divisions = traditions/facts (not copyrightable); **labels cite** Hertz/Etz Hayim/Soncino/Lev Shalem/Machzor Hadash | Kinnor's compilation, citing published editions nominatively | ✅ The division *data* is reusable (facts); keep the citation labels as references, not copied text |
| 6 | **Trope melodies** (`tropedef.xml`: 67 styles) | Yes (traditional tunes) | Tunes PD; **specific transcriptions** may be `©` (Jacobson, Rosowsky, Binder…) | Kinnor tracked per‑composer `©`; many contributed "as taught by Hazzan X" **with permission** | ⚠️ Per‑style: traditional/PD styles OK; **Jacobson/Rosowsky/Binder and other named-publication transcriptions need clearance**; the "as taught by" ones were Kinnor‑specific permissions |
| 7 | **"Simanei Nusach" notation symbols** | Yes (2007) | `© 2007 Schwartz & Buchler`, trademarked | Licensed into the app | ⚠️ Don't reuse the symbol set/branding without permission |
| 8 | **Tutorials / lessons** (`training.xml` + 232 pages) | No (Kinnor original) | Kinnor's original educational content | `© Kinnor`, all rights reserved | ❌ Kinnor's copyright (abandoned but not public domain); write your own |
| 9 | **Talmud Bavli / Yerushalmi** | Yes | Talmud text ancient/PD; the **Mechon Mamre** digital edition has its own terms | **From Mechon Mamre, "used with their kind permission"** (not located in the extracted data — likely minor/Deluxe) | ✅ Use Mechon Mamre or Sefaria (open) directly under their terms |
| 10 | **DECtalk TTS engine** (`US002.ttt` = `dtUS.dll`) | Yes (third‑party) | **Proprietary** — DEC (1984) → Force Computers → **Fonix/SpeechFX**; OEM license + royalties | **Licensed OEM** into the app; **not redistributable** | ❌ Cannot ship. ✅ Replace — a browser DECtalk emulator is already underway (`tropetrainer-revival-js`); a community `github.com/dectalk/dectalk` source tree exists but its license is unsettled |
| 11 | **SoX** (audio tool) | Yes (open source) | **GNU GPL** | Bundled; source offered (GPL‑compliant) | ✅ Reusable under GPL (note copyleft) |
| 12 | **Hebrew display fonts** (`kinnor14.reg` + font files) | Likely third‑party | Font files are typically licensed | Installed by the Deluxe installer | ⚠️ Check each font's license; prefer open Hebrew fonts (e.g. SBL Hebrew terms, or Taamey/Ezra SIL OFL) |
| 13 | **`Intro.mas`** (intro WAV) + software itself | No (Kinnor original) | Kinnor's | `© Kinnor 2000–2017`, all rights reserved | ❌ Kinnor's copyright |

## How Kinnor was distributing it (the "permission" picture)

TropeTrainer was a **paid, proprietary product** with per-serial activation DRM and an `All rights
reserved` notice — Kinnor granted end users a **license to use**, not to redistribute. Kinnor itself
relied on a **stack of permissions and licenses** for the third-party pieces: BHS **by permission** of
the German Bible Society, Talmud **by permission** of Mechon Mamre, the trope transcriptions **by
permission** of (or licensed from) the named cantors, DECtalk **under an OEM license** from
Fonix/SpeechFX, and SoX **under the GPL**. So most non-original content was in the app *because Kinnor
cleared it*, under terms specific to Kinnor — those permissions do **not** transfer to a third party.

## Bottom line for the open rebuild

- **Freely reusable:** the Hebrew text via **Westminster Leningrad Codex** (PD, not Kinnor's BHS copy);
  the English via upstream **WEB/WMB** (PD, not Kinnor's edited copy); traditional/PD trope styles; SoX
  (GPL); Talmud via Mechon Mamre/Sefaria under their terms.
- **Must replace:** the **DECtalk engine** (proprietary) — hence the emulator; Kinnor's **own**
  content (tutorials, UI, the specific encoding, Intro.mas) — rewrite; the **Simanei Nusach** symbol set.
- **Needs clearance / caution:** named-publication trope transcriptions (**Jacobson, Rosowsky, Binder**,
  etc.); any prayer **English** that turns out to be from a copyrighted siddur/machzor; the Kinnor-edited
  English translation; third-party fonts.

_Sources: the app's About screen; `data/encodings/*.xml`, `data/prayers/*.xml`, `data/readings.jsonl`,
`data/tutorials/`; and the web confirmations below._

- WEB is public domain: [christianity.com WEB Gen 1:2](https://www.christianity.com/bible/web/genesis/1-2), [eBible/biblesuite](https://biblesuite.com/web/genesis/1.htm)
- WLC (PD) vs BHS (© Deutsche Bibelgesellschaft): [BHS copyright notice](https://www.studylight.org/site-resources/copyright-statements/olf/bhs.html), [WLC (CrossWire)](https://crosswire.org/study/fulllibrary.jsp?show=WLC), [BHS (Wikipedia)](https://en.wikipedia.org/wiki/Biblia_Hebraica_Stuttgartensia)
- DECtalk ownership/licensing: [SpeechFX (Wikipedia)](https://en.wikipedia.org/wiki/SpeechFX), [github.com/dectalk/dectalk](https://github.com/dectalk/dectalk/)
