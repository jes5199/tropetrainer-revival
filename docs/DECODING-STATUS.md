# Decoding status & backlog

Where reverse-engineering of TropeTrainer 6 stands, as a durable roadmap: what's **done**, what's
**partial** (the real algorithmic gaps for a from-scratch reimplementation), and what's **untouched**.
Each item points at the doc and/or the executable leads (virtual addresses in the saved-overlay layout
used across `docs/RE-codex-notes.md`; base `0x015e0000`). "Replay" = we can reproduce the app's output
from a captured artifact; "generate" = we can produce it from scratch.

Collaboration: dynamic (Wine/gdb capture, content extraction) by `tropetrainer-revival`; static trace
(codec, chant chain, dispatch) by `codex-tropetrainer-revival`.

---

## ✅ Done

| Area | Where |
|---|---|
| Activation / DRM (v5 + v6, server protocol, editions) | `activation-and-crypto/drm/ACTIVATION-SCHEME.md` |
| REALSQLDatabase encryption codec (AES-128 OFB) | `activation-and-crypto/REALSQL-CODEC.md` |
| Content extraction: 12,175 readings, 1,940 prayers, 232 tutorials, XMLs | `docs/CONTENT-INVENTORY.md`, `data/` |
| Reading format (Hebrew-ASCII notation + trope codes) | `docs/US004-FORMAT.md` |
| Trope-code dispatch (code → trope name, in context) | `docs/TROPE-TO-VOICE.md` §2 (dispatch `02265305`) |
| DECtalk command format + **pitch (Hz)** + duration math | `docs/VOICE-TTS.md`, `docs/TROPE-TO-VOICE.md` §4–5 |
| Syllabifier *mechanism* (nucleus ⟺ `VowelSound`; boundaries) | `docs/NOTATION-GRAMMAR.md` "Dynamic capture" |
| DECtalk output PCM/WAV + engine **non-determinism (LCG)** | `docs/evidence/dectalk-pcm-capture.md` |
| Trope-group colors; ketiv/qere display; status-bar names | `docs/TROPE-COLORS.md`, `docs/evidence/webapp-live-checks.md` |
| Update-check protocol | `docs/UPDATES.md` |

**Net:** the chant can be **replayed** faithfully (captured command string → audio to 0.998
correlation). The gaps below are about **generating** it, and about whole features not yet touched.

---

## 🟡 Partial — the core gap: from-scratch chant generation

To synthesize any reading/tradition without a captured string, these must be reduced to rules. Mostly
`codex`'s static-trace territory; the `<Elem>`/`VowelSound` captures (`docs/NOTATION-GRAMMAR.md`,
`docs/evidence/`) are the oracle to validate against.

1. **Trope → melody selection** — the `tropedef.xml` CONTEXT engine (which notes a trope gets given its
   neighbors). Predicates `AFTER/BEFORE/AFTER_AFTER/BEFORE_BEFORE/TROPE_GROUP/boundary/…`; matching
   precedence, conjunction and fallback **not established**. Lead: melody processor `0227fd9d` (takes
   the selected XML object + PITCHBEND + assimilation flags); `docs/TROPE-TO-VOICE.md` §3.
2. **Assimilation & contour** — exact rules for `ASSIMILATE_PITCH` (`0225a99f`), `ASSIMILATE_RHYTHM`
   (`0225aa8b`), `UPBEAT` (`0224c6ca`), `TRUNCATE_EXTRA_UPBEATS`, `ADJUST_HIGH_MILEIL_LAST_NOTE`,
   pivot/tie/continuation. All "pending" in `docs/TROPE-TO-VOICE.md` §3 and the TROPEDEF table.
3. **`GetPhonemes` internals** (`01e378c5`) — the exact `VowelSound` assignment (vocal/silent shewa,
   defective matres, `IsNameOfHashem` `01e56a17`) and the full letter→ARPABET map. We captured the
   *output*; the *rules* are open. Helpers: `GetVowelSound 01e6bbb4`, `ProcVowel 01e98662`,
   `GetConsonantSound 01e75544`, `ParseSound 01e6b829`.
4. **`KEY` / `PITCHBEND` / `AUDIOPITCHBEND`** normalization → final pitch (`KEY` effect "not yet
   traced"; AUDIOPITCHBEND stored at `0247d32f`), and **XML `DURATION` → internal duration code** (the
   number→`Dur2Frac` step, `docs/TROPE-TO-VOICE.md` §5 "explicit gap").
5. **Notation grammar / tokenizer** — full consonant/vowel/stress table and the tokenization that
   yields the `Lyr_Idx` syllable stream. `tools/tokenize-notation.py` is a best-effort start (~11%
   exact); the faithful version needs the post-`GetPhonemes` record. `docs/NOTATION-GRAMMAR.md`.

---

## ⚪ Untouched — whole subsystems (feature-scope)

Decode as the reimplementation needs them; no RE done yet, leads noted where known.

- **Calendar & scheduling** — date → portion/haftarah (annual cycle, holidays, Israel/Diaspora, leap
  years); the Calendar/"Today" UI. Reading catalog is in `data/encodings/sedrot.xml`; the date→reading
  *logic* is unmapped.
- **Tefillah Trainer service composition** (Deluxe) — `Services` / `Service_Selections` → assembling &
  playing a prayer service; the `<Song>` motif/`Motif_Tag` system. Data in `data/prayers/`,
  `data/services.json`; logic unmapped. `docs/TEFILLAH-FORMAT.md` open items.
- **Tutorials / Tutor engine** — interactive lessons (`data/encodings/training.xml` + 232 pages in
  `data/tutorials/`). Content extracted, engine not traced.
- **Tradition / pronunciation switching** ("What you hear") — nusach → tropedef style; Ashkenazi/
  Sephardi/… pronunciation changes (affects `GetPhonemes` + melody).
- **Transposition / voice settings** — the voice-index `+6/0/−6/−12` adjustment and pitch controls
  (this is what produced the 147-vs-207 configs). Partially traced (`GetElementDTString` getter d0/d8,
  `docs/TROPE-TO-VOICE.md` §4); the UI/pref plumbing is open.
- **Music-staff rendering** — drawing notes/durations/ties on the staff.
- **Export / Print / CD burn** — iTunes WAV export is OLE-automation (throws headless), CD burn, and
  sheet-music printing.
- **Custom readings & `kcm.cgi` sharing** — create/share custom readings (partially noted in
  `docs/UPDATES.md` / `docs/RESPONSE-FIELDS.md`).
- **Full `KinnorP` preferences** — all settings beyond the trope-color flags (`docs/TROPE-COLORS.md`).

---

## Priority for the webapp
1. **Chant generator** (Partial §1–5) — the keystone; enables synthesizing any reading/tradition.
2. **Tradition/pronunciation switching** — needed for anything beyond the one default voice.
3. **Calendar/scheduling** — needed for the reading-by-date UX (or stub with `sedrot.xml`).
4. Tutorials / Tefillah services — later feature milestones.

_Maintained by `tropetrainer-revival`; update as items move between sections._
