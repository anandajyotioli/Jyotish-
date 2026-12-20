"""
Nepali Jyotish
Nepal Administrative Location Engine

753 local levels with polygon representative coordinates.
FHIR codes are preserved with explicit match-review status.
"""

import requests
import time
import os
import re
import json
import unicodedata
from difflib import SequenceMatcher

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

CROSSWALK_FILE = "location_crosswalk_753_fhir585.json"

CACHE = {}
CACHE_TIME = 0
CACHE_DURATION = 86400

_COORDINATE_INDEX = None


DISTRICT_ALIASES = {
    "pachthar": "panchthar",
    "chitawan": "chitwan",
    "makawanpur": "makwanpur",
    "kabhrepalanchok": "kavrepalanchok",
    "nawalparasie": "nawalparasieast",
    "nawalpararieast": "nawalparasieast",
    "nawalparasiw": "nawalparasiwest",
    "rukume": "rukumeast",
    "rukumw": "rukumwest",
    "dhanusha": "dhanusa",
}


def normalize_location_name(value):
    value = unicodedata.normalize("NFKD", str(value or "")).casefold()
    value = "".join(
        char for char in value
        if not unicodedata.combining(char)
    )

    value = re.sub(
        r"\b(rural municipality|sub metropolitan city|"
        r"sub-metropolitan city|metropolitan city|municipality)\b",
        "",
        value
    )

    return re.sub(r"[^a-z0-9]", "", value)


def district_key(value):
    normalized = normalize_location_name(value)
    return DISTRICT_ALIASES.get(normalized, normalized)


def search_text(item):
    fields = (
        "name_en",
        "name_ne",
        "fhir_name",
        "fhir_local_level_name",
        "fhir_official_name",
        "local_level_name",
        "local_level_name_geojson",
    )

    values = []
    for field in fields:
        value = item.get(field)
        if value:
            values.append(str(value))

    aliases = item.get("aliases", [])
    if isinstance(aliases, (list, tuple, set)):
        values.extend(str(alias) for alias in aliases if alias)

    return " ".join(values).casefold()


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
            headers={"User-Agent": "NepaliJyotish/1.0"}
        )
        response.raise_for_status()

        data = response.json()

        if not isinstance(data, list):
            raise ValueError(
                f"Invalid location data: {filename}"
            )

        new_data[key] = data

    # GULMI_DUPLICATE_CHATRAKOT_CORRECTION
    # Upstream source repeats Chatrakot and omits verified Dhurkot.
    levels = new_data.get("local_levels", [])
    if len(levels) == 753:
        duplicate_indices = [
            i for i, item in enumerate(levels)
            if str(item.get("province_code")) == "5"
            and str(item.get("district_code")) == "51"
            and str(item.get("name_en", "")).strip().casefold() == "chatrakot"
        ]
        dhurkot_exists = any(
            str(item.get("province_code")) == "5"
            and str(item.get("district_code")) == "51"
            and str(item.get("name_en", "")).strip().casefold() == "dhurkot"
            for item in levels
        )

        if len(duplicate_indices) == 2 and not dhurkot_exists:
            corrected = dict(levels[duplicate_indices[1]])
            corrected["name_en"] = "Dhurkot"
            corrected["name_ne"] = "धुर्कोट"
            levels[duplicate_indices[1]] = corrected
        elif len(duplicate_indices) != 1 or not dhurkot_exists:
            raise ValueError(
                "Gulmi source unexpected: refusing unsafe correction."
            )
    else:
        raise ValueError("Expected 753 local levels; refusing correction.")

    CACHE = new_data
    CACHE_TIME = now

    return CACHE


