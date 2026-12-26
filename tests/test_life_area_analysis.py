import unittest

from life_area_analysis import build_life_area_analysis


class LifeAreaAnalysisTests(unittest.TestCase):
    def setUp(self):
        self.bhava = {
            "available": True,
            "houses": [
                {
                    "house": number,
                    "sign": "मेष",
                    "lord": "Mars",
                    "lord_np": "मंगल",
                    "lord_state": {"available": True},
                    "is_empty": number != 1,
                    "occupants": ["Sun"] if number == 1 else [],
                    "aspects": [],
                    "conjunctions": [],
                }
                for number in range(1, 13)
            ],
        }

    def test_returns_all_twelve_life_areas(self):
        result = build_life_area_analysis(self.bhava)
        self.assertTrue(result["available"])
        self.assertEqual(len(result["areas"]), 12)

    def test_each_area_contains_its_house_evidence(self):
        result = build_life_area_analysis(self.bhava)
        for area in result["areas"]:
            with self.subTest(area=area["key"]):
                self.assertTrue(area["available"])
                self.assertEqual(len(area["evidence"]), 1)
                self.assertEqual(area["evidence"][0]["house"], area["houses"][0])

    def test_preserves_existing_house_facts(self):
        result = build_life_area_analysis(self.bhava)
        first = result["areas"][0]["evidence"][0]
        self.assertEqual(first["occupants"], ["Sun"])
        self.assertEqual(first["lord"], "Mars")

    def test_missing_house_is_disclosed(self):
        partial = {"houses": self.bhava["houses"][:-1]}
        result = build_life_area_analysis(partial)
        last_area = result["areas"][-1]
        self.assertFalse(last_area["available"])
        self.assertEqual(last_area["evidence"], [])

    def test_invalid_input_returns_unavailable(self):
        result = build_life_area_analysis(None)
        self.assertFalse(result["available"])
        self.assertEqual(result["areas"], [])

    def test_does_not_mutate_source(self):
        before = repr(self.bhava)
        build_life_area_analysis(self.bhava)
        self.assertEqual(repr(self.bhava), before)


    def test_all_twelve_life_area_readings_are_differentiated(self):
        result = build_life_area_analysis(self.bhava)
        readings = [area["synthesis"] for area in result["areas"]]
        self.assertEqual(len(readings), 12)
        self.assertEqual(len(set(readings)), 12)

    def test_synthesis_includes_lord_occupant_aspect_and_conjunction(self):
        chart = {"available": True, "houses": [dict(self.bhava["houses"][0])]}
        house = chart["houses"][0]
        house["lord_state"] = {
            "available": True,
            "planet": "Mars",
            "house": 6,
            "sign": "मीन",
            "dignity": "नीच",
        }
        house["occupants"] = [{
            "planet": "Venus",
            "planet_np": "शुक्र",
            "sign": "मेष",
            "dignity": "अन्य",
        }]
        house["aspects"] = [{
            "planet": "Jupiter",
            "planet_np": "बृहस्पति",
            "aspect_number": 7,
        }]
        house["conjunctions"] = [{
            "planet_a": "Sun",
            "planet_b": "Venus",
        }]

        result = build_life_area_analysis(chart)
        area = result["areas"][0]

        self.assertIn("मंगल", area["lord_analysis"]["text"])
        self.assertIn("शुक्र", area["occupant_analysis"][0]["interpretation"])
        self.assertIn("बृहस्पति", area["aspect_analysis"][0]["interpretation"])
        self.assertIn("सूर्य", area["conjunction_analysis"][0]["interpretation"])
        self.assertIn("शुक्र", area["conjunction_analysis"][0]["interpretation"])
        self.assertIn("बृहस्पति", area["synthesis"])
        self.assertIn("शुक्र", area["synthesis"])
        self.assertIn("युति", area["synthesis"])

if __name__ == "__main__":
    unittest.main()
