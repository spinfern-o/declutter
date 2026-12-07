import unittest

from detect import split


class DetectionSplitTests(unittest.TestCase):
    def test_split_removes_duplicate_generic_specific_pair(self):
        zone_of = {"other": "Misc", "bottle": "Toiletries"}
        glass = ("other", 0.816, None, (2484, 1123, 3547, 2960))
        duplicate = ("bottle", 0.320, None, (2468, 1123, 3532, 2981))
        nearby = ("bottle", 0.7, None, (3520, 1130, 3840, 2900))
        assert split([glass, duplicate, nearby], zone_of)[0] == [glass, nearby]


    def test_split_keeps_nested_objects_when_iou_is_low(self):
        zone_of = {"other": "Misc", "bottle": "Toiletries"}
        tray = ("other", 0.9, None, (0, 0, 100, 100))
        bottle = ("bottle", 0.8, None, (10, 10, 30, 30))
        assert split([tray, bottle], zone_of)[0] == [tray, bottle]


    def test_split_keeps_best_candidate_even_when_it_arrives_second(self):
        zone_of = {"other": "Misc", "bottle": "Toiletries", "shelf": "Structure"}
        generic = ("other", 0.6, None, (0, 0, 50, 50))
        bottle = ("bottle", 0.9, None, (0, 0, 50, 50))
        shelf = ("shelf", 0.7, None, (0, 0, 100, 55))
        assert split([generic, bottle, shelf], zone_of) == ([bottle], [shelf])
