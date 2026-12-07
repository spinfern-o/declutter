import unittest

from train.evaluate_detections import evaluate


def record(label, box):
    return {"class": label, "box": box}


class DetectionEvaluationTests(unittest.TestCase):
    def test_matches_by_location_and_reports_labels_and_duplicates(self):
        bottle = record("bottle", [0.1, 0.1, 0.2, 0.2])
        truth = {"photo": [bottle, record("pen", [0.6, 0.6, 0.1, 0.1])]}
        predictions = {
            "photo": [
                record("other", bottle["box"]),
                record("bottle", [0.11, 0.11, 0.2, 0.2]),
                record("book", [0.8, 0.2, 0.1, 0.1]),
            ],
        }
        score = evaluate(truth, predictions)["items"]
        self.assertEqual(score, {
            "expected": 2, "correct": 0, "misclassified": 1,
            "missed": 1, "duplicates": 1, "unmatched": 1,
        })

    def test_shelves_and_items_do_not_compete_for_matches(self):
        box = [0.1, 0.1, 0.4, 0.4]
        truth = {"photo": [record("shelf", box), record("bottle", box)]}
        scores = evaluate(truth, {"photo": [record("bottle", box)]})
        self.assertEqual(scores["items"]["correct"], 1)
        self.assertEqual(scores["shelves"]["correct"], 0)
        self.assertEqual(scores["shelves"]["missed"], 1)

    def test_requires_predictions_for_each_evaluation_photo(self):
        with self.assertRaisesRegex(ValueError, "photo IDs"):
            evaluate({"photo": []}, {})
