"""Tests for the complete twelve-house fact analysis."""

import unittest

from bhava_analysis import build_bhava_analysis


class BhavaAnalysisTests(unittest.TestCase):
    def setUp(self):
        self.positions = {
            "Sun": {"sign_index": 0, "sign": "मेष", "house": 1, "dignity": "उच्च"},
            "Moon": {"sign_index": 1, "sign": "वृष", "house": 2, "dignity": "उच्च"},
            "Mars": {"sign_index": 2, "sign": "मिथुन", "house": 3, "dignity": "अन्य"},
            "Mercury": {"sign_index": 3, "sign": "कर्कट", "house": 4, "dignity": "अन्य"},
            "Jupiter": {"sign_index": 4, "sign": "सिंह", "house": 5, "dignity": "अन्य"},
            "Venus": {"sign_index": 5, "sign": "कन्या", "house": 6, "dignity": "नीच"},
            "Saturn": {"sign_index": 6, "sign": "तुला", "house": 7, "dignity": "उच्च"},
            "Rahu": {"sign_index": 7, "sign": "वृश्चिक", "house": 8, "dignity": "तटस्थ"},
            "Ketu": {"sign_index": 1, "sign": "वृष", "house": 2, "dignity": "तटस्थ"},
        }

    def test_returns_all_twelve_houses_including_empty(self):
        result = build_bhava_analysis(self.positions, 0)
        self.assertEqual(len(result["houses"]), 12)
        self.assertEqual([item["house"] for item in result["houses"]], list(range(1, 13)))
        self.assertTrue(any(item["is_empty"] for item in result["houses"]))
        self.assertTrue(all("lord_state" in item for item in result["houses"]))

    def test_occupants_and_lord_facts_are_attached(self):
        result = build_bhava_analysis(self.positions, 0)
        first = result["houses"][0]
        self.assertEqual(first["sign"], "मेष")
        self.assertEqual(first["lord"], "Mars")
        self.assertEqual([p["planet"] for p in first["occupants"]], ["Sun"])
        self.assertEqual(first["lord_state"]["house"], 3)

    def test_whole_sign_house_is_derived_from_sign_not_stale_input_label(self):
        positions = {
            "Mars": {"sign_index": 2, "sign": "मिथुन", "house": 12},
        }
        result = build_bhava_analysis(positions, 0)
        third = result["houses"][2]
        self.assertEqual(third["occupants"][0]["planet"], "Mars")
        self.assertEqual(third["occupants"][0]["house"], 3)

    def test_boolean_sign_index_is_not_treated_as_sign_one(self):
        result = build_bhava_analysis(
            {"Sun": {"sign_index": True, "sign": "वृष", "house": 2}},
            0,
        )
        self.assertTrue(all(not house["occupants"] for house in result["houses"]))

    def test_malformed_conjunction_and_varga_inputs_do_not_crash(self):
        result = build_bhava_analysis(
            self.positions,
            0,
            conjunction_data={"items": ["not-a-conjunction"]},
            vargas=[],
        )
        self.assertEqual(len(result["houses"]), 12)

    def test_unhashable_conjunction_planets_are_ignored(self):
        result = build_bhava_analysis(
            self.positions,
            0,
            conjunction_data={
                "items": [
                    {"planet_a": ["Sun"], "planet_b": "Moon"},
                    {"planet_a": "Sun", "planet_b": "Moon"},
                ]
            },
        )
        first = result["houses"][0]
        self.assertEqual(first["conjunctions"], [])

    def test_malformed_nested_varga_records_are_ignored(self):
        result = build_bhava_analysis(
            self.positions,
            0,
            vargas={
                "D1": {
                    "Ascendant": ["invalid"],
                    "Mars": "invalid",
                },
                "D9": ["invalid chart"],
            },
        )
        self.assertEqual(len(result["houses"]), 12)
        self.assertTrue(all(
            item["status"] == "उपलब्ध छैन वा गणना गरिएको छैन"
            for house in result["houses"]
            for item in house["related_vargas"]
            if item["division"] in ("D1", "D9")
        ))

    def test_empty_house_is_not_reported_as_fruitless(self):
        result = build_bhava_analysis(self.positions, 0)
        empty = next(item for item in result["houses"] if item["is_empty"])
        self.assertIn("निष्फल होइन", empty["interpretation"])

    def test_includes_aspects_karakas_and_explicit_unavailable_factors(self):
        result = build_bhava_analysis(self.positions, 0)
        self.assertTrue(result["houses"][0]["natural_karakas"])
        self.assertIn("shadbala", result["houses"][0]["calculation_status"])
        self.assertEqual(
            result["houses"][0]["calculation_status"]["dasha_timing"],
            "यो विवरण गणना गरिएको छैन",
        )


    def test_ascendant_sign_index_requires_strict_integer(self):
        for invalid in (True, False, 1.0, "1", -1, 12):
            with self.subTest(value=invalid):
                with self.assertRaises(ValueError):
                    build_bhava_analysis({}, invalid)


if __name__ == "__main__":
    unittest.main()
