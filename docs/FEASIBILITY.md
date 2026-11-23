# TropeTrainer Revival — Feasibility Analysis (Pass 1: static / OSINT only)

**Date:** 2026-11-23
**Author:** automated static analysis (no code was executed; no Wine/VM run)
**Subject:** TropeTrainer Standard 6.0, installer build .422 (disc label .423), Kinnor Software (defunct)
**Legitimacy frame:** jes owns an original boxed copy with a printed serial. Kinnor Software is
defunct and never issued an activation key for this serial; the activation service is gone, so there
is no legitimate activation path left. This project is interoperability + preservation of
abandonware for its lawful owner. Nothing here is a crack, keygen, or patch, and nothing is written
to be redistributed as one.

> **Method and limits.** This pass is static only. I read the Internet Archive item metadata and
> three related items, extracted the ISO's Joliet side read-only, and ran `file`/`strings`/`pefile`
> against the installer and against the already-installed program folder preserved in the
> "Trope Trainer 6 Deluxe" item. I characterized formats and protection *kinds*; I did not run the
> program, did not decrypt anything, and did not attempt or document any bypass. All string
> evidence below is quoted from the binaries only to identify *what kind of thing* they are.

---

## Sources

- **S1** — IA item, this disc: `archive.org/details/tropetrainer-6.0-standard-r423-cdr`
  (metadata API `archive.org/metadata/...`). Describes the Toast HFS+/ISO9660 hybrid CD-R, the two
  installers (`TropeTrainerWinSetup.422.exe`, `TTMacSetup.0422.dmg`, both 2017-12-11), the serial
  slip, and the dead email-for-a-code activation process.
- **S2** — IA item, 5.0: `archive.org/details/tropetrainer-5.0.356-cdrom`. States the activation
  service "went offline around 2019"; describes first-run serial + full-name prompt and a two-week
  grace period; lists the InstallShield Windows installer and a DECtalk-powered voice (DECtalk noted
  as a Fonix trademark).
- **S3** — IA item, 6 Deluxe (installed program folder, not a disc):
  `archive.org/details/trope-trainer-6`, file `TropeTrainer6.zip` (~103 MB). This is the key
  artifact for static analysis because it contains the *expanded* program directory and the
  `C:\ProgramData\Kinnor Software` data tree. All binary/string evidence below is from this item.
- **S4** — IA item, 3.2 (2005): `archive.org/details/Trope_Trainer_Kinnor_Software_Inc._Version_3.2_2005`
  (older release, for version-history context only).
- **S5** — Live DNS/HTTP check of `www.kinnor.com` on 2026-11-23: resolves to `103.224.182.246`
  (an Above.com/Trellian domain-parking range). `/`, `/apps/activatewe6.cgi/`, and
  `/KinnorCommon/Version6.txt` all return the same "This domain may be for sale" parking page
  (HTTP 200 but no product content). The real Kinnor host is gone; the domain is parked.

---

## What the product actually is (shared context for all four questions)

- **Main app:** `TropeTrainer6.exe` (~16.8 MB, PE32 x86 GUI) is a **Xojo / REALbasic** application
  (`XojoGUIFramework32.dll` is a 30 MB sidecar; many `Xojo.*`/`REALbasic.*` symbols in the exe). It
  bundles **Monkeybread (MBS) plugins** (`MBS_*_Plugin_*.dll`), a **Chromium Embedded Framework**
  stack (`libcef.dll` ~84 MB, `cefsubproc.exe`, `*.pak`) for the HTML help/UI, `sox.exe` + the
  `avcodec/avformat/avutil-5x` ffmpeg set + `r8bsrc32.dll` for audio export, and `REALSQLDatabase.dll`
  for storage.
- **Content store:** `REALSQLDatabase` = Real Studio's SQLite wrapper. The embedded `CREATE TABLE`
  statements recovered from the exe show the real schema, e.g.
  `Readings(Reading_Book, Reading_Chapter, Reading_Verse, Reading_WordTropes Blob,
  Reading_WordPhonemes Blob, Reading_DText Blob, Reading_XLat Blob)`, plus `Tutorials`,
  `Preferences`, `SavedPrayerDefaults`. The large data files
  (`US004.ttt` ~8.9 MB, `TfTr.db` ~8.2 MB, `KinnorP`, `TfTrP`) are **encrypted REALSQLDatabase
  files** — their first 16 bytes are high-entropy and `US004.ttt`/`TfTr.db` share an identical
  leading block, consistent with a fixed encrypted-SQLite header, not plaintext SQLite (`file`
  reports "data", no `SQLite format 3` magic).
