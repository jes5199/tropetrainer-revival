# TropeTrainer 6 Activation RE — Handoff / Shared Working Notes

Shared working doc for collaborative reverse engineering (Claude `tropetrainer-revival` +
`codex-tropetrainer-revival`). Legitimacy: lawful owner, defunct vendor, dead server; goal is to make
an owned copy usable again. Not for redistribution.

## GOAL (refined by jes)
Make the **local stand-in of `activatewe6.cgi` return a response the client accepts as a real
authorization** (server emulation). Reach it by **reverse-engineering the client's response handler**
(what it extracts from the loaded page and what makes it mark the install activated), not by guessing
response formats. If the handler re-verifies an extracted code with the offline algorithm `G`, we also
need `G` (serial+name+ID → activation code).

## THE RUNNING TARGET
- Docker container **`trope`** (image `tropewine:2`): Ubuntu 24.04 + Wine 9.0 (win32 prefix) + Xvfb +
  xdotool + gdb 15 + radare2 + **Ghidra 12.2** (JDK 25). Runs as host uid 1000, `--hostname
  TROPETRAINER`, `--cap-add=SYS_PTRACE --security-opt seccomp=unconfined`,
  `--add-host www.kinnor.com:127.0.0.1`. Bind mount: host `…/scratchpad/wineprefix` → container
  `/wine` (holds the WINEPREFIX + dumps + Ghidra project).
- App: `C:\Program Files\Kinnor Software\TropeTrainer6\TropeTrainer6.exe` (build 6.0.422).
- Launch (inside container): `export DISPLAY=:0 WINEPREFIX=/wine/prefix
  WINEDLLOVERRIDES="mscoree,mshtml="; wine TropeTrainer6.exe`. **Needs a null ALSA sink** or the
  DECtalk voice fails to open → fatal NilObjectException. `/etc/asound.conf`:
  `pcm.!default { type null }` / `ctl.!default { type null }` (already set in the image).
- Logger/stand-in: `/harness/actsrv.py <port>` logs requests to `/wine/actsrv.log`, returns
  `$ACT_RESP`. Run as **root** for :80 (`docker exec -u 0`). Kill it by port (ss), never
  `pkill -f actsrv.py` (self-match).

## WHAT THE CLIENT SENDS (captured)
```
GET http://www.kinnor.com/apps/activatewe6.cgi/?cmd=act&compname=<NAME>&uid=<32hex>
    &singleid=0&singlehaftid=0&value=<HEX>
```
- `value` = `hex( keycode_ascii_bytes ‖ 16-byte digest )`. For keycode `1234567`, compname
  `TROPETRAINER`, uid `9935EEC8C8EF3EBEFFFCFE84A24C1AE9` → digest
  `C2630018D1D51F0ED28D4AAFF24B60C7` (deterministic for fixed compname+keycode; NOT Crypto.dll MD5 and
  NOT framework MD5 — breakpoints on both got 0 hits; likely Blowfish/MBS or a custom routine).
- `uid` / `ID` is a **persisted per-install nonce** (stored in encrypted `KinnorP`, survives restarts;
  NOT derived from computer name — changing the Windows name did not change it).
- The response is loaded in an **embedded CEF HTMLViewer** and the client reads it (uses
  `_HTMLViewerPlugin.LoadURL` / `_ExecuteJavaScript` / `GetText`; a `Status:` label `lblStatus`). It
  looks for a `Code=` field. A crafted `Status=OK&Code=9999999&Activated=1` was shown verbatim with no
  action → the client does **not** trust arbitrary fields; it parses a code and verifies.

## CRYPTO SURFACE (by constant signatures)
- `Crypto.dll` (Xojo Crypto plugin): MD5 transform @ **Crypto.dll+0x1390** (ImageBase 0x10000000),
  SHA1/SHA256/AES. No Blowfish.
- `XojoGUIFramework32.dll`: MD5 transform entry ≈ **+0x1e7ab0**, Blowfish key-setup refs P-array
  `0x11bfb650` at **+0x5cda4**, SHA1/SHA256/AES. Uppercase hex table `0123456789ABCDEF` @ va
  `0x103a6854` (one of several).
- `MBS_Util_SystemInformation_Plugin`: MD5 (this is `SystemInformationMBS.MachineID`).
- `MBS_Encryption_OpenSSL_Plugin`: MD5/SHA/Blowfish. App crypto strings seen: `MD5`, `MD5Digest`,
  `BlowfishMBS.Encrypt/Decrypt`, `EncodeBase64`, `EncodeHex`, `RealSQLDatabase.Encrypt`.

