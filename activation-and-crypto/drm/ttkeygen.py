#!/usr/bin/env python3
"""
TropeTrainer 6 activation-code generator (for the lawful owner's own serials).

Legitimacy: the owner has original, serial-bearing copies; Kinnor Software is defunct and its
activation server (kinnor.com) is gone, so no new codes can ever be issued. This reproduces, locally,
the code the dead server would have returned, so an owned copy can be used again. Not for distribution.

Algorithm (recovered by live + static RE; see KEYGEN.md and REACTIVATION-LOG.md in this directory):

    material = UCase(trim(prefix)) + ":" + UCase(trim(serial)) + ":" + trim(name) + "V6"
               (trim = strip surrounding whitespace AND remove any CR/LF)
    digest   = MD5(material)                      # the plain one-shot MD5 in Crypto.dll
    ten      = UCase(hex(digest))[:10]            # first 10 uppercase hex chars
    code     = f"{prefix}-{ten[0:4]}-{ten[4:8]}-{ten[8:10]}"   # e.g. 84-A7A0-1E89-7C

Notes:
- `prefix` is NOT free: the response handler tests the leading nibble and maps the prefix to a product
  EDITION (from static RE: 84 = Standard; the 80/81/82/86/88/8A/8C/8E family selects
  Lite/Single/Megillah/Deluxe/...). Use the prefix for the edition you own; the default "84" (Standard)
  matches the owner's boxed "Trope Trainer Standard". In `material` the prefix is upper-cased; in the
  final code the original prefix text is used verbatim.
- Verification scope: confirmed end-to-end on Windows build 6.0.422 under Wine with an ASCII name.
  Non-ASCII names, editions/prefixes other than "84", and v5/other builds (which may use a suffix
  other than "V6") are NOT yet tested.
- `name` is the registration name; it is part of the binding and may be any name the owner chooses.
  It is NOT upper-cased, only trimmed.
- `serial` is the owner's real serial (upper-cased in the material).
"""
import argparse
import hashlib


def _clean(s: str) -> str:
    # Match the client normalizer's order: Trim first, then remove CR/LF.
    return s.strip().replace("\r", "").replace("\n", "")


def split_name(name: str):
    """Split a full name the way the activation server must transmit it (field1|field2):
    first token, then the rest joined by single spaces. Whitespace runs are collapsed."""
    toks = _clean(name).split()
    first = toks[0] if toks else ""
    last = " ".join(toks[1:])
    return first, last


def canonical_name(name: str) -> str:
    """The exact name string the client hashes: Trim(field1) + ' ' + Trim(field2), trimmed.
    Equivalent to collapsing whitespace to single spaces. The keygen and the server MUST agree
    on this, or the verifier recomputes a different code."""
    first, last = split_name(name)
    return (first + " " + last).strip()


# Version suffix appended to the hashed material. v6 appends the literal "V6"; v5 appends nothing
# (confirmed by static RE of TropeTrainer5.exe — same MD5 shape, no suffix). v5 is NOT yet live-tested.
SUFFIX = {"v6": "V6", "v5": ""}


def activation_code(serial: str, name: str, prefix: str = "84", version: str = "v6") -> str:
    material = _clean(prefix).upper() + ":" + _clean(serial).upper() + ":" + canonical_name(name) + SUFFIX[version]
    ten = hashlib.md5(material.encode("utf-8")).hexdigest().upper()[:10]
    return f"{prefix}-{ten[0:4]}-{ten[4:8]}-{ten[8:10]}"


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate a TropeTrainer 6 activation code for your own serial.")
    ap.add_argument("--serial", required=True, help="your serial, e.g. a101-34f6-2d52")
    ap.add_argument("--name", required=True, help="registration name, e.g. 'Jane Doe'")
    ap.add_argument("--prefix", default="84",
                    help="edition prefix (84=Standard; 80=Lite 81=Single 82=Megillah 86=Deluxe "
                         "88=Tehillim 8A/8C/8E=combos). See RESPONSE-FIELDS.md.")
    ap.add_argument("--version", choices=["v6", "v5"], default="v6",
                    help="v6 (default) appends 'V6' to the hash; v5 appends nothing (static-derived, "
                         "NOT yet live-tested; v5 editions are 80-86, no Tehillim).")
    ap.add_argument("--show-material", action="store_true", help="also print the hashed material")
    args = ap.parse_args()
    code = activation_code(args.serial, args.name, args.prefix, args.version)
    if args.show_material:
        material = (_clean(args.prefix).upper() + ":" + _clean(args.serial).upper() + ":"
                    + canonical_name(args.name) + SUFFIX[args.version])
        print("material:", material)
        print("md5     :", hashlib.md5(material.encode()).hexdigest().upper())
    print("code    :", code)


if __name__ == "__main__":
    main()
