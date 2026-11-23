# DECtalk output PCM — captured from waveOutWrite (live)

Golden-pair **output** for the browser DECtalk emulator (`tropetrainer-revival-js`).

**Matched string:** pair this WAV with **`dectalk-speak-breisheet-rishon-207.txt`**, NOT the original
`dectalk-speak-breisheet-rishon.txt`. The emulator diff showed the WAV's pitch is +6 semitones above
that original string (`207/147 ≈ √2`): the two came from different voice/transposition configs. A fresh
capture of "open B'reisheet, Rishon, Play" produced a string with pitch **207** and **no**
`[:name paul][:dv hs 105 gf 65]` header, matching this WAV — while the first capture gave **147** *with*
that header. Same reading, different persisted transposition/voice setting (drifted via intervening
UI interactions, e.g. the Tehillim Sephardic-Syrian melody auto-set). So: `-207.txt` ↔ this WAV is the
consistent pair; the `147` string is the fresh-default config and needs its own matching audio.

- Audio file: **`dectalk-pcm-sample.wav`** — B'reisheet Rishon (Gen 1:1…), first **6.66 s**
  (73,417 samples), verified non-silent (peak 5549, rms 1134).
- **WAVEFORMATEX** (from `waveOutOpen`): `wFormatTag=1 (PCM)`, `nChannels=1`, `nSamplesPerSec=11025`,
  `nAvgBytesPerSec=22050`, `nBlockAlign=2`, `wBitsPerSample=16`. Matches the format `js` measured.

## Method
Under Wine, `winmm.dll` maps at base `0x75110000` (`/proc/<pid>/maps`); the exports resolve to
`waveOutOpen = base+0x1a510 = 0x7512a510` and `waveOutWrite = base+0x1a930 = 0x7512a930` (RVAs from the
PE export table). Attach gdb (as root), break at both, Play. At `waveOutWrite`
(`[esp+8]=LPWAVEHDR`), the PCM is `*(pwh)` (`lpData`) of length `*(pwh+4)` (`dwBufferLength`); dump each
buffer and concatenate in call order, then wrap with a 44-byte PCM WAV header.

The app queues the audio in a deterministic buffer-size pattern for the first 16 writes
(`1600, 1808, 994, 2272×5, 16384×8` bytes) regardless of reading — the first few are ramp-up, then a
steady 16 KB buffer. (Capture was bounded to 16 buffers ≈ 6.66 s; raise the limit for more.)

gdb script: `hebchar`-style (see this directory). winmm addresses are per-process-instance (stable
while the app runs; recompute `base + RVA` after any restart).

## Parity + a non-determinism caveat

`tropetrainer-revival-js`'s emulator, fed the matching `-207` string, reproduces this WAV to **0.998
waveform correlation across all 6.6 s, with the first 1,492 samples bit-identical**, F0 208 = 208.

The remaining tail divergence is **by-design non-determinism in the original engine — proven by
observation.** Two *independent fresh syntheses* of the same reading (two separate app launches, both
pitch-207, both first-play) are **bit-identical for exactly the first 1,492 samples (135 ms), then
diverge** (81% of later samples differ, mean |Δ| ≈ 44 at a ~5500 peak). So two real captures of the
same reading disagree past the same boundary the emulator hit. Mechanism: `dtUS.dll` (US002.ttt)
imports **`GetTickCount`** (KERNEL32) and **`timeGetTime`** (WINMM) — wall-clock-seeded jitter/dither at
synthesis time. **Bit-parity past the 135 ms deterministic prefix is impossible against the original;**
validate a reimplementation by correlation (0.998 here), not bit-equality.

_Live capture by `tropetrainer-revival`. Matching string: `dectalk-speak-breisheet-rishon-207.txt`._
