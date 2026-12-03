"""Regression tests for the existing location/time conversion engine.

Run with: python -m unittest discover -s tests -v
"""

import unittest
from datetime import datetime, timezone

from location_time import (
    InvalidCoordinatesError,
    InvalidTimezoneError,
    NonexistentLocalTimeError,
    get_timezone_for_coordinates,
    local_to_utc,
    localize_datetime,
    parse_birth_datetime,
    validate_coordinates,
    validate_timezone,
)


class CoordinateValidationTests(unittest.TestCase):
    def test_accepts_valid_coordinates(self):
        self.assertEqual(validate_coordinates("27.7172", "85.3240"), (27.7172, 85.324))

    def test_rejects_out_of_range_coordinates(self):
        with self.assertRaises(InvalidCoordinatesError):
            validate_coordinates(91, 0)
        with self.assertRaises(InvalidCoordinatesError):
            validate_coordinates(0, -181)

    def test_rejects_non_finite_coordinates(self):
        with self.assertRaises(InvalidCoordinatesError):
            validate_coordinates(float("nan"), 0)
        with self.assertRaises(InvalidCoordinatesError):
            validate_coordinates(0, float("inf"))

    def test_resolves_kathmandu_timezone(self):
        self.assertEqual(get_timezone_for_coordinates(27.7172, 85.3240), "Asia/Kathmandu")


class TimezoneConversionTests(unittest.TestCase):
    def test_rejects_unknown_timezone(self):
        with self.assertRaises(InvalidTimezoneError):
            validate_timezone("Invalid/NotAZone")

    def test_converts_kathmandu_local_birth_time_to_utc(self):
        result = parse_birth_datetime(
            "2000-01-01", "12:00", 27.7172, 85.3240,
            timezone_name="Asia/Kathmandu",
        )
        self.assertEqual(result["utc_datetime_object"].isoformat(), "2000-01-01T06:15:00+00:00")
        self.assertEqual(result["timezone"], "Asia/Kathmandu")

    def test_rejects_nonexistent_daylight_saving_local_time(self):
        # New York skipped from 01:59:59 to 03:00:00 on this date.
        with self.assertRaises(NonexistentLocalTimeError):
            local_to_utc(datetime(2024, 3, 10, 2, 30), "America/New_York")

    def test_fold_selects_each_ambiguous_time_occurrence(self):
        ambiguous = datetime(2024, 11, 3, 1, 30)
        first = localize_datetime(ambiguous, "America/New_York", fold=0)
        second = localize_datetime(ambiguous, "America/New_York", fold=1)
        self.assertEqual(
            (second.astimezone(timezone.utc) - first.astimezone(timezone.utc)).total_seconds(),
            3600,
        )

    def test_rejects_invalid_fold(self):
        with self.assertRaises(Exception):
            localize_datetime(datetime(2024, 1, 1), "Asia/Kathmandu", fold=2)


if __name__ == "__main__":
    unittest.main()
