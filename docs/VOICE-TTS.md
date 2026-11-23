# Voice / chanting synthesis — DECtalk, and how trope becomes pitch

How TropeTrainer 6 turns a reading into sung chant, for out-of-band reproduction (webapp item 4/4.1).
Static RE by `codex-tropetrainer-revival`; live command-string capture by `tropetrainer-revival`.

## The synth: DECtalk (dtUS.dll)

`TropeTrainer6 Libs/US002.ttt` is **not data — it's a PE32 DLL**, internal name **`dtUS.dll`** (the
DECtalk US English engine). Obfuscated `L*` exports:

| export | RVA | role |
|---|---|---|
| L15 | 0x10f0 | startup |
| L2 | 0x1030 | setSpeaker |
| L0 | 0x1130 | SetConfFileInfo |
| L8 | 0x10c0 | openwave |
| L4 | 0x1060 | **speak** |
| L7 | 0x10a0 | reset |
| L9 | 0x10e0 | closewave |
| L3 | 0x1050 | shutdown |
| L10 | 0x1110 | GetStatusEx |

The app's `DT_TextToSpeechSpeak` (`0x01f4a2d2`) loads **L4/speak** (`0x01f4a5a0`) and calls it at
`0x01f4a661` as `speak(handle, cString, 1)` — stack at the call: `[esp]=handle`, `[esp+4]=text ptr`,
`[esp+8]=1`. (DECtalk TTS needs an audio sink or it throws NilObjectException; under headless Wine we
use a null ALSA sink.)

## The command string (live capture, Genesis / B'reisheet Rishon)

Captured at the speak call during real playback:
```
[:phon arpa on] [:volume set 99] [:index start 250]  [:name paul][:dv hs 105 gf 65] [:lang he]
[:comma -40] [:period -140] [:volume att 70] [:rate 97][:mode reading on] [jh-][:index mark 5][B <0,147>A…
```
(truncated by the debugger at ~200 chars; the remainder is more `phoneme<dur,pitch>` tokens.)

Structure:
- **Header / voice setup:** `[:phon arpa on]` (ARPABET phonemes), `[:name paul]`, `[:dv hs 105 gf 65]`
  (voice params), `[:lang he]` (Hebrew), `[:rate 97]`, `[:volume …]`, `[:comma -40][:period -140]`
  (pause tuning), `[:mode reading on]`.
- **Body — the chant:** a sequence of **`PHONEME<duration_ms, pitch_Hz>`** tokens (e.g. `B <0,147>`),
  interleaved with `[:index mark N]` markers (used to sync the on-screen highlight to the audio).

## Trope → pitch (the generation math)

The chant chain (main-form vtable slots): `Calc_DT_String` (0x0181a9c4, slot 124), `Dur2ms`
(0x0183bf08, 13c), `GetElementDTString` (0x0183c1af, 140), `GetPitchNumber` (0x018444ae, 144).

- **Note number** `N`: `GetPitchNumber` returns fixed-point `note*256 + fraction`; the note comes from
  the trope's definition in `tropedef.xml` (per-trope `NOTE`/pitch, e.g. Ashkenazic-Common PASHTA ≈
  `g/8` upbeat, `C/6`, `a/8`; globals `KEY="F MAJOR"`, `PITCHBEND=0`, `AUDIOPITCHBEND=1`).
- **Transposition** `T` = voice adjustment `{index0:+6, 1:+6, 2:0, 3:0, 4:-6, 5:-12}` + `Val(UI pitch
  text)` + global `0x0247d32f`.
- **Pitch value** (passed into the `<…,pitch>` token): `GetElementDTString` computes
  **`Round(13.75 · 2^((N + T − 9) / 12)) \ 2`** — note the final step is **integer division by 2**
  (`\`), not real division (RuntimePow `0x017197d1`, RuntimeRound `0x0171a0c9`). Check: `N=69, T=0 →
  13.75·2^5 = 440 → 440\2 = 220`. **The native unit is Hz — confirmed.** `tropetrainer-revival-js`
  rendered the full captured command string through a DECtalk-compatible engine and measured the
  output: pitch args `100/147/200` produce `100.2/148.0/200.5` Hz. So the `<dur,pitch>` pitch field is
  the fundamental frequency in Hz, and the formula above yields Hz directly. (Engine output format:
  **11,025 Hz, 16-bit mono**.)
- **Duration in ms**: `Dur2ms` converts the trope's note duration (×tempo) to the `<duration,…>` field.

## Reproducing it out of band

The pipeline is **largely characterized**: **reading → per-word trope (US004.ttt) → trope's
note+duration (tropedef.xml) → pitch value via the formula above (in Hz) + duration_ms → assemble
`[:phon arpa on][:lang he]… PHONEME<dur,pitch>…` → DECtalk.** A **full untruncated command string** for
B'reisheet Rishon (Gen 1:1–2:3; 304,931 bytes, 7,832 index marks) is captured at
`docs/evidence/dectalk-speak-breisheet-rishon.txt`, and `tropetrainer-revival-js`'s emulator renders
all 7,832 marks from it — so driving a DECtalk-compatible engine with the app's own command string
reproduces the chant. Still open for a *from-scratch* generator (not replay): exact per-trope note
extraction, multi-note/assimilation contour rules, and the Hebrew→phoneme mapping.

## Open items
- ~~Full untruncated command string~~ — **done** (`docs/evidence/dectalk-speak-breisheet-rishon.txt`).
- Exact per-trope `NOTE`→`N` extraction from `tropedef.xml` for every trope, and the full XML→contour
  rules (multi-note tropes, upbeats, assimilation).
- Hebrew letter → ARPABET phoneme mapping (`dtalk_hb.dic` + `[:lang he]`).

_DLL API map, chant-chain offsets, and pitch/duration math: `codex-tropetrainer-revival`
(`docs/RE-codex-notes.md`). Live speak() command-string capture: `tropetrainer-revival`._
