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



class GlobalTimezoneDetectionTests(unittest.TestCase):
    def test_resolves_timezones_across_countries(self):
        places = (
            ("Kathmandu", 27.7172, 85.3240, "Asia/Kathmandu"),
            ("Delhi", 28.6139, 77.2090, "Asia/Kolkata"),
            ("London", 51.5072, -0.1276, "Europe/London"),
            ("New York", 40.7128, -74.0060, "America/New_York"),
            ("Tokyo", 35.6762, 139.6503, "Asia/Tokyo"),
            ("Sydney", -33.8688, 151.2093, "Australia/Sydney"),
        )
        for name, lat, lon, expected in places:
            with self.subTest(place=name):
                self.assertEqual(
                    get_timezone_for_coordinates(lat, lon),
                    expected,
                )


class GlobalBirthTimeConversionTests(unittest.TestCase):
    def test_birth_time_uses_detected_timezone_across_countries(self):
        cases = (
            ("Kathmandu", 27.7172, 85.3240, "06:15:00"),
            ("Delhi", 28.6139, 77.2090, "06:30:00"),
            ("London", 51.5072, -0.1276, "12:00:00"),
            ("New York", 40.7128, -74.0060, "17:00:00"),
            ("Tokyo", 35.6762, 139.6503, "03:00:00"),
            ("Sydney", -33.8688, 151.2093, "01:00:00"),
        )
        for name, lat, lon, expected_utc in cases:
            with self.subTest(place=name):
                result = parse_birth_datetime(
                    "2024-01-15", "12:00", lat, lon
                )
                self.assertEqual(
                    result["utc_datetime_object"].strftime("%H:%M:%S"),
                    expected_utc,
                )


class SeasonalTimezoneTests(unittest.TestCase):
    def test_seasonal_timezone_offsets_across_countries(self):
        cases = (
            ("London winter", "2024-01-15", 51.5072, -0.1276, "12:00:00"),
            ("London summer", "2024-07-15", 51.5072, -0.1276, "11:00:00"),
            ("New York winter", "2024-01-15", 40.7128, -74.0060, "17:00:00"),
            ("New York summer", "2024-07-15", 40.7128, -74.0060, "16:00:00"),
            ("Sydney summer", "2024-01-15", -33.8688, 151.2093, "01:00:00"),
            ("Sydney winter", "2024-07-15", -33.8688, 151.2093, "02:00:00"),
            ("Kathmandu winter", "2024-01-15", 27.7172, 85.3240, "06:15:00"),
            ("Kathmandu summer", "2024-07-15", 27.7172, 85.3240, "06:15:00"),
        )

        for name, birth_date, lat, lon, expected_utc in cases:
            with self.subTest(place=name):
                result = parse_birth_datetime(
                    birth_date, "12:00", lat, lon
                )
                self.assertEqual(
                    result["utc_datetime_object"].strftime("%H:%M:%S"),
                    expected_utc,
                )

if __name__ == "__main__":
    unittest.main()
