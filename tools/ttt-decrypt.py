#!/usr/bin/env python3
"""
Decrypt a Kinnor REALSQLDatabase file (US004.ttt readings, TfTr.db prayers, or KinnorP prefs)
into a plain SQLite database.

The TropeTrainer "encrypted REALSQLDatabase" format is AES-128 in **OFB** mode, applied per 1024-byte
page, with a trivial key schedule and no KDF:

    key  = (passphrase * 16)[:16]                      # passphrase bytes repeated/truncated to 16
    iv   = struct.pack('<I', page_number) + b'\\x00'*12 # page_number is 1-based, little-endian
    page_plaintext = AES128_OFB(key, iv).decrypt(page_ciphertext)

Page 1 is special: SQLite header bytes [16:24] (page size + format bytes) are stored **plaintext** so
the engine can read the page size without the key, so we copy them back from the source after
decrypting. reserve-bytes-per-page is 0, so every page is a full 1024 bytes of data.

Default passphrase is Kinnor's hard-coded `DaLifneiMiAtt` (used for US004.ttt, TfTr.db and KinnorP).

Cipher/parameters reverse-engineered from REALSQLDatabase.dll by `codex-tropetrainer-revival`
(key setup RVA 0x8cc30, codec RVA 0x8c930). Legitimacy: owner's own data; local preservation only.

Usage:
    python3 ttt-decrypt.py US004.ttt US004.sqlite [--key DaLifneiMiAtt]
"""
import argparse
import struct
import sys

try:
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
except ImportError:
    sys.exit("needs `cryptography` (pip install cryptography)")

PAGE = 1024


def decrypt(data: bytes, passphrase: bytes) -> bytes:
    key = (passphrase * 16)[:16]
    out = bytearray()
    npages = len(data) // PAGE
    for pno in range(npages):
        ct = data[pno * PAGE:(pno + 1) * PAGE]
        iv = struct.pack('<I', pno + 1) + b'\x00' * 12          # 1-based page number
        dec = Cipher(algorithms.AES(key), modes.OFB(iv)).decryptor()
        pt = bytearray(dec.update(ct) + dec.finalize())
        if pno == 0:
            pt[16:24] = ct[16:24]                               # header bytes stored plaintext
        out += pt
    # trailing bytes (if the file isn't a whole number of pages) copied verbatim
    out += data[npages * PAGE:]
    return bytes(out)


def main() -> None:
    ap = argparse.ArgumentParser(description="Decrypt a Kinnor REALSQLDatabase (.ttt/.db/KinnorP).")
    ap.add_argument("infile")
    ap.add_argument("outfile")
    ap.add_argument("--key", default="DaLifneiMiAtt", help="passphrase (default: DaLifneiMiAtt)")
    args = ap.parse_args()
    data = open(args.infile, "rb").read()
    plain = decrypt(data, args.key.encode())
    if plain[:16] != b"SQLite format 3\x00":
        sys.stderr.write(f"WARNING: header is {plain[:16]!r}, not a SQLite file — wrong key?\n")
    open(args.outfile, "wb").write(plain)
    print(f"wrote {args.outfile} ({len(plain)} bytes); header={plain[:16]!r}")


if __name__ == "__main__":
    main()