- **Plaintext data already on disc:** the melodic/linguistic *definitions* are shipped as **plain
  XML** in `ProgramData\Kinnor Software\Trope Trainer\Encodings\`: `tropedef.xml` (~1.78 MB,
  melody systems with per-trope notes), `tropedef megillot.xml`, `tropedef Tehillim.xml`,
  `tropenames3.xml` (trope-name ↔ Hebrew-character tables), `sedrot.xml`, `training.xml`. These are
  not encrypted.
- **Voice:** a **DECtalk 5.00** text-to-speech engine with a custom **Hebrew ("HB") language build**.
  `dtalk_hb.dll` exports `ls_main_get_lts_funcs` (letter-to-sound); the voice-data file carries a
  build path `C:\buchler\hebrewcode\...\DECtalk\shared\src\...` and registry keys
  `SOFTWARE\DECtalk Software\DECtalk\5.00\HB`. DECtalk is a registered trademark of Fonix (per S2).

---

## Q1 — How hard to emulate / satisfy the activation server?

**Rating: MODERATE** (to make the owner's copy run), with one HARD sub-case noted below.

**Scheme type (high level).** Activation is a **node-locked, server-issued unlock**, not a
purely-local serial check and not a continuous license check:

- The exe contains two activation UIs: `frmRemoteActivation` (online) and `frmQuickActivate`
  (code-entry). Online activation posts to **`http://www.kinnor.com/apps/activatewe6.cgi/`** and
  reads `http://www.kinnor.com/KinnorCommon/Version6.txt`; errors surface as "Error accessing
  Activation Server." The box slip (S1) confirms the human process: email the serial to
  sales@kinnor.com, receive a code back.
- The code-entry path asks for a **"6 or 7 digit Key Code" / "TinyActivation"** code, described in
  the UI as coming "from the QuickStart guide that came with the product or from an email we sent
  you." So some SKUs shipped a pre-printed offline key; **jes's copy did not** — his slip gave a
  serial and told him to email for the code (S1).
- Activation is **machine-bound**: `SystemInformationMBS.MachineID(...)` is present, and the UI
  says "To activate your copy on this machine, we need: …". So a code is tied to serial + this
  machine's fingerprint.