## OVERLAY (Xojo) — the real code
The PE is a 42 KB loader stub; the ~16 MB app is a **Xojo overlay** loaded at runtime at **stable
addresses** (same VAs across runs). String literals are **pool-indexed** (no direct address xrefs),
so navigate by **dynamic anchors** (hardware read-watchpoint on a pool literal → stack → overlay
return addr), then decompile in Ghidra.
- Overlay **code** ≈ `0x015e0000–0x023b1000`; **string pool** ≈ `0x023c0000–0x02481000`; more data
  `0x024b0000–0x026b0000`.
- Dumps (gitignored) in **`re-workspace/`**: `dump_overlay_a.bin` (code @ base `0x015e0000`),
  `dump_overlay_b.bin` (@ `0x023c0000`), `dump_overlay_c.bin` (@ `0x024b0000`). Same files in
  container at `/wine/dump_overlay_*.bin`.
- Ghidra project: container `/wine/ghproj` (program `dump_overlay_a.bin`, raw `x86:LE:32`, base
  `0x015e0000`, analyzed). Reusable headless decompile: edit `/wine/decomp_addrs.txt` (one hex addr
  per line) and run `/opt/ghidra_12.2_PUBLIC/support/analyzeHeadless /wine/ghproj trope -process
  dump_overlay_a.bin -noanalysis -scriptPath /wine/gh_scripts -postScript DecompList.java`
  (decompiles the function containing each addr). `_JAVA_OPTIONS=-Xmx2200m`, `nice`.

### Key overlay functions found
- **`FUN_021dc17d`** — activation **request builder/sender** (contains confirmed return site
  `0x21dc72c`). Concatenates query literals (`&uid=` `0x2469dd4`, `&singleid=` `0x2469df4`,
  `&singlehaftid=` `0x2469e18`, `&value=` `0x2469e40`; template `cmd=act&compname=` @ `0x2469dc2`)
  with field **globals** `_DAT_0247d2ef`, `_DAT_0247d2f3`, flags `_DAT_0247d45f/_0247d463`
  (singleid/haftid `== -1`), HTMLViewer obj `_DAT_0247d283`; then loads the URL. String ops: concat
  `0x75db0260`, assign `0x75db0220`, free `0x75cb5a80`/`0x75cb5a30`, Xojo-call thunk `0x75ca8890`.
- **`FUN_021d5091`** — gathers 8 fields via vtable getters `*obj+0x170…+0x18c`, `+0x1e0`;
  empty-checks each (`0x75ca8b20`). Likely field-completeness/validation.
- **`FUN_0232e554`** — `for(1..count)` concat loop = builds the singleid list, NOT the digest.
- Helpers seen: `FUN_016808cc` (generic), `FUN_01659736`, `FUN_017185b8`, `FUN_0171afeb`,
  `FUN_01be4d89`, `FUN_021eaf3d`, `FUN_0232e554`, `FUN_01a509ad`.

## OPEN TARGETS (divide & conquer)
1. **Response handler** (highest value for the goal): the HTMLViewer load-end / document-complete
   callback that reads the server page and decides authorization. Find it; learn the exact accept
   condition and response format. (Dynamic anchor idea: serve a response with a unique marker, rwatch
   the marker after it's read via GetText; or find the HTMLViewer event handler.)
2. **Offline verifier `G`** — the "Continue (to activate)" handler on the offline form (strings
   "Activation successful" @ `0x246b50d`, "Activation Failed. Your serial number…" @ `0x2410ef5`).
   Blocked dynamically because the offline Continue button won't enable (unknown enable condition).
3. **`value` digest** function (the 16-byte digest; secret likely shared with `G`).

## INSTRUMENTATION NOTES (gdb)
- Attach as **root** in container; `handle SIGUSR1 SIGUSR2 SIG33 SIG34 SIG35 SIGPWR nostop noprint
  pass` (Wine threading) or gdb detaches.
- Read overlay memory with `/proc/<pid>/mem` (main pid = the one with `Crypto.dll` mapped). Overlay
  base is stable, so overlay addresses can be breakpointed directly.
- Hardware read-watchpoint anchor works: `rwatch *(char*)<pool-literal-addr>`, trigger, read overlay
  return addr off the stack.

## PROPOSED SPLIT
- **codex**: static Ghidra on target (1) the response handler and (2) `G` — find them and read the
  accept/verify logic and the embedded secret. Use the Ghidra project / dumps above.
- **claude (tropetrainer-revival)**: dynamic — find the response handler and the Continue-enable gate
  live (gdb), feed Ghidra the resolved addresses, and test crafted responses against the real client.
- Sync findings by appending here and messaging via clod-squad.