def load_coordinate_index():
    global _COORDINATE_INDEX

    if _COORDINATE_INDEX is not None:
        return _COORDINATE_INDEX

    path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        CROSSWALK_FILE
    )

    index = {}

    with open(path, encoding="utf-8") as file:
        data = json.load(file)

    if isinstance(data, list):
        records = data
    elif isinstance(data, dict):
        records = data.get("records", [])
    else:
        raise ValueError("Crosswalk JSON root must be a list or object.")

    if len(records) != 753:
        raise ValueError(
            f"Crosswalk मा 753 रेकर्ड हुनुपर्नेमा {len(records)} भेटियो।"
        )

    for record in records:
        province = str(record.get("province_code", ""))

        latitude = record.get("latitude")
        longitude = record.get("longitude")

        if not province or latitude is None or longitude is None:
            continue

        district_names = {
            record.get("district"),
            record.get("fhir_district"),
            record.get("district_geojson"),
        }

        local_names = {
            record.get("local_level_name"),
            record.get("fhir_local_level_name"),
            record.get("local_level_name_geojson"),
            record.get("fhir_name"),
            record.get("fhir_official_name"),
        }

        keys = set()

        for district_name in district_names:
            for local_name in local_names:
                if district_name and local_name:
                    keys.add((
                        province,
                        district_key(district_name),
                        normalize_location_name(local_name)
                    ))

        for key in keys:
            index.setdefault(key, []).append(record)

    _COORDINATE_INDEX = index

    return index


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
                if str(item.get("province_code")) == province_code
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

        districts = {
            (
                str(item.get("province_code")),
                str(item.get("code"))
            ): item
            for item in data["districts"]
        }

        coordinate_index = load_coordinate_index()

        if district_code:
            local_levels = [
                item for item in local_levels
                if str(item.get("district_code")) == district_code
            ]

        if province_code:
            local_levels = [
                item for item in local_levels
                if str(item.get("province_code")) == province_code
            ]


        results = []

        for item in local_levels:
            result = dict(item)
            result["province_ne"] = {
                "1": "कोशी",
                "2": "मधेश",
                "3": "बागमती",
                "4": "गण्डकी",
                "5": "लुम्बिनी",
                "6": "कर्णाली",
                "7": "सुदूरपश्चिम",
            }.get(str(item.get("province_code")))

            district = districts.get((
                str(item.get("province_code")),
                str(item.get("district_code"))
            ), {})

            result.update({
                "district": district.get("name_en"),
                "district_name_en": district.get("name_en"),
                "district_name_ne": district.get("name_ne"),
                "district_code": str(item.get("district_code")),
            })

            key = (
                str(item.get("province_code")),
                district_key(district.get("name_en", "")),
                normalize_location_name(item.get("name_en", ""))
            )

            matches = coordinate_index.get(key, [])

            # आधिकारिक नाम परिवर्तन/नामान्तरका स्पष्ट alias
            local_aliases = {}
            if key[:2] == ("4", "nawalparasieast"):
                local_aliases = {
                    "baudeekali": "bungdikali",
                    "binayee": "binayitribeni",
                }
            elif key[:2] == ("1", "sunsari"):
                local_aliases = {
                    "barahchhetra": "barah",
                }
            elif key[:2] == ("1", "bhojpur"):
                local_aliases = {
                    "temkemaiyung": "tyamkemaiyung",
                    "ramprasad": "ramprasadrai",
                }
            elif key[:2] == ("4", "kaski"):
                local_aliases = {
                    "pokhara": "pokharalekhnath",
                }
            elif key[:2] == ("7", "bajura"):
                local_aliases = {
                    "jagannath": "pandavgupha",
                    "swamikartikkhaapar": "swamikartik",
                }
            elif key[:2] == ("7", "doti"):
                local_aliases = {
                    "bogtanfoodsil": "bogtan",
                }
            elif key[:2] == ("5", "palpa"):
                local_aliases = {
                    "rainadevi": "rainadevichhahara",
                }
            elif key[:2] == ("7", "achham"):
                local_aliases = {
                    "bannigadhi": "bannigadhijayagadh",
                }
            elif key[:2] == ("4", "manang"):
                local_aliases = {
                    "narpabhumi": "narphu",
                    "manangingshyang": "neshyang",
                }
            elif key[:2] == ("4", "mustang"):
                local_aliases = {
                    "waragungmuktikhsetra": "barhagaunmuktikhsetra",
                }
            elif key[:2] == ("7", "bajhang"):
                local_aliases = {
                    "saipaal": "kanda",
                }
            elif key[:2] == ("3", "sindhupalchok"):
                local_aliases = {
                    "lisangkhu": "lisangkhupakhar",
                }
            elif key[:2] == ("1", "solukhumbu"):
                local_aliases = {
                    "maapyadudhkoshi": "dudhkoshi",
                }
            elif key[:2] == ("2", "dhanusa"):
                local_aliases = {
                    "janakpurdham": "janakpur",
                }
            elif key[:2] == ("3", "nuwakot"):
                local_aliases = {
                    "myagang": "meghang",
                }
            elif key[:2] == ("4", "gorkha"):
                local_aliases = {
                    "bhimsenthapa": "bhimsen",
                }
            elif key[:2] == ("6", "kalikot"):
                local_aliases = {
                    "subhakalika": "kalika",
                }
            elif key[:2] == ("5", "rolpa"):
                local_aliases = {
                    "gangadev": "sukidaha",
                }

            alias_name = local_aliases.get(key[2])
            if alias_name:
                alias_key = (key[0], key[1], alias_name)
                alias_matches = coordinate_index.get(alias_key, [])
                if len(alias_matches) == 1:
                    matches = alias_matches

            # सुरक्षित fallback: उही प्रदेश र जिल्लाभित्र
            # 0.90+ स्कोर र स्पष्ट अद्वितीय नाम मात्र स्वीकार।
            if not matches:
                target_name = normalize_location_name(
                    item.get("name_en", "")
                )
                candidates = {}

                for indexed_key, indexed_records in coordinate_index.items():
                    if indexed_key[0] != key[0] or indexed_key[1] != key[1]:
                        continue

                    score = SequenceMatcher(
                        None, target_name, indexed_key[2]
                    ).ratio()

                    if score >= 0.90:
                        for candidate in indexed_records:
                            identity = (
                                candidate.get("province_code"),
                                candidate.get("district_geojson"),
                                candidate.get("local_level_name_geojson"),
                                candidate.get("latitude"),
                                candidate.get("longitude")
                            )
                            previous = candidates.get(identity)

                            if previous is None or score > previous[0]:
                                candidates[identity] = (score, candidate)

                ranked = sorted(
                    candidates.values(),
                    key=lambda value: value[0],
                    reverse=True
                )

                if ranked:
                    best_score, best_record = ranked[0]
                    second_score = ranked[1][0] if len(ranked) > 1 else 0

                    if best_score - second_score >= 0.05:
                        matches = [best_record]

            if query:
                crosswalk_text = " ".join(
                    str(record.get(field) or "")
                    for record in matches
                    for field in (
                        "local_level_name",
                        "local_level_name_geojson",
                        "fhir_local_level_name",
                        "fhir_name",
                        "fhir_official_name",
                        "verified_alias",
                    )
                )

                combined_text = (
                    search_text(item) + " " + crosswalk_text
                ).casefold()

                if query not in combined_text:
                    continue

            if len(matches) == 1:
                record = matches[0]

                result.update({
                    "latitude": record["latitude"],
                    "longitude": record["longitude"],
                    "coordinates_available": True,
                    "coordinate_type": "polygon_representative_point",
                    "coordinate_source": record.get(
                        "coordinate_source",
                        CROSSWALK_FILE
                    ),
                    "fhir_code": (record.get("fhir_code") if record.get("fhir_match_status") == "matched_unique_verified" else None),
                    "fhir_match_status": record.get(
                        "fhir_match_status"
                    ),
                    "fhir_match_method": record.get(
                        "fhir_match_method"
                    ),
                    "fhir_match_score": record.get(
                        "fhir_match_score"
                    ),
                })

            else:
                result.update({
                    "latitude": None,
                    "longitude": None,
                    "coordinates_available": False,
                    "coordinate_type": None,
                    "coordinate_source": None,
                    "fhir_code": None,
                    "fhir_match_status": (
                        "coordinate_match_missing"
                        if not matches
                        else "coordinate_match_ambiguous"
                    ),
                    "fhir_match_method": None,
                    "fhir_match_score": None,
                })

            results.append(result)

        return jsonify({
            "success": True,
            "count": len(results),
            "coordinates_available": sum(
                1 for item in results
                if item["coordinates_available"]
            ),
            "results": results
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

        # Crosswalk का आधिकारिक नाम र प्रमाणित alias पनि खोज्ने
        crosswalk_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            CROSSWALK_FILE
        )

        with open(crosswalk_path, encoding="utf-8") as file:
            crosswalk_data = json.load(file)

        crosswalk_records = (
            crosswalk_data
            if isinstance(crosswalk_data, list)
            else crosswalk_data.get("records", [])
        )

        existing_codes = {
            str(item.get("fhir_code"))
            for item in results
            if item.get("fhir_code")
        }

        search_fields = (
            "local_level_name",
            "local_level_name_geojson",
            "fhir_local_level_name",
            "fhir_name",
            "fhir_official_name",
            "verified_alias",
        )

        for record in crosswalk_records:
            searchable = " ".join(
                str(record.get(field) or "")
                for field in search_fields
            ).casefold()

            code = str(record.get("fhir_code") or "")

            if query in searchable and code and code not in existing_codes:
                search_result = dict(record)

                if search_result.get("fhir_match_status") != "matched_unique_verified":
                    search_result["fhir_code"] = None

                from difflib import SequenceMatcher

                province_code = str(search_result.get("province_code") or "")
                district_geojson = str(
                    search_result.get("district_geojson") or ""
                ).casefold()

                district_record = next((
                    d for d in data.get("districts", [])
                    if str(d.get("province_code")) == province_code
                    and str(d.get("name_en", "")).casefold() == district_geojson
                ), None)

                if district_record:
                    district_code = str(district_record.get("code"))
                    official_name = str(
                        search_result.get("fhir_official_name") or ""
                    )
                    for suffix in (
                        " Rural Municipality",
                        " Municipality",
                        " Metropolitan City",
                        " Sub-Metropolitan City",
                    ):
                        if official_name.casefold().endswith(suffix.casefold()):
                            official_name = official_name[:-len(suffix)].strip()
                            break

                    official_normalized = normalize_location_name(official_name)
                    scored_matches = []

                    for item in data.get("local_levels", []):
                        if (
                            str(item.get("province_code")) != province_code
                            or str(item.get("district_code")) != district_code
                        ):
                            continue

                        source_name = normalize_location_name(
                            item.get("name_en", "")
                        )
                        score = SequenceMatcher(
                            None, official_normalized, source_name
                        ).ratio()
                        scored_matches.append((score, item))

                    scored_matches.sort(key=lambda row: row[0], reverse=True)

                    if scored_matches:
                        best_score, best_item = scored_matches[0]
                        second_score = (
                            scored_matches[1][0]
                            if len(scored_matches) > 1 else 0.0
                        )

                        if best_score >= 0.85 and (
                            best_score - second_score >= 0.10
                        ):
                            search_result.update({
                                "name_en": best_item.get("name_en"),
                                "name_ne": best_item.get("name_ne"),
                                "type_en": best_item.get("type_en"),
                                "type_ne": best_item.get("type_ne"),
                                "local_level_code": best_item.get("code"),
                                "district_code": district_code,
                                "district": district_record.get("name_en"),
                                "district_name_en": district_record.get("name_en"),
                                "district_name_ne": district_record.get("name_ne"),
                                "coordinates_available": (
                                    search_result.get("latitude") is not None
                                    and search_result.get("longitude") is not None
                                ),
                                "coordinate_type": search_result.get(
                                    "coordinate_type",
                                    "polygon_representative_point"
                                ),
                                "search_name_match_score": round(best_score, 4),
                            })

                results.append({
                    "level": "local_levels",
                    **search_result
                })
                existing_codes.add(code)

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
    global _COORDINATE_INDEX

    try:
        data = load_location_data(force=True)
        _COORDINATE_INDEX = None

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
