#!/usr/bin/env python3
"""
Align the Deluxe prayer lyric notation against its decoded note-event stream.

Each extracted prayer (data/prayers/*.xml, see docs/TEFILLAH-FORMAT.md) is a
<Song> with a <Lyrics> layer (per-verse `Heb` Kinnor-ASCII notation) and a
<Music> layer of <Elem> note events. Every Elem has a `Lyr_Idx` that is a
GLOBAL syllable index into the song's concatenated lyrics, plus `Syl_Start`/
`Syl_End` boundary flags. This tool uses that linkage to study the notation
grammar (docs/NOTATION-GRAMMAR.md): how the Heb text splits into syllables and
which embedded digit-runs are trope codes vs. vowel/stress markers.

Modes:
  align  <prayer.xml>   human-readable aligned dump: each verse's Heb/Eng, then
                        syllable_idx -> [ (Dur,Pitch), ... ] for its notes.
  stats  [dir]          corpus-wide checks over data/prayers/ (default):
                        - invariant: distinct Lyr_Idx>=0 == count(Syl_Start=TRUE)?
                        - special Lyr_Idx (<0) values and their Dur/Pitch signature
                        - digit-run inventory in Heb, known-trope vs unknown

Usage:
    python3 tools/align-lyrics-notes.py align data/prayers/<file>.xml
    python3 tools/align-lyrics-notes.py stats [data/prayers]
"""
import collections
import glob
import os
import re
import sys
import xml.etree.ElementTree as ET

# Trope codes confirmed from the executable's dispatch (docs/US004-FORMAT.md).
KNOWN_TROPES = {
    "00": "SOF_PASUK", "92": "ETNACHTA", "73": "TIPCHA", "74": "MUNACH",
    "71": "MERCHA", "75": "SILLUQ", "35": "METEG", "95": "METEG",
}
DIGITRUN = re.compile(r"\d+")


def load_song(path: str) -> ET.Element:
    # one source blob has a leading newline before <?xml>; tolerate it
    return ET.fromstring(open(path, encoding="utf-8").read().lstrip())


def syllable_map(song: ET.Element):
    """Return (by_idx, specials): by_idx[k] = [(Dur,Pitch),...] for Lyr_Idx>=0,
    in first-seen order; specials[k] likewise for k<0."""
    by_idx = collections.OrderedDict()
    specials = collections.OrderedDict()
    music = song.find("Music")
    for e in (music if music is not None else []):
        try:
            k = int(e.attrib.get("Lyr_Idx", "-1"))
        except ValueError:
            k = -99
        dp = (e.attrib.get("Dur", ""), e.attrib.get("Pitch", ""))
        (by_idx if k >= 0 else specials).setdefault(k, []).append(dp)
    return by_idx, specials


def cmd_align(path: str) -> None:
    song = load_song(path)
    print("# %s" % os.path.basename(path))
    for a in ("Name", "DName", "Nusach"):
        if a in song.attrib:
            print("#   %s = %s" % (a, song.attrib[a]))
    by_idx, specials = syllable_map(song)
    lyrics = song.find("Lyrics")
    verses = lyrics.findall("Verse") if lyrics is not None else []
    print("# verses=%d  syllables(distinct Lyr_Idx>=0)=%d  special-idx=%s"
          % (len(verses), len(by_idx), dict((k, len(v)) for k, v in specials.items())))
    print()
    for v in verses:
        print("V%s  %s" % (v.attrib.get("V", "?"), v.attrib.get("Heb", "")))
        if v.attrib.get("Eng"):
            print("     (%s)" % v.attrib["Eng"])
    print("\n--- syllable -> notes (Dur,Pitch) ---")
    for k, notes in by_idx.items():
        print("  %4d: %s" % (k, " ".join("%s/%s" % (d, p) for d, p in notes)))


