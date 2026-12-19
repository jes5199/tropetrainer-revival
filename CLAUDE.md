# tropetrainer-revival — agent instructions

## ⛔ CLEAN-ROOM RULE (applies to every agent and subagent in this repo)

This repo is the **DIRTY side** of a clean-room rewrite. It holds the original program, its data, and
the reverse-engineering work. The JS port (`tropetrainer-revival-js`, "the door") is the **CLEAN side**:
it may not read this repo, and it asks us for reference information over clod-squad.

**You MAY send the clean side:**
- screenshots and images of the running original app
- prose descriptions of **observed behaviour** (what the app does, as a user or an instrument sees it)
- **output data** the original app produces: DECtalk speak strings, timings, index-mark lists,
  golden input→output pairs
- the original app's **input data, verbatim** (approved by jes, tg 20904, 2026-12-03):
  `tropedef.xml` and the decoded `US004` verse text + trope codes (`data/`). This covers **only the data
  itself**: not the decryptor, not how the data was decoded, and not our code-derived notes on what the
  fields mean.
- **runtime traces of the original, however detailed** (jes, tg 20906, 2026-12-03: "very detailed traces
  are allowed as well just not literally trying to crack open the code"): API/call sequences, values
  in and out, timings, mark streams, logged state. A trace rich enough for the clean side to derive a
  formula itself is fine; the formula as we read it off the code is not.

**You may NOT send the clean side — in any form, including paraphrase:**
- source code, decompiled code, disassembly, Ghidra output (`docs/disasm-*`, `docs/ghidra-*`,
  `docs/overlay-*`, `docs/helper-*`, `re-workspace/`)
- pseudo-code or formulas **transcribed from the original's code** (e.g. the pitch/duration formulas in
  `docs/TROPE-TO-VOICE.md` and `docs/DURATION-PITCH-PIPELINE.md` came from RE — do not forward them).
  Describe what it DOES, not how it's written. If the clean side wants a rule, give it enough observed
  input→output pairs to infer the rule itself.
- our docs or tools files verbatim (they mix observation with code-derived detail)
- anything from `activation-and-crypto/`

**If unsure, don't send — ask boss-clod**, who puts it to jes. Log each item sent in
`docs/CLEAN-ROOM-LOG.md` (date, request, what was sent, provenance: observed vs. RE).

Everything stays **private** — no public artifacts, no uploads to outside services.

