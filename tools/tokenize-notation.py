#!/usr/bin/env python3
"""
Tokenize Kinnor Hebrew-ASCII notation into syllables (best-effort, documented).

The notation (Michigan-Claremont-style; docs/NOTATION-GRAMMAR.md) encodes each
Hebrew consonant as a Latin letter/symbol, optionally followed by a dagesh `.`
and a vowel point or shewa `:`. A *syllable nucleus* is one of:
  - a full vowel:  A F E I O U "   (patach qamats segol tsere hiriq holam ...)
  - a chatef (reduced) vowel:  `:` immediately followed by a full vowel
  - a shureq:  a vav with dagesh (`W.`) acting as the vowel /u/
  - a vocal shewa:  a bare `:` that is pronounced (not syllable-closing)

This nucleus set was validated against the Deluxe prayer corpus (the <Elem>
Lyr_Idx syllable ground truth): counting full vowels + chatef + shureq NEVER
exceeds the true syllable count (0% overcount over 1,722 no-repeat songs), and
the true count lies between "no shewa" and "all shewa" in ~87% of songs. The
*exact* rules the app uses for (a) vocal-vs-silent shewa and (b) defective
matres lectionis (e.g. holem written as a bare vav) are NOT fully reproduced
here and should come from the executable's own syllabifier; `--eval` reports
the honest accuracy. See docs/NOTATION-GRAMMAR.md.

Usage:
    python3 tools/tokenize-notation.py "B.:]5/R\")$I73YT"      # one string -> syllables
    python3 tools/tokenize-notation.py --eval [data/prayers]   # accuracy vs ground truth
"""
import collections
import glob
import re
import sys
import xml.etree.ElementTree as ET

CONS = set(")BGDHWZX+YKLMNS(PCQR$&#T")
VOWELS = set('AFEIOU"')
CHATEF_VOWELS = set("AFE")   # :A :F :E only, per the app's IsVowel
SEP = set(" /-]?,^=*@!;_")
DIGIT = re.compile(r"\d")


class Unit:
    __slots__ = ("raw", "cons", "dagesh", "mark", "nucleus")
    def __init__(self, raw, cons, dagesh, mark):
        self.raw, self.cons, self.dagesh, self.mark = raw, cons, dagesh, mark
        self.nucleus = False


def parse_units(word):
    """word with digit trope-codes already stripped -> list of consonant Units,
    each keeping its raw text. mark in {vowel, chatef, shureq, shewa, none}."""
    units = []
    i, n = 0, len(word)
    while i < n:
        c = word[i]
        if c in SEP:
            i += 1
            continue
        if c in CONS:
            j = i + 1
            dagesh = False
            if j < n and word[j] == ".":
                dagesh = True
                j += 1
            mark = "none"
            if j < n and word[j] == ":":
                # chatef (reduced) vowels are only :A :F :E (per the app's
                # IsVowel token set) — NOT colon+any-vowel.
                if j + 1 < n and word[j + 1] in CHATEF_VOWELS:
                    mark = "chatef"; j += 2
                else:
                    mark = "shewa"; j += 1
            elif j < n and word[j] in VOWELS:
                mark = "vowel"; j += 1
            if c == "W" and dagesh and mark in ("none", "shewa"):
                mark = "shureq"
            units.append(Unit(word[i:j], c, dagesh, mark))
            i = j
        else:
            i += 1
    return units


def mark_nuclei(units):
    """Set .nucleus using the validated set + a heuristic vocal-shewa rule."""
    for idx, u in enumerate(units):
        if u.mark in ("vowel", "chatef", "shureq"):
            u.nucleus = True
        elif u.mark == "shewa":
            prev_full = idx > 0 and units[idx - 1].mark in ("vowel", "chatef", "shureq")
            nxt = units[idx + 1] if idx + 1 < len(units) else None
            next_onset = nxt is not None and nxt.mark in ("vowel", "chatef", "shureq")
            # Silent shewa closes a syllable: preceded by a vowelled consonant,
            # not doubled, and the next consonant begins a fresh vowel (so this
            # consonant is a coda), or it is word-final. Otherwise vocal.
            # (Heuristic — the exact rule lives in the app; ~71% of shewas are
            # vocal in the corpus. See docs/NOTATION-GRAMMAR.md.)
            silent = prev_full and not u.dagesh and (nxt is None or next_onset)
            u.nucleus = not silent
    return units


def syllabify(word):
    """Return a list of syllable strings (raw onset+nucleus+coda) for one word.

    Grouping: a nucleus-bearing unit (its consonant is the onset, its mark the
    nucleus) starts a new syllable; a vowelless unit (silent shewa or bare
    consonant) is a CODA and attaches to the current syllable. (Codex caught an
    earlier version that attached codas forward to the next syllable, giving
    e.g. MAL:K.FH -> MA|L:K.FH instead of the correct MAL:|K.FH = mal-ka.)"""
    units = mark_nuclei(parse_units(word))
    sylls, cur = [], []
    for u in units:
        if u.nucleus:
            if cur:
                sylls.append(cur)
            cur = [u]
        else:
            cur.append(u)        # coda of the current syllable
    if cur:
        sylls.append(cur)
    return ["".join(u.raw for u in s) for s in sylls]


def count_syllables(heb):
    return sum(len(syllabify(w)) for w in DIGIT.sub("", heb).split())


def cmd_eval(root):
    def gt(song):
        by, st = set(), collections.Counter()
        for e in song.find("Music"):
            k = e.attrib.get("Lyr_Idx", "-1")
            kk = int(k) if k.lstrip("-").isdigit() else -99
            if kk >= 0:
                by.add(kk)
                if e.attrib.get("Syl_Start") == "TRUE":
                    st[kk] += 1
        return len(by), sum(st.values())

    diffs = collections.Counter()
    exact = within1 = over = tot = 0
    for p in glob.glob(root + "/*.xml"):
        try:
            song = ET.fromstring(open(p, encoding="utf-8").read().lstrip())
        except ET.ParseError:
            continue
        L, M = song.find("Lyrics"), song.find("Music")
        if L is None or M is None:
            continue
        d, s = gt(song)
        if d == 0 or d != s:   # no-repeat songs only (clean ground truth)
            continue
        heb = " ".join(v.attrib.get("Heb", "") for v in L.findall("Verse"))
        pred = count_syllables(heb)
        diff = pred - d
        diffs[diff] += 1
        tot += 1
        if diff == 0:
            exact += 1
        if abs(diff) <= 1:
            within1 += 1
        if diff > 0:
            over += 1
    print("no-repeat songs evaluated: %d" % tot)
    print("exact syllable-count match: %d (%.1f%%)" % (exact, 100 * exact / tot))
    print("within +/-1:               %d (%.1f%%)" % (within1, 100 * within1 / tot))
    print("OVERcount (pred>truth):    %d (%.1f%%)  <- nucleus model should rarely overcount" % (over, 100 * over / tot))
    print("diff distribution (top):",
          [("%+d:%d" % (x, c)) for x, c in sorted(diffs.items(), key=lambda z: -z[1])[:9]])
    print("\nNote: exact match is limited by the vocal/silent-shewa rule and defective")
    print("matres lectionis; the authoritative syllabifier is the app's own code.")


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    if sys.argv[1] == "--eval":
        cmd_eval(sys.argv[2] if len(sys.argv) > 2 else "data/prayers")
    else:
        for w in DIGIT.sub("", sys.argv[1]).split():
            print("%-24s -> %s" % (w, " | ".join(syllabify(w))))


if __name__ == "__main__":
    main()
