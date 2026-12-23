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


    def test_real_kathmandu_sunrise_panchanga_regression(self):
        from datetime import datetime
        from panchanga import calculate_daily_panchanga

        result = calculate_daily_panchanga(
            "2026-12-18",
            27.7172,
            85.3240,
            "Asia/Kathmandu",
        )

        self.assertEqual(result["date"], "2026-12-18")
        self.assertEqual(result["timezone"], "Asia/Kathmandu")
        self.assertEqual(result["weekday"], "शुक्रबार")

        sunrise = datetime.fromisoformat(result["sunrise"])
        sunset = datetime.fromisoformat(result["sunset"])

        self.assertEqual(sunrise.strftime("%Y-%m-%d"), "2026-12-18")
        self.assertEqual(sunset.strftime("%Y-%m-%d"), "2026-12-18")
        self.assertEqual(sunrise.strftime("%H:%M"), "06:48")
        self.assertEqual(sunset.strftime("%H:%M"), "17:11")
        self.assertEqual(sunrise.utcoffset().total_seconds(), 20700)

        self.assertEqual(result["at"], "स्थानीय सूर्योदय")
        self.assertEqual(result["tithi"]["name"], "नवमी")
        self.assertEqual(result["tithi"]["index"], 9)
        self.assertEqual(result["tithi"]["paksha"], "शुक्ल पक्ष")

        self.assertEqual(result["nakshatra"]["name"], "उत्तराभाद्रपदा")
        self.assertEqual(result["nakshatra"]["index"], 26)
        self.assertEqual(result["nakshatra"]["pada"], 3)

        self.assertEqual(result["yoga"]["name"], "व्यतीपात")
        self.assertEqual(result["yoga"]["index"], 17)

        self.assertEqual(result["karana"]["name"], "बालव")
        self.assertEqual(result["karana"]["index"], 17)

        calculation = result["calculation"]
        self.assertEqual(calculation["ephemeris"], "Swiss Ephemeris")
        self.assertEqual(calculation["zodiac"], "Sidereal")
        self.assertEqual(calculation["ayanamsa"], "Lahiri")
        self.assertEqual(
            calculation["location"],
            {"latitude": 27.7172, "longitude": 85.324},
        )

    def test_multiple_nepal_locations_have_distinct_sunrise(self):
        from datetime import datetime
        from panchanga import calculate_daily_panchanga

        places = [
            ("काठमाडौं", 27.7172, 85.3240, "06:48"),
            ("पोखरा", 28.2096, 83.9856, "06:54"),
            ("विराटनगर", 26.4525, 87.2718, "06:37"),
        ]

        results = []
        for name, lat, lon, expected_sunrise in places:
            with self.subTest(place=name):
                result = calculate_daily_panchanga(
                    "2026-12-18", lat, lon, "Asia/Kathmandu"
                )
                self.assertEqual(result["timezone"], "Asia/Kathmandu")
                self.assertEqual(
                    datetime.fromisoformat(result["sunrise"]).strftime("%H:%M"),
                    expected_sunrise,
                )
                self.assertEqual(result["tithi"]["name"], "नवमी")
                self.assertEqual(result["nakshatra"]["name"], "उत्तराभाद्रपदा")
                results.append(result)

        sunrise_times = [r["sunrise"] for r in results]
        self.assertEqual(len(set(sunrise_times)), 3)

if __name__ == "__main__":
    unittest.main()
