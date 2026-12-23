"""Production entry point health and API contract tests."""

import unittest
from datetime import datetime, timezone
from unittest.mock import patch

from flask import jsonify

from server import add_security_headers, app


class ServerTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        app.config.update(TESTING=True)
        cls.client = app.test_client()

    def test_liveness_and_readiness(self):
        live = self.client.get("/health")
        ready = self.client.get("/health/ready")

        self.assertEqual(live.status_code, 200)
        self.assertEqual(ready.status_code, 200)
        self.assertEqual(
            ready.get_json()["status"],
            "ready",
        )

    @patch("server.run_j2000_test")
    def test_readiness_rejects_failed_validation(self, test):
        test.return_value = {
            "validation": {
                "passed": False,
            },
            "calculation_method": {
                "ephemeris_source_verified": False,
            },
        }

        response = self.client.get("/health/ready")

        self.assertEqual(response.status_code, 503)
        self.assertEqual(
            response.get_json()["status"],
            "not_ready",
        )

    @patch("server.run_j2000_test")
    def test_readiness_rejects_unverified_ephemeris(self, test):
        test.return_value = {
            "validation": {
                "passed": True,
            },
            "calculation_method": {
                "ephemeris_source_verified": False,
            },
        }

        response = self.client.get("/health/ready")

        self.assertEqual(response.status_code, 503)
        self.assertEqual(
            response.get_json()["status"],
            "not_ready",
        )

    def test_api_index_lists_integrated_services(self):
        response = self.client.get("/api")

        self.assertEqual(response.status_code, 200)

        payload = response.get_json()

        self.assertIn(
            "daily_panchanga",
            payload["calendar"],
        )

        self.assertIn(
            "ashtakavarga",
            payload["jyotish"],
        )

    def test_standard_pages_load(self):
        for path in (
            "/",
            "/jyotish",
            "/api/calendar/panchanga/page",
        ):
            with self.subTest(path=path):
                self.assertEqual(
                    self.client.get(path).status_code,
                    200,
                )

    def test_api_404_is_json_and_security_headers_are_set(self):
        response = self.client.get("/api/not-a-route")

        self.assertEqual(response.status_code, 404)
        self.assertFalse(response.get_json()["success"])

        self.assertEqual(
            response.headers["X-Content-Type-Options"],
            "nosniff",
        )

    def test_invalid_chart_payload_returns_client_error(self):
        response = self.client.post("/api/chart", json={})

        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.get_json())

    def test_api_server_errors_do_not_expose_exception_details(self):
        with app.test_request_context(
            "/api/chart",
            method="POST",
        ):
            response = jsonify({
                "success": False,
                "error": "calculation failed",
                "detail": "private traceback detail",
            })

            response.status_code = 500
            response = add_security_headers(response)

        payload = response.get_json()

        self.assertEqual(payload, {
            "success": False,
            "error": "सर्भरमा अस्थायी समस्या आयो।",
        })

        self.assertNotIn("detail", payload)

    def test_location_upstream_errors_use_safe_message(self):
        with app.test_request_context(
            "/api/nepal/provinces",
            method="GET",
        ):
            response = jsonify({
                "success": False,
                "error": "private upstream URL",
            })

            response.status_code = 503
            response = add_security_headers(response)

        self.assertEqual(response.get_json(), {
            "success": False,
            "error": "स्थान सेवा अस्थायी रूपमा उपलब्ध छैन।",
        })

    @patch("server.calculate_daily_panchanga", create=True)
    def test_successful_chart_gets_sunrise_panchanga(self, daily):
        daily.return_value = {
            "sunrise": "2000-01-01T06:00:00+05:45",
        }

        payload = {
            "success": True,
            "birth": {
                "date": "2000-01-01",
                "latitude": 27.7,
                "longitude": 85.3,
                "timezone": "Asia/Kathmandu",
            },
        }

        with app.test_request_context(
            "/api/chart",
            method="POST",
        ):
            response = add_security_headers(jsonify(payload))

        self.assertEqual(
            response.get_json()["birth"]["daily_panchanga"]["sunrise"],
            "2000-01-01T06:00:00+05:45",
        )



    def test_chart_detects_timezone_across_countries(self):
        cases = [
            ("Kathmandu", 27.7172, 85.3240, "Asia/Kathmandu", 6, 15),
            ("Delhi", 28.6139, 77.2090, "Asia/Kolkata", 6, 30),
            ("London", 51.5074, -0.1278, "Europe/London", 12, 0),
            ("New York", 40.7128, -74.0060, "America/New_York", 17, 0),
            ("Tokyo", 35.6762, 139.6503, "Asia/Tokyo", 3, 0),
            ("Sydney", -33.8688, 151.2093, "Australia/Sydney", 1, 0),
        ]

        for place, lat, lon, zone, hour, minute in cases:
            with self.subTest(place=place):
                response = self.client.post(
                    "/api/chart",
                    json={
                        "date": "2024-01-15",
                        "time": "12:00",
                        "place": place,
                        "lat": lat,
                        "lon": lon,
                    },
                )

                self.assertEqual(
                    response.status_code, 200,
                    msg=f"{place}: {response.get_json()}",
                )

                birth = response.get_json()["birth"]
                self.assertEqual(birth["timezone"], zone)

                local = datetime.fromisoformat(birth["local_datetime"])
                self.assertEqual((local.hour, local.minute), (12, 0))

                actual_utc = datetime.fromisoformat(birth["utc_datetime"])
                expected_utc = datetime(
                    2024, 1, 15, hour, minute, tzinfo=timezone.utc
                )
                self.assertEqual(actual_utc, expected_utc)


if __name__ == "__main__":
    unittest.main()
