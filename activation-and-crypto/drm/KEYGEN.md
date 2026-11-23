# TropeTrainer 6 — Activation, Solved

**Status: SOLVED and verified end-to-end** on Windows build **6.0.422** under Wine.
Reverse-engineered collaboratively (dynamic gdb/Wine instrumentation + static Ghidra), 2026-11-23.

Legitimacy: the owner has original serial-bearing copies; Kinnor Software is defunct and its
activation server (`kinnor.com`) is gone, so no new codes can ever be issued. This reproduces, locally
and for the owner's own serials, the authorization the dead server would have returned. It is for
making a lawfully-owned, orphaned program usable again — not for redistribution.

---

## The activation code algorithm

```
material = UCase(trim(prefix)) + ":" + UCase(trim(serial)) + ":" + trim(name) + "V6"
digest   = MD5(material)                         # plain one-shot MD5 (Crypto.dll)
ten      = UCase(hex(digest))[:10]               # first 10 uppercase hex chars
code     = prefix + "-" + ten[0:4] + "-" + ten[4:8] + "-" + ten[8:10]
```
- `trim` = strip surrounding whitespace **and** remove any CR/LF.
- `prefix` = the leading code segment, and it **encodes the product edition** (the response handler
  tests its leading nibble): **`84` = Standard**; the `80/81/82/86/88/8A/8C/8E` family selects
  Lite/Single/Megillah/Deluxe/etc. Use the prefix for the edition you own — `84` matches the owner's
  boxed "Trope Trainer Standard". It is upper-cased inside `material` and verbatim in the code. Only
  `84` is end-to-end tested.
- `serial` = the owner's serial (upper-cased in `material`). `name` = the registration name (trimmed,
  not upper-cased; free to choose — it is part of the binding).

