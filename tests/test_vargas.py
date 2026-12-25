"""Regression tests for divisional chart boundaries and API chart content."""

import unittest

from app import build_vargas, varga_sign, SUPPORTED_VARGA_DIVISIONS


class VargaCalculationTests(unittest.TestCase):
    def test_supported_divisions_return_valid_sign_indexes(self):
        for division in SUPPORTED_VARGA_DIVISIONS:
            for longitude in (0, 29.999999, 30, 179.999999, 359.999999):
                with self.subTest(division=division, longitude=longitude):
                    self.assertIn(varga_sign(longitude, division), range(12))

    def test_rejects_non_integer_or_out_of_range_division(self):
        for division in (0, 61, 1.5, True):
            with self.subTest(division=division), self.assertRaises(ValueError):
                varga_sign(10, division)

    def test_unsupported_divisions_are_rejected(self):
        for division in set(range(1, 61)) - SUPPORTED_VARGA_DIVISIONS:
            with self.subTest(division=division), self.assertRaisesRegex(
                ValueError, "प्रमाणित गणना सूत्र"
            ):
                varga_sign(10, division)

    def test_rejects_non_finite_longitude(self):
        for longitude in (float("nan"), float("inf"), -float("inf")):
            with self.subTest(longitude=longitude), self.assertRaises(ValueError):
                varga_sign(longitude, 1)

    def test_key_classical_varga_rules(self):
        # D3: first, second and third decanate of Aries begin in Aries, Leo, Sagittarius.
        self.assertEqual([varga_sign(value, 3) for value in (0, 10, 20)], [0, 4, 8])
        # D9: Taurus (fixed sign) begins in Capricorn, its ninth sign.
        self.assertEqual(varga_sign(30, 9), 9)
        # D30 uses unequal Parashari divisions; Aries first segment is Aries.
        self.assertEqual(varga_sign(4.999, 30), 0)
        self.assertEqual(varga_sign(5, 30), 10)

    def test_d5_panchamsha_sequences(self):
        self.assertEqual(
            [varga_sign(i * 6, 5) for i in range(5)],
            [0, 10, 8, 2, 6],
        )
        self.assertEqual(
            [varga_sign(30 + i * 6, 5) for i in range(5)],
            [1, 5, 11, 9, 7],
        )

    def test_d6_shashthamsha_odd_even_starts(self):
        self.assertEqual(varga_sign(0, 6), 0)
        self.assertEqual(varga_sign(5, 6), 1)
        self.assertEqual(varga_sign(30, 6), 6)
        self.assertEqual(varga_sign(35, 6), 7)

    def test_d8_ashtamsha_modality_starts(self):
        self.assertEqual(varga_sign(0, 8), 0)
        self.assertEqual(varga_sign(30, 8), 8)
        self.assertEqual(varga_sign(60, 8), 4)

    def test_d11_rudramsha_reverse_start(self):
        self.assertEqual(varga_sign(0, 11), 0)
        self.assertEqual(varga_sign(30, 11), 11)
        self.assertEqual(varga_sign(60, 11), 10)
        self.assertEqual(varga_sign(30 + 30 / 11, 11), 0)

    def test_d60_shashtiamsha_counts_from_occupied_sign(self):
        self.assertEqual(varga_sign(0, 60), 0)
        self.assertEqual(varga_sign(0.5, 60), 1)
        self.assertEqual(varga_sign(1.0, 60), 2)
        self.assertEqual(varga_sign(30, 60), 1)
        self.assertEqual(varga_sign(30.5, 60), 2)
        self.assertEqual(varga_sign(31.0, 60), 3)
        self.assertEqual(varga_sign(359.5, 60), 10)

    def test_every_chart_includes_ascendant_without_mutating_input(self):
        planets = {"Sun": {"longitude": 10.0}}
        charts = build_vargas(planets, ascendant_longitude=75.0)
        self.assertEqual(len(charts), 60)
        self.assertEqual(charts["D1"]["Ascendant"]["sign_index"], 2)
        self.assertEqual(charts["D9"]["Ascendant"]["sign_index"], varga_sign(75.0, 9))
        self.assertEqual(charts["D13"], {})
        self.assertEqual(charts["D60"]["Ascendant"]["sign_index"], varga_sign(75.0, 60))
        self.assertNotIn("Ascendant", planets)


if __name__ == "__main__":
    unittest.main()