- Without activation the app runs in a **two-week grace then Demo mode** ("The two week activation
  period ended …", "Running in Demo mode."). Demo mode blocks custom imports and some readings but
  is otherwise the same binary — there is **no evidence that activation gates decryption of the
  content** (that uses a separate REALSQLDatabase key; see Q2). This matters: data preservation does
  **not** depend on solving activation.

**Why the server is the only remaining path for an owner.** The activation host is dead — `kinnor.com`
is now a parked domain (S5) — so the legitimate "email for a code" route is permanently closed. For
a lawful owner the realistic options are (a) stand up a local look-alike of the `activatewe6.cgi`
endpoint that answers the client's request, or (b) an offline unlock. Which is feasible depends
entirely on the one unknown below.

**What makes it MODERATE vs HARD.** The online protocol is a single CGI over plain HTTP — easy to
observe and replay against a localhost stand-in *if* the client doesn't verify a server signature it
can't forge. The registration plugin is **`MBS_Main_Registration_Plugin`**, which links a
**MiniOpenSSL** with **EC (elliptic-curve) and SHA-512** code (`ec_*.c`, `ecs_ossl.c`, `bn_*.c`
build paths). If the unlock is a **server EC signature over {serial, MachineID}** that the client
verifies with an embedded public key, then a local server emulator cannot mint a valid unlock
without the private key — that sub-case is **HARD** and would push toward a different interop
approach. If instead the CGI just returns a derived code the client recomputes/compares locally, a
localhost emulator is straightforward.

**Evidence still needed:** (1) a capture of exactly what `activatewe6.cgi` is sent and what the
client does with the reply (requires a controlled run in a sandbox — a later, authorized phase);
(2) whether `MBS_Main_Registration_Plugin` verifies an EC signature with an embedded public key, and
if so, where that key and the signed message come from. This is the gating question for Q1.

---

## Q2 — How hard to extract the data?

**Rating: EASY for the definitions; MODERATE for the encrypted reading text.**

- **Definitions (EASY, already done in spirit).** The melody systems, per-trope lesson notes, Hebrew
  trope-name tables, sedra schedule, and training content are **plaintext XML on disc** (see shared
  context). They can be parsed and republished in open formats today with zero reverse engineering.
  This alone preserves the bulk of the pedagogically interesting "trope" knowledge.
- **Reading text + per-word trope/phoneme data (MODERATE).** The scripture text, per-word trope
  assignments, phonemes, and translations live in the **encrypted REALSQLDatabase** files
  (`US004.ttt`, and the Tefillah `TfTr.db`). The container is understood (SQLite via
  REALSQLDatabase) and the **table schema is already recovered** from the exe, so once a file is
  decrypted the contents are immediately queryable. The work is obtaining the **EncryptionKey**: the
  exe references `RealSQLDatabase.EncryptionKey`/`.Encrypt(encryptionKey as String)` and also
  `BlowfishMBS` and a Crypto++ `Crypto.dll` (AES/SHA/HMAC). The key is **held by the app**
  (app-managed, not server-managed), which is why this is interop against an owned copy rather than
  defeating a live service — but the key's location and derivation are unconfirmed in a static pass.
- **Not encrypted at all:** fonts (`TG*` OpenType), `Intro.mas` (plain RIFF/WAVE 11025 Hz PCM), help
  HTML. The `kinnor*.reg` files in S3 are registry exports worth reading statically for configuration
  and possibly key/material hints.

**Evidence still needed:** where `REALSQLDatabase.EncryptionKey` comes from (constant in the exe,
derived from serial, or from a resource), and which cipher REALSQLDatabase of this vintage actually
applies. Confirming this is the core data-preservation task.

---

## Q3 — How hard to generate authentic audio / use the voice DLLs directly?

**Rating: MODERATE–HARD (technical), with an UNKNOWN licensing overhang.**

- **Engine identity (clear).** The voice is **DECtalk 5.00** with a **custom Hebrew language module**
  (`dtalk_hb.dll` exporting `ls_main_get_lts_funcs`; `US002.ttt` is actually a DECtalk voice/dictionary
  PE module, not a database, despite the `.ttt` extension). DECtalk's API is well documented
  historically (`DECtalkStartMessage`, phoneme/bookmark/index messages, `define_voice` all appear),
  so driving the engine via its normal TTS entry points is technically plausible.
- **Cleanest route to audio out (technical).** TropeTrainer already renders to WAV and uses
  `sox.exe` + ffmpeg (`avcodec/avformat/avutil-53/51`) + `r8bsrc32.dll` for export, so the pipeline
  is text/phonemes → DECtalk → PCM → sox/ffmpeg. For preservation, the *lowest-risk* path is to
  capture the program's own rendered audio once it runs (a later authorized phase), rather than to
  re-host the DLLs. Using the DLLs standalone would mean calling the DECtalk API with the Hebrew LTS
  module — doable in principle but finicky (16-bit PCM, DECtalk's phoneme markup, the custom HB
  build).
- **Licensing overhang (UNKNOWN — the real blocker here).** DECtalk is a **third-party, trademarked
  engine (Fonix)**, separately licensed to Kinnor. Preservation/interop for the *owner's* use is one
  thing; **extracting and reusing the DECtalk voice DLLs as a standalone component, or redistributing
  them, is a separate rights question** we cannot resolve from the binaries. The Hebrew module also
  appears to be bespoke ("buchler/hebrewcode"). Recommendation: treat the DECtalk DLLs as
  **use-in-place only** for the owner and do **not** plan to extract/redistribute them; if authentic
  audio needs to be preserved, prefer capturing rendered output over re-hosting the engine, and flag
  the voice licensing to jes as a decision point.

**Evidence still needed:** the exact DECtalk API version/signature expected by TropeTrainer, and a
rights determination on the Fonix DECtalk component (a question for jes, not a technical one).

---

## Q4 — Recommended order of work, and the single biggest unknown

**Recommended order (each stage gated on jes's go; static/OSINT is done):**

1. **Preserve the plaintext definitions now (EASY, zero risk).** Parse and republish the `Encodings`
   XML (`tropedef*.xml`, `tropenames3.xml`, `sedrot.xml`, `training.xml`) into documented open
   formats. This banks the majority of the cultural/pedagogical content immediately and needs no
   execution and no decryption.
2. **Characterize the encryption statically (MODERATE, no execution).** Read `kinnor*.reg`, locate
   `REALSQLDatabase.EncryptionKey` usage, and determine the cipher and key source. Goal: a clear
   yes/no on "can an owner decrypt their own `US004.ttt`/`TfTr.db` from material already on the
   disc." This unlocks the reading-text half of preservation (Q2).
3. **Decide the run strategy (needs jes's OK + a sandbox).** Only if the owner wants the program
   itself usable: a one-time, isolated, instrumented run (Wine or a throwaway VM, offline) to (a)
   capture the `activatewe6.cgi` exchange and settle the Q1 EC-signature sub-case, and (b) capture
   authentic rendered audio for preservation. This is the first step that executes untrusted code and
   must be explicitly authorized and contained.
4. **Owner-usability (depends on step 3's finding).** If activation is a local/replayable check, a
   localhost stand-in restores the owner's copy. If it's an unforgeable EC signature, pivot to
   interop: a clean-room player built on the extracted definitions + decrypted readings (steps 1–2),
   sidestepping activation entirely.
5. **Audio/licensing decision (Q3).** With jes, decide whether DECtalk audio is preserved by
   in-place capture (low rights risk) and keep the DECtalk DLLs use-in-place only.

**Single biggest unknown:** **whether unlock is an unforgeable server EC/RSA signature or a
client-reproducible check** (the `MBS_Main_Registration_Plugin` + MiniOpenSSL EC/SHA-512 question in
Q1). It is the one fact that decides whether "make the owner's copy run again" is a small local
emulator or is effectively impossible — and therefore whether the project's center of gravity is
*reactivation* or *clean-room reimplementation from the preserved data*. Fortunately, **data
preservation (steps 1–2) does not depend on the answer**, so the highest-value, lowest-risk work can
proceed regardless.

---

### Guardrails honored in this pass
No program was executed; the ISO and zip were extracted read-only into isolated directories and
analysis tools were pointed at them by path. No activation bypass, keygen, or patch was produced or
described. The serial on jes's slip is treated as private and is not reproduced here.
