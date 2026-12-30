# SPDX-License-Identifier: GPL-3.0-or-later
"""Inspect plates with Pillow. No output files, network calls or metadata values."""
import argparse
import json
import struct
import sys
import warnings
from pathlib import Path

from PIL import Image


ORDER = ("back", "mid", "shadow", "subject", "light", "front", "air")


def inspect_png(path):
    with path.open("rb") as stream:
        header = stream.read(26)
    if len(header) != 26 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("Invalid PNG header")
    w, h, bits, channels = struct.unpack(">IIBB", header[16:26])
    if bits not in (8, 16) or channels not in (2, 6):
        raise ValueError("Expected RGB or RGBA, 8/16 bits")
    with Image.open(path) as image:
        image.verify()
    with Image.open(path) as image:
        if getattr(image, "n_frames", 1) != 1:
            raise ValueError("Animated file")
        if image.getexif().get(274, 1) != 1:
            raise ValueError("Apply orientation before compositing")
        image.load()
        if image.mode == "RGBA":
            hist = image.getchannel("A").histogram()
            opaque = hist[255]
            empty = hist[0]
        else:
            if "transparency" in image.info:
                raise ValueError("Use explicit RGBA instead of a transparency key")
            opaque, empty = w*h, 0
        if empty == w*h:
            raise ValueError("All transparent")
        return {
            "size": [w, h], "bits": bits, "clear_px": empty,
            "partial_px": w*h - empty - opaque,
            "opaque_px": opaque, "metadata_review": bool(image.text or image.getexif()),
        }


def check(root):
    errors, notes, plates = [], [], {}
    manifest = root / "stack.json"
    expected = {}
    if manifest.is_file():
        try:
            expected = json.loads(manifest.read_text(encoding="utf-8"))
            if not isinstance(expected, dict) or not isinstance(expected.get("plates"), list):
                raise ValueError
            if "back.png" not in expected["plates"] or "size" not in expected:
                raise ValueError
            allowed = [k + ".png" for k in ORDER]
            if any(k not in allowed for k in expected["plates"]):
                raise ValueError
        except (OSError, ValueError):
            expected = {}
            errors.append("Invalid stack.json")
    else:
        notes.append("No manifest. Confirm the render finished and no optional plate is missing.")
    dims = expected.get("size")
    for key in ORDER:
        path = root / (key + ".png")
        if not path.is_file():
            if key in ("back", "subject") or path.name in expected.get("plates", []):
                errors.append(path.name + " missing")
            continue
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("error", Image.DecompressionBombWarning)
                item = inspect_png(path)
        except (ValueError, OSError, SyntaxError, Image.DecompressionBombError,
                Image.DecompressionBombWarning, struct.error) as exc:
            errors.append(path.name + " invalid: " + type(exc).__name__ +
                          ((" " + str(exc)) if type(exc) is ValueError else ""))
            continue
        plates[key] = item
        if dims is None:
            dims = item["size"]
        if item["size"] != dims:
            errors.append(path.name + " canvas mismatch")
        if key != "back" and item["clear_px"] + item["partial_px"] == 0:
            errors.append(path.name + " fully opaque, use a transparent plate")
        if key == "back" and item["clear_px"] + item["partial_px"]:
            notes.append("Check coverage of the background before moving upper layers.")
    if len({p["bits"] for p in plates.values()}) > 1:
        notes.append("Mixed depths. Photoshop assembly uses the depth of back.png.")
    return {"ok": not errors, "errors": errors, "notes": notes, "plates": plates}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    result = check(args.folder)
    print(json.dumps(result, indent=2))
    sys.exit(0 if result["ok"] else 1)
