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
    from difflib import SequenceMatcher

    query = request.args.get("q", "").strip()

    if len(query) < 2:
        return jsonify({"success": True, "count": 0, "results": []})

    folded = query.casefold()
    normalized = normalize_location_name(query)

    def score_name(values):
        best = 0
        for value in values:
            if value is None:
                continue

            value = str(value).strip()
            if not value:
                continue

            candidate = value.casefold()
            norm = normalize_location_name(value)

            if candidate == folded or (
                normalized and norm == normalized
            ):
                best = max(best, 100)
            elif candidate.startswith(folded) or (
                normalized and norm.startswith(normalized)
            ):
                best = max(best, 80)
            elif folded in candidate or (
                normalized and normalized in norm
            ):
                best = max(best, 50)

        return best

    def identity(item):
        level = item.get("level")
        province = str(item.get("province_code") or "")

        if level == "local_levels":
            district = str(item.get("district_code") or "")
            name = (
                item.get("name_en")
                or item.get("local_level_name_geojson")
                or item.get("local_level_name")
                or item.get("name")
                or ""
            )
            return (
                "local_levels",
                province,
                district,
                normalize_location_name(name)
            )

        return (
            level,
            province,
            str(item.get("code") or item.get("name_en") or "")
        )

    try:
        data = load_location_data()
        merged = {}

        # Upstream administrative data
        for level, items in data.items():
            if not isinstance(items, list):
                continue

            for item in items:
                score = score_name([
                    item.get("name_en"),
                    item.get("name_ne"),
                    item.get("name"),
                    *(
                        item.get("aliases", [])
                        if isinstance(item.get("aliases"), (list, tuple, set))
                        else []
                    ),
                ])

                if score == 0:
                    continue

                result = {"level": level, **item}
                result["_score"] = score
                result["_exact"] = (
                    level == "local_levels" and score == 100
                )
                merged[identity(result)] = result

        # Crosswalk data
        crosswalk_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            CROSSWALK_FILE
        )

        with open(crosswalk_path, encoding="utf-8") as file:
            raw = json.load(file)

        records = raw if isinstance(raw, list) else raw.get("records", [])

        local_signature = tuple(
            (
                str(item.get("province_code") or ""),
                str(item.get("district_code") or ""),
                str(item.get("name_en") or ""),
            )
            for item in data.get("local_levels", [])
        )
        cache_key = (
            os.stat(crosswalk_path).st_mtime_ns,
            local_signature,
        )
        cache_state = globals().get("_NEPAL_LOCAL_MATCH_CACHE")
        if not isinstance(cache_state, dict) or cache_state.get("key") != cache_key:
            cache_state = {"key": cache_key, "matches": {}}
            globals()["_NEPAL_LOCAL_MATCH_CACHE"] = cache_state

        local_matches = cache_state["matches"]

        for record in records:
            aliases = record.get("verified_alias", [])
            if not isinstance(aliases, (list, tuple, set)):
                aliases = [aliases] if aliases else []

            fields = [
                record.get("local_level_name"),
                record.get("local_level_name_geojson"),
                record.get("fhir_local_level_name"),
                record.get("fhir_name"),
                record.get("fhir_official_name"),
                record.get("name"),
                *aliases,
            ]

            score = score_name(fields)

            province = str(record.get("province_code") or "")
            district_name = normalize_location_name(
                record.get("district_geojson", "")
            )

            district = next(
                (
                    d for d in data.get("districts", [])
                    if str(d.get("province_code")) == province
                    and normalize_location_name(d.get("name_en", ""))
                    == district_name
                ),
                None
            )

            district_code = (
                str(district.get("code")) if district else None
            )

            official = (
                record.get("fhir_official_name")
                or record.get("fhir_name")
                or record.get("fhir_local_level_name")
                or record.get("local_level_name")
                or ""
            )

            for suffix in (
                " Rural Municipality",
                " Municipality",
                " Metropolitan City",
                " Sub-Metropolitan City",
            ):
                if official.casefold().endswith(suffix.casefold()):
                    official = official[:-len(suffix)].strip()
                    break

            official_norm = normalize_location_name(official)
            geojson_norm = normalize_location_name(
                record.get("local_level_name_geojson", "")
            )

            match_key = (
                province,
                district_code,
                official_norm,
                geojson_norm,
            )
            cached_match = local_matches.get(match_key)

            if cached_match is not None:
                best_local, best_score = cached_match
            else:
                candidates = []

                for local in data.get("local_levels", []):
                    if str(local.get("province_code")) != province:
                        continue

                    if (
                        district_code is not None
                        and str(local.get("district_code")) != district_code
                    ):
                        continue

                    local_norm = normalize_location_name(
                        local.get("name_en", "")
                    )

                    if geojson_norm and local_norm == geojson_norm:
                        candidate_score = 1.0
                    elif (
                        official_norm and local_norm
                        and (
                            official_norm.startswith(local_norm)
                            or local_norm.startswith(official_norm)
                        )
                    ):
                        candidate_score = 0.90
                    else:
                        candidate_score = SequenceMatcher(
                            None, official_norm, local_norm
                        ).ratio()

                    candidates.append((candidate_score, local))

                candidates.sort(key=lambda x: x[0], reverse=True)

                best_local = None
                best_score = 0.0

                if candidates:
                    best_score, candidate = candidates[0]
                    second_score = (
                        candidates[1][0] if len(candidates) > 1 else 0.0
                    )

                    if best_score >= 0.85 and (
                        best_score == 1.0
                        or best_score - second_score >= 0.10
                    ):
                        best_local = candidate

                local_matches[match_key] = (best_local, best_score)

            if best_local:
                score = max(score, score_name([
                    best_local.get("name_en"),
                    best_local.get("name_ne"),
                ]))

            if score == 0:
                continue

            result = dict(record)
            result["level"] = "local_levels"

            if not best_local:
                result["name_en"] = (
                    record.get("local_level_name_geojson")
                    or record.get("local_level_name")
                )

            if record.get("fhir_match_status") != "matched_unique_verified":
                result["fhir_code"] = None

            if district:
                result.update({
                    "district": district.get("name_en"),
                    "district_name_en": district.get("name_en"),
                    "district_name_ne": district.get("name_ne"),
                    "district_code": district.get("code"),
                })

            if best_local:
                result.update({
                    "name_en": best_local.get("name_en"),
                    "name_ne": best_local.get("name_ne"),
                    "type_en": best_local.get("type_en"),
                    "type_ne": best_local.get("type_ne"),
                    "district_code": best_local.get("district_code"),
                    "search_name_match_score": round(best_score, 4),
                })

            result["coordinates_available"] = (
                result.get("latitude") is not None
                and result.get("longitude") is not None
            )
            result.setdefault(
                "coordinate_type", "polygon_representative_point"
            )

            result["_score"] = score
            result["_exact"] = score == 100

            key = identity(result)

            if key in merged:
                existing = merged[key]

                # Upstream नाम र code जोगाउँदै Crosswalk metadata जोड्ने।
                for field, value in result.items():
                    if field.startswith("_") or field == "level":
                        continue
                    if value is not None:
                        existing[field] = value

                existing["_score"] = max(
                    existing.get("_score", 0), score
                )
                existing["_exact"] = (
                    existing.get("_exact", False) or score == 100
                )
            else:
                merged[key] = result

        results = list(merged.values())

        # Exact local-level match हुँदा partial local-level हटाउने।
        exact_local = any(
            r.get("level") == "local_levels" and r.get("_exact")
            for r in results
        )

        if exact_local:
            results = [
                r for r in results
                if r.get("level") != "local_levels" or r.get("_exact")
            ]

        priority = {
            "local_levels": 0,
            "districts": 1,
            "provinces": 2,
        }

        results.sort(
            key=lambda r: (
                priority.get(r.get("level"), 9),
                -r.get("_score", 0),
                str(r.get("name_en") or r.get("name") or ""),
            )
        )

        clean = [
            {k: v for k, v in r.items() if not k.startswith("_")}
            for r in results[:50]
        ]

        return jsonify({
            "success": True,
            "count": len(results),
            "results": clean,
        })

    except Exception as exc:
        return jsonify({
            "success": False,
            "error": str(exc),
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
