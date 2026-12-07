import unittest

from train.check_model_classes import class_difference, expected_classes


class CheckpointVocabularyTests(unittest.TestCase):
    def test_detects_missing_classes_in_current_release(self):
        expected = expected_classes()
        names = dict(enumerate(sorted(expected - {"battery", "shelf"})))
        self.assertEqual(class_difference(names, expected), (["battery", "shelf"], []))

    def test_reports_extra_labels_and_accepts_matching_vocab(self):
        self.assertEqual(class_difference(["shelf", "unknown"], {"shelf"}), ([], ["unknown"]))
        self.assertEqual(class_difference(["bottle", "shelf"], {"shelf", "bottle"}), ([], []))
