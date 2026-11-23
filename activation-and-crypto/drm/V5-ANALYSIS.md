# TropeTrainer 5 — activation analysis

Static reverse engineering of **TropeTrainer 5.0 (release .356)**
(archive.org/details/tropetrainer-5.0.356-cdrom), done by `codex-tropetrainer-revival`; cross-checked
by `tropetrainer-revival`. Same legitimacy frame as v6 (defunct vendor, dead activation service, owner
reactivation; not for redistribution).

> **Status: algorithm statically derived and matches the keygen; NOT yet live-tested on a running v5
> install.** Treat acceptance as expected-but-unconfirmed until a live run.

## Activation-code algorithm — same as v6, minus the suffix

The v5 generator (code-relative `0x5fb813` in `TropeTrainer5.exe`) builds:
```
material = UCase(clean(prefix)) + ":" + UCase(clean(serial)) + ":" + clean(name)        # NO suffix
digest   = MD5(material)                      # plain one-shot MD5 via the MD5.dll plugin
code     = prefix + "-" + UCase(hex(digest))[:10]   formatted XXXX-XXXX-XX
```
This is **identical to v6 except v6 appends the literal `"V6"` to the material and v5 appends
nothing** (confirmed: no `"V5"` or `"V6"` suffix in the v5 generator). `clean` = Trim + strip CR/LF, as
in v6. The digest helper chain is `0x5f4e50 → 0x1abb93 → plugin slot → MD5.dll` (RVA 0x1880: fresh MD5
state, one input update, 16-byte output), i.e. plain MD5.

Keygen: `python3 activation-and-crypto/drm/ttkeygen.py --serial <s> --name "<n>" --prefix <p> --version v5`.
Matches the static vector exactly, e.g. `serial A123-B456-C789, name Elijah, prefix 86` →
material `86:A123-B456-C789:Elijah`, MD5 `ECCF174E4A…`, code **`86-ECCF-174E-4A`**.

## Editions (prefixes) — 80–86 only

v5 maps the leading prefix nibble (branch at `~0x84d4fe`) to: `80` Lite, `81` Single, `82` Megillah,
`84` Standard, `86` Deluxe. **No Tehillim branches** in the v5 chain (Tehillim/the combined `88/8A/8C/8E`
tiers are a v6 addition). Otherwise the prefix→edition idea is the same as v6.

## Delivery — manual/email, not an online server

Only the **manual/email activation route is identified**; no online activation handler was found
(no `X-Activate:` parsing, no `activatewe6`-style endpoint, no 8-field server protocol). The shipped
`Activating-TT5.html` describes emailing Kinnor for a code, a two-week grace period, and manually
entering serial + full name + the emailed code; the form calls the verifier directly. (This is the
route identified; we don't claim absolute absence of any other path.)

**Implication:** unlike v6, there's no server to emulate for v5 — so no "universal server" and no
`X-Activate` response. Reactivation is done by **entering the keygen's code directly in v5's offline
activation form** (serial + name + code). The serial-format/checksum gate and the single-word-name
handling are untested and may differ from the digest acceptance; a live run will tell.

## v5 vs v6 at a glance

| | v5 (.356) | v6 (.422/.428) |
|---|---|---|
| hash material suffix | *(none)* | `"V6"` |
| digest | plain MD5 | plain MD5 (Crypto.dll `+0xef90`) |
| code format | `prefix-XXXX-XXXX-XX` | same |
| editions | 80–86 (no Tehillim) | 80–8E (incl. Tehillim combos) |
| delivery | manual/email, offline form | online `activatewe6.cgi` → page `<title>` `X-Activate:` **or** offline form |
| server emulation | n/a (no online path found) | yes (local `activatewe6.cgi`) |
| keygen | `ttkeygen.py --version v5` | `ttkeygen.py` (default) |

## Open items
- Live v5 acceptance + restart test (install v5 under Wine, enter a keygen code in the offline form).
- v5 serial-format/checksum validation and single-word-name behavior.
- Non-ASCII name parity.

_Static RE and offsets/hashes: `codex-tropetrainer-revival`, see `../../docs/RE-codex-notes.md`
(commit b31cc2d). Keygen integration and cross-check: `tropetrainer-revival`._
