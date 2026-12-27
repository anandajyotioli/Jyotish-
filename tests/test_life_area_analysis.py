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
        self.assertEqual(last_area["rule_status"], "insufficient_evidence")

    def test_invalid_input_returns_unavailable(self):
        result = build_life_area_analysis(None)
        self.assertFalse(result["available"])
        self.assertEqual(result["areas"], [])

    def test_does_not_mutate_source(self):
        before = repr(self.bhava)
        build_life_area_analysis(self.bhava)
        self.assertEqual(repr(self.bhava), before)

    def test_no_unverified_rules_are_applied(self):
        result = build_life_area_analysis(self.bhava)
        self.assertEqual(
            result["rule_status"],
            "evidence_only_no_unverified_interpretation",
        )
        for area in result["areas"]:
            self.assertEqual(area["rule_status"], "no_verified_rule_applied")
            self.assertEqual(area["applied_rules"], [])

    def test_planet_and_aspect_are_reported_as_facts_not_fruit(self):
        chart = {"houses": [dict(self.bhava["houses"][0])]}
        house = chart["houses"][0]
        house["lord_state"] = {
            "available": True,
            "planet": "Mars",
            "house": 6,
            "sign": "मीन",
            "dignity": "नीच",
        }
        house["occupants"] = [{"planet": "Venus", "sign": "मेष"}]
        house["aspects"] = [{"planet": "Jupiter", "aspect_number": 7}]
        house["conjunctions"] = [{"planet_a": "Sun", "planet_b": "Venus"}]

        area = build_life_area_analysis(chart)["areas"][0]

        self.assertIn("मंगल", area["lord_analysis"]["text"])
        self.assertIn("शुक्र", area["occupant_analysis"][0]["interpretation"])
        self.assertIn("बृहस्पति", area["aspect_analysis"][0]["interpretation"])
        self.assertIn("सूर्य", area["conjunction_analysis"][0]["interpretation"])
        self.assertEqual(area["applied_rules"], [])
        self.assertIn("फलादेश", area["synthesis"])

    def test_all_areas_have_distinct_titles_and_house_numbers(self):
        result = build_life_area_analysis(self.bhava)
        self.assertEqual(len({a["title"] for a in result["areas"]}), 12)
        self.assertEqual(
            [a["houses"][0] for a in result["areas"]],
            list(range(1, 13)),
        )


    def test_preserves_degree_in_sign_for_lord_and_occupants(self):
        chart = {"houses": [dict(self.bhava["houses"][0])]}
        house = chart["houses"][0]
        house["lord_state"] = {
            "available": True,
            "planet": "Mars",
            "house": 6,
            "sign": "मीन",
            "degree_in_sign": 12.345,
        }
        house["occupants"] = [{
            "planet": "Venus",
            "sign": "मेष",
            "house": 1,
            "degree_in_sign": 23.456,
        }]

        area = build_life_area_analysis(chart)["areas"][0]

        self.assertEqual(
            area["lord_analysis"]["facts"]["degree_in_sign"], 12.345
        )
        self.assertEqual(
            area["occupant_analysis"][0]["facts"]["degree_in_sign"], 23.456
        )


if __name__ == "__main__":
    unittest.main()
