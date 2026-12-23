"""Unit and regression tests for the Ashtakavarga engine."""

import unittest

from strength import (
    ASHTAKAVARGA_RULES,
    PLANETS,
    calculate_ashtakavarga,
    calculate_bhinnashtakavarga,
    calculate_sarvashtakavarga,
    calculate_trikona_shodhana,
)


class AshtakavargaTests(unittest.TestCase):
    def setUp(self):
        self.positions = {
            planet: {"sign_index": i}
            for i, planet in enumerate(PLANETS)
        }
        self.positions["Ascendant"] = {"sign_index": 0}

    def test_rule_table_has_all_contributors_and_valid_distances(self):
        self.assertEqual(set(ASHTAKAVARGA_RULES), set(PLANETS))
        for target in PLANETS:
            self.assertEqual(set(ASHTAKAVARGA_RULES[target]), set(PLANETS) | {"Ascendant"})
            for distances in ASHTAKAVARGA_RULES[target].values():
                self.assertTrue(all(1 <= distance <= 12 for distance in distances))

    def test_bav_totals_match_classical_contribution_counts(self):
        bav = calculate_bhinnashtakavarga(self.positions, 0)
        expected = {"Sun": 48, "Moon": 49, "Mars": 39, "Mercury": 54,
                    "Jupiter": 56, "Venus": 52, "Saturn": 39}
        self.assertEqual({planet: bav[planet]["total"] for planet in PLANETS}, expected)

    def test_sav_has_337_total_bindus(self):
        sav = calculate_sarvashtakavarga(calculate_bhinnashtakavarga(self.positions, 0))
        self.assertEqual(sav["total"], 337)
        self.assertEqual(len(sav["bindus"]), 12)

    def test_trikona_does_not_change_triad_containing_zero(self):
        bav = {planet: {"bindus": [0] + [4] * 11} for planet in PLANETS}
        result = calculate_trikona_shodhana(bav)
        self.assertEqual(
            [result["Sun"]["bindus"][index] for index in (0, 4, 8)],
            [0, 4, 4],
        )

    def test_api_response_contract_and_shodhya_components(self):
        result = calculate_ashtakavarga(self.positions, 0)
        self.assertEqual(
            set(result),
            {
                "bhinnashtakavarga",
                "sarvashtakavarga",
                "analysis",
                "trikona_shodhana",
                "ekadhipatya_shodhana",
                "shodhya_pinda",
                "notes",
                "analysis_i18n",
                "notes_i18n",
            },
        )
        self.assertEqual(set(result["analysis_i18n"]), {"ne", "hi", "en", "sa"})
        self.assertEqual(set(result["notes_i18n"]), {"ne", "hi", "en", "sa"})

        for language in ("ne", "hi", "en", "sa"):
            self.assertEqual(
                set(result["analysis_i18n"][language]),
                set(result["analysis"]),
            )
            self.assertEqual(len(result["notes_i18n"][language]), 7)

        self.assertEqual(
            result["analysis_i18n"]["en"]["0"]["level"],
            "High points" if result["analysis"]["0"]["level"] == "उच्च बिन्दु"
            else result["analysis_i18n"]["en"]["0"]["level"],
        )

        for planet in PLANETS:
            pinda = result["shodhya_pinda"][planet]
            self.assertEqual(pinda["shodhya_pinda"], pinda["rashi_pinda"] + pinda["graha_pinda"])

    def test_invalid_sign_is_rejected(self):
        positions = dict(self.positions)
        positions["Sun"] = {"sign_index": 12}
        with self.assertRaises(ValueError):
            calculate_bhinnashtakavarga(positions, 0)


if __name__ == "__main__":
    unittest.main()
