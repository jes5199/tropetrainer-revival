# TropeTrainer activation scheme — v5 and v6

One reference for the activation-code algorithm across **TropeTrainer 5.0 (.356)** and **TropeTrainer
6.0 (.422/.428)**. Reverse-engineered collaboratively (dynamic gdb/Wine instrumentation + static
Ghidra), 2026-11-23.

**Status:** v6 is **SOLVED and verified end-to-end** (keygen + served code → activated, surviving
restart) on build **6.0.422** under Wine. v5 is **statically derived and matches the keygen** but
**not yet live-tested** on a running install.

Legitimacy: the owner has original serial-bearing copies; Kinnor Software is defunct and its
activation server (`kinnor.com`) is gone, so no new codes can ever be issued. This reproduces, locally
and for the owner's own serials, the authorization the dead server would have returned — for making a
lawfully-owned, orphaned program usable again, not for redistribution.

---

## 1. The algorithm (both versions)

```
material = UCase(clean(prefix)) + ":" + UCase(clean(serial)) + ":" + clean(name) + SUFFIX
digest   = MD5(material)                              # plain one-shot MD5
ten      = UCase(hex(digest))[:10]                    # first 10 uppercase hex chars
code     = prefix + "-" + ten[0:4] + "-" + ten[4:8] + "-" + ten[8:10]     # prefix-XXXX-XXXX-XX
```

- **`SUFFIX` is the only algorithmic difference between versions:** `"V6"` for v6, **empty** for v5
  (the v5 generator contains no `"V5"`/`"V6"` literal at all).
- `clean` = strip surrounding whitespace **and** remove any CR/LF.
- `prefix` = the leading code segment; it **encodes the product edition** (see §2). It is upper-cased
  inside `material` and copied verbatim into the code.
- `serial` = the owner's disc serial (upper-cased in `material`). `name` = the registration name
  (trimmed, **not** upper-cased; free to choose — it is part of the binding).

The DRM is entirely **client-side and symmetric**: there is no server signature. The code is just a
truncated MD5 the client can recompute and compare. Binding is to **serial + registration name +
edition prefix** — **not** to any hardware/machine id. (The per-install `ID`/`uid` shown in the UI and
the online `value` field are a separate per-session request token, observed to vary across sessions;
not part of the activation hash.)

### Worked vectors

```
# v6 (owner's disc serial) — verified end-to-end
serial = a101-34f6-2d52 ,  name = "Zeta Namerson" ,  prefix = 84 ,  SUFFIX = "V6"
material = 84:A101-34F6-2D52:Zeta NamersonV6
MD5      = A7A01E897C87BE6379FE65AD7771A54A
code     = 84-A7A0-1E89-7C

# v5 (static vector) — reproduced by the keygen, not yet live-tested
serial = A123-B456-C789 ,  name = Elijah ,  prefix = 86 ,  SUFFIX = ""
material = 86:A123-B456-C789:Elijah
MD5      = ECCF174E4A…
code     = 86-ECCF-174E-4A
```

Keygen:
```
# v6 (default)
activation-and-crypto/drm/ttkeygen.py --serial a101-34f6-2d52 --name "Zeta Namerson" --prefix 84
# v5
activation-and-crypto/drm/ttkeygen.py --serial a123-b456-c789 --name Elijah --prefix 86 --version v5
```

---

## 2. Editions (the prefix)

The response/verifier handler tests the prefix's leading nibble to select the edition.

| prefix | edition | v5 | v6 |
|---|---|:--:|:--:|
| `80` | Lite | ✓ | ✓ |
| `81` | Single | ✓ | ✓ |
| `82` | Megillah | ✓ | ✓ |
| `84` | Standard | ✓ | ✓ (end-to-end tested) |
| `86` | Deluxe | ✓ | ✓ |
| `88` / `8A` / `8C` / `8E` | Tehillim / combined tiers | — | ✓ |

v5 has **no Tehillim branch** and none of the combined `88/8A/8C/8E` tiers — those are a v6 addition.
Use the prefix for the edition you own. On v6 only `84` (Standard) is end-to-end tested.

---

## 3. Delivery / how to activate

