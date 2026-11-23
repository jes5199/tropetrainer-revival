#!/usr/bin/env python3
"""Inventory original TropeTrainer XML without normalizing attribute spelling.

Usage: python3 tools/inventory-trope-xml.py /path/to/Encodings > inventory.json
This describes observed data; it does not implement the app's XML semantics.
"""
import collections
import hashlib
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET


def inventory(directory):
    result = {}
    for name in ("tropedef.xml", "tropedef megillot.xml",
                 "tropedef Tehillim.xml", "tropenames3.xml"):
        raw = (directory / name).read_bytes()
        info = {"sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)}
        try:
            root = ET.fromstring(raw)
        except ET.ParseError as error:
            if name not in ("tropedef megillot.xml", "tropedef Tehillim.xml"):
                raise
            info["parse_error"] = str(error)
            info["parse_mode"] = "synthetic root around original fragment for inventory only"
            root = ET.fromstring(b"<FRAGMENT>" + raw + b"</FRAGMENT>")
        tags = {}
        for node in root.iter():
            if node.tag == "FRAGMENT":
                continue
            tag = tags.setdefault(node.tag, {"count": 0, "attributes": {}})
            tag["count"] += 1
            for key, value in node.attrib.items():
                tag["attributes"].setdefault(key, collections.Counter())[value] += 1
        info["tags"] = tags
        info["styles"] = [node.attrib for node in root.findall("TROPEDEF")]
        result[name] = info
    return result


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    print(json.dumps(inventory(Path(sys.argv[1])), indent=2, ensure_ascii=False))
