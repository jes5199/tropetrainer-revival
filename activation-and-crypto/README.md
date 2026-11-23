# activation-and-crypto/

Everything in this project that concerns **DRM/activation** and **encryption** is collected here, in
one clearly-labelled place, so the security-relevant work can be read, audited, and reasoned about
without hunting through the rest of the repo.

## Why this exists / legitimacy

TropeTrainer was made by **Kinnor Software, which is defunct**. Its activation server
(`www.kinnor.com`) is gone, so **no new activation codes can ever be issued** for the serials on discs
people already own. The project owner has **original, boxed, serial-bearing copies** (Standard and
Deluxe; ownership evidence in `evidence/ownership-slip.jpg`) and the discs are preserved on the
Internet Archive.

The work here reproduces — **locally, for the owner's own serials** — the authorization the dead
server would have returned, and documents the encryption used on the program's own data files so that
lawfully-owned content can be read and preserved. This is **interoperability and preservation of an
abandoned, lawfully-owned program**. It is **not** a crack or keygen published for others, and nothing
here is intended or packaged for redistribution. The DRM is entirely client-side and symmetric (a
truncated MD5), so this documents a historical scheme rather than defeating any live protection.

## Layout

```
activation-and-crypto/
├── REALSQL-CODEC.md        the REALSQLDatabase encryption codec (AES-128 OFB, key "DaLifneiMiAtt")
├── decrypt-realsql.py      decryptor: US004.ttt / TfTr.db / KinnorP  →  plain SQLite
├── drm/                    the DRM / activation material (the "looks like a crack out of context" part)
│   ├── ACTIVATION-SCHEME.md    ★ unified v5 + v6 activation-code scheme (start here)
│   ├── KEYGEN.md               v6 keygen writeup (verified end-to-end)
│   ├── V5-ANALYSIS.md          v5 (.356) activation analysis
│   ├── ACTIVATION.md           static determination + OSINT on the activation flow
│   ├── RESPONSE-FIELDS.md      the 8-field server response payload + edition prefixes
│   ├── REACTIVATION-LOG.md     chronological RE log + owner reactivation walkthrough
│   ├── ttkeygen.py             activation-code generator (--version v6/v5, --prefix <edition>)
│   ├── activation-server.py    local stand-in for the dead activatewe6.cgi (one serial)
│   └── universal-server.py     activate any request at the max edition; can also answer the update check
└── evidence/               disassembly listings, screenshots, schema, ownership proof
    ├── crypto-ef90.txt, generator-0x1a576e7.txt, decoder-0x1a56204.txt, helper-0x1a509ad.txt
    ├── US004-schema.json              (proof the cipher decrypts to valid SQLite)
    ├── activation-*.png, activated-restart-no-dialog.png, install-complete.png, deluxe-megillot-unlocked.png
    └── ownership-slip.jpg             (owner's serial / "Important – User Instructions" slip)
```

## The two halves in one line each

- **Encryption codec** (`REALSQL-CODEC.md`): the app's content DBs (`US004.ttt`, Deluxe `TfTr.db`,
  `KinnorP` prefs) are encrypted REALSQLDatabase files — AES-128 **OFB**, key `(passphrase*16)[:16]`
  with no KDF, IV = little-endian page number + 12 zero bytes, 1024-byte pages, page-1 header bytes
  `[16:24]` left plaintext, passphrase `DaLifneiMiAtt`. `decrypt-realsql.py` turns any of them into
  plain SQLite.
- **Activation / DRM** (`drm/`): the activation code is `prefix-XXXX-XXXX-XX`, a formatted truncated
  **MD5** of `UCase(prefix):UCase(serial):name` (+ `"V6"` for v6, nothing for v5); the **prefix selects
  the edition**. The keygen reproduces it and the local servers return the response the dead
  `activatewe6.cgi` would have. Full scheme: `drm/ACTIVATION-SCHEME.md`.

## Relationship to the rest of the repo

The **content/format** work lives outside this directory: extraction tools in `../tools/`, format and
algorithm docs in `../docs/`, extracted content in `../data/`. Those tools call this directory's
`decrypt-realsql.py` to open the encrypted databases; everything else here is self-contained.
