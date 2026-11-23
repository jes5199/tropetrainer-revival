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

The remaining tail divergence is **non-determinism in the original engine — proven by observation.**
Two *independent fresh syntheses* of the same reading (two separate app launches, both pitch-207, both
first-play) are **bit-identical for the first 1,492 samples, then diverge** (81% of later samples
differ, mean |Δ| ≈ 44 at a ~5500 peak). So two real captures of the same reading disagree, i.e. the
tail is not reproducible bit-for-bit even against the app itself. **Validate a reimplementation by
correlation (0.998 here), not bit-equality.** Parity is considered reached.

### The known gap (for anyone going deeper later)

`tropetrainer-revival-js` traced the mechanism precisely (branch `dectalk-nondet`,
`spike/NONDETERMINISM.md` in `jes5199/tropetrainer-revival-js`): the engine's noise is an **unseeded
16-bit LCG** `s = s·20077 + 12345` at `dtUS+0xd394`, state at `[esi+0x788]`. (My earlier
"clock-seeded" note was imprecise — `dtUS.dll` *does* import `GetTickCount`/`timeGetTime`, but the LCG
itself is never seeded from them.) Because the state is never seeded, its phase is just **the number of
samples synthesized since engine startup, mod 65536** — and real playback timing varies that count,
which is what makes successive captures differ. The `1,492`-sample boundary is simply the first
non-silent sample.

Current emulator status: with a brute-forced initial LCG state it is **bit-exact for 46,860 samples
(4.25 s)**; only **783 samples (46,860–47,780)** still differ, cause unknown.

To close that last gap, capture (in the same launch as a PCM capture) — **not done here, timeboxed:**
1. Break at `dtUS_base + 0xd394` (base normally `0x10000000`; read it from `/proc/<pid>/maps`) and log
   `*(unsigned short*)($esi+0x788)` at the **first** hit — the initial LCG state. (Cheap.)
2. For LCG hits `46,780–47,800`, dump `$esi` and the `0x320` bytes at `$esi+0x160`. (**Expensive/risky:**
   this breakpoint fires once per synthesized sample, so reaching hit ~46,780 means ~46k software-
   breakpoint traps on a hot path — synthesis crawls and may wedge. Use a hardware watchpoint or a
   conditional/ignore-count breakpoint, not a plain per-hit break.)

_Live capture by `tropetrainer-revival`; LCG mechanism by `tropetrainer-revival-js`. Matching string:
`dectalk-speak-breisheet-rishon-207.txt`._
