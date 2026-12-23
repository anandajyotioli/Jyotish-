"""HTTP regression tests for the sunrise Panchanga API and page."""

import unittest
from pathlib import Path
from unittest.mock import patch

from nepali_calendar import calendar_bp
from flask import Flask


class DailyPanchangaEndpointTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        project_root = Path(__file__).resolve().parents[1]
        cls.app = Flask(
            __name__,
            template_folder=str(project_root / "templates")
        )
        cls.app.register_blueprint(calendar_bp)
        cls.client = cls.app.test_client()

    def test_requires_date_and_coordinates(self):
        response = self.client.get("/api/calendar/panchanga")
        self.assertEqual(response.status_code, 400)
        self.assertFalse(response.get_json()["success"])

    def test_rejects_invalid_coordinates(self):
        response = self.client.get(
            "/api/calendar/panchanga?date=2026-06-01&lat=91&lon=85"
        )
        self.assertEqual(response.status_code, 400)

    def test_rejects_non_finite_coordinates(self):
        invalid_queries = [
            "lat=nan&lon=85.3",
            "lat=inf&lon=85.3",
            "lat=-inf&lon=85.3",
            "lat=27.7&lon=inf",
        ]
        for coordinates in invalid_queries:
            with self.subTest(coordinates=coordinates):
                response = self.client.get(
                    "/api/calendar/panchanga?date=2026-06-01&" + coordinates
                )
                self.assertEqual(response.status_code, 400)

    def test_rejects_invalid_timezone(self):
        response = self.client.get(
            "/api/calendar/panchanga?date=2026-06-01"
            "&lat=27.7&lon=85.3&timezone=Invalid/NotAZone"
        )
        self.assertEqual(response.status_code, 400)

    def test_rejects_invalid_date(self):
        response = self.client.get(
            "/api/calendar/panchanga?date=not-a-date&lat=27.7&lon=85.3"
        )
        self.assertEqual(response.status_code, 400)

    @patch("nepali_calendar.calculate_daily_panchanga")
    def test_returns_daily_panchanga_payload(self, calculate):
        calculate.return_value = {
            "date": "2026-06-01", "timezone": "Asia/Kathmandu",
            "sunrise": "2026-06-01T05:10:00+05:45", "sunset": None,
            "weekday": "सोमबार", "tithi": {"name": "पूर्णिमा"},
            "nakshatra": {"name": "रेवती"}, "yoga": {"name": "सिद्धि"},
            "karana": {"name": "बव"}, "calculation": {"ephemeris": "Swiss Ephemeris"}
        }
        response = self.client.get(
            "/api/calendar/panchanga?date=2026-06-01&lat=27.7&lon=85.3"
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.get_json()["success"])
        self.assertEqual(response.get_json()["panchanga"]["weekday"], "सोमबार")

    def test_page_is_rendered(self):
        response = self.client.get("/api/calendar/panchanga/page")
        self.assertEqual(response.status_code, 200)
        self.assertIn("dailyPanchangaForm".encode(), response.data)


if __name__ == "__main__":
    unittest.main()
