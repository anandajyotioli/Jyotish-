import os
import math
import requests
import swisseph as swe

from dasha import calculate_vimshottari
from strength import calculate_ashtakavarga
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from timezonefinder import TimezoneFinder

# --------------------------------------------------
# APP SETTINGS
# --------------------------------------------------

app = Flask(__name__, template_folder="templates", static_folder="static")
CORS(app)

tf = TimezoneFinder()

swe.set_sid_mode(swe.SIDM_LAHIRI)

FLAGS = (
    swe.FLG_SWIEPH
    | swe.FLG_SIDEREAL
    | swe.FLG_SPEED
)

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

WEEKDAYS = [
    "सोमबार", "मंगलबार", "बुधबार", "बिहीबार",
    "शुक्रबार", "शनिबार", "आइतबार"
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

# --------------------------------------------------
# BASIC HELPERS
# --------------------------------------------------

def normalize(degree):
    return degree % 360


def sign_details(longitude):
    longitude = normalize(longitude)
    sign_index = int(longitude // 30)
    degree = longitude % 30

    return {
        "sign": SIGNS[sign_index],
        "sign_en": ENGLISH_SIGNS[sign_index],
        "sign_index": sign_index,
        "degree_in_sign": round(degree, 6),
        "degree_text": (
            f"{int(degree)}° "
            f"{int((degree % 1) * 60)}' "
            f"{int((((degree % 1) * 60) % 1) * 60)}''"
        )
    }


def nakshatra_details(longitude):
    longitude = normalize(longitude)

    nak_size = 360 / 27
    pada_size = nak_size / 4

    index = int(longitude / nak_size)
    position = longitude % nak_size
    pada = int(position / pada_size) + 1

    return {
        "name": NAKSHATRAS[index],
        "index": index + 1,
        "pada": pada,
        "remaining_degrees": round(nak_size - position, 6)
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


# --------------------------------------------------
# DIVISIONAL CHARTS D1-D60
# --------------------------------------------------

def varga_sign(longitude, division):
    """
    Calculates divisional sign.

    Special traditional rules are applied for major
    Parashari Vargas. Remaining divisions use an
    equal-division odd/even sign progression.
    """

    longitude = normalize(longitude)
    rashi = int(longitude // 30)
    degree = longitude % 30

    # D1
    if division == 1:
        return rashi

    # D2 Hora
    if division == 2:
        first = int(degree // 15)
        if rashi % 2 == 0:
            return 4 if first == 0 else 3
        return 3 if first == 0 else 4

    part = min(
        division - 1,
        int((degree / 30) * division)
    )

    # D3 Drekkana
    if division == 3:
        return (rashi + part * 4) % 12

    # D4 Chaturthamsa
    if division == 4:
        return (rashi + part * 3) % 12

    # D7 Saptamsa
    if division == 7:
        start = rashi if rashi % 2 == 0 else (rashi + 6) % 12
        return (start + part) % 12

    # D9 Navamsa
    if division == 9:
        modality = rashi % 3
        if modality == 0:
            start = rashi
        elif modality == 1:
            start = (rashi + 8) % 12
        else:
            start = (rashi + 4) % 12
        return (start + part) % 12

    # D10 Dasamsa
    if division == 10:
        start = rashi if rashi % 2 == 0 else (rashi + 8) % 12
        return (start + part) % 12

    # D12 Dwadashamsa
    if division == 12:
        return (rashi + part) % 12

    # D16 Shodashamsa
    if division == 16:
        modality = rashi % 3
        start = [rashi, (rashi + 4) % 12, (rashi + 8) % 12][modality]
        return (start + part) % 12

    # D20 Vimshamsa
    if division == 20:
        modality = rashi % 3
        start = [rashi, (rashi + 8) % 12, (rashi + 4) % 12][modality]
        return (start + part) % 12

    # D24 Chaturvimshamsa
    if division == 24:
        start = 4 if rashi % 2 == 0 else 3
        return (start + part) % 12

    # D27 Bhamsa
    if division == 27:
        element_starts = [0, 3, 6, 9]
        start = element_starts[rashi % 4]
        return (start + part) % 12

    # D30 Trimsamsa - unequal divisions
    if division == 30:
        if rashi % 2 == 0:
            sections = [
                (5, 0), (10, 10), (18, 8),
                (25, 2), (30, 6)
            ]
        else:
            sections = [
                (5, 1), (12, 5), (20, 11),
                (25, 9), (30, 7)
            ]

        for limit, target in sections:
            if degree < limit:
                return target

        return rashi

    # D40 Khavedamsa
    if division == 40:
        start = 0 if rashi % 2 == 0 else 6
        return (start + part) % 12

    # D45 Akshavedamsa
    if division == 45:
        modality = rashi % 3
        start = [0, 4, 8][modality]
        return (start + part) % 12

    # D60 Shashtiamsa
    if division == 60:
        start = rashi if rashi % 2 == 0 else (rashi + 6) % 12
        return (start + part) % 12

    # Generic equal-division method for other Vargas.
    start = rashi if rashi % 2 == 0 else (rashi + 6) % 12
    return (start + part) % 12


def build_vargas(positions):
    result = {}

    for d in range(1, 61):
        chart = {}

        for name, planet in positions.items():
            target_sign = varga_sign(
                planet["longitude"],
                d
            )

            chart[name] = {
                "sign": SIGNS[target_sign],
                "sign_en": ENGLISH_SIGNS[target_sign],
                "sign_index": target_sign
            }

        result[f"D{d}"] = chart

    return result


# --------------------------------------------------
# PLANETARY ASPECTS
# --------------------------------------------------

def get_aspects(positions, ascendant_sign):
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


# --------------------------------------------------
# TIME AND LOCATION
# --------------------------------------------------

def get_birth_julian(date_text, time_text, lat, lon, timezone_name=None):
    birth = datetime.strptime(
        f"{date_text} {time_text}",
        "%Y-%m-%d %H:%M"
    )

    if timezone_name:
        local_zone = ZoneInfo(timezone_name)
    else:
        found = tf.timezone_at(lat=lat, lng=lon)
        if not found:
            raise ValueError("जन्मस्थानको समय क्षेत्र पत्ता लागेन।")
        local_zone = ZoneInfo(found)
        timezone_name = found

    aware = birth.replace(tzinfo=local_zone)
    utc_birth = aware.astimezone(timezone.utc)

    hour = (
        utc_birth.hour
        + utc_birth.minute / 60
        + utc_birth.second / 3600
    )

    jd = swe.julday(
        utc_birth.year,
        utc_birth.month,
        utc_birth.day,
        hour
    )

    return jd, timezone_name, aware.isoformat(), utc_birth.isoformat()


# --------------------------------------------------
# PLANET CALCULATIONS
# --------------------------------------------------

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

    # Ketu is opposite Rahu
    rahu_longitude = positions["Rahu"]["longitude"]
    ketu_longitude = normalize(rahu_longitude + 180)

    ketu_details = sign_details(ketu_longitude)
    ketu_nak = nakshatra_details(ketu_longitude)

    positions["Ketu"] = {
        "longitude": ketu_longitude,
        "latitude": 0,
        "distance": 0,
        "speed": positions["Rahu"]["speed"],
        "retrograde": True,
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


# --------------------------------------------------
# ASCENDANT AND HOUSES
# --------------------------------------------------

def calculate_houses(jd, lat, lon):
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

        for i, cusp in enumerate(cusps):
            house_list.append({
                "house": i + 1,
                "longitude": normalize(cusp),
                "sign": sign_details(cusp)["sign"],
                "degree": sign_details(cusp)["degree_in_sign"]
            })

        return ascendant, mc, house_list

    except Exception:
        # Fallback: whole-sign houses
        ascendant = normalize(
            swe.calc_ut(jd, swe.SUN, FLAGS)[0][0]
        )
        mc = ascendant

        house_list = []

        for i in range(12):
            cusp = (ascendant + i * 30) % 360
            house_list.append({
                "house": i + 1,
                "longitude": cusp,
                "sign": sign_details(cusp)["sign"],
                "degree": 0
            })

        return ascendant, mc, house_list


def assign_houses(positions, ascendant_sign):
    for name, planet in positions.items():
        planet["house"] = (
            (planet["sign_index"] - ascendant_sign) % 12
        ) + 1


def combustion_status(name, positions):
    if name in ("Sun", "Rahu", "Ketu"):
        return False

    sun = positions["Sun"]["longitude"]
    planet = positions[name]["longitude"]

    difference = abs((sun - planet + 180) % 360 - 180)

    limits = {
        "Moon": 12,
        "Mars": 17,
        "Mercury": 14,
        "Jupiter": 11,
        "Venus": 10,
        "Saturn": 15
    }

    return difference <= limits.get(name, 10)


# --------------------------------------------------
# PANCHANG BASICS
# --------------------------------------------------

def calculate_panchang(jd, positions):
    sun = positions["Sun"]["longitude"]
    moon = positions["Moon"]["longitude"]

    elongation = normalize(moon - sun)

    tithi_number = int(elongation / 12) + 1
    paksha = "शुक्ल पक्ष" if tithi_number <= 15 else "कृष्ण पक्ष"

    tithi_names = [
        "प्रतिपदा", "द्वितीया", "तृतीया", "चतुर्थी",
        "पञ्चमी", "षष्ठी", "सप्तमी", "अष्टमी",
        "नवमी", "दशमी", "एकादशी", "द्वादशी",
        "त्रयोदशी", "चतुर्दशी", "पूर्णिमा"
    ]

    if tithi_number == 30:
        tithi_name = "अमावस्या"
    else:
        tithi_name = tithi_names[(tithi_number - 1) % 15]

    yoga_value = normalize(sun + moon)
    yoga_number = int(yoga_value / (360 / 27))
    yoga_names = [
        "विष्कम्भ", "प्रीति", "आयुष्मान", "सौभाग्य",
        "शोभन", "अतिगण्ड", "सुकर्मा", "धृति",
        "शूल", "गण्ड", "वृद्धि", "ध्रुव",
        "व्याघात", "हर्षण", "वज्र", "सिद्धि",
        "व्यतीपात", "वरीयान", "परिघ", "शिव",
        "सिद्ध", "साध्य", "शुभ", "शुक्ल",
        "ब्रह्म", "इन्द्र", "वैधृति"
    ]

    karana_number = int(elongation / 6)
    karana_names = [
        "बव", "बालव", "कौलव", "तैतिल",
        "गर", "वणिज", "विष्टि"
    ]

    if karana_number == 0:
        karana = "किंस्तुघ्न"
    elif karana_number >= 57:
        karana = ["शकुनि", "चतुष्पद", "नाग"][
            min(karana_number - 57, 2)
        ]
    else:
        karana = karana_names[(karana_number - 1) % 7]

    nak = nakshatra_details(moon)

    return {
        "tithi_number": tithi_number,
        "tithi": tithi_name,
        "paksha": paksha,
        "nakshatra": nak["name"],
        "nakshatra_pada": nak["pada"],
        "yoga": yoga_names[yoga_number],
        "karana": karana,
        "note": "पञ्चाङ्गका समय अवधि र सूर्योदयसहितको पूर्ण विवरण अर्को चरणमा थपिनेछ।"
    }


# --------------------------------------------------
# CHART API
# --------------------------------------------------

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/health")
def health():
    return jsonify({
        "status": "ok",
        "service": "Nepali Jyotish",
        "version": "2.0"
    })


@app.route("/api/geocode")
def geocode():
    query = request.args.get("q", "").strip()

    if len(query) < 2:
        return jsonify({"error": "स्थानको नाम लेख्नुहोस्।"}), 400

    try:
        response = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={
                "name": query,
                "count": 7,
                "language": "en",
                "format": "json"
            },
            timeout=15
        )

        response.raise_for_status()
        data = response.json()

        results = []

        for item in data.get("results", []):
            lat = item.get("latitude")
            lon = item.get("longitude")

            timezone_name = item.get("timezone")

            if not timezone_name and lat is not None and lon is not None:
                timezone_name = tf.timezone_at(
                    lat=lat,
                    lng=lon
                )

            results.append({
                "name": item.get("name"),
                "country": item.get("country", ""),
                "admin1": item.get("admin1", ""),
                "lat": lat,
                "lon": lon,
                "timezone": timezone_name
            })

        return jsonify({"results": results})

    except Exception as error:
        return jsonify({
            "error": "स्थान खोज्न समस्या भयो।",
            "detail": str(error)
        }), 502


@app.route("/api/chart", methods=["POST"])
def chart():
    try:
        data = request.get_json(silent=True) or {}

        date_text = data.get("date")
        time_text = data.get("time")
        place = data.get("place", "")

        lat = float(data.get("lat"))
        lon = float(data.get("lon"))

        timezone_name = data.get("timezone")

        if not date_text or not time_text:
            return jsonify({
                "error": "जन्ममिति र जन्मसमय आवश्यक छ।"
            }), 400

        if not -90 <= lat <= 90 or not -180 <= lon <= 180:
            return jsonify({
                "error": "अक्षांश वा देशान्तर गलत छ।"
            }), 400

        jd, timezone_name, local_time, utc_time = get_birth_julian(
            date_text,
            time_text,
            lat,
            lon,
            timezone_name
        )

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
                "date": date_text,
                "time": time_text,
                "place": place,
                "latitude": lat,
                "longitude": lon,
                "timezone": timezone_name,
                "local_datetime": local_time,
                "utc_datetime": utc_time,
                "julian_day": jd
            },
            "ayanamsa": round(swe.get_ayanamsa_ut(jd), 6),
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
                "varga_note": (
                    "D1-D60 उपलब्ध छन्। प्रमुख वर्गमा परम्परागत "
                    "नियम र अन्य वर्गमा सामान्य समान-विभाजन "
                    "विधि प्रयोग गरिएको छ। सबै वर्गको शास्त्रीय "
                    "प्रमाणीकरण अझै आवश्यक छ।"
                )
            }
        })

    except ValueError as error:
        return jsonify({
            "error": str(error)
        }), 400

    except Exception as error:
        app.logger.exception("Chart calculation failed")

        return jsonify({
            "error": "कुण्डली गणना गर्दा समस्या भयो।",
            "detail": str(error)
        }), 500


# --------------------------------------------------
# INDIVIDUAL VARGA API
# --------------------------------------------------

@app.route("/api/varga/<int:division>", methods=["POST"])
def single_varga(division):
    if division < 1 or division > 60:
        return jsonify({
            "error": "D1 देखि D60 सम्म मात्र उपलब्ध छ।"
        }), 400

    try:
        data = request.get_json(silent=True) or {}

        jd, timezone_name, local_time, utc_time = get_birth_julian(
            data["date"],
            data["time"],
            float(data["lat"]),
            float(data["lon"]),
            data.get("timezone")
        )

        positions = calculate_planets(jd)

        asc, mc, houses = calculate_houses(
            jd,
            float(data["lat"]),
            float(data["lon"])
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

    except Exception as error:
        return jsonify({
            "error": "वर्ग कुण्डली निकाल्न समस्या भयो।",
            "detail": str(error)
        }), 400
        # --------------------------------------------------
# ASHTAKAVARGA API
# --------------------------------------------------

@app.route("/api/strength", methods=["POST"])
def strength_api():
    try:
        data = request.get_json(silent=True) or {}

        date_value = data.get("date")
        time_value = data.get("time")

        if not date_value or not time_value:
            return jsonify({
                "error": "जन्ममिति र जन्मसमय आवश्यक छ।"
            }), 400

        lat = float(data.get("lat"))
        lon = float(data.get("lon"))

        if not -90 <= lat <= 90 or not -180 <= lon <= 180:
            return jsonify({
                "error": "अक्षांश वा देशान्तर गलत छ।"
            }), 400

        jd, timezone_name, local_time, utc_time = get_birth_julian(
            date_value,
            time_value,
            lat,
            lon,
            data.get("timezone")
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
                "date": date_value,
                "time": time_value,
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
        app.logger.exception("Ashtakavarga calculation failed")

        return jsonify({
            "error": "अष्टकवर्ग गणना गर्दा समस्या भयो।",
            "detail": str(error)
        }), 500


# --------------------------------------------------
# RUN
# --------------------------------------------------
# VIMSHOTTARI DASHA API
# --------------------------------------------------

@app.route("/api/dasha", methods=["POST"])
def dasha_api():
    try:
        data = request.get_json(silent=True) or {}

        date_value = data.get("date")
        time_value = data.get("time")
        lat = float(data.get("lat"))
        lon = float(data.get("lon"))
        timezone_name = data.get("timezone")

        if not date_value or not time_value:
            return jsonify({
                "error": "जन्ममिति र जन्मसमय आवश्यक छ।"
            }), 400

        if not -90 <= lat <= 90 or not -180 <= lon <= 180:
            return jsonify({
                "error": "अक्षांश वा देशान्तर गलत छ।"
            }), 400

        jd, timezone_name, local_time, utc_time = get_birth_julian(
            date_value,
            time_value,
            lat,
            lon,
            timezone_name
        )

        positions = calculate_planets(jd)

        moon_longitude = positions["Moon"]["longitude"]

        birth_datetime = datetime.fromisoformat(local_time)

        result = calculate_vimshottari(
            moon_longitude=moon_longitude,
            birth_datetime=birth_datetime,
            include_pratyantardasha=True
        )

        if "error" in result:
            return jsonify(result), 400

        return jsonify({
            "success": True,
            "birth": {
                "date": date_value,
                "time": time_value,
                "place": data.get("place", ""),
                "timezone": timezone_name,
                "local_datetime": local_time,
                "utc_datetime": utc_time
            },
            "dasha": result
        })

    except Exception as error:
        app.logger.exception("Dasha calculation failed")

        return jsonify({
            "error": "दशा गणना गर्दा समस्या भयो।",
            "detail": str(error)
        }), 500
# --------------------------------------------------

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000))
      )
