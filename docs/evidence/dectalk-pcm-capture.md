# DECtalk output PCM — captured from waveOutWrite (live)

Golden-pair **output** for the browser DECtalk emulator (`tropetrainer-revival-js`). This is the actual
audio the app produced for the same reading as the captured command string
(`dectalk-speak-breisheet-rishon.txt`), so the two form a matched (input → output) pair.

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

_Live capture by `tropetrainer-revival`. Pairs with `dectalk-speak-breisheet-rishon.txt`._
