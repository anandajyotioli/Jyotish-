from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import swisseph as swe
import requests as pyrequests
import datetime

app = Flask(__name__)
CORS(app)

# Vedic sidereal zodiac - Lahiri Ayanamsa
swe.set_sid_mode(swe.SIDM_LAHIRI, 0, 0)

RASHI = [
    "मेष", "वृष", "मिथुन", "कर्कट", "सिंह", "कन्या",
    "तुला", "वृश्चिक", "धनु", "मकर", "कुम्भ", "मीन"
]

NAK = [
    "अश्विनी", "भरणी", "कृत्तिका", "रोहिणी", "मृगशिरा",
    "आर्द्रा", "पुनर्वसु", "पुष्य", "अश्लेषा", "मघा",
    "पूर्वफाल्गुनी", "उत्तरफाल्गुनी", "हस्त", "चित्रा",
    "स्वाती", "विशाखा", "अनुराधा", "ज्येष्ठा", "मूल",
    "पूर्वाषाढा", "उत्तराषाढा", "श्रवण", "धनिष्ठा",
    "शतभिषा", "पूर्वभाद्रपद", "उत्तरभाद्रपद", "रेवती"
]

TITHI = [
    "प्रतिपदा", "द्वितीया", "तृतीया", "चतुर्थी", "पञ्चमी",
    "षष्ठी", "सप्तमी", "अष्टमी", "नवमी", "दशमी",
    "एकादशी", "द्वादशी", "त्रयोदशी", "चतुर्दशी"
]

YOGA = [
    "विष्कुम्भ", "प्रीति", "आयुष्मान", "सौभाग्य", "शोभन",
    "अतिगण्ड", "सुकर्मा", "धृति", "शूल", "गण्ड",
    "वृद्धि", "ध्रुव", "व्याघात", "हर्षण", "वज्र",
    "सिद्धि", "व्यतीपात", "वरीयान्", "परिघ", "शिव",
    "सिद्ध", "साध्य", "शुभ", "शुक्ल", "ब्रह्म",
    "इन्द्र", "वैधृति"
]

