import base64
from io import BytesIO

import unittest
from PIL import Image

from scripts.smoke_detect import validate


class SmokeResponseTests(unittest.TestCase):
    def test_validate_checks_cutout_and_shelf_contract(self):
        image = BytesIO()
        Image.new("RGBA", (8, 8), (0, 0, 0, 127)).save(image, format="PNG")
        item = {
            "class": "bottle", "zone": "Toiletries", "confidence": 0.9,
            "box": [0.1, 0.2, 0.2, 0.3],
            "cutout": base64.b64encode(image.getvalue()).decode(),
        }
        body = {"zones": ["Toiletries"], "items": [item], "shelves": []}
        assert validate(body) == {"items": 1, "shelves": 0}
        item["cutout"] = base64.b64encode(b"this is not a PNG").decode()
        with self.assertRaisesRegex(ValueError, "cutout"):
            validate(body)
