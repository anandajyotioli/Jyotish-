"""Production entry point health and API contract tests."""

import unittest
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


if __name__ == "__main__":
    unittest.main()
