import os
import requests
import swisseph as swe

from nepal_locations import nepal_locations_bp
from location_time import parse_birth_datetime, LocationTimeError
from nepali_calendar import calendar_bp
from datetime import datetime, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from timezonefinder import TimezoneFinder

from dasha import calculate_vimshottari
from strength import calculate_ashtakavarga
from ephemeris_validation import run_j2000_test

# ==================================================
# APP SETTINGS
# ==================================================

app = Flask(
    __name__,
    template_folder="templates",
    static_folder="static"
)

CORS(app)

tf = TimezoneFinder()
app.register_blueprint(calendar_bp)
app.register_blueprint(nepal_locations_bp)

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
    "मेष", "वृष", "मिथुन", "कर्कट",
    "सिंह", "कन्या", "तुला", "वृश्चिक",
    "धनु", "मकर", "कुम्भ", "मीन"
]

ENGLISH_SIGNS = [
    "Aries", "Taurus", "Gemini", "Cancer",
    "Leo", "Virgo", "Libra", "Scorpio",
    "Sagittarius", "Capricorn", "Aquarius", "Pisces"
]

NAKSHATRAS = [
    "अश्विनी", "भरणी", "कृत्तिका", "रोहिणी",
    "मृगशिरा", "आर्द्रा", "पुनर्वसु", "पुष्य",
    "आश्लेषा", "मघा", "पूर्वाफाल्गुनी", "उत्तराफाल्गुनी",
    "हस्त", "चित्रा", "स्वाती", "विशाखा",
    "अनुराधा", "ज्येष्ठा", "मूल", "पूर्वाषाढा",
    "उत्तराषाढा", "श्रवण", "धनिष्ठा", "शतभिषा",
    "पूर्वाभाद्रपदा", "उत्तराभाद्रपदा", "रेवती"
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


# ==================================================
# BASIC HELPERS
# ==================================================

def normalize(degree):
    return float(degree) % 360.0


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
        )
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
        "remaining_degrees": round(
            nak_size - position, 6
        )
    }


def planet_dignity(name, sign_index):

    if name not in EXALTATION:
        return "तटस्थ"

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

def varga_sign(longitude, division):

    if not 1 <= division <= 60:
        raise ValueError("D1 देखि D60 सम्म मात्र उपलब्ध छ।")

    longitude = normalize(longitude)

    rashi = int(longitude // 30)
    degree = longitude % 30

    if division == 1:
        return rashi

    if division == 2:
        first = int(degree // 15)

        if rashi % 2 == 0:
            return 4 if first == 0 else 3

        return 3 if first == 0 else 4

    part = min(
        division - 1,
        int((degree / 30) * division)
    )

    if division == 3:
        return (rashi + part * 4) % 12

    if division == 4:
        return (rashi + part * 3) % 12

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
        modality = rashi % 3
        start = [
            rashi,
            (rashi + 4) % 12,
            (rashi + 8) % 12
        ][modality]

        return (start + part) % 12

    if division == 20:
        modality = rashi % 3
        start = [
            rashi,
            (rashi + 8) % 12,
            (rashi + 4) % 12
        ][modality]

        return (start + part) % 12

    if division == 24:
        start = 4 if rashi % 2 == 0 else 3
        return (start + part) % 12

    if division == 27:
        element_starts = [0, 3, 6, 9]
        start = element_starts[rashi % 4]

        return (start + part) % 12

    if division == 30:

        if rashi % 2 == 0:
            sections = [
                (5, 0),
                (10, 10),
                (18, 8),
                (25, 2),
                (30, 6)
            ]
        else:
            sections = [
                (5, 1),
                (12, 5),
                (20, 11),
                (25, 9),
                (30, 7)
            ]

        for limit, target in sections:
            if degree < limit:
                return target

        return rashi

    if division == 40:
        start = 0 if rashi % 2 == 0 else 6
        return (start + part) % 12

    if division == 45:
        modality = rashi % 3
        start = [0, 4, 8][modality]

        return (start + part) % 12

    if division == 60:
        start = (
            rashi
            if rashi % 2 == 0
            else (rashi + 6) % 12
        )

        return (start + part) % 12

    # अन्य वर्गहरूको सामान्य विभाजन विधि।
    start = (
        rashi
        if rashi % 2 == 0
        else (rashi + 6) % 12
    )

    return (start + part) % 12


def build_vargas(positions):

    result = {}

    for division in range(1, 61):

        chart = {}

        for name, planet in positions.items():

            target_sign = varga_sign(
                planet["longitude"],
                division
            )

            chart[name] = {
                "sign": SIGNS[target_sign],
                "sign_en": ENGLISH_SIGNS[target_sign],
                "sign_index": target_sign
            }

        result[f"D{division}"] = chart

    return result


# ==================================================
# PLANETARY ASPECTS
# ==================================================

def get_aspects(positions, ascendant_sign=None):

    rules = {
        "Sun": [7],
        "Moon": [7],
        "Mars": [4, 7, 8],
        "Mercury": [7],
        "Jupiter": [5, 7, 9],
        "Venus": [7],
        "Saturn": [3, 7, 10],
        "Rahu": [5, 7, 9],
        "Ketu": [5, 7, 9]
    }

    output = {}

    for name, data in positions.items():

        source = data["sign_index"]
        targets = []

        for aspect in rules.get(name, [7]):

            target = (source + aspect - 1) % 12

            targets.append({
                "aspect": aspect,
                "sign": SIGNS[target],
                "sign_index": target
            })

        output[name] = targets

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
    """
    Convert local birth date and time into UTC
    and calculate Julian Day using Swiss Ephemeris.
    """

    try:
        parsed = parse_birth_datetime(
            birth_date=date_text,
            birth_time=time_text,
            latitude=lat,
            longitude=lon,
            timezone_name=timezone_name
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

    except (TypeError, ValueError) as exc:
        raise ValueError(
            f"जन्म मिति, समय वा स्थान गलत छ: {exc}"
        ) from exc


# ==================================================
# PLANET CALCULATIONS
# ==================================================

def calculate_planets(jd):

    positions = {}

    for name, planet_id in PLANETS.items():

        values, retflag = swe.calc_ut(
            jd,
            planet_id,
            FLAGS
        )

        longitude = normalize(values[0])
        speed = values[3]

        details = sign_details(longitude)
        nak = nakshatra_details(longitude)

        positions[name] = {
            "longitude": longitude,
            "latitude": round(values[1], 6),
            "distance": round(values[2], 6),
            "speed": round(speed, 6),
            "retrograde": speed < 0,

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
                details["sign_index"]
            )
        }

    # Ketu is 180 degrees opposite Rahu.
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
        "distance": 0,
        "speed": ketu_speed,
        "retrograde": ketu_speed < 0,

        "sign": ketu_details["sign"],
        "sign_en": ketu_details["sign_en"],
        "sign_index": ketu_details["sign_index"],

        "degree_in_sign": ketu_details["degree_in_sign"],
        "degree_text": ketu_details["degree_text"],

        "nakshatra": ketu_nak["name"],
        "nakshatra_number": ketu_nak["index"],
        "pada": ketu_nak["pada"],

        "dignity": "तटस्थ"
    }

    return positions


# ==================================================
# ASCENDANT AND HOUSES
# ==================================================

def calculate_houses(jd, lat, lon):

    """
    Calculate actual sidereal Ascendant and Placidus cusps.

    If Swiss Ephemeris cannot calculate the requested
    house system, return an error instead of using
    the Sun longitude as a fake Ascendant.
    """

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
                "degree": details["degree_in_sign"]
            })

        return ascendant, mc, house_list

    except Exception as error:

        raise ValueError(
            "यस जन्मस्थान र समयका लागि Placidus भाव गणना "
            f"हुन सकेन। विवरण: {str(error)}"
        )


def assign_houses(positions, ascendant_sign):

    """
    Assign whole-sign houses.

    This is explicitly labelled Whole Sign.
    It is not the same as Placidus house placement.
    """

    for name, planet in positions.items():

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
        "Saturn": 15
    }

    return difference <= limits.get(name, 10)


# ==================================================
# PANCHANG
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
        "त्रयोदशी", "चतुर्दशी", "पूर्णिमा"
    ]

    if tithi_number == 30:
        tithi_name = "अमावस्या"
    else:
        tithi_name = tithi_names[
            (tithi_number - 1) % 15
        ]

    yoga_value = normalize(sun + moon)

    yoga_names = [
        "विष्कम्भ", "प्रीति", "आयुष्मान", "सौभाग्य",
        "शोभन", "अतिगण्ड", "सुकर्मा", "धृति",
        "शूल", "गण्ड", "वृद्धि", "ध्रुव",
        "व्याघात", "हर्षण", "वज्र", "सिद्धि",
        "व्यतीपात", "वरीयान", "परिघ", "शिव",
        "सिद्ध", "साध्य", "शुभ", "शुक्ल",
        "ब्रह्म", "इन्द्र", "वैधृति"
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
            "यो आधारभूत पञ्चाङ्ग विवरण हो। "
            "सूर्योदयअनुसारको पूर्ण पञ्चाङ्ग "
            "अझै थप्न बाँकी छ।"
        )
    }


# ==================================================
# COMMON BIRTH INPUT
# ==================================================

def get_birth_data(data):

    date_value = data.get("date")
    time_value = data.get("time")

    if not date_value or not time_value:
        raise ValueError(
            "जन्ममिति र जन्मसमय आवश्यक छ।"
        )

    try:
        lat = float(data.get("lat"))
        lon = float(data.get("lon"))
    except (TypeError, ValueError):
        raise ValueError(
            "जन्मस्थानको अक्षांश र देशान्तर आवश्यक छ।"
        )

    if not -90 <= lat <= 90:
        raise ValueError("अक्षांश गलत छ।")

    if not -180 <= lon <= 180:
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
        "version": "2.1"
    })
    # ==================================================
# EPHEMERIS VALIDATION API
# ==================================================

@app.route("/api/ephemeris-test", methods=["GET"])
def ephemeris_test():

    try:

        result = run_j2000_test()

        return jsonify({
            "success": True,
            "result": result
        }), 200

    except Exception as error:

        app.logger.exception(
            "Ephemeris validation failed"
        )

        return jsonify({
            "success": False,
            "error": str(error)
        }), 500


# ==================================================
# GEOCODING API
# ==================================================

@app.route("/api/geocode", methods=["GET"])
def geocode():
    query = request.args.get("q", "").strip()

    if len(query) < 2:
        return jsonify({
            "results": [],
            "success": True
        })

    results = []
    seen = set()

    def add_result(name, admin1, country, lat, lon, timezone_name=None, admin2=""):
        try:
            lat = float(lat)
            lon = float(lon)

            if not (-90 <= lat <= 90 and -180 <= lon <= 180):
                return

            key = (round(lat, 5), round(lon, 5))

            if key in seen:
                return

            seen.add(key)

            if not timezone_name:
                timezone_name = tf.timezone_at(
                    lat=lat,
                    lng=lon
                )

            if not timezone_name and country and country.lower() in (
                "nepal", "नेपाल"
            ):
                timezone_name = "Asia/Kathmandu"

            results.append({
                "name": str(name or "Unknown"),
                "admin1": str(admin1 or ""),
                "admin2": str(admin2 or ""),
                "country": str(country or ""),
                "lat": lat,
                "lon": lon,
                "timezone": timezone_name or ""
            })

        except (TypeError, ValueError):
            return

    # -----------------------------------------
    # SOURCE 1: PHOTON / OPENSTREETMAP
    # -----------------------------------------

    try:
        photon_response = requests.get(
            "https://photon.komoot.io/api/",
            params={
                "q": query,
                "limit": 15,
                "lang": "en"
            },
            headers={
                "User-Agent": "NepaliJyotish/2.1 location-search"
            },
            timeout=8
        )

        if photon_response.ok:
            photon_data = photon_response.json()

            for feature in photon_data.get("features", []):
                properties = feature.get("properties", {})
                coordinates = feature.get(
                    "geometry", {}
                ).get("coordinates", [])

                if len(coordinates) < 2:
                    continue

                lon, lat = coordinates[0], coordinates[1]

                name = properties.get("name", "")

                admin1 = (
                    properties.get("state")
                    or properties.get("county")
                    or ""
                )

                admin2 = (
                    properties.get("district")
                    or properties.get("county")
                    or ""
                )

                country = properties.get("country", "")

                add_result(
                    name=name,
                    admin1=admin1,
                    admin2=admin2,
                    country=country,
                    lat=lat,
                    lon=lon
                )

    except (requests.RequestException, ValueError):
        pass

    # -----------------------------------------
    # SOURCE 2: OPEN-METEO FALLBACK
    # -----------------------------------------

    try:
        openmeteo_response = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={
                "name": query,
                "count": 15,
                "language": "en",
                "format": "json"
            },
            timeout=8
        )

        if openmeteo_response.ok:
            openmeteo_data = openmeteo_response.json()

            for item in openmeteo_data.get("results", []):
                add_result(
                    name=item.get("name", ""),
                    admin1=item.get("admin1", ""),
                    admin2=item.get("admin2", ""),
                    country=item.get("country", ""),
                    lat=item.get("latitude"),
                    lon=item.get("longitude"),
                    timezone_name=item.get("timezone")
                )

    except (requests.RequestException, ValueError):
        pass

    return jsonify({
        "success": True,
        "count": len(results),
        "results": results
    })


