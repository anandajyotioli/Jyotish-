import os
import math
import logging
import requests
import swisseph as swe

from datetime import datetime
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from timezonefinder import TimezoneFinder

from astrology.aspect_calculation import calculate_parashari_aspects
from astrology.conjunction_analysis import calculate_conjunctions
from aspect_interpretation import build_aspect_analysis
from bhava_analysis import build_bhava_analysis
from life_area_analysis import build_life_area_analysis
from divisional_analysis import build_varga_analysis
from matching import calculate_matching
from nepal_locations import nepal_locations_bp, get_local_levels
from location_time import parse_birth_datetime, LocationTimeError
from bs_date_utils import parse_bs_date
from nepali_calendar import calendar_bp
from calendar_events import calendar_events_bp
from dasha import calculate_vimshottari
from dasha_phal import get_dasha_phala
from yoga_dosha import calculate_yogas_doshas
from strength import calculate_ashtakavarga

# Swiss Ephemeris setup and validation
from ephemeris_setup import configure_ephemeris
from ephemeris_validation import run_j2000_test, run_custom_test


# ==================================================
# APP SETTINGS
# ==================================================

app = Flask(
    __name__,
    template_folder="templates",
    static_folder="static"
)

app.config["JSON_AS_ASCII"] = False

CORS(app)

app.logger.setLevel(logging.INFO)

tf = TimezoneFinder()

app.register_blueprint(calendar_bp)
app.register_blueprint(nepal_locations_bp)
app.register_blueprint(calendar_events_bp)


# ==================================================
# SWISS EPHEMERIS CONFIGURATION
# ==================================================

# Extract and configure Swiss Ephemeris data from ZIP.
# Application startup will fail if required data files
# are missing, corrupted, or cannot be extracted.

EPHEMERIS_SETUP = configure_ephemeris()

swe.set_sid_mode(swe.SIDM_LAHIRI)

FLAGS = (
    swe.FLG_SWIEPH
    | swe.FLG_SIDEREAL
    | swe.FLG_SPEED
)


# ==================================================
# PLANETS AND SIGNS
# ==================================================

PLANETS = {
    "Sun": swe.SUN,
    "Moon": swe.MOON,
    "Mars": swe.MARS,
    "Mercury": swe.MERCURY,
    "Jupiter": swe.JUPITER,
    "Venus": swe.VENUS,
    "Saturn": swe.SATURN,
    "Rahu": swe.MEAN_NODE,
}

SIGNS = [
    "मेष", "वृष", "मिथुन", "कर्कट", "सिंह", "कन्या",
    "तुला", "वृश्चिक", "धनु", "मकर", "कुम्भ", "मीन"
]

ENGLISH_SIGNS = [
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"
]

NAKSHATRAS = [
    "अश्विनी", "भरणी", "कृत्तिका", "रोहिणी", "मृगशिरा", "आर्द्रा",
    "पुनर्वसु", "पुष्य", "आश्लेषा", "मघा", "पूर्वाफाल्गनी",
    "उत्तराफाल्गुनी", "हस्त", "चित्रा", "स्वाती", "विशाखा",
    "अनुराधा", "ज्येष्ठा", "मूल", "पूर्वाषाढा", "उत्तराषाढा",
    "श्रवण", "धनिष्ठा", "शतभिषा", "पूर्वाभाद्रपदा",
    "उत्तराभाद्रपदा", "रेवती"
]

EXALTATION = {
    "Sun": 0,
    "Moon": 1,
    "Mars": 9,
    "Mercury": 5,
    "Jupiter": 3,
    "Venus": 11,
    "Saturn": 6,
}

DEBILITATION = {
    "Sun": 6,
    "Moon": 7,
    "Mars": 3,
    "Mercury": 11,
    "Jupiter": 9,
    "Venus": 5,
    "Saturn": 0,
}

OWN_SIGNS = {
    "Sun": [4],
    "Moon": [3],
    "Mars": [0, 7],
    "Mercury": [2, 5],
    "Jupiter": [8, 11],
    "Venus": [1, 6],
    "Saturn": [9, 10],
}


# BPHS Chapter 3, verses 51-54.
# (sign_index, start_degree_inclusive, end_degree_exclusive)
MOOLATRIKONA_RANGES = {
    "Sun": (4, 0.0, 20.0),
    "Moon": (1, 4.0, 30.0),
    "Mars": (0, 0.0, 12.0),
    "Mercury": (5, 16.0, 20.0),
    "Jupiter": (8, 0.0, 10.0),
    "Venus": (6, 0.0, 15.0),
    "Saturn": (10, 0.0, 20.0),
}


# ==================================================
# BASIC HELPERS
# ==================================================

def normalize(degree):

    try:
        value = float(degree)

    except (TypeError, ValueError):
        raise ValueError("Longitude संख्यात्मक हुनुपर्छ।")

    if not math.isfinite(value):
        raise ValueError("Longitude मान गलत छ।")

    return value % 360.0


