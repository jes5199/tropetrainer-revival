# TropeTrainer Activation — Feasibility Determination (static analysis)

**Date:** 2026-11-23
**Scope:** Can a lawful owner of a boxed TropeTrainer copy make it run again, now that
Kinnor Software is defunct and its activation server (kinnor.com) is a parked domain?
**Method:** static only. No program was executed. Evidence is from reading the Internet Archive
metadata and from `file`/`strings`/`pefile` over the installer and the already-installed program
folder preserved in the IA "Trope Trainer 6 Deluxe" item. No activation bypass, keygen, patch, or
working code is produced or described here; this characterizes the *scheme* and rates feasibility.
The owner's serial is treated as private and is not reproduced.

> See also `docs/FEASIBILITY.md` (pass 1). This document answers the pass-1 "single biggest unknown."

---

## Bottom line

**Reactivation is almost certainly possible for a lawful owner.** The one thing that would have made
it effectively impossible — an unforgeable public-key signature issued by the (now-dead) server and
verified by the client — **is not present** in TropeTrainer's own activation path. The validation is
symmetric/hash-based and client-side, activation state is persisted locally, and a newer build than
the owner's disc already runs offline in a community package. The open items are engineering details
(exact algorithm, key location, whether machine-binding is enforced at rest), not a wall.

Confidence: **high at the feasibility level.** Final proof of the exact mechanism needs either
disassembly-level work or one controlled, offline, instrumented run (a later, authorized phase).

---

## The scheme, as recovered statically

**App stack.** `TropeTrainer6.exe` is a Xojo/REALbasic app. Activation UIs are Xojo windows *in the
exe*: `frmRemoteActivation` (online) and `frmQuickActivate` (code entry). So activation logic lives
in the application, not in a plugin or the server alone.

**Two activation inputs.**
- **Online:** posts to `http://www.kinnor.com/apps/activatewe6.cgi/`; also reads
  `http://www.kinnor.com/KinnorCommon/Version6.txt`. The owner's SKU used this path (the box slip
  said to email the serial to sales@kinnor.com and receive a code back).
- **Offline:** `frmQuickActivate` accepts a **6–7 digit "TinyActivation" Key Code**, described in the
  UI as coming "from the QuickStart guide that came with the product or from an email we sent you."

**Persistence.** At launch the app reads a **`LicenseKey`** from the encrypted prefs database
**`KinnorP`** (`C:\ProgramData\Kinnor Software\Common\KinnorP`), with activation states
`ActivationV6` / `Activation0` / `Activation1` and an error path `"Failed on LicenseKey"`. The
Windows registry keys under `HKLM\...\Kinnor Software\TropeTrainer6\6.0.42x` exist but are **empty**
(verified in the preserved `kinnor17.reg`/`kinnor18.reg`) — i.e. **no activation value in the
registry and no server round-trip at startup** once a stored `LicenseKey` validates.

**Machine binding.** `SystemInformationMBS.MachineID(flags)` is present and the UI says "To activate
your copy on this machine, we need: …", so a *code* is bound to serial + machine at activation time.
Whether that binding is re-checked against the stored `LicenseKey` at every launch is the main open
question (see below).

---

## Why "unforgeable signature" is ruled out (the decisive point)

1. **The app's crypto surface for its own use is symmetric/hash only.** Xojo symbol strings in the
   exe show `MD5`, `MD5Digest`, `BlowfishMBS.Encrypt/Decrypt`, `EncodeBase64`/`DecodeBase64`,
   `EncodeHex`, and `RealSQLDatabase.Encrypt/Decrypt`. `Crypto.dll` is the stock Xojo Crypto plugin
   (single export `REALPluginMain`). **No RSA/ECDSA *verify* is wired for the app's own use.**
2. **The ECDSA/P-256 code belongs to someone else.** It is inside
   `MBS_Main_Registration_Plugin`, whose exposed API is
   `RegistrationGlobalsMBS.RegisterMBSPlugin(name, product, enddate, serial)` — the standard call
   that licenses **Monkeybread's own plugins** so they don't run in demo mode. That EC verification
   checks *MBS's* license key, not TropeTrainer's user activation. (The only RSA strings in the exe
   itself are the COMODO **code-signing** chain, i.e. the Authenticode signature of the binary.)
3. **A 6–7 digit code cannot be a signature.** ~20 bits of entropy is far too small for RSA/ECDSA.
   And because that code was *printed* in some QuickStart guides, it must validate **offline**,
   which means the validation algorithm is in the client and is deterministic.

A symmetric/hash check is reproducible from the client; a public-key signature is not. There is no
public-key signature in the way.

---

## Why offline operation is already demonstrated

- The exe analyzed is **build 6.0.428.1** — *newer* than the owner's disc (.422/.423) — and it
  **still contains the full activation machinery** (no "activation removed" strings). Kinnor never
  shipped an activation-free final build.
- Yet the IA "Trope Trainer 6 Deluxe" package runs with the server dead. Its documented install is
  literally "copy this `C:\ProgramData` tree (including `KinnorP`) and this `Program Files` tree,
  install the fonts/reg, run the exe." It works because the uploader shipped a **pre-activated
  `KinnorP`** prefs DB. This is empirical proof that a valid *local* state is sufficient and the dead
  server is not contacted at launch.

---

## Routes to reactivation (for the owner), easiest first

These are *directions*, not instructions; each is a later, authorized phase. None requires the
server.

1. **Restore a valid local state.** If the stored `LicenseKey` is portable (binding not enforced at
   rest), seeding `KinnorP` with a valid state reactivates — the method the community already uses.
2. **Re-derive the code locally.** If `frmQuickActivate` computes/compares the TinyActivation code
   client-side from {serial (+ name / MachineID)}, the derivation is in the binary and can be
   reproduced for the owner's own serial.
3. **Local server stand-in.** If the app merely wants an "OK" (or a code it then stores) from
   `activatewe6.cgi`, a localhost responder satisfies it — feasibility depends on whether the reply
   is cryptographically bound (unlikely, per the crypto surface above).

The three overlap; whichever is simplest once the dynamic phase confirms the details.

---

## Open items (engineering, not blockers)

- **Is the stored `LicenseKey` machine-bound at launch?** Decides whether route 1 is trivially
  portable or needs the per-machine derivation.
- **Exact `LicenseKey` / TinyActivation algorithm** and the **`KinnorP` / REALSQLDatabase encryption
  key.** Recoverable by disassembly or one controlled offline run.
- **Exact `activatewe6.cgi` request/response shape** (only needed if pursuing route 3), which
  requires a controlled run to capture.

## Guardrails honored
No execution; read-only extraction into isolated directories; no bypass/keygen/patch content; the
owner's serial and any third-party serial/code material seen in preserved registry exports are
treated as private and not reproduced.

---

*OSINT pass (Wayback Machine snapshots of Kinnor's activation pages; community reports of reactivating
after the shutdown) was running in parallel and will be appended here when complete — it may confirm
the machine-binding question or a documented offline method without further reverse engineering.*