The accepted code is written into the encrypted `KinnorP` prefs DB and re-verified at every launch —
no activation service is needed again. (On v6 the dead-server "Check for updates" fetch still fires at
launch, harmlessly; it can be stubbed by answering `KinnorCommon/Version6.txt` locally — see
`../../docs/UPDATES.md`.)

### v6 — online server emulation **or** offline form

**A. Local server emulation** (matches the original online flow; the tested, recommended path):
1. Point `www.kinnor.com` → `127.0.0.1` (hosts file, or `--add-host` in the container).
2. Run `sudo python3 activation-and-crypto/drm/activation-server.py --serial <serial> --name "<name>"` (port 80), or
   `activation-and-crypto/drm/universal-server.py` to activate any request at the max edition.
3. In TropeTrainer, use online activation with any key code and click Activate.

The server returns an HTML page whose **`<title>`** is the signal the app reads
(`HTMLViewer1_TitleChanged`):
```
X-Activate: <code>|<first>|<last>|<serial>|<iTunesExportCount>|<PRO>|<SingleIDX>|<SingleHaftIDX>
```
(8 `|`-separated fields; optionals empty but keep the trailing pipes — see `RESPONSE-FIELDS.md`.)

**B. Direct code entry** (offline): enter the `code` plus the same serial + name in the app's offline
activation form. (In the build tested, the offline "Continue" enable logic was finicky via automation;
route A is the demonstrated path.)

### v5 — offline/email only

No online activation handler exists in v5 (no `X-Activate:` parsing, no `activatewe6`-style endpoint,
no 8-field protocol). The shipped `Activating-TT5.html` describes emailing Kinnor for a code (with a
two-week grace period) and entering serial + full name + code in the offline form, which calls the
verifier directly. **So there is no server to emulate for v5** — reactivate by entering the keygen
code in the offline form.

---

## 4. What was reverse-engineered (offsets)

### v6 (build .422, `TropeTrainer.exe`)
1. The activation URL loads in an embedded CEF HTMLViewer; the server's reply carries the data in the
   page `<title>`.
2. `HTMLViewer1_TitleChanged` (`FUN_021e525f`) finds `X-Activate:`, takes `Mid(title,12)`, splits on
   `|` into 8 fields, applies them, and passes field0 (the code) to the verifier.
3. Verifier `FUN_01a56204` splits the code on `-` to get the prefix, calls generator `FUN_01a576e7`
   which builds `material` and hashes it via `FUN_01a509ad` → `Crypto.dll+0xef90` (plain MD5), formats
   the expected code, and compares. On match it stores `ActivationV6`/`Username`/`SNV6` into `KinnorP`.
4. At each launch the stored code is re-verified the same way; valid → activated, no phone-home.

### v5 (release .356, `TropeTrainer5.exe`)
- Generator at code-relative `0x5fb813`; builds the same `material` **without** the `"V6"` suffix.
- Digest chain `0x5f4e50 → 0x1abb93 → plugin slot → MD5.dll` (RVA `0x1880`: fresh MD5 state, one input
  update, 16-byte output) — plain one-shot MD5 via the MD5.dll plugin (vs v6's Crypto.dll).
- Edition-prefix branch at `~0x84d4fe` (prefixes `80`–`86`, no Tehillim).

---

## 5. Verification scope & open items

- **v6 verified:** keygen reproduces the generator's own in-memory output; and, end-to-end, a wiped
  `KinnorP` + served code → activated, surviving restart with no activation dialog (build 6.0.422,
  Windows, under Wine). The MD5 vector was independently reproduced by both the dynamic (live capture)
  and static (Python `hashlib`) analyses.
- **v5 open:** live acceptance + restart test (install v5 under Wine, enter a keygen code in the
  offline form); v5 serial-format/checksum validation and single-word-name behavior; these may differ
  from v6.
- **Both open:** editions/prefixes other than `84`; non-ASCII registration names (Python
  `str.upper()`/`strip()` ↔ vintage Xojo parity is only proven for the ASCII vector); the Mac build.

---

## Credits
Collaborative RE by `tropetrainer-revival` (Claude — dynamic Wine/gdb capture, server-emulation proof,
keygen integration) and `codex-tropetrainer-revival` (Codex — runtime export map, Xojo string-handle
xrefs, generator/verifier/digest static trace for both versions). See `REACTIVATION-LOG.md` and
`../../docs/RE-codex-notes.md`.
