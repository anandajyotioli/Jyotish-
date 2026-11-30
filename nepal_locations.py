"""
Nepali Jyotish
Nepal Administrative Location Engine

Data source:
abinrimal/nepal-administrative-divisions-json

Provides:
- Province list
- District list
- Local government list
- Nepali and English name search
- Cached remote data
"""

import requests
import time

from flask import Blueprint, jsonify, request


nepal_locations_bp = Blueprint(
    "nepal_locations",
    __name__,
    url_prefix="/api/nepal"
)


BASE_URL = (
    "https://raw.githubusercontent.com/"
    "abinrimal/nepal-administrative-divisions-json/main/"
)

DATA_FILES = {
    "provinces": "provinces.json",
    "districts": "districts.json",
    "local_levels": "local_levels.json",
}

CACHE = {}
CACHE_TIME = 0
CACHE_DURATION = 86400


def load_location_data(force=False):
    global CACHE, CACHE_TIME

    now = time.time()

    if (
        CACHE
        and not force
        and now - CACHE_TIME < CACHE_DURATION
    ):
        return CACHE

    new_data = {}

    for key, filename in DATA_FILES.items():

        response = requests.get(
            BASE_URL + filename,
            timeout=20,
            headers={
                "User-Agent": "NepaliJyotish/1.0"
            }
        )

        response.raise_for_status()

        data = response.json()

        if not isinstance(data, list):
            raise ValueError(
                f"Invalid location data: {filename}"
            )

        new_data[key] = data

    CACHE = new_data
    CACHE_TIME = now

    return CACHE


def search_text(item):
    return (
        str(item.get("name_en", "")) + " " +
        str(item.get("name_ne", ""))
    ).casefold()


def find_by_code(items, code):
    code = str(code)

    for item in items:
        if str(item.get("code")) == code:
            return item

    return None


@nepal_locations_bp.route("/provinces", methods=["GET"])
def get_provinces():

    try:
        data = load_location_data()

        return jsonify({
            "success": True,
            "count": len(data["provinces"]),
            "results": data["provinces"]
        })

    except Exception as exc:
        return jsonify({
            "success": False,
            "error": str(exc)
        }), 503


@nepal_locations_bp.route("/districts", methods=["GET"])
def get_districts():

    province_code = request.args.get(
        "province_code", ""
    ).strip()

    try:
        data = load_location_data()

        districts = data["districts"]

        if province_code:
            districts = [
                item for item in districts
                if str(item.get("province_code"))
                == province_code
            ]

        return jsonify({
            "success": True,
            "count": len(districts),
            "results": districts
        })

    except Exception as exc:
        return jsonify({
            "success": False,
            "error": str(exc)
        }), 503


@nepal_locations_bp.route("/local-levels", methods=["GET"])
def get_local_levels():

    district_code = request.args.get(
        "district_code", ""
    ).strip()

    province_code = request.args.get(
        "province_code", ""
    ).strip()

    query = request.args.get(
        "q", ""
    ).strip().casefold()

    try:
        data = load_location_data()

        local_levels = data["local_levels"]

        if district_code:
            local_levels = [
                item for item in local_levels
                if str(item.get("district_code"))
                == district_code
            ]

        if province_code:
            local_levels = [
                item for item in local_levels
                if str(item.get("province_code"))
                == province_code
            ]

        if query:
            local_levels = [
                item for item in local_levels
                if query in search_text(item)
            ]

        return jsonify({
            "success": True,
            "count": len(local_levels),
            "results": local_levels
        })

    except Exception as exc:
        return jsonify({
            "success": False,
            "error": str(exc)
        }), 503


@nepal_locations_bp.route("/search", methods=["GET"])
def search_locations():

    query = request.args.get(
        "q", ""
    ).strip().casefold()

    if len(query) < 2:
        return jsonify({
            "success": True,
            "results": []
        })

    try:
        data = load_location_data()

        results = []

        for level, items in data.items():

            for item in items:

                if query in search_text(item):

                    results.append({
                        "level": level,
                        **item
                    })

        return jsonify({
            "success": True,
            "count": len(results),
            "results": results[:50]
        })

    except Exception as exc:
        return jsonify({
            "success": False,
            "error": str(exc)
        }), 503


@nepal_locations_bp.route("/refresh", methods=["POST"])
def refresh_locations():

    try:
        data = load_location_data(force=True)

        return jsonify({
            "success": True,
            "message": "Location data refreshed.",
            "counts": {
                key: len(value)
                for key, value in data.items()
            }
        })

    except Exception as exc:
        return jsonify({
            "success": False,
            "error": str(exc)
        }), 503