# ==================================================
# MAIN CHART API
# ==================================================

@app.route("/api/chart", methods=["POST"])
def chart():

    try:

        data = request.get_json(silent=True) or {}

        (
            jd,
            lat,
            lon,
            timezone_name,
            local_time,
            utc_time
        ) = get_birth_data(data)

        positions = calculate_planets(jd)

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

        vargas = build_vargas(positions)

        aspects = get_aspects(
            positions,
            asc_details["sign_index"]
        )

        panchang = calculate_panchang(
            jd,
            positions
        )

        return jsonify({

            "success": True,

            "birth": {
                "date": data.get("date"),
                "time": data.get("time"),
                "place": data.get("place", ""),
                "latitude": lat,
                "longitude": lon,
                "timezone": timezone_name,
                "local_datetime": local_time,
                "utc_datetime": utc_time,
                "julian_day": jd
            },

            "ayanamsa": round(
                swe.get_ayanamsa_ut(jd),
                6
            ),

            "ascendant": {
                **asc_details,
                "nakshatra": nakshatra_details(asc)["name"],
                "pada": nakshatra_details(asc)["pada"]
            },

            "midheaven": mc_details,

            "moon_sign": positions["Moon"]["sign"],
            "moon_nakshatra": moon_nak,

            "planets": positions,
            "houses": houses,
            "aspects": aspects,
            "vargas": vargas,
            "panchang": panchang,

            "calculation": {
                "engine": "Swiss Ephemeris",
                "ayanamsa": "Lahiri",
                "zodiac": "Sidereal",
                "house_cusp_system": "Placidus",
                "planet_house_assignment": "Whole Sign",
                "varga_note": (
                    "D1-D60 उपलब्ध छन्। सबै वर्गको "
                    "परम्परागत गणना विधिको स्वतन्त्र "
                    "प्रमाणीकरण अझै आवश्यक छ।"
                )
            }
        })

    except ValueError as error:

        return jsonify({
            "error": str(error)
        }), 400

    except Exception as error:

        app.logger.exception(
            "Chart calculation failed"
        )

        return jsonify({
            "error": "कुण्डली गणना गर्दा समस्या भयो।",
            "detail": str(error)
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

        (
            jd,
            lat,
            lon,
            timezone_name,
            local_time,
            utc_time
        ) = get_birth_data(data)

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
                "sign_index": sign_index
            }

        return jsonify({
            "success": True,
            "division": f"D{division}",
            "chart": result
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
            "detail": str(error)
        }), 500


# ==================================================
# ASHTAKAVARGA API
# ==================================================

@app.route("/api/strength", methods=["POST"])
def strength_api():

    try:

        data = request.get_json(silent=True) or {}

        (
            jd,
            lat,
            lon,
            timezone_name,
            local_time,
            utc_time
        ) = get_birth_data(data)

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
                "time": data.get("time"),
                "place": data.get("place", ""),
                "timezone": timezone_name,
                "local_datetime": local_time,
                "utc_datetime": utc_time
            },

            "ascendant": asc_details,
            "ashtakavarga": result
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
            "detail": str(error)
        }), 500


# ==================================================
# VIMSHOTTARI DASHA API
# ==================================================

@app.route("/api/dasha", methods=["POST"])
def dasha_api():

    try:

        data = request.get_json(silent=True) or {}

        (
            jd,
            lat,
            lon,
            timezone_name,
            local_time,
            utc_time
        ) = get_birth_data(data)

        positions = calculate_planets(jd)

        moon_longitude = positions["Moon"]["longitude"]

        birth_datetime = datetime.fromisoformat(
            local_time
        )

        result = calculate_vimshottari(
            moon_longitude=moon_longitude,
            birth_datetime=birth_datetime,
            include_pratyantardasha=True
        )

        if "error" in result:

            return jsonify({
                "error": result["error"]
            }), 400

        return jsonify({

            "success": True,

            "birth": {
                "date": data.get("date"),
                "time": data.get("time"),
                "place": data.get("place", ""),
                "timezone": timezone_name,
                "local_datetime": local_time,
                "utc_datetime": utc_time
            },

            "dasha": result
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
            "detail": str(error)
        }), 500


# ==================================================
# RUN
# ==================================================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000))
    )
