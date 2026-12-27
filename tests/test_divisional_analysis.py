import unittest

from app import build_vargas, SUPPORTED_VARGA_DIVISIONS
from divisional_analysis import build_varga_analysis


class DivisionalAnalysisTests(unittest.TestCase):
    def setUp(self):
        self.positions = {
            "Sun": {"longitude": 10.0},
            "Moon": {"longitude": 45.0},
            "Mars": {"longitude": 75.0},
            "Mercury": {"longitude": 100.0},
            "Jupiter": {"longitude": 130.0},
            "Venus": {"longitude": 160.0},
            "Saturn": {"longitude": 190.0},
            "Rahu": {"longitude": 220.0},
            "Ketu": {"longitude": 40.0},
        }
        self.vargas = build_vargas(
            self.positions,
            ascendant_longitude=75.0,
        )
        self.analysis = build_varga_analysis(self.vargas)

    def test_returns_all_sixty_divisions(self):
        self.assertEqual(len(self.analysis), 60)
        self.assertIn("D1", self.analysis)
        self.assertIn("D60", self.analysis)

    def test_only_explicitly_supported_charts_are_available(self):
        for number in range(1, 61):
            division = f"D{number}"
            result = self.analysis[division]
            with self.subTest(division=division):
                self.assertEqual(
                    result["available"],
                    number in SUPPORTED_VARGA_DIVISIONS,
                )
                if number in SUPPORTED_VARGA_DIVISIONS:
                    self.assertEqual(len(result["houses"]), 12)
                    self.assertEqual(
                        [item["house"] for item in result["houses"]],
                        list(range(1, 13)),
                    )
                else:
                    self.assertEqual(result["houses"], [])

    def test_house_lord_and_sign_are_valid(self):
        for result in self.analysis.values():
            for house in result["houses"]:
                self.assertIn(house["sign"], (
                    "मेष", "वृष", "मिथुन", "कर्कट", "सिंह", "कन्या",
                    "तुला", "वृश्चिक", "धनु", "मकर", "कुम्भ", "मीन",
                ))
                self.assertIn(house["lord"], (
                    "Sun", "Moon", "Mars", "Mercury",
                    "Jupiter", "Venus", "Saturn",
                ))

    def test_same_sign_planets_are_reported_as_sign_based_conjunction(self):
        chart = {
            "Ascendant": {"sign_index": 0},
            "Sun": {"sign_index": 1},
            "Moon": {"sign_index": 1},
        }
        result = build_varga_analysis({"D1": chart})["D1"]
        second_house = result["houses"][1]
        self.assertEqual(len(second_house["conjunctions"]), 1)
        self.assertIn("अंश उपलब्ध नभएकाले", second_house["conjunctions"][0]["limitation"])

    def test_planet_reports_dispositor_and_relationship(self):
        chart = {
            "Ascendant": {"sign_index": 0},
            "Sun": {"sign_index": 1},
            "Venus": {"sign_index": 2},
        }
        result = build_varga_analysis({"D1": chart})["D1"]
        sun = next(
            item for item in result["planet_analysis"]
            if item["planet"] == "Sun"
        )

        self.assertTrue(sun["dispositor"]["available"])
        self.assertEqual(sun["dispositor"]["planet"], "Venus")
        self.assertEqual(
            sun["dispositor"]["relationship"]["natural"],
            "enemy",
        )
        self.assertEqual(
            sun["dispositor"]["relationship"]["temporary"],
            "friend",
        )
        self.assertEqual(
            sun["dispositor"]["relationship"]["compound"],
            "neutral",
        )

    def test_dispositor_unavailable_when_sign_lord_is_absent(self):
        chart = {
            "Ascendant": {"sign_index": 0},
            "Sun": {"sign_index": 1},
        }
        result = build_varga_analysis({"D1": chart})["D1"]
        sun = next(
            item for item in result["planet_analysis"]
            if item["planet"] == "Sun"
        )

        self.assertFalse(sun["dispositor"]["available"])
        self.assertEqual(sun["dispositor"]["planet"], "Venus")

    def test_nodes_are_excluded_from_bphs_verified_varga_aspects(self):
        result = build_varga_analysis({
            "D1": {
                "Ascendant": {"sign_index": 0},
                "Rahu": {"sign_index": 1},
                "Ketu": {"sign_index": 7},
                "Sun": {"sign_index": 4},
            }
        })["D1"]

        rahu = next(
            item for item in result["planet_analysis"]
            if item["planet"] == "Rahu"
        )
        ketu = next(
            item for item in result["planet_analysis"]
            if item["planet"] == "Ketu"
        )
        self.assertEqual(rahu["aspects_given"], [])
        self.assertEqual(ketu["aspects_given"], [])
        self.assertEqual(
            rahu["evidence"]["node_aspect_status"],
            "excluded_insufficient_verified_bphs_basis",
        )
        self.assertEqual(
            rahu["evidence"]["excluded_node_planets"],
            ["Rahu", "Ketu"],
        )

        # Classical planets retain their configured aspect rules.
        sun = next(
            item for item in result["planet_analysis"]
            if item["planet"] == "Sun"
        )
        self.assertTrue(sun["aspects_given"])

    def test_missing_ascendant_is_reported_unavailable(self):
        result = build_varga_analysis({"D1": {"Sun": {"sign_index": 1}}})
        self.assertFalse(result["D1"]["available"])
        self.assertEqual(result["D1"]["houses"], [])

    def test_does_not_mutate_source_vargas(self):
        before = repr(self.vargas)
        build_varga_analysis(self.vargas)
        self.assertEqual(repr(self.vargas), before)


if __name__ == "__main__":
    unittest.main()
