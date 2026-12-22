"""Regression tests for Nepal-wide location APIs and FHIR crosswalk."""
import json
import math
import unittest
from pathlib import Path
from unittest.mock import patch

from flask import Flask

import nepal_locations


PROJECT_ROOT = Path(__file__).resolve().parents[1]
CROSSWALK_PATH = PROJECT_ROOT / "location_crosswalk_753_fhir585.json"


def load_crosswalk():
    return json.loads(CROSSWALK_PATH.read_text(encoding="utf-8"))


class NepalLocationAPITests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = Flask(__name__)
        cls.app.register_blueprint(nepal_locations.nepal_locations_bp)
        cls.client = cls.app.test_client()
        cls.crosswalk = load_crosswalk()

        cls.chatrakot = next(
            r for r in cls.crosswalk
            if r.get("local_level_name_geojson") == "Chatrakot"
        )
        cls.pauwadungma = next(
            r for r in cls.crosswalk
            if r.get("local_level_name_geojson") == "Pauwadungma"
        )

        cls.mock_data = {
            "provinces": [
                {"code": "5", "name_en": "Lumbini", "name_ne": "लुम्बिनी"},
                {"code": "1", "name_en": "Koshi", "name_ne": "कोशी"},
            ],
            "districts": [
                {"code": "51", "province_code": "5",
                 "name_en": "Gulmi", "name_ne": "गुल्मी"},
                {"code": "1", "province_code": "1",
                 "name_en": "Bhojpur", "name_ne": "भोजपुर"},
            ],
            "local_levels": [
                {"code": "4", "province_code": "5", "district_code": "51",
                 "name_en": "Chatrakot", "name_ne": "चत्रकोट"},
                {"code": "1", "province_code": "1", "district_code": "1",
                 "name_en": "Pauwadungma", "name_ne": "पौवादुङमा"},
            ],
        }

    def setUp(self):
        nepal_locations._COORDINATE_INDEX = None
        self.loader_patch = patch.object(
            nepal_locations, "load_location_data",
            return_value=self.mock_data
        )
        self.loader_patch.start()

    def tearDown(self):
        self.loader_patch.stop()
        nepal_locations._COORDINATE_INDEX = None

    def test_chatrakot_local_levels_returns_verified_code_and_coordinates(self):
        response = self.client.get(
            "/api/nepal/local-levels?q=Chhatrakot"
        )
        self.assertEqual(response.status_code, 200)
        payload = response.get_json()
        self.assertTrue(payload["success"])
        self.assertEqual(payload["count"], 1)

        result = payload["results"][0]
        self.assertEqual(result["name_en"], "Chatrakot")
        self.assertEqual(result["fhir_code"], "50411")
        self.assertEqual(
            result["fhir_match_status"], "matched_unique_verified"
        )
        self.assertTrue(result["coordinates_available"])
        self.assertAlmostEqual(
            result["latitude"], self.chatrakot["latitude"], places=7
        )
        self.assertAlmostEqual(
            result["longitude"], self.chatrakot["longitude"], places=7
        )

    def test_chatrakot_search_returns_one_result(self):
        response = self.client.get("/api/nepal/search?q=Chhatrakot")
        self.assertEqual(response.status_code, 200)
        payload = response.get_json()
        self.assertTrue(payload["success"])
        self.assertEqual(payload["count"], 1)
        self.assertEqual(len(payload["results"]), 1)

        result = payload["results"][0]
        self.assertEqual(result["fhir_code"], "50411")
        self.assertEqual(
            result["fhir_match_status"], "matched_unique_verified"
        )
        self.assertTrue(result["coordinates_available"])

    def test_review_required_fhir_code_is_not_exposed(self):
        response = self.client.get(
            "/api/nepal/local-levels?q=Pauwadungma"
        )
        self.assertEqual(response.status_code, 200)
        payload = response.get_json()
        self.assertTrue(payload["success"])
        self.assertEqual(payload["count"], 1)

        result = payload["results"][0]
        self.assertEqual(
            result["fhir_match_status"],
            "matched_high_confidence_review_required"
        )
        self.assertIsNone(result["fhir_code"])
        self.assertTrue(result["coordinates_available"])

    def test_crosswalk_contains_753_records_with_coordinates(self):
        self.assertEqual(len(self.crosswalk), 753)

        missing = [
            r for r in self.crosswalk
            if r.get("latitude") is None or r.get("longitude") is None
        ]
        self.assertEqual(missing, [])

        invalid = [
            r for r in self.crosswalk
            if not math.isfinite(float(r["latitude"]))
            or not math.isfinite(float(r["longitude"]))
            or not -90 <= float(r["latitude"]) <= 90
            or not -180 <= float(r["longitude"]) <= 180
        ]
        self.assertEqual(invalid, [])

    def test_crosswalk_fhir_codes_are_unique(self):
        codes = [
            str(r["fhir_code"])
            for r in self.crosswalk
            if r.get("fhir_code")
        ]
        self.assertEqual(len(codes), len(set(codes)))


if __name__ == "__main__":
    unittest.main()
