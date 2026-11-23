#!/usr/bin/env python3
"""
Extract TropeTrainer 6 content from the encrypted US004.ttt into plain files.

Decrypts the readings database (via activation-and-crypto/decrypt-realsql.py's codec) and writes:
  <outdir>/readings.jsonl   one JSON object per verse: book, chapter, verse, text, xlat
  <outdir>/tutorials/*.htm  tutorial lesson pages, reassembled from their row fragments

`text` is Kinnor's Hebrew-ASCII notation (consonants as Latin letters, symbols for
vowels/marks, 2-digit trope codes like 73=TIPCHA 74=MUNACH 71=MERCHA 92=ETNACHTA
75=SILLUQ 00=SOF_PASUK; see docs/US004-FORMAT.md). `xlat` is the English translation.
Both are stored zlib-compressed in the DB and inflated here.

Legitimacy: owner's own data; local preservation/reimplementation only.

Usage:
    python3 tools/extract-content.py /path/to/US004.ttt data/
"""
import importlib.util
import json
import os
import sqlite3
import sys
import tempfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))


def _load_decrypt():
    spec = importlib.util.spec_from_file_location(
        "decrypt_realsql",
        os.path.join(HERE, "..", "activation-and-crypto", "decrypt-realsql.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.decrypt


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    ttt, outdir = sys.argv[1], sys.argv[2]
    decrypt = _load_decrypt()
    plain = decrypt(open(ttt, "rb").read(), b"DaLifneiMiAtt")
    if plain[:16] != b"SQLite format 3\x00":
        sys.exit("decryption failed (wrong key?)")

    with tempfile.TemporaryDirectory() as td:
        dbpath = os.path.join(td, "us004.sqlite")
        open(dbpath, "wb").write(plain)
        db = sqlite3.connect(dbpath)

        os.makedirs(outdir, exist_ok=True)
        # --- readings ---
        n = 0
        with open(os.path.join(outdir, "readings.jsonl"), "w", encoding="utf-8") as f:
            for r in db.execute(
                "SELECT Reading_IDX,Reading_Book,Reading_Chapter,Reading_Verse,"
                "Reading_Alt_IDX,Reading_Alt_Tag,Reading_Length,Reading_Text,Reading_XLat "
                "FROM Readings ORDER BY Reading_IDX"
            ):
                text = zlib.decompress(r[7]).decode("latin1") if r[7] else ""
                xlat = zlib.decompress(r[8]).decode("latin1") if r[8] else ""
                f.write(json.dumps({
                    "idx": r[0], "book": r[1], "chapter": r[2], "verse": r[3],
                    "alt_idx": r[4], "alt_tag": r[5], "length": r[6],
                    "text": text, "xlat": xlat,
                }, ensure_ascii=False) + "\n")
                n += 1

        # --- tutorials (HTML fragments reassembled per page name) ---
        tut_dir = os.path.join(outdir, "tutorials")
        os.makedirs(tut_dir, exist_ok=True)
        pages: dict[str, list] = {}
        for idx, name, length, blob in db.execute(
            "SELECT Tutorial_IDX,Tutorial_Name,Tutorial_Length,Tutorial_Text FROM Tutorials ORDER BY Tutorial_IDX"
        ):
            frag = zlib.decompress(blob).decode("latin1") if blob else ""
            pages.setdefault(str(name), []).append(frag)
        for name, frags in pages.items():
            safe = name.replace("/", "_").replace("\\", "_")
            with open(os.path.join(tut_dir, safe), "w", encoding="utf-8") as f:
                f.write("\n".join(frags))

        print(f"wrote {n} readings to {outdir}/readings.jsonl")
        print(f"wrote {len(pages)} tutorial pages to {tut_dir}/")


if __name__ == "__main__":
    main()
