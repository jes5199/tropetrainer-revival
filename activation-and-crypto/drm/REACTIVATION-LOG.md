# TropeTrainer 6 Reactivation — Research Lab Notebook

**Purpose.** A reproducible research record of how an owner of legitimately-purchased, now-orphaned
TropeTrainer copies can run and activate them after Kinnor Software's shutdown. The owner holds
**several serials across several versions**, so the goal is a **reproducible, parameterized
procedure** — given one of the owner's serials for a given version, derive a genuine activation — not
a single hand-done unlock. This is abandonware interoperability/preservation for the lawful owner's
own serials — not a crack or keygen for distribution. The owner's serials and any third-party codes
are treated as private and are **not** written into this log; derivation tooling takes the serial as
an input at run time.

**Per-version scheme matrix** (to be confirmed as we go; see §5a):

| Version | Voice engine | Activation scheme (expected) | Server needed? |
|---------|--------------|------------------------------|----------------|
| 3.2 (2005) | Dynatek TTS | static `XXXX-XXXX-XXXX` code checked client-side | no |
| 5.0 (.356) | DECtalk | serial + full name; emailed code; 2-week grace | yes (dead) |
| 6.0 (.422/.428) | DECtalk (HB) | serial + computer-name binding; emailed code / TinyActivation | yes (dead) |

A reproducible solution documents each scheme and provides a per-version derivation that runs against
the owner's own serials offline.

**Status:** IN PROGRESS. Sections are filled as each step is executed and verified; every claim is
backed by captured evidence (logs, screenshots, hashes) stored alongside.

See `../../docs/FEASIBILITY.md` (formats/scope) and `ACTIVATION.md` (static determination + OSINT) for
the analysis this builds on.

---

## 0. What we already know (going in)

- The app (`TropeTrainer6.exe`, Xojo/REALbasic) validates a **`LicenseKey`** read from an encrypted
  prefs DB `KinnorP`; states `ActivationV6`/`Activation0`/`Activation1`; error path
  `"Failed on LicenseKey"`. No startup registry activation value; the registry keys are empty.
- Two dead-server calls: activation `http://www.kinnor.com/apps/activatewe6.cgi/` and an update check
  `http://www.kinnor.com/KinnorCommon/Version6.txt`. Both must be neutralized to run offline.
- Per-machine binding is to the **Windows computer name** (Kinnor v6 changelog; community XP-VM
  guide), which we control.
- App crypto surface is symmetric/hash only (MD5, Blowfish, Base64, Hex) — no public-key signature
  verification in the app. So a valid activation state is client-reproducible in principle.
- Offline input exists: a 6–7 digit **TinyActivation** "Key Code" (`frmQuickActivate`), too small to
  be a signature.

## 1. Environment (host-isolated)

- Host: shared box (also runs live trading); **no host changes** — no host Wine, no host i386
  multiarch. All execution is inside a Docker container.
- Image `tropewine:1`: `ubuntu:24.04` + `wine`/`wine32:i386`/`wine64` (9.0) + Xvfb + xdotool + scrot +
  imagemagick + python3. (Build: `scratchpad/winebox/Dockerfile`.)
- `WINEPREFIX=/wine/prefix`, `WINEARCH=win32`, bind-mounted to the host so the generated `KinnorP`
  and logs can be inspected after runs.
- Network: container has outbound for installation, but `www.kinnor.com` is pinned to `127.0.0.1`
  (`--add-host`) so the owner's serial can only ever reach the local logger — never the parked
  domain. Activation/update traffic is captured by `scratchpad/winebox/harness/actsrv.py`.