VAR = [
    "आइतबार", "सोमबार", "मङ्गलबार",
    "बुधबार", "बिहीबार", "शुक्रबार", "शनिबार"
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


def navamsa_idx(rashi_idx0, deg):
    d_in_sign = deg % 30
    pada = int(d_in_sign // (30 / 9))
    return (rashi_idx0 * 9 + pada) % 12


def get_input_data():
    """Accept both old GET parameters and new POST form/JSON data."""

    if request.method == "POST":
        data = request.get_json(silent=True) or request.form.to_dict()
    else:
        data = request.args.to_dict()

    # Accept common date field names
    date_value = (
        data.get("birth_date")
        or data.get("date")
        or data.get("dob")
    )

    if date_value and isinstance(date_value, str):
        date_parts = date_value.split("-")
        if len(date_parts) == 3:
            data.setdefault("year", date_parts[0])
            data.setdefault("month", date_parts[1])
            data.setdefault("day", date_parts[2])

    # Accept common time field names
    time_value = (
        data.get("birth_time")
        or data.get("time")
    )

    if time_value and isinstance(time_value, str):
        time_parts = time_value.split(":")
        if len(time_parts) >= 2:
            data.setdefault("hour", time_parts[0])
            data.setdefault("minute", time_parts[1])

    return data


@app.route("/api/chart", methods=["GET", "POST"])
def chart():

    try:
        data = get_input_data()

        year = int(data["year"])
        month = int(data["month"])
        day = int(data["day"])

        hour = float(data.get("hour", 0))
        minute = float(data.get("minute", 0))

        tz = float(
            data.get("tz")
            or data.get("utc_offset")
            or data.get("timezone")
            or 5.75
        )

        lat = float(
            data.get("lat")
            or data.get("latitude")
        )

        lon = float(
            data.get("lon")
            or data.get("longitude")
        )

        # Validate date and time
        datetime.date(year, month, day)

        if not 0 <= hour <= 23:
            raise ValueError("घण्टा 0 देखि 23 सम्म हुनुपर्छ")

        if not 0 <= minute < 60:
            raise ValueError("मिनेट 0 देखि 59 सम्म हुनुपर्छ")

        if not -90 <= lat <= 90:
            raise ValueError("Latitude गलत छ")

        if not -180 <= lon <= 180:
            raise ValueError("Longitude गलत छ")

    except (KeyError, ValueError, TypeError):
        return jsonify({
            "error": (
                "जन्म मिति, समय, latitude, longitude "
                "र timezone सही रूपमा दिनुहोस्।"
            )
        }), 400

    try:
        ut_hour = hour + minute / 60 - tz

        jd_ut = swe.julday(
            year, month, day, ut_hour, swe.GREG_CAL
        )

        flag = swe.FLG_MOSEPH | swe.FLG_SIDEREAL

        planet_data = []
        rahu_sid = 0

        for name, short, pid in PLANETS:

            xx, _ = swe.calc_ut(jd_ut, pid, flag)

            sid_lon = xx[0]

            if name == "राहु":
                rahu_sid = sid_lon

            r_idx = int(sid_lon // 30)
            deg_in_r = sid_lon % 30
            nak_idx = int(sid_lon // (360 / 27))

            planet_data.append({
                "name": name,
                "short": short,
                "sidereal_lon": sid_lon,
                "rashi": RASHI[r_idx],
                "rashi_idx": r_idx,
                "deg": (
                    f"{int(deg_in_r)}° "
                    f"{int((deg_in_r % 1) * 60)}'"
                ),
                "nakshatra": NAK[nak_idx]
            })

        # Ketu calculation
        ketu_sid = (rahu_sid + 180) % 360

        k_idx = int(ketu_sid // 30)
        k_nak = int(ketu_sid // (360 / 27))

        planet_data.append({
            "name": "केतु",
            "short": "के",
            "sidereal_lon": ketu_sid,
            "rashi": RASHI[k_idx],
            "rashi_idx": k_idx,
            "deg": (
                f"{int(ketu_sid % 30)}° "
                f"{int(((ketu_sid % 30) % 1) * 60)}'"
            ),
            "nakshatra": NAK[k_nak]
        })

        # Ascendant / Lagna
        cusps, ascmc = swe.houses_ex(
            jd_ut, lat, lon, b'P', swe.FLG_SIDEREAL
        )

        lagna_sid = ascmc[0] % 360
        lagna_idx = int(lagna_sid // 30)

        # Sun and Moon calculations
        sun_trop, _ = swe.calc_ut(
            jd_ut, swe.SUN, swe.FLG_MOSEPH
        )

        moon_trop, _ = swe.calc_ut(
            jd_ut, swe.MOON, swe.FLG_MOSEPH
        )

        sun_sid = next(
            p["sidereal_lon"]
            for p in planet_data
            if p["name"] == "सूर्य"
        )

        moon_sid = next(
            p["sidereal_lon"]
            for p in planet_data
            if p["name"] == "चन्द्र"
        )

        # Tithi
        elong = (moon_trop[0] - sun_trop[0]) % 360

        tithi_num = int(elong // 12) + 1

        paksha = (
            "शुक्ल पक्ष"
            if tithi_num <= 15
            else "कृष्ण पक्ष"
        )

        t_idx = (
            tithi_num
            if tithi_num <= 15
            else tithi_num - 15
        )

        tithi_name = (
            "पूर्णिमा"
            if paksha == "शुक्ल पक्ष"
            else "औंसी"
        ) if t_idx == 15 else TITHI[t_idx - 1]

        # Yoga
        yoga_idx = int(
            ((sun_sid + moon_sid) % 360) // (360 / 27)
        )

        # Moon Nakshatra and Pada
        moon_nak_idx = int(moon_sid // (360 / 27))

        moon_pada = (
            int((moon_sid % (360 / 27)) / ((360 / 27) / 4))
            + 1
        )

        # Weekday
        weekday = datetime.date(
            year, month, day
        ).weekday()

        vaar_idx = (weekday + 1) % 7

        # D1 Chart
        d1_houses = {
            h: [] for h in range(1, 13)
        }

        d1_houses[1].append("लग्न")

        # D9 Chart
        d9_lagna_idx = navamsa_idx(
            lagna_idx, lagna_sid
        )

        d9_houses = {
            h: [] for h in range(1, 13)
        }

        d9_houses[1].append("ल")

        d1_rashis = {}
        d9_rashis = {}

        for h in range(1, 13):

            d1_rashis[h] = (
                (lagna_idx + h - 1) % 12
            ) + 1

            d9_rashis[h] = (
                (d9_lagna_idx + h - 1) % 12
            ) + 1

        # Planet placements
        for p in planet_data:

            house = (
                (p["rashi_idx"] - lagna_idx + 12) % 12
            ) + 1

            d1_houses[house].append(p["short"])

            d9i = navamsa_idx(
                p["rashi_idx"],
                p["sidereal_lon"]
            )

            d9house = (
                (d9i - d9_lagna_idx + 12) % 12
            ) + 1

            d9_houses[d9house].append(p["short"])

        # API Response
        return jsonify({

            "ayanamsa": swe.get_ayanamsa_ut(jd_ut),

            "lagna_rashi": RASHI[lagna_idx],

            "moon_rashi": RASHI[
                int(moon_sid // 30)
            ],

            "vaar": VAR[vaar_idx],

            "tithi": f"{paksha} - {tithi_name}",

            "nakshatra": (
                f"{NAK[moon_nak_idx]} "
                f"(पाद {moon_pada})"
            ),

            "yoga": f"{YOGA[yoga_idx]} योग",

            "planets": planet_data,

            "d1_houses": {
                str(k): v
                for k, v in d1_houses.items()
            },

            "d1_rashis": {
                str(k): v
                for k, v in d1_rashis.items()
            },

            "d9_houses": {
                str(k): v
                for k, v in d9_houses.items()
            },

            "d9_rashis": {
                str(k): v
                for k, v in d9_rashis.items()
            }

        })

    except Exception as e:

        app.logger.exception("Chart calculation error")

        return jsonify({
            "error": str(e)
        }), 500


@app.route("/api/geocode")
def geocode():

    q = request.args.get("q", "").strip()

    if not q:
        return jsonify({
            "error": "खोज्ने ठाउँको नाम (q) चाहिन्छ"
        }), 400

    try:

        r = pyrequests.get(
            "https://nominatim.openstreetmap.org/search",

            params={
                "q": q,
                "format": "json",
                "limit": 8
            },

            headers={
                "User-Agent": "NepaliKundaliApp/1.0 (personal use)"
            },

            timeout=8
        )

        r.raise_for_status()

        results = [
            {
                "name": item.get("display_name"),
                "lat": float(item["lat"]),
                "lon": float(item["lon"])
            }

            for item in r.json()
        ]

        return jsonify({
            "results": results
        })

    except Exception as e:

        app.logger.exception("Geocoding error")

        return jsonify({
            "error": f"Geocoding सर्भरमा समस्या: {e}"
        }), 502


# Website homepage
@app.route("/")
def home():
    return render_template("index.html")


# Health check
@app.route("/health")
def health():
    return jsonify({
        "status": "ok",
        "message": "Jyotish server is running"
    })


if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )
