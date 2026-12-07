"""Check the deployed detection response from a saved JSON file."""

import base64
import binascii
import json
import math
import sys
from io import BytesIO
from pathlib import Path

from PIL.PngImagePlugin import PngImageFile


def valid_box(box):
    def number(value):
        return type(value) in (int, float) and math.isfinite(value)

    if not isinstance(box, list) or len(box) != 4 or not all(map(number, box)):
        return False
    x, y, w, h = box
    return 0 <= x and 0 <= y and 0 < w and 0 < h and x + w <= 1.0001 and y + h <= 1.0001


def validate(body):
    if not isinstance(body, dict):
        raise ValueError("Expected a JSON object")
    zones, items, shelves = (body.get(key) for key in ("zones", "items", "shelves"))
    if not all(isinstance(field, list) for field in (zones, items, shelves)):
        raise ValueError("Expected zones, items, and shelves arrays")
    if not zones or not all(isinstance(zone, str) and zone for zone in zones):
        raise ValueError("Expected nonempty zone names")
    for record in items + shelves:
        if not isinstance(record, dict) or not valid_box(record.get("box")):
            raise ValueError("Invalid normalized box")
        confidence = record.get("confidence")
        if type(confidence) not in (int, float) or not 0 <= confidence <= 1:
            raise ValueError("Invalid confidence")
    for item in items:
        label = item.get("class")
        if not isinstance(label, str) or not label or item.get("zone") not in zones:
            raise ValueError("Invalid item class or zone")
        try:
            with PngImageFile(BytesIO(base64.b64decode(item["cutout"], validate=True))) as image:
                if not 0 < max(image.size) <= 256:
                    raise ValueError("Expected a PNG with a long edge of at most 256 pixels")
                image.load()
        except (KeyError, TypeError, ValueError, OSError, SyntaxError, binascii.Error) as exc:
            raise ValueError("Invalid cutout") from exc
    return {"items": len(items), "shelves": len(shelves)}


if __name__ == "__main__":
    print(json.dumps(validate(json.loads(Path(sys.argv[1]).read_text()))))
