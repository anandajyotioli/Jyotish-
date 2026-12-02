"""Regression tests for Vimshottari Dasha calculations."""

import unittest
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from dasha import (
    DASHA_ORDER,
    DASHA_YEARS,
    NAKSHATRA_SPAN,
    YEAR_DAYS,
    calculate_vimshottari,
    generate_subperiods,
    get_nakshatra,
)


class DashaTests(unittest.TestCase):
    def test_cycle_and_nakshatra_lords(self):
        self.assertEqual(sum(DASHA_YEARS.values()), 120)
        self.assertEqual(get_nakshatra(0)["name"], "Ashwini")
        self.assertEqual(get_nakshatra(27 * NAKSHATRA_SPAN - 1e-8)["name"], "Revati")
        result = calculate_vimshottari(0, datetime(2000, 1, 1, tzinfo=timezone.utc))
        self.assertEqual(result["birth_dasha_lord"], "Ketu")
        self.assertEqual(result["nakshatra_number"], 1)

    def test_rejects_bad_longitudes_and_naive_datetimes(self):
        for longitude in (-1, 360, float("nan"), float("inf")):
            with self.subTest(longitude=longitude):
                result = calculate_vimshottari(longitude, datetime(2000, 1, 1, tzinfo=timezone.utc))
                self.assertIn("error", result)
        self.assertIn("error", calculate_vimshottari(10, datetime(2000, 1, 1)))

    def test_active_periods_contain_birth_and_balance_is_consistent(self):
        birth = datetime(1990, 5, 17, 12, 30, tzinfo=ZoneInfo("Asia/Kathmandu"))
        result = calculate_vimshottari(123.456, birth)
        self.assertNotIn("error", result)
        current = result["current_at_birth"]
        birth_utc = birth.astimezone(timezone.utc)
        for level in ("mahadasha", "antardasha", "pratyantardasha"):
            period = current[level]
            self.assertLessEqual(datetime.fromisoformat(period["start"]).astimezone(timezone.utc), birth_utc)
            self.assertGreater(datetime.fromisoformat(period["end"]).astimezone(timezone.utc), birth_utc)
        self.assertAlmostEqual(
            result["mahadasha_balance_at_birth_days"],
            result["mahadasha_balance_at_birth_years"] * YEAR_DAYS,
            places=3,
        )

    def test_subperiods_are_contiguous_and_sum_to_parent_duration(self):
        start = datetime(2024, 1, 1, tzinfo=timezone.utc)
        periods = generate_subperiods(start, 1000, "Venus")
        self.assertEqual([p["lord"] for p in periods], ["Venus"] + DASHA_ORDER[2:] + DASHA_ORDER[:1])
        self.assertAlmostEqual(sum(p["duration_days"] for p in periods), 1000)
        for left, right in zip(periods, periods[1:]):
            self.assertEqual(left["end"], right["start"])

    def test_optional_pratyantardasha_and_timezone_display(self):
        birth = datetime(2000, 1, 1, tzinfo=ZoneInfo("Asia/Kathmandu"))
        result = calculate_vimshottari(0, birth, include_pratyantardasha=False)
        self.assertNotIn("error", result)
        self.assertIsNone(result["current_at_birth"]["pratyantardasha"])
        self.assertEqual(result["calculation_settings"]["display_timezone"], "Asia/Kathmandu")
        self.assertNotIn("pratyantardasha", result["mahadashas"][0]["antardasha"][0])

    def test_invalid_option_type_returns_clear_error(self):
        result = calculate_vimshottari(10, datetime(2000, 1, 1, tzinfo=timezone.utc), 1)
        self.assertIn("error", result)


if __name__ == "__main__":
    unittest.main()
