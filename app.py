from flask import Flask, request, jsonify, render_template
from flask_cors import CORS

from timezonefinder import TimezoneFinder
from zoneinfo import ZoneInfo

from datetime import datetime, timezone, timedelta

import swisseph as swe
import requests
import logging


# =====================================
# APPLICATION SETUP
# =====================================

app = Flask(__name__)
CORS(app)

logging.basicConfig(level=logging.INFO)

tf = TimezoneFinder()

swe.set_sid_mode(swe.SIDM_LAHIRI, 0, 0)


# =====================================
# ASTROLOGY DATA
# =====================================

RASHI = [
    "मेष", "वृष", "मिथुन", "कर्कट",
    "सिंह", "कन्या", "तुला", "वृश्चिक",
    "धनु", "मकर", "कुम्भ", "मीन"
]

NAK = [
    "अश्विनी", "भरणी", "कृत्तिका",
    "रोहिणी", "मृगशिरा", "आर्द्रा",
    "पुनर्वसु", "पुष्य", "अश्लेषा",
    "मघा", "पूर्वफाल्गुनी", "उत्तरफाल्गुनी",
    "हस्त", "चित्रा", "स्वाती",
    "विशाखा", "अनुराधा", "ज्येष्ठा",
    "मूल", "पूर्वाषाढा", "उत्तराषाढा",
    "श्रवण", "धनिष्ठा", "शतभिषा",
    "पूर्वभाद्रपद", "उत्तरभाद्रपद", "रेवती"
]

YOGA = [
    "विष्कुम्भ", "प्रीति", "आयुष्मान",
    "सौभाग्य", "शोभन", "अतिगण्ड",
    "सुकर्मा", "धृति", "शूल",
    "गण्ड", "वृद्धि", "ध्रुव",
    "व्याघात", "हर्षण", "वज्र",
    "सिद्धि", "व्यतीपात", "वरीयान्",
    "परिघ", "शिव", "सिद्ध",
    "साध्य", "शुभ", "शुक्ल",
    "ब्रह्म", "इन्द्र", "वैधृति"
]

TITHI = [
    "प्रतिपदा", "द्वितीया", "तृतीया",
    "चतुर्थी", "पञ्चमी", "षष्ठी",
    "सप्तमी", "अष्टमी", "नवमी",
    "दशमी", "एकादशी", "द्वादशी",
    "त्रयोदशी", "चतुर्दशी"
]

PLANETS = [
    ("सूर्य", "सू", swe.SUN),
    ("चन्द्र", "चं", swe.MOON),
    ("मङ्गल", "मं", swe.MARS),
    ("बुध", "बु", swe.MERCURY),
    ("बृहस्पति", "बृ", swe.JUPITER),
    ("शुक्र", "शु", swe.VENUS),
    ("शनि", "श", swe.SATURN),
    ("राहु", "रा", swe.TRUE_NODE)
]


# =====================================
# HELPER FUNCTIONS
# =====================================

