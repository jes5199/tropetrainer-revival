#!/usr/bin/env python3
"""
Extract TropeTrainer / Tefillah Trainer Deluxe content from the encrypted
TfTr.db into plain files.

TfTr.db is the Deluxe-only prayer database: an encrypted REALSQLDatabase
(AES-128 OFB, key DaLifneiMiAtt; same codec as US004.ttt, see
activation-and-crypto/REALSQL-CODEC.md). Decrypts to ordinary SQLite, then writes:

  <outdir>/prayers/<name>.xml    one <Song> definition per prayer (inflated)
  <outdir>/prayers-index.jsonl   one JSON row per prayer: name + metadata + file
  <outdir>/services.json         services with their ordered selections

Each Prayer_Definition blob is a zlib stream of a <Song><Music>...<Elem/>...
XML: the materialized note grammar (Dur/Pitch letter tokens, Syl_Start/Syl_End
syllable boundaries, Upbeat/Carry/Pivot/EOP flags, Lyr_Idx -> lyrics). See
docs/TEFILLAH-FORMAT.md.

Legitimacy: owner's own Deluxe disc content; local preservation/reimplementation
only, not redistribution.

Usage:
    python3 tools/extract-tefillah.py /path/to/TfTr.db data/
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


def _safe(name: str) -> str:
    return name.replace("/", "_").replace("\\", "_").strip()


def _blob_text(v):
    """Inflate a (possibly zlib) blob to text; pass through plain text."""
    if v is None:
        return ""
    if isinstance(v, (bytes, bytearray)):
        try:
            return zlib.decompress(v).decode("utf-8", "replace")
        except zlib.error:
            return bytes(v).decode("utf-8", "replace")
    return str(v)


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    dbfile, outdir = sys.argv[1], sys.argv[2]
    decrypt = _load_decrypt()
    plain = decrypt(open(dbfile, "rb").read(), b"DaLifneiMiAtt")
    if plain[:16] != b"SQLite format 3\x00":
        sys.exit("decryption failed (wrong key?)")

    with tempfile.TemporaryDirectory() as td:
        dbpath = os.path.join(td, "tftr.sqlite")
        open(dbpath, "wb").write(plain)
        db = sqlite3.connect(dbpath)
        db.row_factory = sqlite3.Row

        os.makedirs(outdir, exist_ok=True)
        prayer_dir = os.path.join(outdir, "prayers")
        os.makedirs(prayer_dir, exist_ok=True)

        # --- prayers: one Song XML per row + a metadata index ---
        n = 0
        seen = {}
        with open(os.path.join(outdir, "prayers-index.jsonl"), "w", encoding="utf-8") as idx:
            for r in db.execute("SELECT * FROM Prayers ORDER BY Prayer_Name"):
                name = r["Prayer_Name"] or ("prayer_%d" % n)
                safe = _safe(name)
                if not safe.lower().endswith(".xml"):
                    safe += ".xml"
                # guard against name collisions after sanitizing
                seen[safe] = seen.get(safe, 0) + 1
                if seen[safe] > 1:
                    base, ext = os.path.splitext(safe)
                    safe = "%s~%d%s" % (base, seen[safe], ext)
                xml = _blob_text(r["Prayer_Definition"])
                with open(os.path.join(prayer_dir, safe), "w", encoding="utf-8") as f:
                    f.write(xml)
                idx.write(json.dumps({
                    "name": name,
                    "file": "prayers/" + safe,
                    "nusach": r["Prayer_Text_Nusach"],
                    "traditional": r["Prayer_Text_Traditional"],
                    "composer": r["Prayer_Text_Composer"],
                    "date": r["Prayer_Date"],
                    "description": r["Prayer_Description"],
                    "def_length": r["Prayer_Def_Length"],
                }, ensure_ascii=False) + "\n")
                n += 1

        # --- services + their ordered selections (nested) ---
        services = []
        for s in db.execute("SELECT * FROM Services ORDER BY Service_Order, Service_Idx"):
            svc = {k: s[k] for k in s.keys()}
            sels = []
            for sel in db.execute(
                "SELECT * FROM Service_Selections WHERE Service_Idx=? "
                "ORDER BY Service_Selection_Idx", (s["Service_Idx"],)
            ):
                sels.append({k: sel[k] for k in sel.keys()})
            svc["selections"] = sels
            services.append(svc)
        with open(os.path.join(outdir, "services.json"), "w", encoding="utf-8") as f:
            json.dump(services, f, ensure_ascii=False, indent=1)

        total_sel = sum(len(s["selections"]) for s in services)
        print("wrote %d prayers to %s/ + prayers-index.jsonl" % (n, prayer_dir))
        print("wrote %d services (%d selections) to %s/services.json"
              % (len(services), total_sel, outdir))


if __name__ == "__main__":
    main()