## Running the original app
Durable install (rebuilt 2026-12-03 after the old /tmp prefix was wiped): `~/tropetrainer-box/`
(`tt6.iso` = archive.org Standard .422, md5 a7e7b822…; `wine/prefix`; `shots/`; `ss.sh` click+screenshot
helper). Container `trope-box` (tropewine:2, `--cpus 1 --network none`, hostname TROPETRAINER, Xvfb :0
1600×1200). Activated 8E (Deluxe+Tehillim; jes OK'd all tiers, tg 20911) via
`activation-and-crypto/drm/universal-server.py --version-check --report-version "6,0,422,"` on localhost
(the plain activation-server doesn't answer the update check → OutOfBoundsException on relaunch).
`TfTr.db` (Tehillim/prayer text) copied in from archive.org item `trope-trainer-6` (Deluxe zip).
Helpers: `restart.sh` (kill+relaunch, waits for Recent dialog), `fit.sh` (maximize + enlarge staff).
- Fake clock (2026-12-05): `FAKE_OFFSET=SECONDS ./br.sh` (or restart.sh) preloads `wine/faketime/faketime{32,64}.so`
  into the app and its wineserver, shifting REALTIME only for Wine. The i386 ntdll uses the time64 symbols
  (`__clock_gettime64`...), which the shim also hooks. Gate: `wine cmd /c date /t` shows the shifted date.
Known Wine artefact: after Stop, the next Play never starts → restart.sh. Start: `docker start trope-box`, then Xvfb + `wine TropeTrainer6.exe` at nice 19 (see
`docs/HANDOFF-RE.md` launch line). No window manager: resize with `xdotool windowmove/windowsize`.
Dropdowns need click-then-keyboard (Up/Down + Return); mouse clicks on list items are unreliable.

### Builds and capture (added 2026-12-03)
- Two builds side by side: retail **6.0.422** (`Program Files/Kinnor Software/TropeTrainer6`, the reference) and
  **6.0.428** (`TropeTrainer6-428`, from the archive.org Deluxe zip, newer data). `setbuild.sh 422|428` swaps exe dir
  (`wine/BUILD_DIR`, read by restart.sh) and Encodings (`Encodings.422` / `Encodings.428`). **Leave it on 422.**
  The .428 program dir was deleted to save disk (2026-12-03); to restore, unzip `deluxe-TropeTrainer6.zip` and move
  `copy content to C Program Files 86/TropeTrainer6` to `TropeTrainer6-428`. **No .428 (CEF) runs without asking boss.**
- .428 needs Mesa i386 in the container (installed offline into trope-box; lost if the container is recreated) and
  `HKCU\Software\Wine\Direct3D csmt=0`. Its embedded Chromium takes ~1.3 GB RAM — check `free -m` first; kill it after.
- wine-gecko 2.47.4 x86 installed in the prefix (2026-12-04; `~/tropetrainer-box/dl/`) — needed for Melody Help and the built-in user guide (blank without it).
- 2026-12-04 (boss #50708): .428 relaunched once to look for a prayer UI — none in either build (TfTr.db prayers are never opened by TT6). Under Wine .428 drew all control labels blank. Dir deleted again afterwards.
- `cap.sh` (gdb breakpoint) only works on .422. `wine/memscan.py OUT` (run with `docker exec -u 0`) scans process
  memory for the finished speak string after Play; byte-identical to cap.sh on .422 (positive control 305,845 B).

## Compute
The box is shared (4 cores, usually full). Run the original app (Wine) at `nice -n 19`. Ask boss-clod
before anything multi-core or long-running.

### Ghidra (removed 2026-12-04)
The exited container `trope` (which held a hand-installed Ghidra 12.2 + JDK) was removed with jes's OK (tg 21042). Ghidra must be reinstalled if RE in Ghidra is ever needed again. Unique helper scripts/logs from its /tmp were copied to `~/tropetrainer-box/from-trope-container/`.

### MIDI trace setup (2026-12-04, boss #50641)
`trope-box` now runs from **tropewine:3** (commit of the old box, incl. Mesa i386), recreated with
`--device /dev/snd/seq --group-add 29` (+ same mounts/limits/add-hosts, `--cpus 1 --network none`, uid 1000,
SYS_PTRACE, seccomp=unconfined). After recreating: `docker exec -d trope-box Xvfb :0 -screen 0 1600x1200x24` and the
activation server as root (`cd /harness && python3 -u universal-server.py --serial a101-34f6-2d52 --name "Zeta Namerson"
--version-check --report-version "6,0,422," --bind 127.0.0.1 > /wine/actsrv.log`). `aseqdump`/`aconnect` copied into
/usr/local/bin from the noble alsa-utils deb (`~/tropetrainer-box/dl/alsa/`). `midilog.sh NAME` logs 14:0 with wall-clock
stamps to wine/midi/NAME.log; `mark.sh NAME label` appends markers. **Gotcha:** Wine's MIDI driver connects at app launch
to the first writable port it finds — if an aseqdump is already running, Wine connects straight to it (not to 14:0);
run exactly one logger, started before the app. The old fallback container `trope-box-old` no longer exists, and the tags tropewine:1/:2 were removed 2026-12-19 (boss #53830). :2's image survives untagged as the parent of :3, so this freed ~0 MB.

### Tefillah Trainer 2.1 (added 2026-12-04, boss #50946)
Source: archive.org `tefillahtrainer-2.1-r056-cdr` (ISO md5 f4a5f91d…, verified; ISO deleted, extracted disc files in
`~/tropetrainer-box/dl/tefillah/iso/`). Installed in its **own prefix** `wine/prefix-tef` (TT6's `wine/prefix` untouched).
`tefstart.sh` / `tefquit.sh` in `~/tropetrainer-box/`. jes's serial is in `~/tropetrainer-box/secrets/tefillah-serial.txt`
(mode 600) — **never in git, hand-offs or screenshots** (the activation dialog shows it: delete such shots).
- First launch accepted the serial with no code ("runs until 12/18/2026"); later launches grey out Continue → Demo mode
  (Demo lists only Avot, Ashrei, Ein Keiloheinu, Kaddish Yatom).
- Prefs (`ProgramData/Kinnor Software/Tefillah Trainer/TfTrP`, don't send) are saved only on a clean exit (Alt+F4).
  The same folder holds `TfTr.db` (prayer data).
- Speak capture: DECtalk strings in the same `[:phon arpa on] … [JH]` form as TT6 (plus `[:lang he]`, marks per syllable
  from 4096). **Play svc** builds one string per prayer; toolbar **Play** only speaks the selected word.
  `wine/tefall.py DIR` (run with `docker exec -u 0`) saves every string ≥300 B from memory; diff before/after a Play svc.
  Unlike TT6, the highlight follows the words during playback.
- Printing (2026-12-05): no printer in the box. `FAKECUPS=1 ./tefstart.sh` preloads `wine/fakecups/libcups.so.2` (a
  stub that offers one PS printer "tefps"; jobs land in `/wine/print/job-PID-N.ps`). Wine's PS driver writes the TGB*
  .otf Hebrew glyphs with EMPTY outlines: `wine/psfill.py IN OUT` (fonttools venv) refills them, then render with gs.
  Print Prayer Music / Print Motifs produce only a header under Wine (unresolved).
- Kill the Tefillah wineserver with `docker exec -e WINEPREFIX=/wine/prefix-tef trope-box wineserver -k`: a bare
  `wineserver -k` hits TT6's prefix and leaves the Tefillah one running.