def navamsa_sign(longitude):

    sign = int(longitude // 30)

    part = int(
        (longitude % 30) // (30 / 9)
    )

    return (sign * 9 + part) % 12


def fmt_deg(value):

    d = value % 30

    deg = int(d)

    minute = int((d - deg) * 60)

    return f"{deg}° {minute:02d}'"


# =====================================
# BIRTH DATE AND TIMEZONE
# =====================================

def get_birth_datetime(data):

    raw_date = (
        data.get("birth_date")
        or data.get("date")
    )

    raw_time = (
        data.get("birth_time")
        or data.get("time")
        or "12:00"
    )

    if not raw_date:

        raise ValueError(
            "जन्म मिति आवश्यक छ।"
        )

    local_naive = datetime.fromisoformat(
        raw_date + "T" + raw_time
    )

    lat = float(
        data.get("latitude", data.get("lat"))
    )

    lon = float(
        data.get("longitude", data.get("lon"))
    )

    zone_name = (
        data.get("timezone")
        or tf.timezone_at(
            lat=lat,
            lng=lon
        )
    )

    if zone_name:

        local_aware = local_naive.replace(
            tzinfo=ZoneInfo(zone_name)
        )

        utc_dt = local_aware.astimezone(
            timezone.utc
        )

        offset = (
            local_aware.utcoffset().total_seconds()
            / 3600
        )

    else:

        offset = float(
            data.get("utc_offset", data.get("tz", 5.75))
        )

        utc_dt = (
            local_naive - timedelta(hours=offset)
        ).replace(tzinfo=timezone.utc)

        zone_name = "manual-offset-fallback"

    decimal_hour = (
        utc_dt.hour
        + utc_dt.minute / 60
        + utc_dt.second / 3600
    )

    jd = swe.julday(
        utc_dt.year,
        utc_dt.month,
        utc_dt.day,
        decimal_hour,
        swe.GREG_CAL
    )

    return (
        jd,
        lat,
        lon,
        zone_name,
        offset,
        local_naive
    )


# =====================================
# HOME PAGE
# =====================================

@app.get("/")
def home():

    return render_template(
        "index.html"
    )


# =====================================
# HEALTH CHECK
# =====================================

@app.get("/health")
def health():

    return jsonify({

        "status": "ok",

        "service": "Nepali Jyotish"

    })


# =====================================
# PLACE SEARCH API
# OPEN-METEO
# =====================================

@app.get("/api/geocode")
def geocode():

    query = request.args.get(
        "q", ""
    ).strip()

    if len(query) < 2:

        return jsonify({
            "results": []
        })

    try:

        response = requests.get(

            "https://geocoding-api.open-meteo.com/v1/search",

            params={

                "name": query,

                "count": 8,

                "language": "en",

                "format": "json"

            },

            headers={

                "User-Agent": "NepaliJyotish/1.0"

            },

            timeout=15

        )

        response.raise_for_status()

        data = response.json()

        results = []

        for item in data.get("results", []):

            lat = float(
                item["latitude"]
            )

            lon = float(
                item["longitude"]
            )

            timezone_name = (

                item.get("timezone")

                or tf.timezone_at(
                    lat=lat,
                    lng=lon
                )

            )

            parts = [

                item.get("name"),

                item.get("admin1"),

                item.get("country")

            ]

            place_name = ", ".join(

                dict.fromkeys(
                    p for p in parts if p
                )

            )

            results.append({

                "name": place_name,

                "lat": lat,

                "lon": lon,

                "timezone": timezone_name

            })

        return jsonify({

            "results": results

        })

    except requests.RequestException as e:

        app.logger.exception(
            "Open-Meteo geocoding request failed"
        )

        return jsonify({

            "error": (
                "जन्मस्थान खोज्ने सेवा अहिले उपलब्ध छैन। "
                "केहीबेरपछि फेरि प्रयास गर्नुहोस्।"
            ),

            "detail": str(e)

        }), 502

    except Exception as e:

        app.logger.exception(
            "Geocoding failed"
        )

        return jsonify({

            "error": "स्थानको जानकारी तयार गर्दा समस्या भयो।",

            "detail": str(e)

        }), 500


# =====================================
# KUNDALI CALCULATION API
# =====================================

@app.route(
    "/api/chart",
    methods=["GET", "POST"]
)
def chart():

    data = (

        request.get_json(silent=True)

        or request.form.to_dict()

        or request.args.to_dict()

    )

    try:

        (
            jd,
            lat,
            lon,
            tz_name,
            offset,
            local_dt
        ) = get_birth_datetime(data)

        flags = (

            swe.FLG_MOSEPH

            | swe.FLG_SIDEREAL

            | swe.FLG_SPEED

        )

        planets = []

        rahu_lon = 0.0

        sun_trop = swe.calc_ut(

            jd,

            swe.SUN,

            swe.FLG_MOSEPH

        )[0][0]

        moon_trop = swe.calc_ut(

            jd,

            swe.MOON,

            swe.FLG_MOSEPH

        )[0][0]


        # PLANET CALCULATIONS

        for name, short, pid in PLANETS:

            pos, retflag = swe.calc_ut(

                jd,

                pid,

                flags

            )

            longitude = pos[0] % 360

            speed = pos[3]

            if name == "राहु":

                rahu_lon = longitude

            sign = int(
                longitude // 30
            )

            nak_idx = int(
                longitude // (360 / 27)
            )

            planets.append({

                "name": name,

                "short": short,

                "longitude": round(
                    longitude, 6
                ),

                "rashi": RASHI[sign],

                "rashi_index": sign,

                "degree": fmt_deg(
                    longitude
                ),

                "nakshatra": NAK[nak_idx],

                "retrograde": speed < 0,

                "speed": round(
                    speed, 6
                )

            })


        # KETU

        ketu_lon = (
            rahu_lon + 180
        ) % 360

        ketu_sign = int(
            ketu_lon // 30
        )

        planets.append({

            "name": "केतु",

            "short": "के",

            "longitude": round(
                ketu_lon, 6
            ),

            "rashi": RASHI[ketu_sign],

            "rashi_index": ketu_sign,

            "degree": fmt_deg(
                ketu_lon
            ),

            "nakshatra": NAK[
                int(ketu_lon // (360 / 27))
            ],

            "retrograde": True,

            "speed": None

        })


        # LAGNA

        cusps, ascmc = swe.houses_ex(

            jd,

            lat,

            lon,

            b'P',

            swe.FLG_SIDEREAL

        )

        lagna_lon = ascmc[0] % 360

        lagna_sign = int(
            lagna_lon // 30
        )


        # MOON

        moon_lon = next(

            p["longitude"]

            for p in planets

            if p["name"] == "चन्द्र"

        )

        moon_nak = int(
            moon_lon // (360 / 27)
        )

        pada = int(

            (moon_lon % (360 / 27))

            // ((360 / 27) / 4)

        ) + 1


        # TITHI

        elongation = (
            moon_trop - sun_trop
        ) % 360

        tithi_number = int(
            elongation // 12
        ) + 1

        if tithi_number == 30:

            tithi_label = (
                "कृष्ण पक्ष - औंसी"
            )

        elif tithi_number == 15:

            tithi_label = (
                "शुक्ल पक्ष - पूर्णिमा"
            )

        else:

            paksha = (

                "शुक्ल पक्ष"

                if tithi_number <= 15

                else "कृष्ण पक्ष"

            )

            tithi_label = (

                paksha

                + " - "

                + TITHI[
                    (tithi_number - 1) % 15
                ]

            )


        # YOGA

        yoga_index = int(

            ((sun_trop + moon_trop) % 360)

            // (360 / 27)

        )


        # WEEKDAY

        weekday = local_dt.weekday()

        vaar = [

            "सोमबार",

            "मङ्गलबार",

            "बुधबार",

            "बिहीबार",

            "शुक्रबार",

            "शनिबार",

            "आइतबार"

        ][weekday]


        # D1 AND D9

        d1_houses = {

            str(i): []

            for i in range(1, 13)

        }

        d9_houses = {

            str(i): []

            for i in range(1, 13)

        }

        d9_lagna = navamsa_sign(
            lagna_lon
        )

        for p in planets:

            house = (

                (p["rashi_index"] - lagna_sign)

                % 12

            ) + 1

            d1_houses[
                str(house)
            ].append(
                p["short"]
            )

            d9_sign = navamsa_sign(
                p["longitude"]
            )

            d9_house = (

                (d9_sign - d9_lagna)

                % 12

            ) + 1

            d9_houses[
                str(d9_house)
            ].append(
                p["short"]
            )


        # FINAL RESPONSE

        return jsonify({

            "status": "ok",

            "birth": {

                "date": local_dt.date().isoformat(),

                "time": local_dt.time().isoformat(
                    timespec="minutes"
                ),

                "timezone": tz_name,

                "utc_offset_hours": offset,

                "latitude": lat,

                "longitude": lon

            },

            "ayanamsa": round(

                swe.get_ayanamsa_ut(jd),

                6

            ),

            "lagna": {

                "rashi": RASHI[lagna_sign],

                "longitude": round(
                    lagna_lon, 6
                ),

                "degree": fmt_deg(
                    lagna_lon
                )

            },

            "moon_rashi": RASHI[
                int(moon_lon // 30)
            ],

            "vaar": vaar,

            "tithi": tithi_label,

            "nakshatra": (

                f"{NAK[moon_nak]} "

                f"(पाद {pada})"

            ),

            "yoga": (

                YOGA[yoga_index]

                + " योग"

            ),

            "planets": planets,

            "d1_houses": d1_houses,

            "d9_houses": d9_houses,

            "note": (

                "ग्रहस्थितिको गणना Swiss Ephemeris बाट "
                "गरिएको हो। थप कुण्डली र फलादेशका "
                "सुविधा आगामी चरणमा थपिनेछन्।"

            )

        })


    except (ValueError, TypeError, KeyError) as e:

        return jsonify({

            "error": str(e)

        }), 400


    except Exception as e:

        app.logger.exception(
            "Chart calculation failed"
        )

        return jsonify({

            "error": (
                "कुण्डली गणना गर्दा समस्या आयो: "
                + str(e)
            )

        }), 500


# =====================================
# RUN APPLICATION
# =====================================

if __name__ == "__main__":

    app.run(

        host="0.0.0.0",

        port=5000,

        debug=False

  )
