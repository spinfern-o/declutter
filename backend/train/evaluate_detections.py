"""Compare hand-labeled boxes with saved /detect responses on the same photos."""

import argparse
import json
from pathlib import Path

from detect import _box_iou

MATCH_IOU = 0.50
COUNT_FIELDS = ("expected", "correct", "misclassified", "missed", "duplicates", "unmatched")


def _corners(box):
    x, y, width, height = box
    return x, y, x + width, y + height


def _score_photo(truth, predictions):
    overlaps = []
    for i, expected in enumerate(truth):
        for j, predicted in enumerate(predictions):
            overlap = _box_iou(_corners(expected["box"]), _corners(predicted["box"]))
            if overlap >= MATCH_IOU:
                overlaps.append((overlap, i, j))

    matched_truth = set()
    matched_predictions = set()
    correct = 0
    for _, i, j in sorted(overlaps, key=lambda pair: -pair[0]):
        if i in matched_truth or j in matched_predictions:
            continue
        matched_truth.add(i)
        matched_predictions.add(j)
        correct += truth[i]["class"] == predictions[j]["class"]

    duplicates = len({j for _, _, j in overlaps} - matched_predictions)
    return {
        "expected": len(truth),
        "correct": correct,
        "misclassified": len(matched_truth) - correct,
        "missed": len(truth) - len(matched_truth),
        "duplicates": duplicates,
        "unmatched": len(predictions) - len(matched_predictions) - duplicates,
    }


def evaluate(truth, predictions):
    """Match boxes by descending overlap within each photo and report class agreement."""
    if truth.keys() != predictions.keys():
        raise ValueError("Ground truth and predictions must have the same photo IDs")
    scores = {
        kind: dict.fromkeys(COUNT_FIELDS, 0)
        for kind in ("items", "shelves")
    }
    for photo_id in truth:
        for kind in scores:
            shelves = kind == "shelves"
            expected = [item for item in truth[photo_id] if (item["class"] == "shelf") == shelves]
            predicted = [
                item for item in predictions[photo_id] if (item["class"] == "shelf") == shelves
            ]
            for field, count in _score_photo(expected, predicted).items():
                scores[kind][field] += count
    return scores


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("truth", type=Path, help="JSON mapping photo IDs to labeled boxes")
    parser.add_argument("responses", type=Path, help="Directory of raw /detect JSON, named by photo ID")
    args = parser.parse_args()
    truth = json.loads(args.truth.read_text())
    predictions = {}
    for file in sorted(args.responses.glob("*.json")):
        response = json.loads(file.read_text())
        predictions[file.stem] = response["items"] + [
            {**shelf, "class": "shelf"} for shelf in response["shelves"]
        ]
    print(json.dumps(evaluate(truth, predictions), indent=2))


if __name__ == "__main__":
    main()
