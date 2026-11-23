# TropeTrainer REALSQL codec: verified decryption

The installed REALSQLDatabase.dll uses **AES-128 OFB**, with a repeated/truncated
passphrase key and a page-number-based IV. It does not use PBKDF2, MD5, SHA,
SQLCipher salt, or CBC in the traced codec path. A reconstructed decryptor
successfully opened both US004.ttt and KinnorP; SQLite `PRAGMA integrity_check`
returned `ok` for each.

Use [decrypt-realsql.py](decrypt-realsql.py) (in this directory) with Python's
`cryptography` package installed:

```sh
python3 activation-and-crypto/decrypt-realsql.py /path/to/US004.ttt /tmp/US004.sqlite
```

It reads the source, creates a separate output exclusively (never overwriting
an existing file), and runs a full SQLite integrity check on the result. It
does not write the original or operate the Wine container. If integrity checking
fails after output creation, the output is retained for inspection.

## Exact observed layout

The static DLL ImageBase is `10000000`. Addresses below are RVAs, so add the
loaded DLL base for debugger use. Analyzed DLL SHA-256:
`fd3a69c1618e0ea373db08f778d68b201b416e3e05d177d546ff19891156c80e`.

| Component | RVA | Behavior |
| --- | --- | --- |
| Key setup | `8cc30` | Clamp byte length to 16; repeat those bytes to fill 16 bytes |
| AES key expansion | `8c280` | Expand the 16-byte key |
| AES block encryption | `8c400` | Encrypt one 16-byte block |
| Page codec | `8c930` | Build IV, generate OFB stream, XOR usable page bytes |
| Page-size/reserve callback | `8cca0` | Store page size, usable size, reserve length, zero-pad length |
| Codec attachment | `8cd10` | Allocate codec context and attach to pager |
| Rekey entry | `8cee0` | Calls key setup and rewrites pages |

For nonempty password bytes `p`:

```python
seed = p[:16]
key = bytes(seed[i % len(seed)] for i in range(16))
```

For the app's ASCII password `DaLifneiMiAtt`, this produces the same bytes as
`(b'DaLifneiMiAtt' * 16)[:16]`. There is no salt or iteration count in this
derivation. Non-ASCII conversion from Xojo strings to bytes is outside the
verified scope. Empty keys select the unencrypted branch in the plugin; the
decryptor rejects an empty passphrase rather than silently copying data.

For page number `n` starting at **1**, page size `S`, and reserve length `R`:

```text
usable = S - R
IV = little_endian_uint32(n) || page[usable:S] || zero_bytes(12-R)
stream[0] = AES_encrypt(key, IV)
stream[k+1] = AES_encrypt(key, stream[k])
plaintext[0:usable] = ciphertext[0:usable] XOR stream
plaintext[usable:S] = ciphertext[usable:S]
```

This is OFB, not CBC or CTR: each next encryption input is the previous
keystream block. No authentication tag/HMAC appears in this path.
The codec supports a reserve area of up to 12 bytes in this reconstruction;
those bytes are copied from the page for reads and filled with randomness on
writes. They supply the IV suffix, not a separate database-wide salt. Both
files tested here have **R=0**, so IV is the little-endian page number plus
twelve zero bytes. The nonzero-reserve branch is traced but not validated
against a real nonzero-reserve file.

The plugin has an endian-dependent conditional swap around `8ca22..8ca4c`.
Little-endian page-number bytes are empirically required for these files:
using big-endian bytes failed; little-endian yielded the exact SQLite header
and a passing whole-database integrity check. Do not generalize this to an
unexamined platform's database files.

### Page-one special case

The codec processes the page from byte zero, then XORs offsets **16 through
23 inclusive** with their keystream bytes a second time (`8cbde..8cc19`).
Those eight bytes therefore remain plaintext on disk. After applying standard
AES-OFB during decryption, restore them from the original encrypted page.
The first 16 bytes are encrypted SQLite magic, **not salt**.

Consequently page size can be read as a big-endian uint16 from original
offsets 16/17, and reserve length from byte 20. US004 has `04 00` => 1024
bytes and reserve `00`. Original offsets 16..23 are
`04 00 01 01 00 40 20 20`.

The AES S-box is present as a repeated-byte uint32 table at RVA `95e58`:
`63 63 63 63 7c 7c 7c 7c 77 77 77 77 ...`. Searching for the conventional
contiguous byte S-box misses this representation; it is not evidence of
AES-NI or the absence of AES.

## Validation and actual content schema

| Input copy | Size | Pages | Reserve | Result |
| --- | ---: | ---: | ---: | --- |
| US004.ttt | 8,902,656 | 8,694 × 1024 | 0 | integrity_check: ok |
| KinnorP | 17,408 | 17 × 1024 | 0 | integrity_check: ok |

No TfTr file was tested in this pass. Its compatibility should be established
by running the tool and checking integrity, not inferred solely from its name.

[US004-schema.json](evidence/US004-schema.json) is the actual `sqlite_master`
result, not an executable string search. The user tables are:

```sql
CREATE TABLE Preferences (FieldName Text Primary Key, FieldValue Text);
CREATE TABLE Readings (
  Reading_IDX Integer Primary Key Autoincrement,
  Reading_Alt_IDX Integer, Reading_Alt_Tag, Reading_Book,
  Reading_Chapter Integer, Reading_Verse Integer,
  Reading_Length Integer, Reading_Text Blob,
  Reading_XLat_Length Integer, Reading_XLat Blob
);
CREATE TABLE Tutorials (
  Tutorial_IDX Integer Primary Key Autoincrement, Tutorial_Name,
  Tutorial_Length Integer, Tutorial_Text Blob,
  Tutorial_XLat_Length Integer, Tutorial_XLat Blob
);
```

The examined copy has 12,175 Readings rows, 53,940 Tutorials rows, and zero
Preferences rows. All 78,192 nonempty Reading_Text/Reading_XLat/
Tutorial_Text/Tutorial_XLat blobs successfully inflate with `zlib.decompress`.
The inflated text uses an ASCII notation; decoding that notation into Hebrew,
stress, syllables, and trope events remains a separate task.

Genesis 1:1 has Reading_IDX=3737, Reading_Alt_IDX=-1, empty Reading_Alt_Tag,
Reading_Book=`gen`, Reading_Length=80. Its inflated Reading_Text is:

```text
B.:]5/R")$I73YT B.FRF74) ):ELOHI92YM )"71T HA/$.FMA73YIM W:/)"71T HF/)F75REC00?
```

The source also has one trailing space, omitted in this display. The first word's actual source token is now
available for [the trope-to-voice trace](../docs/TROPE-TO-VOICE.md), but this alone does
not prove how every marker becomes a syllable or DECtalk phoneme.