- Disc installer used: `TropeTrainerWinSetup.422.exe` (the owner's CD, build .422), mounted read-only.

_Method guards: start with a **dummy serial** to learn the protocol with known-fake input; only after
the local responder is built do we enter the owner's real serial (and only against localhost)._

**Test data & provenance.** The owner's disc serial is **`a101-34f6-2d52`** (used as the valid-serial
test input; it is an input to the activation algorithm). Provenance: the boxed "Trope Trainer Standard
– User Instructions" slip, `../evidence/ownership-slip.jpg`, which shows this serial and the
original activation process ("email Kinnor your Serial Number to ACTIVATE … You'll receive an
activation code", `sales@kinnor.com`). The same serial is in the owner's public Internet Archive
upload. Recording it here is authorized by the owner; this is reactivation of a legitimately-owned
copy, not redistribution. The slip does **not** disclose the activation-code format.

## 2. Clean install under Wine  ✅

- Installer `TropeTrainerWinSetup.422.exe` (owner's CD) runs under Wine 9.0 (win32 prefix) with no
  winetricks. Wizard: Read Me → Welcome → License (accept; license explicitly permits install on up to
  two of the owner's computers) → Install → Finish. Evidence: `../evidence/install-complete.png`.
- Installs to `C:\Program Files\Kinnor Software\TropeTrainer6\` (build 6.0.422), content to
  `C:\ProgramData\Kinnor Software\…` (incl. the plaintext `Encodings\*.xml`), registry key
  `HKLM\Software\Kinnor Software\TropeTrainer6\6.0.422` (empty values).
- **One blocker + fix (reproducibility-critical):** on first launch the DECtalk voice (`US002.ttt`,
  the engine+US-English voice) fails to *open* because the container has no sound card
  (`ALSA: cannot find card '0'`). Wine loads the DLL fine (`+loaddll` confirms); the failure is the
  TTS *open* (it opens a `winmm`/ALSA output). That cascades to a fatal
  `NilObjectException → "The application must shut down."` **Fix:** give Wine a dummy ALSA sink —
  `/etc/asound.conf` with `pcm.!default { type null }` / `ctl.!default { type null }`. After that the
  app runs. (So: TTS is not optional for the app to start, even though we don't need real audio yet.)

## 3. First launch & the dead-server calls  ✅

- With `kinnor.com → 127.0.0.1` (local logger) the app starts to the activation dialog and, choosing
  Demo, into the full main UI (toolbar: Recent/Readings/Tutor/Calendar/What you see/What you hear/
  Print/Export/Play/…). No crash from the dead update server in this build/run — the redirect absorbs
  the `Version6.txt` fetch. (The community-reported update-checker crash is on the .428 Deluxe build;
  our .422 disc build reaches Demo cleanly.)
- Note: the Demo grace-expiry date rendered as `1/1/1904` (Xojo date epoch = uninitialized first-run
  timestamp) — cosmetic here.

## 4. Activation UI & structure  ✅ (protocol capture: in progress)

Two activation paths (evidence: `../evidence/activation-quickactivate.png`,
`../evidence/activation-offline-form.png`):

**A. Quick activation (online)** — `frmQuickActivate`: "Enter your seven digit Key Code" + **Activate**.
Labeled *"requires your computer to be connected to the internet"*. **Captured** against the local
stand-in (it's a GET, not POST):
```
GET /apps/activatewe6.cgi/?cmd=act&compname=<COMPUTERNAME>&uid=<32-hex UID>
    &singleid=0&singlehaftid=0&value=<HEX>
```
- `uid` = the same 128-bit challenge shown on the offline form (here `9935EEC8…1AE9`).
- `value` = `hex( keycode_ascii_bytes || digest16 )`. For key code `1234567`, the prefix is
  `31323334353637` (ASCII of the 7 digits) followed by a **16-byte digest**
  `D67FA71D0DA183307B4D07A841BDA22E`.
- The client renders the server's reply in an embedded browser (a `Status:` label), parsing a
  `Code=` field (the activation code) from it. So the server returns an activation code; the client
  then applies/verifies it.
- The deactivate path is symmetric: `?cmd=deact&compname=…`. There's also a secondary endpoint
  `https://www.kinnor.com/cgi-bin/kcm.cgi?Command=` (licensing/version management).

**Crux (the actual DRM):** the 16-byte `digest16` is a **keyed hash with an embedded secret** — an
extensive MD5/SHA preimage search over the public values (keycode, uid raw+hex, computer name, many
orderings/separators, and a dictionary of likely salts) produced **no match**, so a secret constant
is mixed in. And the binary is a **Xojo overlay app**: the PE is a 42 KB loader stub (`.text` = 42 KB)
with the entire ~16 MB of compiled code + string constants in the **overlay** (starts at file
`0x5aa00`), loaded/executed by `XojoGUIFramework32.dll` at runtime. Ordinary static string-xref
disassembly doesn't resolve (strings aren't in a normally-mapped section), so the secret/algorithm is
recovered **dynamically from the running process**, not by static guessing. This matches the public
record that the v6 scheme has not been bypassed to date.

**B. Offline activation** — "Enter activation information" form, a **client-side challenge/response,
no network**:
- Inputs: **Full name**, **Serial number**. Displays **Computer name** (= Wine/host name) and a
  128-bit **challenge `ID`**, shown as 8×16-bit groups, e.g. `9935-EEC8-C8EF-3EBE-FFFC-FE84-A24C-1AE9`.
- You enter an **activation code** → **Continue (to activate)** → the client **verifies it locally**
  and activates. No server is contacted on this path.
- **Finding:** the displayed `ID` is **independent of the name and serial** (unchanged after entering
  a dummy name + dummy serial) ⇒ `ID` is a function of the machine (computer name) only. So the
  accepted activation code is `code = F(ID/computer-name, serial, name)`, and **F is evaluated inside
  the client** — exactly the reproducible target. Cracking F yields a server-free activation for any
  of the owner's serials.

_All inputs used so far are throwaway (`Test User`, `AAAA-BBBB-CCCC`); the owner's real serials have
not been entered. The `ID` shown is specific to this disposable container, not sensitive._

## 5. The activation algorithm / LicenseKey derivation  — IN PROGRESS (hard core)

### Live-instrumentation rig (works)
The Wine process is a native Linux process, so the Windows DLLs + Xojo overlay are all mapped in its
address space and can be instrumented with **Linux gdb** and `/proc/pid/mem`. Requirements found:
- Container needs `--cap-add=SYS_PTRACE --security-opt seccomp=unconfined`; attach as **root** inside
  the container (the `--user 1000` process doesn't get the cap effectively, and host
  `ptrace_scope=1` blocks non-descendant attach).
- gdb must pass Wine's threading signals or it detaches:
  `handle SIGUSR1 SIGUSR2 SIG33 SIG34 SIG35 SIGPWR nostop noprint pass`.
- `/proc/<pid>/mem` + `/proc/<pid>/maps` scanning (as root) locates strings/structures in the loaded
  overlay. Main process = the one with `Crypto.dll` mapped.

### Findings
- **The `ID` is a persisted per-install nonce, not a function of the computer name.** Changing the
  Windows computer name (`78934D6B8E7C` → `TROPETRAINER`) left the ID unchanged
  (`9935-EEC8-…-1AE9`); it survives restarts (stored in the encrypted `KinnorP`). So binding is to
  this stored ID, and the keygen must read the ID from the target install.
- **Serial is validated client-side** (format = three groups of four lowercase hex, e.g.
  `a101-34f6-2d52`; a random hex serial is rejected). This gate is independent of activation.
- **The online `value` digest is NOT Crypto.dll MD5.** Breakpoint on `MD5::Transform`
  (Crypto.dll+0x1390, found via the `0xd76aa478` constant) got **zero hits** while the online
  activate fired. So the 16-byte digest is computed elsewhere.
- **Crypto surface mapped** (by constant signatures): `Crypto.dll` (Xojo Crypto: MD5/SHA/AES, no
  Blowfish); `XojoGUIFramework32.dll` (MD5/SHA1/SHA256/Blowfish/AES — the likely home of `Crypto.*`
  and `BlowfishMBS`); `MBS_Encryption_OpenSSL_Plugin` (MD5/SHA/Blowfish); and
  **`MBS_Util_SystemInformation_Plugin` has MD5 — i.e. `SystemInformationMBS.MachineID()` is an MD5**.
- **Xojo string constants are referenced by table index, not by address** (the literals sit in a
  length-prefixed constant table in the overlay ~`0x24xxxxx`; scanning for pointers to the string data
  yields zero refs). So the verifier function can't be found by a simple string-xref — it needs the
  crypto-breakpoint route or overlay-format work.

### Current blocker
To capture the offline verifier `G` directly (enter a sentinel code, watch its memory, read the
compared/expected value), the offline **"Continue (to activate)"** button must be enabled — and it
stays disabled even with a two-word name + a valid-format serial + a 16-char code. The remaining
ungated condition is the **activation-code format** (length/grouping), which isn't yet known (we have
no example of a real v6 offline code). Next options in §8.

### 5b. Overlay anchoring — BREAKTHROUGH (how to read the activation code)

Static string-xref fails (Xojo strings are pool-indexed), so the way into the overlay is a **dynamic
anchor**: set a hardware read-watchpoint on a string-pool literal that is read *only* by the target
code (not by UI rendering), trigger the action, and read the overlay return address off the stack.

Worked example (online activate):
- The request template `cmd=act&compname=` has a single pool copy at **`0x2469dc2`** (stable across
  runs). `rwatch *(char*)0x2469dc2`, then click Activate → one hit; the stack carried exactly one
  overlay-code address, **`0x21dc72c`**.
- That is the return site inside the **activation/URL-builder method** at overlay entry **`0x21d5091`**.
  Disassembled, it: reads the request params via vtable getters (`call [ecx+0x170 … +0x18c]`),
  converts each (overlay helper `0x16808cc`), then concatenates (framework `0x75db0260`/`0x75db0220`)
  the literals — `?…` `0x2469da8`, `&uid=` `0x2469dd4`, `&singleid=` `0x2469df4`, `&singlehaftid=`
  `0x2469e18`, `&value=` `0x2469e40` — with the param variables, and loads the URL via the HTMLViewer
  (`call [ecx+0xac]`). Temp strings are freed with `0x75cb5a80`/`0x75cb5a30`.
- Memory layout (stable across runs): overlay **code** ≈ `0x015e0000–0x023b1000`; overlay **string
  pool** ≈ `0x023c0000–0x02481000`. Instrumentation: dump with `/proc/<pid>/mem` as root, disassemble
  with capstone.

**Remaining to finish the keygen:** follow this method's param-getters to the one that returns
`value` (the 16-byte digest) to read the exact computation + embedded secret; then anchor the same way
on the **verifier `G`** (rwatch the activation-code / serial buffer during a verify). The raw-capstone
trace through Xojo's getter/string-object indirection is slow; **recommend loading the overlay dump
into Ghidra** (decompiler) for the final extraction now that the entry points and anchoring method are
known.

### 5c. Ghidra decompilation (overlay)

Tooling: Ghidra 12.2 (needs **JDK 25**) headless, in the container; import `dump_overlay_a.bin`
(overlay code, base `0x015e0000`) as raw `x86:LE:32`, auto-analyze (~6.5 min, capped 2 CPU / 2.2 GB),
then a reusable `DecompList.java` post-script decompiles the function *containing* each address in
`/wine/decomp_addrs.txt` (re-run fast with `-process … -noanalysis`). Project at `/wine/ghproj`.

Findings so far:
- **`FUN_021dc17d`** (contains the confirmed return site `0x21dc72c`) is the **activation request
  builder/sender**: it assembles the query by concatenating literals + fields and calls the HTMLViewer
  to load it. Request fields are held in **overlay globals** (`_DAT_0247d2ef`, `_DAT_0247d2f3`,
  `_DAT_0247d283` = the HTMLViewer object, flags `_DAT_0247d45f/_463` for the singleid/singlehaftid
  `== -1` cases). String ops: concat `0x75db0260`, assign `0x75db0220`, free `0x75cb5a80/0x75cb5a30`.
- **`FUN_021d5091`** gathers 8 fields via vtable getters (`*obj+0x170…+0x18c`, `+0x1e0`) and
  empty-checks each (`0x75ca8b20`) — a field-completeness/validation routine.
- **`FUN_0232e554`** is a `for` loop (`1..count`) concatenating items — i.e. it builds the
  **singleid list** (selected readings), **not** the 16-byte digest.
- **Obstacles:** the decompiler reports "Unable to track spacebase fully for stack" on these large
  Xojo methods (Xojo's custom calling convention pushes args via a `local_30` stack thunk, e.g.
  `*(puVar1-0x14)=<retaddr>` then `call 0x75ca8890`), and field data flows through generic runtime
  wrappers + globals. So the digest/`G` computation is reachable but needs careful per-helper tracing;
  the `value` digest function is not yet pinned.

Next: find the digest by its hex-encode step (the `value` ends in 32 hex chars) or by a write-watchpoint
on the forming `value`, then recover the embedded secret; then locate the offline verifier `G` the same
way.

### 5a. Generalization across serials/versions
Deliverable remains a local tool `(serial, name, ID) -> activation code`, reproducible for any of the
owner's serials. Not yet reached — pending recovery of the `value`/`G` computation (now well-scoped
via §5b).