def cmd_stats(root: str) -> None:
    files = sorted(glob.glob(os.path.join(root, "*.xml")))
    n = 0
    no_repeat = with_repeat = 0          # gap==0  vs  gap>0
    gap_explained = gap_unexplained = 0  # does gap == sum of per-index extra Syl_Start?
    special_vals = collections.Counter()
    special_pitch = collections.Counter()
    digit_runs = collections.Counter()
    pair_counter = collections.Counter()
    odd_runs = collections.Counter()
    syl_per_song = []
    weird_dur = collections.Counter()
    weird_pitch = collections.Counter()
    ALPH_DUR = set("wihjqkelsmtnfo.")  # letter codes + dot (docs/TROPE-TO-VOICE.md Dur2Frac)
    for p in files:
        try:
            song = load_song(p)
        except ET.ParseError:
            continue
        n += 1
        by_idx, specials = syllable_map(song)
        music = song.find("Music")
        # count Syl_Start=TRUE grouped by (nonnegative) Lyr_Idx
        starts_by_idx = collections.Counter()
        for e in (music if music is not None else []):
            d, pt = e.attrib.get("Dur", ""), e.attrib.get("Pitch", "")
            if d and d != "-" and not set(d) <= ALPH_DUR:
                weird_dur[d] += 1
            if pt == '""' or d == '""':
                weird_pitch[(d, pt)] += 1
            k = int(e.attrib.get("Lyr_Idx", "-1")) if e.attrib.get("Lyr_Idx", "-1").lstrip("-").isdigit() else -99
            if k >= 0 and e.attrib.get("Syl_Start") == "TRUE":
                starts_by_idx[k] += 1
        distinct = len(by_idx)
        nonneg_starts = sum(starts_by_idx.values())
        gap = nonneg_starts - distinct
        extra = sum(c - 1 for c in starts_by_idx.values() if c > 1)
        if gap == 0:
            no_repeat += 1
        else:
            with_repeat += 1
        if gap == extra:
            gap_explained += 1
        else:
            gap_unexplained += 1
        syl_per_song.append(distinct)
        for k, notes in specials.items():
            special_vals[k] += 1
            for _, pitch in notes:
                special_pitch[(k, pitch)] += 1
        lyrics = song.find("Lyrics")
        for v in (lyrics.findall("Verse") if lyrics is not None else []):
            for run in DIGITRUN.findall(v.attrib.get("Heb", "")):
                digit_runs[run] += 1
                if len(run) % 2 == 0:
                    for i in range(0, len(run), 2):
                        pair_counter[run[i:i+2]] += 1
                else:
                    odd_runs[run] += 1

    print("prayers analyzed: %d" % n)
    print("\n== syllable inventory vs. sung realizations ==")
    print("  distinct Lyr_Idx>=0 is the syllable inventory; Syl_Start=TRUE counts sung realizations.")
    print("  songs with no repeats (gap==0): %d   songs with repeats (gap>0): %d" % (no_repeat, with_repeat))
    print("  gap fully explained by repeated Lyr_Idx (gap == extra Syl_Start): %d   NOT explained: %d"
          % (gap_explained, gap_unexplained))
    print("  => distinct Lyr_Idx is the robust syllable count; Syl_Start over-counts by refrain/repeats.")
    print("  syllables/song: min=%d max=%d total=%d"
          % (min(syl_per_song), max(syl_per_song), sum(syl_per_song)))
    if weird_dur or weird_pitch:
        print("\n== raw token anomalies (do NOT normalize silently) ==")
        print("  non-alphabet Dur values:", dict(weird_dur.most_common(8)))
        print("  quote-literal tokens (Dur,Pitch):", dict(weird_pitch.most_common(8)))

    print("\n== special Lyr_Idx (<0): songs containing each ==")
    for k, c in special_vals.most_common():
        print("  Lyr_Idx %-4d in %d songs" % (k, c))
    print("  their Pitch tokens (top):")
    for (k, pitch), c in special_pitch.most_common(8):
        print("    Lyr_Idx %-4d Pitch=%-4r  %d" % (k, pitch, c))

    print("\n== digit-run inventory in Heb (as-is maximal runs; top 30) ==")
    for run, c in digit_runs.most_common(30):
        tag = ""
        if len(run) == 2:
            tag = "  <- KNOWN %s" % KNOWN_TROPES[run] if run in KNOWN_TROPES else "  (unknown 2-digit)"
        print("  %-8s %8d%s" % (run, c, tag))
    print("  distinct runs: %d   odd-length runs: %d" % (len(digit_runs), len(odd_runs)))

    print("\n== 2-digit chunks (even runs split into pairs; top 30) ==")
    known = sum(c for k, c in pair_counter.items() if k in KNOWN_TROPES)
    unknown = sum(c for k, c in pair_counter.items() if k not in KNOWN_TROPES)
    print("  total pair-chunks: known-trope=%d  other=%d" % (known, unknown))
    for pair, c in pair_counter.most_common(30):
        tag = KNOWN_TROPES.get(pair, "")
        print("  %s %10d  %s" % (pair, c, tag))


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    mode = sys.argv[1]
    if mode == "align" and len(sys.argv) == 3:
        cmd_align(sys.argv[2])
    elif mode == "stats":
        cmd_stats(sys.argv[2] if len(sys.argv) > 2 else "data/prayers")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