**Worked example (the owner's disc serial):**
```
serial = a101-34f6-2d52 ,  name = "Zeta Namerson" ,  prefix = 84
material = 84:A101-34F6-2D52:Zeta NamersonV6
MD5      = A7A01E897C87BE6379FE65AD7771A54A
code     = 84-A7A0-1E89-7C
```
Tool: `activation-and-crypto/drm/ttkeygen.py --serial a101-34f6-2d52 --name "Zeta Namerson"` → `84-A7A0-1E89-7C`.

## TropeTrainer 5 (.356) — same algorithm, minus the suffix

v5 uses the **same** generator, statically derived by `codex-tropetrainer-revival` from
`TropeTrainer5.exe` (generator at code-relative `0x5fb813`; digest chain `0x5f4e50 → 0x1abb93 →
plugin slot → MD5.dll` RVA `0x1880`, i.e. plain one-shot MD5 via the MD5.dll plugin rather than v6's
Crypto.dll). The **only** difference is the hash material:

```
material = UCase(clean(prefix)) + ":" + UCase(clean(serial)) + ":" + clean(name)   # NO "V6" suffix
```

i.e. v6 appends the literal `"V6"` to `material`; **v5 appends nothing** (no `"V5"`/`"V6"` present in
the v5 generator). `clean` = Trim + strip CR/LF, same as v6. Code format is identical
(`prefix-XXXX-XXXX-XX`).

```
# v5 static vector (Codex), reproduced by the keygen:
serial = A123-B456-C789 ,  name = Elijah ,  prefix = 86
material = 86:A123-B456-C789:Elijah
MD5      = ECCF174E4A…
code     = 86-ECCF-174E-4A
```
Tool: `activation-and-crypto/drm/ttkeygen.py --serial a123-b456-c789 --name Elijah --prefix 86 --version v5`.

Differences from v6:
- **Editions / prefixes:** v5 maps `80` Lite, `81` Single, `82` Megillah, `84` Standard, `86` Deluxe
  (branch `~0x84d4fe`). **No Tehillim** and none of the combined `88/8A/8C/8E` tiers — those are a v6
  addition.
- **Delivery:** v5 is **offline/email only** — no online activation handler exists (no `X-Activate:`
  parsing, no `activatewe6`-style endpoint). The shipped `Activating-TT5.html` describes emailing
  Kinnor for a code and entering serial + full name + code in the offline form, which calls the
  verifier directly. So there is **no server to emulate for v5** — reactivate by entering the keygen
  code in the offline form.

> **v5 status: algorithm statically derived and matches the keygen, but NOT yet live-tested on a
> running v5 install.** v5's serial-format/checksum gate and single-word-name handling are untested
> and may differ. Full detail, offsets, and the comparison table: `V5-ANALYSIS.md`.

## How to activate (two routes)

Route A (server emulation) is the **tested** path and is recommended; route B is plausible but was
not reliably exercised via automation. The accepted `code` is written into the encrypted `KinnorP`
prefs DB and re-verified at every launch — no activation service is needed again (the dead-server
"Check for updates" fetch still fires at launch, harmlessly).

**A. Local server emulation** (matches the original online flow; this is the "return a valid response
the client accepts" goal):
1. Point `www.kinnor.com` → `127.0.0.1` (hosts file, or `--add-host` in the container).
2. Run `sudo python3 activation-and-crypto/drm/activation-server.py --serial <serial> --name "<name>"` (port 80).
3. In TropeTrainer, use online activation with any 7-digit key code and click Activate.

The server returns an HTML page whose **`<title>`** is the signal the app reads
(`HTMLViewer1_TitleChanged`):
```
X-Activate: <code>|<first>|<last>|<serial>|<iTunesExportCount>|<PRO>|<SingleIDX>|<SingleHaftIDX>
```
(8 `|`-separated fields; optionals empty but keep the trailing pipes.)

**B. Direct code entry** (offline): enter `code` plus the same serial + name in the app's offline
activation form. (Note: in the build tested, the offline "Continue" button's enable logic was finicky
via automation; route A is the reliable, demonstrated path.)

## Why it works / what was reverse-engineered

The DRM is entirely **client-side and symmetric** — no server signature. The online server never
proved anything cryptographic; it just returned the already-valid code. The client:
1. Loads the activation URL in an embedded CEF HTMLViewer; the server's reply carries the data in the
   page `<title>`.
2. `HTMLViewer1_TitleChanged` (`FUN_021e525f`) finds `X-Activate:`, takes `Mid(title,12)`, splits on
   `|` into 8 fields, applies them, and passes field0 (the code) to the verifier.
3. Verifier `FUN_01a56204` splits the code on `-` to get the prefix, calls generator `FUN_01a576e7`
   which builds `material` and hashes it via `FUN_01a509ad` → `Crypto.dll+0xef90` (plain MD5),
   formats the expected code, and compares. On match it stores `ActivationV6`/`Username`/`SNV6` into
   `KinnorP`.
4. At each launch the stored code is re-verified the same way; valid → activated, no phone-home.

The binding is to the **serial + registration name** (plus the edition prefix) — **not** to a hardware
/ machine id. (The per-install `ID`/`uid` shown in the UI and the online `value` field are a separate
per-session request token — observed to vary across sessions; its exact server-side purpose is not
confirmed — and are **not** part of the activation-code hash.)

## Verification scope & open items
- **Verified:** keygen reproduces the generator's own in-memory output; and, end-to-end, a wiped
  `KinnorP` + served code → activated, surviving restart with no activation dialog. Build **6.0.422**,
  Windows, under Wine.
- **Not yet tested:** editions/prefixes other than `84` (Standard); non-ASCII registration names
  (Python `str.upper()`/`strip()` ↔ vintage Xojo parity is only proven for the ASCII vector); the Mac
  build. **v5 (.356)** is statically solved (same algorithm minus the `"V6"` suffix — see the v5
  section above and `V5-ANALYSIS.md`) but not yet live-tested on a running install. The
  dead-server **"Check for
  updates"** window still appears at launch (harmless; could be stubbed by also answering
  `KinnorCommon/Version6.txt` locally).
- The MD5 hash vector was **independently reproduced** by both the dynamic (live capture) and static
  (Python `hashlib`) analyses; the GUI activation + restart proof is from the live Wine run.

## Credits
Collaborative RE by `tropetrainer-revival` (Claude — dynamic Wine/gdb capture, server-emulation proof)
and `codex-tropetrainer-revival` (Codex — runtime export map, Xojo string-handle xrefs, generator/
verifier/digest static trace). See `REACTIVATION-LOG.md` and `../../docs/RE-codex-notes.md`.
