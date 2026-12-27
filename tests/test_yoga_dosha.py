import unittest

from yoga_dosha import (
    calculate_yogas_doshas,
    calculate_manglik,
    calculate_gajakesari,
    calculate_kaal_sarp,
    calculate_pitru_dosha,
)


def chart():
    # Complete, internally valid sample chart facts. This is a software
    # fixture, not an astrological reference chart.
    return {
        "Sun": {"longitude": 10.0, "sign_index": 0, "house": 1},
        "Moon": {"longitude": 40.0, "sign_index": 1, "house": 2},
        "Mars": {"longitude": 70.0, "sign_index": 2, "house": 3},
        "Mercury": {"longitude": 100.0, "sign_index": 3, "house": 4},
        "Jupiter": {"longitude": 130.0, "sign_index": 4, "house": 5},
        "Venus": {"longitude": 160.0, "sign_index": 5, "house": 6},
        "Saturn": {"longitude": 190.0, "sign_index": 6, "house": 7},
        "Rahu": {"longitude": 220.0, "sign_index": 7, "house": 8},
        "Ketu": {"longitude": 40.0, "sign_index": 1, "house": 2},
    }


class YogaDoshaValidationTests(unittest.TestCase):
    def test_all_outputs_are_explicitly_preliminary_not_verified(self):
        result = calculate_yogas_doshas(chart())
        self.assertEqual(set(result), {
            "manglik_dosha", "gajakesari_yoga",
            "kaal_sarp_dosha", "pitru_dosha",
        })
        for item in result.values():
            with self.subTest(item=item):
                self.assertEqual(item["status"], "preliminary")
                self.assertEqual(item["evidence_level"], "positional_indicator")
                self.assertFalse(item["verified"])
                self.assertIsNone(item["is_present"])
                self.assertIsInstance(item["base_condition_met"], bool)
                self.assertTrue(item["limitation"])

    def test_manglik_requires_all_three_reference_positions(self):
        positions = chart()
        del positions["Moon"]
        result = calculate_manglik(positions)
        self.assertEqual(result["status"], "unavailable")
        self.assertIsNone(result["base_condition_met"])
        self.assertIsNone(result["is_present"])

    def test_gajakesari_reports_base_condition_without_claiming_yoga(self):
        positions = chart()
        positions["Jupiter"]["sign_index"] = 4  # 4th from Moon
        result = calculate_gajakesari(positions)
        self.assertTrue(result["base_condition_met"])
        self.assertIsNone(result["is_present"])
        self.assertFalse(result["verified"])

    def test_kaal_sarp_rejects_out_of_range_longitudes(self):
        positions = chart()
        positions["Rahu"]["longitude"] = 721.0
        result = calculate_kaal_sarp(positions)
        self.assertEqual(result["status"], "unavailable")

    def test_kaal_sarp_rejects_boolean_longitudes(self):
        positions = chart()
        positions["Rahu"]["longitude"] = True
        result = calculate_kaal_sarp(positions)
        self.assertEqual(result["status"], "unavailable")

    def test_pitru_indicator_does_not_claim_final_dosha(self):
        positions = chart()
        positions["Sun"]["sign_index"] = positions["Rahu"]["sign_index"]
        result = calculate_pitru_dosha(positions)
        self.assertTrue(result["base_condition_met"])
        self.assertIsNone(result["is_present"])
        self.assertFalse(result["verified"])

    def test_fractional_sign_and_house_indices_are_rejected(self):
        positions = chart()
        positions["Mars"]["sign_index"] = 2.5
        positions["Mars"]["house"] = 3.5
        result = calculate_manglik(positions)
        self.assertEqual(result["status"], "unavailable")

    def test_non_dictionary_input_is_rejected(self):
        with self.assertRaises(TypeError):
            calculate_yogas_doshas([])


    def test_individual_calculators_fail_closed_for_non_dictionary_input(self):
        calculators = (
            calculate_manglik,
            calculate_gajakesari,
            calculate_kaal_sarp,
            calculate_pitru_dosha,
        )
        for calculator in calculators:
            with self.subTest(calculator=calculator.__name__):
                result = calculator([])
                self.assertEqual(result["status"], "unavailable")
                self.assertIsNone(result["is_present"])
                self.assertFalse(result["verified"])


if __name__ == "__main__":
    unittest.main()
