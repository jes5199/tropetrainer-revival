#!/usr/bin/env python3
"""Decrypt a COPY of the observed TropeTrainer REALSQL AES-OFB database.

Requires cryptography. Never overwrites an existing output. The source format
was verified against US004.ttt with a full SQLite integrity check.
"""
import argparse
from pathlib import Path
import sqlite3

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes


def decrypt(raw, passphrase):
    if len(raw) < 100 or raw.startswith(b"SQLite format 3\0"):
        raise ValueError("Expected an encrypted REALSQL database")
    if not passphrase:
        raise ValueError("Passphrase must contain at least one byte")
    seed = passphrase[:16]
    key = (seed * ((16 + len(seed) - 1) // len(seed)))[:16]
    page_size = int.from_bytes(raw[16:18], "big")
    if page_size == 1:
        page_size = 65536
    reserve = raw[20]
    if (page_size < 512 or page_size > 65536 or
            page_size & (page_size - 1) or len(raw) % page_size):
        raise ValueError("Invalid page size or incomplete source pages")
    if reserve > 12:
        raise ValueError("Reserve > 12 is outside the reconstructed codec layout")
    result = bytearray()
    usable = page_size - reserve
    for offset in range(0, len(raw), page_size):
        page = raw[offset:offset + page_size]
        page_number = offset // page_size + 1
        iv = (page_number.to_bytes(4, "little") + page[usable:] +
              bytes(12 - reserve))
        cipher = Cipher(algorithms.AES(key), modes.OFB(iv)).decryptor()
        decoded = bytearray(cipher.update(page[:usable]) + cipher.finalize())
        decoded.extend(page[usable:])
        if page_number == 1:
            decoded[16:24] = page[16:24]
        result.extend(decoded)
    if not result.startswith(b"SQLite format 3\0"):
        raise ValueError("Decryption did not produce a SQLite header; check key/format")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--passphrase", default="DaLifneiMiAtt",
                        help="ASCII passphrase (non-ASCII runtime encoding is unverified)")
    args = parser.parse_args()
    decoded = decrypt(args.source.read_bytes(), args.passphrase.encode("ascii"))
    with args.output.open("xb") as stream:
        stream.write(decoded)
    connection = sqlite3.connect(args.output.resolve().as_uri() + "?mode=ro", uri=True)
    try:
        result = connection.execute("PRAGMA integrity_check").fetchall()
    finally:
        connection.close()
    if result != [("ok",)]:
        raise SystemExit(f"Output retained for inspection; integrity_check: {result}")
    print(f"Wrote {len(decoded)} bytes to {args.output}; integrity_check: ok")


if __name__ == "__main__":
    main()