## 6. Reactivating the owner's serial (fresh KinnorP)  ✅ SOLVED

**Cracked (see `KEYGEN.md` for the clean writeup).** Collaborative RE (this session's dynamic
Wine/gdb capture + `codex-tropetrainer-revival`'s static Ghidra trace). The activation code is a plain
client-side MD5:
```
material = UCase(trim(prefix)) ":" UCase(trim(serial)) ":" trim(name) "V6"
code     = prefix "-" UCase(hex(MD5(material)))[:10] as XXXX-XXXX-XX
```
Live proof: at the MD5 primitive (`Crypto.dll+0xef90`) the captured material was
`84:A101-34F6-2D52:Zeta NamersonV6`; `MD5 = A7A01E897C87BE6379FE65AD7771A54A` → code
**`84-A7A0-1E89-7C`**, matching the `84-A7A0…` the generator built in memory.

**End-to-end verified:** wiped `KinnorP` → unactivated → served the local activation server's response
(`<title>X-Activate: 84-A7A0-1E89-7C|Zeta|Namerson|a101-34f6-2d52||||</title>`) → app accepted it and
stored it; **restart shows no activation dialog** (activated, no server contact). The binding is to
**serial + registration name + edition-prefix**, NOT a machine id. (The `prefix` encodes the edition:
`84` = Standard.)

How the client consumes it: `HTMLViewer1_TitleChanged` (`FUN_021e525f`) reads the page `<title>`,
finds `X-Activate:`, `Mid(,12)`, splits on `|` into 8 fields, applies them, and passes field0 to
verifier `FUN_01a56204` → generator `FUN_01a576e7` → digest `FUN_01a509ad` → `Crypto.dll+0xef90`
(MD5). Matches are written to `KinnorP` and re-verified every launch.

## 7. Reproducible procedure (summary for an owner)  ✅

1. Compute the code: `python3 activation-and-crypto/drm/ttkeygen.py --serial <your-serial> --name "<name>"` (prefix `84`
   for Standard). For the owner's disc: `a101-34f6-2d52` + "Zeta Namerson" → `84-A7A0-1E89-7C`.
2. Point `www.kinnor.com` → `127.0.0.1` and run `sudo python3 activation-and-crypto/drm/activation-server.py
   --serial <serial> --name "<name>"` (serves the `X-Activate` page on :80).
3. In TropeTrainer, use online activation with any 7-digit key code → Activate. Done; it stays
   activated across restarts (verified offline each launch).
   (Alternative: enter the code + serial + name directly in the offline activation form.)

## 8. Open issues / limits / session end-state

**Solved / working:** clean install under Wine; app runs (Demo) with the null-ALSA fix; full
activation-flow map; online protocol capture; live gdb/`proc` instrumentation rig; many structural
findings (stored-nonce ID, Xojo overlay, crypto surface, deterministic compname-dependent `value`).

**Not yet solved — the keygen core (`G`).** Recovering the client-side activation-code verifier is
blocked on *triggering or locating* it:
- **Offline path:** the "Continue (to activate)" button stays disabled even with a two-word name, the
  real disc serial `a101-34f6-2d52`, and a 6–7 digit code. The persistent "Please enter this required
  information" suggests a field is still considered invalid (serial checksum? name? code format?),
  and the exact enable condition / activation-code format is unknown (we have no example of a real v6
  offline code).
- **Online path:** the client just *displays* the CGI response in the embedded CEF HTMLViewer; it does
  not auto-extract/verify a `Code=` from an arbitrary page (tested: `Status=OK&Code=…&Activated=1`
  was shown verbatim, no action). The real server page likely drives activation via a JS bridge
  (`_HTMLViewerPlugin._ExecuteJavaScript`, `GetText`) or specific markup not yet reverse-engineered.
- **Crypto:** Crypto.dll MD5 (`+0x1390`) got 0 hits during activate — `G`/`value` use a different
  primitive (XojoGUIFramework or MBS Blowfish/MD5, or non-MD5). A full crypto-breakpoint sweep across
  those modules during code-field typing is the next untried capture.

**Candidate next approaches (by effort):**
1. Sweep breakpoints on MD5/SHA/Blowfish entries in `XojoGUIFramework32.dll` + `MBS_Encryption_*`
   while typing in the activation-code field (if the app verifies on keystroke, `G` runs there).
2. Dump the loaded overlay and disassemble the verifier (Xojo strings are index-referenced, so this
   needs overlay-format work — heavier).
3. Fully RE the CEF online activation (JS bridge / page format) → build a local `activatewe6.cgi`
   emulator that activates (produces a working activation, not necessarily a portable keygen).

**Other limits:** DECtalk audio not exercised (needs a null-ALSA sink at minimum; rights = use-in-place
only). CEF help UI / rendering not validated. Mac build not attempted.