def sign_details(longitude):

    longitude = normalize(longitude)

    sign_index = int(longitude // 30)

    degree = longitude % 30

    minutes_float = (degree % 1) * 60

    seconds = int((minutes_float % 1) * 60)

    return {
        "sign": SIGNS[sign_index],
        "sign_en": ENGLISH_SIGNS[sign_index],
        "sign_index": sign_index,
        "degree_in_sign": round(degree, 6),
        "degree_text": (
            f"{int(degree)}° "
            f"{int(minutes_float)}' "
            f"{seconds}''"
        ),
    }


def nakshatra_details(longitude):

    longitude = normalize(longitude)

    nak_size = 360.0 / 27.0

    pada_size = nak_size / 4.0

    index = min(int(longitude / nak_size), 26)

    position = longitude - index * nak_size

    pada = min(int(position / pada_size) + 1, 4)

    return {
        "name": NAKSHATRAS[index],
        "index": index + 1,
        "pada": pada,
        "remaining_degrees": round(nak_size - position, 6),
    }


def planet_dignity(name, sign_index, degree_in_sign=None):
    """
    Return classical dignity using BPHS sign and degree ranges.

    degree_in_sign is measured from 0 to less than 30 degrees.
    When omitted, retain the legacy sign-level behaviour.
    """
    if name not in EXALTATION:
        return "तटस्थ"

    # Validate the supplied degree instead of silently accepting bad data.
    degree = None
    if degree_in_sign is not None:
        try:
            degree = float(degree_in_sign)
        except (TypeError, ValueError):
            raise ValueError("ग्रहको राशि-अंश संख्यात्मक हुनुपर्छ।")

        if not math.isfinite(degree) or not 0 <= degree < 30:
            raise ValueError("ग्रहको राशि-अंश ० देखि ३० डिग्रीभन्दा कम हुनुपर्छ।")

    # Moon and Mercury have exaltation and Moolatrikona zones
    # within the same sign; their degree boundaries must be respected.
    moola = MOOLATRIKONA_RANGES.get(name)

    if degree is not None and moola is not None:
        moola_sign, start_degree, end_degree = moola
        if (
            sign_index == moola_sign
            and start_degree <= degree < end_degree
        ):
            return "मूलत्रिकोण"

    # Mercury in Virgo: exaltation below 16°, Moolatrikona
    # from 16° to below 20°, and own-sign dignity from 20° onward.
    if (
        degree is not None
        and name == "Mercury"
        and sign_index == 5
        and degree >= 20.0
    ):
        return "स्वगृही"

    if sign_index == EXALTATION[name]:
        return "उच्च"

    if sign_index == DEBILITATION[name]:
        return "नीच"

    if sign_index in OWN_SIGNS.get(name, []):
        return "स्वगृही"

    return "अन्य"

# ==================================================
# DIVISIONAL CHARTS D1-D60
# ==================================================

# Only divisions with an explicitly implemented rule are calculated.
# Other D1-D60 divisions remain present in the API as unavailable.
SUPPORTED_VARGA_DIVISIONS = frozenset({
    1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12,
    16, 20, 24, 27, 30, 40, 45, 60,
})


def varga_sign(longitude, division):

    if (
        isinstance(division, bool)
        or not isinstance(division, int)
        or not 1 <= division <= 60
    ):
        raise ValueError("वर्ग संख्या 1 देखि 60 सम्म हुनुपर्छ।")

    if division not in SUPPORTED_VARGA_DIVISIONS:
        raise ValueError(
            f"D{division} को प्रमाणित गणना सूत्र अहिले उपलब्ध छैन।"
        )

    longitude = normalize(longitude)

    rashi = int(longitude // 30)

    degree = longitude % 30.0

    if division == 1:
        return rashi

    if division == 2:

        first = degree < 15.0

        if rashi % 2 == 0:
            return 4 if first else 3

        return 3 if first else 4

    part = min(
        division - 1,
        int((degree / 30.0) * division + 1e-10)
    )

    if division == 3:
        return (rashi + part * 4) % 12

    if division == 4:
        return (rashi + part * 3) % 12

    if division == 5:
        odd_starts = (0, 10, 8, 2, 6)
        even_starts = (1, 5, 11, 9, 7)
        starts = odd_starts if rashi % 2 == 0 else even_starts
        return starts[part]

    if division == 6:
        start = 0 if rashi % 2 == 0 else 6
        return (start + part) % 12

    if division == 8:
        starts = {
            0: 0,
            1: 8,
            2: 4,
        }
        return (starts[rashi % 3] + part) % 12

    if division == 11:
        start = (-rashi) % 12
        return (start + part) % 12

    if division == 7:

        start = (
            rashi
            if rashi % 2 == 0
            else (rashi + 6) % 12
        )

        return (start + part) % 12

    if division == 9:

        modality = rashi % 3

        if modality == 0:
            start = rashi

        elif modality == 1:
            start = (rashi + 8) % 12

        else:
            start = (rashi + 4) % 12

        return (start + part) % 12

    if division == 10:

        start = (
            rashi
            if rashi % 2 == 0
            else (rashi + 8) % 12
        )

        return (start + part) % 12

    if division == 12:
        return (rashi + part) % 12

    if division == 16:

        starts = {
            0: 0,
            1: 4,
            2: 8,
        }

        return (starts[rashi % 3] + part) % 12

    if division == 20:

        starts = {
            0: 0,
            1: 8,
            2: 4,
        }

        return (starts[rashi % 3] + part) % 12

    if division == 24:

        start = 4 if rashi % 2 == 0 else 3

        return (start + part) % 12

    if division == 27:

        starts = {
            0: 0,
            1: 3,
            2: 6,
            3: 9,
        }

        return (starts[rashi % 4] + part) % 12

    if division == 30:

        if rashi % 2 == 0:

            sections = (
                (5, 0),
                (10, 10),
                (18, 8),
                (25, 2),
                (30, 6),
            )

        else:

            sections = (
                (5, 1),
                (12, 5),
                (20, 11),
                (25, 9),
                (30, 7),
            )

        for limit, target in sections:

            if degree < limit:
                return target

        return sections[-1][1]

    if division == 40:

        start = 0 if rashi % 2 == 0 else 6

        return (start + part) % 12

    if division == 45:

        starts = {
            0: 0,
            1: 4,
            2: 8,
        }

        return (starts[rashi % 3] + part) % 12

    if division == 60:
        # BPHS 6.33: count Shashtiamsha from the occupied sign.
        return (rashi + part) % 12

    raise ValueError(
        f"D{division} को प्रमाणित गणना सूत्र अहिले उपलब्ध छैन।"
    )


def _varga_degree_in_sign(longitude, division):
    """Calculate degree within the divisional sign."""
    normalized = normalize(longitude)
    rashi = int(normalized // 30)
    degree = normalized % 30.0

    if division == 30:
        if rashi % 2 == 0:
            sections = (
                (5.0, 0), (10.0, 10), (18.0, 8),
                (25.0, 2), (30.0, 6),
            )
        else:
            sections = (
                (5.0, 1), (12.0, 5), (20.0, 11),
                (25.0, 9), (30.0, 7),
            )

        lower = 0.0
        for upper, _target in sections:
            if degree < upper:
                return (degree - lower) * 30.0 / (upper - lower)
            lower = upper

        return 0.0

    return (degree * division) % 30.0


def build_vargas(positions, ascendant_longitude=None):

    if not isinstance(positions, dict):
        raise ValueError("Planet positions गलत छन्।")

    chart_positions = dict(positions)

    if ascendant_longitude is not None:

        chart_positions["Ascendant"] = {
            "longitude": ascendant_longitude
        }

    result = {}

    for division in range(1, 61):

        chart = {}

        if division not in SUPPORTED_VARGA_DIVISIONS:
            result[f"D{division}"] = chart
            continue

        for name, planet in chart_positions.items():

            if (
                not isinstance(planet, dict)
                or "longitude" not in planet
            ):
                continue

            target_sign = varga_sign(
                planet["longitude"],
                division
            )

            normalized_longitude = normalize(planet["longitude"])
            degree_in_rasi = normalized_longitude % 30.0

            # D30 uses unequal Parashari segments.
            degree_in_varga = _varga_degree_in_sign(
                normalized_longitude, division
            )

            varga_longitude = (
                target_sign * 30.0 + degree_in_varga
            ) % 360.0

            chart[name] = {
                "sign": SIGNS[target_sign],
                "sign_en": ENGLISH_SIGNS[target_sign],
                "sign_index": target_sign,
                "longitude": round(varga_longitude, 9),
                "degree_in_sign": round(degree_in_varga, 9),
                "source_longitude": round(normalized_longitude, 9),
                "source_degree_in_sign": round(degree_in_rasi, 9),
                "source_degree_in_sign_exact": degree_in_rasi,
            }

        result[f"D{division}"] = chart

    return result


# ==================================================
# PLANETARY ASPECTS
# ==================================================

def get_aspects(positions, ascendant_sign=None, calculated=None):
    """Return the legacy UI shape from the shared aspect calculation."""
    result = calculated
    if result is None:
        result = calculate_parashari_aspects(
            positions,
            ascendant_sign
        )

    output = {}
    for item in result.get("items", []):
        source = item["source_planet"]
        output.setdefault(source, []).append({
            "aspect": item["aspect_number"],
            "sign": item["target_sign_np"],
            "sign_index": item["target_sign_index"],
        })

    return output


# ==================================================
# DATE, TIME AND LOCATION
# ==================================================

def get_birth_julian(
    date_text,
    time_text,
    lat,
    lon,
    timezone_name=None
):

    try:

        parsed = parse_birth_datetime(
            birth_date=date_text,
            birth_time=time_text,
            latitude=lat,
            longitude=lon,
            timezone_name=timezone_name,
        )

        utc_birth = parsed["utc_datetime_object"]

        utc_hour = (
            utc_birth.hour
            + utc_birth.minute / 60.0
            + utc_birth.second / 3600.0
            + utc_birth.microsecond / 3600000000.0
        )

        jd = swe.julday(
            utc_birth.year,
            utc_birth.month,
            utc_birth.day,
            utc_hour,
            swe.GREG_CAL
        )

        return (
            jd,
            parsed["timezone"],
            parsed["local_datetime"],
            parsed["utc_datetime"]
        )

    except LocationTimeError as exc:

        raise ValueError(str(exc)) from exc

    except (TypeError, ValueError, KeyError) as exc:

        raise ValueError(
            f"जन्म मिति, समय वा स्थान गलत छ: {exc}"
        ) from exc


# ==================================================
# PLANET CALCULATIONS
# ==================================================

def calculate_planets(jd):
    # pyswisseph ephemeris configuration is thread-local.
    # Reconfigure it inside every request worker before calculation.
    swe.set_ephe_path(EPHEMERIS_SETUP["data_directory"])
    swe.set_sid_mode(swe.SIDM_LAHIRI)

    positions = {}

    for name, planet_id in PLANETS.items():
        try:
            values, retflag = swe.calc_ut(jd, planet_id, FLAGS)

            # Equatorial coordinates are calculated separately.
            # FLG_SIDEREAL is intentionally omitted: declination
            # is referred to the celestial equator, not the sidereal
            # ecliptic longitude used by the chart.
            equatorial_flags = (
                (FLAGS & ~swe.FLG_SIDEREAL)
                | swe.FLG_EQUATORIAL
            )
            equatorial_values, equatorial_retflag = swe.calc_ut(
                jd, planet_id, equatorial_flags
            )
            if not (equatorial_retflag & swe.FLG_SWIEPH):
                raise RuntimeError(
                    f"{name}: equatorial calculation did not use Swiss Ephemeris"
                )

        except Exception:
            app.logger.exception(
                "Swiss Ephemeris calculation exception: "
                "planet=%s jd=%.12f pid=%s flags=%s ephe=%s",
                name,
                jd,
                os.getpid(),
                FLAGS,
                EPHEMERIS_SETUP.get("data_directory"),
            )
            raise

        # Reject Moshier or any non-Swiss-Ephemeris result.
        if not (retflag & swe.FLG_SWIEPH):
            app.logger.error(
                "Swiss Ephemeris fallback detected: "
                "planet=%s jd=%.12f pid=%s requested_flags=%s "
                "returned_flags=%s ephe=%s",
                name,
                jd,
                os.getpid(),
                FLAGS,
                retflag,
                EPHEMERIS_SETUP.get("data_directory"),
            )

            raise RuntimeError(
                f"{name}: Swiss Ephemeris data प्रयोग भएन। "
                "Moshier fallback वा अर्को calculation method "
                "प्रयोग भएको हुन सक्छ। "
                "Ephemeris ZIP र data files जाँच गर्नुहोस्।"
            )

        longitude = normalize(values[0])
        speed = values[3]

        details = sign_details(longitude)
        nak = nakshatra_details(longitude)

        positions[name] = {
            "longitude": longitude,
            "latitude": round(values[1], 6),
            "equatorial_declination_degrees": round(
                float(equatorial_values[1]), 6
            ),
            "distance": round(values[2], 6),
            "speed": round(speed, 6),
            "retrograde": speed < 0,

            # Calculation source information
            "calculation_flags": int(retflag),
            "ephemeris_source": "Swiss Ephemeris",

            "sign": details["sign"],
            "sign_en": details["sign_en"],
            "sign_index": details["sign_index"],
            "degree_in_sign": details["degree_in_sign"],
            "degree_text": details["degree_text"],

            "nakshatra": nak["name"],
            "nakshatra_number": nak["index"],
            "pada": nak["pada"],

            "dignity": planet_dignity(
                name,
                details["sign_index"],
                longitude % 30.0
            ),
        }

    rahu = positions["Rahu"]

    ketu_longitude = normalize(
        rahu["longitude"] + 180
    )

    ketu_details = sign_details(ketu_longitude)
    ketu_nak = nakshatra_details(ketu_longitude)
    ketu_speed = rahu["speed"]

    positions["Ketu"] = {
        "longitude": ketu_longitude,
        "latitude": 0,
        "equatorial_declination_degrees": round(
            -float(rahu["equatorial_declination_degrees"]), 6
        ),
        "distance": 0,
        "speed": ketu_speed,
        "retrograde": ketu_speed < 0,

        # Ketu is derived from the calculated Rahu position.
        "calculation_flags": int(rahu["calculation_flags"]),
        "ephemeris_source": "Derived from Swiss Ephemeris Mean Rahu",

        "sign": ketu_details["sign"],
        "sign_en": ketu_details["sign_en"],
        "sign_index": ketu_details["sign_index"],
        "degree_in_sign": ketu_details["degree_in_sign"],
        "degree_text": ketu_details["degree_text"],

        "nakshatra": ketu_nak["name"],
        "nakshatra_number": ketu_nak["index"],
        "pada": ketu_nak["pada"],

        "dignity": "तटस्थ",
    }

    return positions


# ==================================================
# ASCENDANT AND HOUSES
# ==================================================

def calculate_houses(jd, lat, lon):

    """Calculate sidereal Ascendant and Placidus cusps."""

    try:

        cusps, ascmc = swe.houses_ex(
            jd,
            lat,
            lon,
            b"P",
            swe.FLG_SIDEREAL
        )

        ascendant = normalize(ascmc[0])

        mc = normalize(ascmc[1])

        house_list = []

        for index, cusp in enumerate(cusps):

            details = sign_details(cusp)

            house_list.append({
                "house": index + 1,
                "longitude": normalize(cusp),
                "sign": details["sign"],
                "sign_en": details["sign_en"],
                "degree": details["degree_in_sign"],
                "house_system": "Placidus",
            })

        if len(house_list) != 12:
            raise ValueError("१२ वटा भाव प्राप्त भएनन्।")

        return ascendant, mc, house_list

    except Exception as error:

        raise ValueError(
            "यस जन्मस्थान र समयका लागि Placidus भाव "
            "गणना हुन सकेन। "
            f"विवरण: {str(error)}"
        ) from error


def assign_houses(positions, ascendant_sign):

    """Assign Whole Sign houses."""

    for planet in positions.values():

        house_number = (
            (planet["sign_index"] - ascendant_sign) % 12
        ) + 1

        planet["house"] = house_number

        planet["whole_sign_house"] = house_number

        planet["house_method"] = "Whole Sign"


# ==================================================
# COMBUSTION
# ==================================================

def combustion_status(name, positions):

    if name in ("Sun", "Rahu", "Ketu"):
        return False

    sun = positions["Sun"]["longitude"]

    planet = positions[name]["longitude"]

    difference = abs(
        (sun - planet + 180) % 360 - 180
    )

    limits = {
        "Moon": 12,
        "Mars": 17,
        "Mercury": 14,
        "Jupiter": 11,
        "Venus": 10,
        "Saturn": 15,
    }

    return difference <= limits.get(name, 10)


# ==================================================
# BASIC PANCHANG
# ==================================================

def calculate_panchang(jd, positions):

    sun = positions["Sun"]["longitude"]

    moon = positions["Moon"]["longitude"]

    elongation = normalize(moon - sun)

    tithi_number = min(
        int(elongation / 12) + 1,
        30
    )

    paksha = (
        "शुक्ल पक्ष"
        if tithi_number <= 15
        else "कृष्ण पक्ष"
    )

    tithi_names = [
        "प्रतिपदा", "द्वितीया", "तृतीया", "चतुर्थी",
        "पञ्चमी", "षष्ठी", "सप्तमी", "अष्टमी",
        "नवमी", "दशमी", "एकादशी", "द्वादशी",
        "त्रयोदशी", "चतुर्दशी", "पूर्णिमा",
    ]

    tithi_name = (
        "अमावस्या"
        if tithi_number == 30
        else tithi_names[(tithi_number - 1) % 15]
    )

    yoga_value = normalize(sun + moon)

    yoga_names = [
        "विष्कम्भ", "प्रीति", "आयुष्मान", "सौभाग्य",
        "शोभन", "अतिगण्ड", "सुकर्मा", "धृति",
        "शूल", "गण्ड", "वृद्धि", "ध्रुव",
        "व्याघात", "हर्षण", "वज्र", "सिद्धि",
        "व्यतीपात", "वरीयान", "परिघ", "शिव",
        "सिद्ध", "साध्य", "शुभ", "शुक्ल",
        "ब्रह्म", "इन्द्र", "वैधृति",
    ]

    yoga_number = min(
        int(yoga_value / (360.0 / 27.0)),
        26
    )

    karana_number = int(elongation / 6)

    karana_names = [
        "बव", "बालव", "कौलव", "तैतिल",
        "गर", "वणिज", "विष्टि"
    ]

    if karana_number == 0:

        karana = "किंस्तुघ्न"

    elif karana_number >= 57:

        fixed_karanas = [
            "शकुनि",
            "चतुष्पद",
            "नाग"
        ]

        karana = fixed_karanas[
            min(karana_number - 57, 2)
        ]

    else:

        karana = karana_names[
            (karana_number - 1) % 7
        ]

    nak = nakshatra_details(moon)

    return {
        "tithi_number": tithi_number,
        "tithi": tithi_name,
        "paksha": paksha,
        "nakshatra": nak["name"],
        "nakshatra_pada": nak["pada"],
        "yoga": yoga_names[yoga_number],
        "karana": karana,
        "note": (
            "यो जन्मसमयको आधारभूत पञ्चाङ्ग विवरण हो। "
            "दैनिक सूर्योदयमा आधारित पूर्ण पञ्चाङ्गका लागि "
            "नेपाली पात्रोको पञ्चाङ्ग सुविधा प्रयोग गर्नुहोस्।"
        ),
    }


# ==================================================
# COMMON BIRTH INPUT
# ==================================================
# COMMON BIRTH INPUT
# ==================================================

def get_birth_data(data):

    if not isinstance(data, dict):
        raise ValueError("जन्म विवरणको ढाँचा गलत छ।")

    date_value = data.get("date")
    bs_date_value = data.get("bs_date")
    if bs_date_value:
        normalized_bs, converted_ad = parse_bs_date(bs_date_value)
        data["bs_date"] = normalized_bs
        data["date"] = converted_ad.isoformat()
        date_value = data["date"]

    time_value = data.get("time")

    if not date_value or not time_value:
        raise ValueError("जन्ममिति र जन्मसमय आवश्यक छ।")

    try:

        lat = float(data.get("lat"))

        lon = float(data.get("lon"))

    except (TypeError, ValueError):

        raise ValueError(
            "जन्मस्थानको अक्षांश र देशान्तर आवश्यक छ।"
        )

    if not math.isfinite(lat) or not -90 <= lat <= 90:
        raise ValueError("अक्षांश गलत छ।")

    if not math.isfinite(lon) or not -180 <= lon <= 180:
        raise ValueError("देशान्तर गलत छ।")

    jd, timezone_name, local_time, utc_time = get_birth_julian(
        date_value,
        time_value,
        lat,
        lon,
        data.get("timezone")
    )

    return (
        jd,
        lat,
        lon,
        timezone_name,
        local_time,
        utc_time
    )


# ==================================================
# HOME AND HEALTH
# ==================================================


@app.route("/")
def home():

    return render_template("index.html")


@app.route("/jyotish")
def jyotish():

    return render_template("jyotish.html")


@app.route("/health")
def health():

    return jsonify({
        "status": "ok",
        "service": "Nepali Jyotish",
        "version": "2.5",
        "ephemeris": "Swiss Ephemeris",
        "ephemeris_setup": EPHEMERIS_SETUP,
    })


# ==================================================
# EPHEMERIS VALIDATION API
# ==================================================

@app.route("/api/ephemeris-files", methods=["GET"])
def ephemeris_files_diagnostic():
    """Read-only comparison of ZIP and extracted ephemeris files."""

    import hashlib
    import zipfile
    from pathlib import Path
    from ephemeris_setup import ZIP_PATH, EPHE_DIR, REQUIRED_FILES

    try:
        if not ZIP_PATH.is_file():
            raise FileNotFoundError("Ephemeris ZIP file is missing.")

        results = []

        with zipfile.ZipFile(ZIP_PATH, "r") as archive:
            for member in REQUIRED_FILES:
                info = archive.getinfo(member)
                zip_data = archive.read(member)
                filename = Path(member).name
                extracted_path = EPHE_DIR / filename

                zip_hash = hashlib.sha256(zip_data).hexdigest()

                item = {
                    "file": filename,
                    "zip_size": info.file_size,
                    "zip_sha256": zip_hash,
                    "extracted_exists": extracted_path.is_file(),
                }

                if extracted_path.is_file():
                    extracted_data = extracted_path.read_bytes()
                    extracted_hash = hashlib.sha256(extracted_data).hexdigest()

                    item.update({
                        "extracted_size": len(extracted_data),
                        "extracted_sha256": extracted_hash,
                        "size_match": len(extracted_data) == info.file_size,
                        "hash_match": extracted_hash == zip_hash,
                        "match": (
                            len(extracted_data) == info.file_size
                            and extracted_hash == zip_hash
                        ),
                    })
                else:
                    item["match"] = False

                results.append(item)

        return jsonify({
            "success": True,
            "read_only": True,
            "zip_exists": True,
            "files": results,
            "all_files_match": all(
                item["match"] for item in results
            ),
        }), 200

    except Exception as error:
        app.logger.exception("Ephemeris file diagnostic failed")
        return jsonify({
            "success": False,
            "error": str(error),
        }), 500


@app.route("/api/ephemeris-test", methods=["GET"])
def ephemeris_test():

    try:

        result = run_j2000_test()

        return jsonify({
            "success": True,
            "result": result,
        }), 200

    except Exception as error:

        app.logger.exception(
            "Ephemeris validation failed"
        )

        return jsonify({
            "success": False,
            "error": str(error),
        }), 500


@app.route("/api/ephemeris-test/custom", methods=["GET"])
def ephemeris_custom_test():
    """Diagnose the known birth-date UTC epoch against both calculation paths."""

    reference_time = datetime(1994, 5, 14, 13, 45, 0)
    jd = swe.julday(
        reference_time.year,
        reference_time.month,
        reference_time.day,
        13.75,
        swe.GREG_CAL
    )

    try:
        validation_result = run_custom_test(
            1994, 5, 14, hour=13, minute=45
        )
    except Exception as error:
        validation_result = {
            "passed": False,
            "error": str(error),
        }

    app_calculation = {}
    for name, planet_id in PLANETS.items():
        try:
            values, returned_flags = swe.calc_ut(
                jd, planet_id, FLAGS
            )
            app_calculation[name] = {
                "longitude": round(normalize(values[0]), 10),
                "calculation_flags": int(returned_flags),
                "swiss_ephemeris_used": bool(
                    returned_flags & swe.FLG_SWIEPH
                ),
                "error": None,
            }
        except Exception as error:
            app_calculation[name] = {
                "calculation_flags": None,
                "swiss_ephemeris_used": False,
                "error": str(error),
            }

    try:
        calculate_planets(jd)
        production_calculation = {
            "passed": True,
            "error": None,
        }
    except Exception as error:
        production_calculation = {
            "passed": False,
            "error": str(error),
        }

    return jsonify({
        "success": True,
        "test_name": "1994-05-14 13:45 UTC Ephemeris Diagnostic",
        "reference_utc": "1994-05-14T13:45:00+00:00",
        "julian_day": jd,
        "validation_engine": validation_result,
        "app_calculation_flags": app_calculation,
        "production_calculation": production_calculation,
    }), 200


# ==================================================
# GEOCODING API
# ==================================================

@app.route("/api/geocode", methods=["GET"])
def geocode():

    query = request.args.get("q", "").strip()

    if len(query) < 2:

        return jsonify({
            "results": [],
            "success": True,
            "count": 0,
        })

    results = []

    seen = set()

    def add_result(
        name,
        admin1,
        country,
        lat,
        lon,
        timezone_name=None,
        admin2=""
    ):

        try:

            lat = float(lat)

            lon = float(lon)

            if not math.isfinite(lat) or not math.isfinite(lon):
                return

            if not (-90 <= lat <= 90 and -180 <= lon <= 180):
                return

            key = (
                round(lat, 5),
                round(lon, 5)
            )

            if key in seen:
                return

            seen.add(key)

            if not timezone_name:

                try:

                    timezone_name = tf.timezone_at(
                        lat=lat,
                        lng=lon
                    )

                except Exception:

                    timezone_name = None

            if (
                not timezone_name
                and country
                and str(country).lower() in ("nepal", "नेपाल")
            ):

                timezone_name = "Asia/Kathmandu"

            results.append({
                "name": str(name or "Unknown"),
                "admin1": str(admin1 or ""),
                "admin2": str(admin2 or ""),
                "country": str(country or ""),
                "lat": lat,
                "lon": lon,
                "timezone": timezone_name or "",
            })

        except (TypeError, ValueError):

            return

    # नेपालका स्थानीय तह: विद्यमान verified coordinate matching पुनः प्रयोग
    try:
        with app.test_request_context(
            "/api/nepal/local-levels",
            query_string={"q": query}
        ):
            local_response = get_local_levels()

        if isinstance(local_response, tuple):
            local_response = local_response[0]

        local_payload = local_response.get_json() or {}

        if local_payload.get("success"):
            for item in local_payload.get("results", []):
                if not item.get("coordinates_available"):
                    continue

                lat = item.get("latitude")
                lon = item.get("longitude")

                if lat is None or lon is None:
                    continue

                add_name = (
                    item.get("name_ne")
                    or item.get("name_en")
                    or ""
                ).strip().rstrip(" ।.,")

                add_result(
                    add_name,
                    item.get("province_ne")
                    or item.get("province_name_en")
                    or "",
                    "Nepal",
                    lat,
                    lon,
                    timezone_name="Asia/Kathmandu",
                    admin2=(
                        item.get("district_name_ne")
                        or item.get("district_name_en")
                        or item.get("district")
                        or ""
                    ),
                )

    except Exception:
        app.logger.warning(
            "Nepal local-level geocoding failed",
            exc_info=True
        )

    if not results:
        # Photon geocoding

        try:

            photon_response = requests.get(
                "https://photon.komoot.io/api/",
                params={
                    "q": query,
                    "limit": 15,
                    "lang": "en",
                },
                headers={
                    "User-Agent": "NepaliJyotish/2.5 location-search"
                },
                timeout=8,
            )

            if photon_response.ok:

                for feature in photon_response.json().get("features", []):

                    properties = feature.get("properties") or {}

                    coordinates = (
                        feature.get("geometry") or {}
                    ).get("coordinates") or []

                    if (
                        not isinstance(coordinates, (list, tuple))
                        or len(coordinates) < 2
                    ):
                        continue

                    lon, lat = coordinates[0], coordinates[1]

                    add_result(
                        properties.get("name", ""),
                        properties.get("state")
                        or properties.get("county")
                        or "",
                        properties.get("country", ""),
                        lat,
                        lon,
                        admin2=(
                            properties.get("district")
                            or properties.get("county")
                            or ""
                        ),
                    )

        except (
            requests.RequestException,
            ValueError,
            TypeError
        ):

            app.logger.warning(
                "Photon geocoding request failed",
                exc_info=True
            )

        # Open-Meteo geocoding fallback

        try:

            openmeteo_response = requests.get(
                "https://geocoding-api.open-meteo.com/v1/search",
                params={
                    "name": query,
                    "count": 15,
                    "language": "en",
                    "format": "json",
                },
                timeout=8,
            )

            if openmeteo_response.ok:

                for item in (
                    openmeteo_response.json().get("results") or []
                ):

                    add_result(
                        item.get("name", ""),
                        item.get("admin1", ""),
                        item.get("country", ""),
                        item.get("latitude"),
                        item.get("longitude"),
                        timezone_name=item.get("timezone"),
                        admin2=item.get("admin2", ""),
                    )

        except (
            requests.RequestException,
            ValueError,
            TypeError
        ):

            app.logger.warning(
                "Open-Meteo geocoding request failed",
                exc_info=True
            )

    return jsonify({
        "success": True,
        "count": len(results),
        "results": results,
    })


# ==================================================
# MAIN CHART API
# ==================================================

@app.route("/api/chart", methods=["POST"])
def chart():

    try:
        chart_stage = "request_received"

        data = request.get_json(silent=True) or {}

        chart_stage = "birth_data"
        jd, lat, lon, timezone_name, local_time, utc_time = (
            get_birth_data(data)
        )

        chart_stage = "planet_calculation"
        positions = calculate_planets(jd)

        chart_stage = "house_calculation"
        asc, mc, houses = calculate_houses(
            jd,
            lat,
            lon
        )

        asc_details = sign_details(asc)

        mc_details = sign_details(mc)

        assign_houses(
            positions,
            asc_details["sign_index"]
        )

        for name in positions:

            positions[name]["combust"] = combustion_status(
                name,
                positions
            )

        moon_nak = nakshatra_details(
            positions["Moon"]["longitude"]
        )

        chart_stage = "varga_calculation"
        vargas = build_vargas(
            positions,
            ascendant_longitude=asc
        )

        varga_analysis = build_varga_analysis(vargas)

        parashari_aspect_data = calculate_parashari_aspects(
            positions,
            asc_details["sign_index"]
        )

        aspects = get_aspects(
            positions,
            asc_details["sign_index"],
            calculated=parashari_aspect_data
        )

        aspect_analysis = build_aspect_analysis(
            positions,
            asc_details["sign_index"]
        )

        conjunction_data = calculate_conjunctions(
            positions,
            display_orb=10.0
        )

        bhava_analysis = build_bhava_analysis(
            positions,
            asc_details["sign_index"],
            conjunction_data=conjunction_data,
            vargas=vargas,
        )

        life_area_analysis = build_life_area_analysis(bhava_analysis, varga_analysis)

        chart_stage = "panchanga_calculation"
        panchang = calculate_panchang(
            jd,
            positions
        )

        try:

            yogas_doshas = calculate_yogas_doshas(
                positions
            )

            yoga_calculation_status = "success"

        except Exception as error:

            app.logger.exception(
                "Yoga Dosha calculation failed"
            )

            yogas_doshas = {
                "calculation_status": "unavailable",
                "error": str(error),
            }

            yoga_calculation_status = "failed"

        return jsonify({

            "success": True,

            "birth": {
                "date": data.get("date"),
                "bs_date": data.get("bs_date", ""),
                "time": data.get("time"),
                "place": data.get("place", ""),
                "latitude": lat,
                "longitude": lon,
                "timezone": timezone_name,
                "local_datetime": local_time,
                "utc_datetime": utc_time,
                "julian_day": jd,
            },

            "ayanamsa": round(
                swe.get_ayanamsa_ut(jd),
                6
            ),

            "ascendant": {
                **asc_details,
                "nakshatra": nakshatra_details(asc)["name"],
                "pada": nakshatra_details(asc)["pada"],
            },

            "midheaven": mc_details,

            "moon_sign": positions["Moon"]["sign"],

            "moon_nakshatra": moon_nak,

            "planets": positions,

            "houses": houses,

            "aspects": aspects,

            "aspect_analysis": aspect_analysis,

            "parashari_aspect_data": parashari_aspect_data,

            "conjunction_data": conjunction_data,

            "bhava_analysis": bhava_analysis,
            "life_area_analysis": life_area_analysis,

            "vargas": vargas,

            "varga_analysis": varga_analysis,

            "panchang": panchang,

            "yogas_doshas": yogas_doshas,

            "calculation": {

                "engine": "Swiss Ephemeris",

                "ephemeris_source": "Swiss Ephemeris",

                "ephemeris_setup": EPHEMERIS_SETUP,

                "ayanamsa": "Lahiri",

                "zodiac": "Sidereal",

                "house_cusp_system": "Placidus",

                "planet_house_assignment": "Whole Sign",

                "yoga_dosha_status": yoga_calculation_status,

                "varga_note": (
                    "D1-D60 उपलब्ध छन्। "
                    "केही वर्गमा परम्परागत सूत्र र "
                    "अन्य वर्गमा cyclic convention प्रयोग गरिएको छ।"
                ),

            },

        })

    except ValueError as error:

        return jsonify({
            "error": str(error)
        }), 400

    except Exception as error:

        ephe_file = "unavailable"

        try:
            file_info = swe.get_current_file_data(0)
            ephe_file = repr(file_info)
        except Exception as diagnostic_error:
            ephe_file = f"diagnostic_failed: {diagnostic_error}"

        app.logger.error(
            "CHART DIAGNOSTIC | stage=%s | pid=%s | instance=%s | "
            "jd=%s | ephemeris_file=%s | error=%s",
            chart_stage,
            os.getpid(),
            os.environ.get("RENDER_INSTANCE_ID", "unknown"),
            locals().get("jd", "unknown"),
            ephe_file,
            str(error),
            exc_info=True,
        )

        return jsonify({
            "error": "कुण्डली गणना गर्दा समस्या भयो।",
            "detail": str(error),
        }), 500


# ==================================================
# INDIVIDUAL VARGA API
# ==================================================

@app.route("/api/varga/<int:division>", methods=["POST"])
def single_varga(division):

    if not 1 <= division <= 60:

        return jsonify({
            "error": "D1 देखि D60 सम्म मात्र उपलब्ध छ।"
        }), 400

    try:

        data = request.get_json(silent=True) or {}

        jd, lat, lon, timezone_name, local_time, utc_time = (
            get_birth_data(data)
        )

        positions = calculate_planets(jd)

        asc, mc, houses = calculate_houses(
            jd,
            lat,
            lon
        )

        positions["Ascendant"] = {
            "longitude": asc
        }

        result = {}

        for name, planet in positions.items():

            sign_index = varga_sign(
                planet["longitude"],
                division
            )

            result[name] = {
                "sign": SIGNS[sign_index],
                "sign_en": ENGLISH_SIGNS[sign_index],
                "sign_index": sign_index,
            }

        return jsonify({

            "success": True,

            "division": f"D{division}",

            "chart": result,

        })

    except ValueError as error:

        return jsonify({
            "error": str(error)
        }), 400

    except Exception as error:

        app.logger.exception(
            "Varga calculation failed"
        )

        return jsonify({
            "error": "वर्ग कुण्डली निकाल्न समस्या भयो।",
            "detail": str(error),
        }), 500


# ==================================================
# ASHTAKAVARGA API
# ==================================================

@app.route("/api/strength", methods=["POST"])
def strength_api():

    try:

        data = request.get_json(silent=True) or {}

        jd, lat, lon, timezone_name, local_time, utc_time = (
            get_birth_data(data)
        )

        positions = calculate_planets(jd)

        asc, mc, houses = calculate_houses(
            jd,
            lat,
            lon
        )

        asc_details = sign_details(asc)

        result = calculate_ashtakavarga(
            positions,
            asc_details["sign_index"]
        )

        return jsonify({

            "success": True,

            "birth": {
                "date": data.get("date"),
                "bs_date": data.get("bs_date", ""),
                "time": data.get("time"),
                "place": data.get("place", ""),
                "timezone": timezone_name,
                "local_datetime": local_time,
                "utc_datetime": utc_time,
            },

            "ascendant": asc_details,

            "ashtakavarga": result,

        })

    except ValueError as error:

        return jsonify({
            "error": str(error)
        }), 400

    except Exception as error:

        app.logger.exception(
            "Ashtakavarga calculation failed"
        )

        return jsonify({
            "error": "अष्टकवर्ग गणना गर्दा समस्या भयो।",
            "detail": str(error),
        }), 500


# ==================================================
# VIMSHOTTARI DASHA API
# ==================================================

@app.route("/api/dasha", methods=["POST"])
def dasha_api():

    try:

        data = request.get_json(silent=True) or {}

        jd, lat, lon, timezone_name, local_time, utc_time = (
            get_birth_data(data)
        )

        positions = calculate_planets(jd)

        birth_datetime = datetime.fromisoformat(
            local_time
        )

        result = calculate_vimshottari(
            positions["Moon"]["longitude"],
            birth_datetime,
            include_pratyantardasha=True,
        )

        if not isinstance(result, dict):

            raise ValueError(
                "दशा गणनाबाट मान्य परिणाम प्राप्त भएन।"
            )

        if "error" in result:

            return jsonify({
                "error": result["error"]
            }), 400

        # Generate interpretation in all supported languages.
        current_periods = result.get("current_at_birth") or {}
        maha = current_periods.get("mahadasha") or {}
        antara = current_periods.get("antardasha") or {}
        pratyantara = current_periods.get("pratyantardasha") or {}

        maha_lord = maha.get("lord")
        antara_lord = antara.get("lord")
        pratyantara_lord = pratyantara.get("lord")

        result["phala_i18n"] = {}
        if maha_lord:
            for lang in ("ne", "hi", "en", "sa"):
                phala = get_dasha_phala(
                    positions,
                    maha_lord,
                    antardasha_lord=antara_lord,
                    pratyantardasha_lord=pratyantara_lord,
                    language=lang,
                )
                if phala.get("success"):
                    result["phala_i18n"][lang] = phala

        return jsonify({

            "success": True,

            "birth": {
                "date": data.get("date"),
                "bs_date": data.get("bs_date", ""),
                "time": data.get("time"),
                "place": data.get("place", ""),
                "timezone": timezone_name,
                "local_datetime": local_time,
                "utc_datetime": utc_time,
            },

            "dasha": result,

        })

    except ValueError as error:

        return jsonify({
            "error": str(error)
        }), 400

    except Exception as error:

        app.logger.exception(
            "Dasha calculation failed"
        )

        return jsonify({
            "error": "दशा गणना गर्दा समस्या भयो।",
            "detail": str(error),
        }), 500


# ==================================================
# MATCHING API
# ==================================================

@app.route("/api/match", methods=["POST"])
def match_api():

    try:

        data = request.get_json(silent=True) or {}

        boy_jd, _, _, _, _, _ = get_birth_data(
            data.get("boy", {})
        )

        boy_positions = calculate_planets(
            boy_jd
        )

        boy_moon = nakshatra_details(
            boy_positions["Moon"]["longitude"]
        )

        boy_moon_sign = boy_positions["Moon"]["sign_index"]

        girl_jd, _, _, _, _, _ = get_birth_data(
            data.get("girl", {})
        )

        girl_positions = calculate_planets(
            girl_jd
        )

        girl_moon = nakshatra_details(
            girl_positions["Moon"]["longitude"]
        )

        girl_moon_sign = girl_positions["Moon"]["sign_index"]

        result = calculate_matching(

            boy_moon["index"] - 1,

            boy_moon_sign,

            girl_moon["index"] - 1,

            girl_moon_sign,

            language=data.get("language", "ne"),

        )

        return jsonify({

            "success": True,

            "matching": result,

        })

    except ValueError as error:

        return jsonify({
            "error": str(error)
        }), 400

    except Exception as error:

        app.logger.exception(
            "Matching calculation failed"
        )

        return jsonify({
            "error": "मिलान गणना गर्दा समस्या भयो।",
            "detail": str(error),
        }), 500


# ==================================================
# MATCHING PAGE
# ==================================================

@app.route("/matching")
def matching_page():

    return render_template("matching.html")


# ==================================================
# RUN
# ==================================================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000))
    )
