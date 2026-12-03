"""Tests for sunrise Panchanga limb indexing and endpoint output."""

import unittest
from unittest.mock import patch

from panchanga import _karana_name, _limb_readings, _tithi_name


class PanchangaLimbTests(unittest.TestCase):
    def test_tithi_and_karana_indices_at_phase_boundaries(self):
        readings = _limb_readings(0.0, 12.0)
        self.assertEqual(readings["tithi"][0], 1)
        self.assertEqual(readings["karana"][0], 2)

    def test_amavasya_and_purnima_names(self):
        self.assertEqual(_tithi_name(14), "पूर्णिमा")
        self.assertEqual(_tithi_name(29), "अमावस्या")

    def test_karana_fixed_and_repeating_names(self):
        self.assertEqual(_karana_name(0), "किंस्तुघ्न")
        self.assertEqual(_karana_name(1), "बव")
        self.assertEqual(_karana_name(8), "बव")
        self.assertEqual(_karana_name(57), "शकुनि")
        self.assertEqual(_karana_name(58), "चतुष्पद")
        self.assertEqual(_karana_name(59), "नाग")


if __name__ == "__main__":
    unittest.main()
