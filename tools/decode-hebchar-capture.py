#!/usr/bin/env python3
"""
Decode a gdb capture of TropeTrainer's HebChar records into readable
syllabification.

The capture is produced by breaking in the app's Syllabicate routine
(0x01e9d6c3) and dumping, per character object, the Cons / Vowel / VowelSound
Xojo-string handles (32 bytes each) plus the StartOfSyllable / EndOfSyllable /
dagesh / meteg / end-of-word flag bytes. See docs/NOTATION-GRAMMAR.md
("Dynamic capture") and docs/evidence/hebchar-syllabicate-capture.txt.

Xojo string layout (recovered): the 4-byte little-endian data pointer at
handle+4 points to an inline `[1-byte length][text…]` blob; the uint32 at
handle+12 is also the length. Text = (byte at dataptr)+1 .. +length.

The capture line format this parser expects:
    === WORD len=N ===
    i=K SoS=.. EoS=.. Dag=.. Met=.. Maq=.. EoW=..
      Cons 0xHANDLE:\t0x..\t0x.. (4 rows of 8 bytes)
      Vowel 0xHANDLE:\t...        (present only when the field is non-null)
      VowelSound 0xHANDLE:\t...

Usage:
    python3 tools/decode-hebchar-capture.py docs/evidence/hebchar-syllabicate-capture.txt
"""
import re
import sys


def _field(lines, start):
    """Decode a string field whose first line is '  <Name> 0xADDR:\t0x..'."""
    addr = int(re.search(r"0x([0-9a-f]+):", lines[start]).group(1), 16)
    b = []
    for k in range(4):
        b += [int(h, 16) for h in re.findall(r"0x([0-9a-f]{2})\b", lines[start + k].split(":", 1)[1])]
    dp = b[4] | (b[5] << 8) | (b[6] << 16) | (b[7] << 24)   # data pointer @ handle+4
    off = dp - addr
    ln = b[12]                                              # length @ handle+12
    if 0 <= off < len(b):
        return bytes(b[off + 1: off + 1 + ln]).decode("latin1", "replace")
    return "?EXT?"   # data stored outside the captured window


def parse(path):
    lines = open(path, encoding="latin1").read().splitlines()
    words, cur, i = [], None, 0
    while i < len(lines):
        if "=== WORD" in lines[i]:
            cur = []
            words.append(cur)
            i += 1
            continue
        m = re.match(r"i=(\d+) SoS=(\d) EoS=(\d) Dag=(\d) Met=(\d) Maq=(\d) EoW=(\d)", lines[i])
        if m and cur is not None:
            r = dict(i=int(m[1]), SoS=int(m[2]), EoS=int(m[3]), Dag=int(m[4]),
                     Met=int(m[5]), EoW=int(m[7]), Cons="", Vowel="", VowelSound="")
            j = i + 1
            while j < len(lines) and not lines[j].startswith("i=") and "WORD" not in lines[j]:
                s = lines[j].strip()
                for f in ("Cons", "Vowel", "VowelSound"):
                    if s.startswith(f + " 0x"):
                        r[f] = _field(lines, j)
                j += 1
            cur.append(r)
            i = j
            continue
        i += 1
    return [w for w in words if w]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    for wi, w in enumerate(parse(sys.argv[1])):
        cells, recon = [], ""
        for r in w:
            cell = r["Cons"] + ("." if r["Dag"] else "") + r["Vowel"]
            vs = "<%s>" % r["VowelSound"] if r["VowelSound"] else ""
            cells.append(("*" if r["SoS"] else " ") + cell + vs)
            recon += ("|" if r["SoS"] and recon else "") + r["Cons"] + ("." if r["Dag"] else "") + r["Vowel"]
        print("W%-2d %-46s  syllabified: %s" % (wi, " ".join(cells), recon))


if __name__ == "__main__":
    main()
