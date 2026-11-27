from flask import Flask, request, jsonify
from flask_cors import CORSfrom flask import Flask, request, jsonify
from flask_cors import CORS
import swisseph as swe
import requests as pyrequests

app = Flask(__name__)
CORS(app)  # allows your HTML (any origin) to call this API

swe.set_sid_mode(swe.SIDM_LAHIRI, 0, 0)  # Vedic sidereal zodiac, Lahiri ayanamsa

RASHI = ["मेष","वृष","मिथुन","कर्कट","सिंह","कन्या","तुला","वृश्चिक","धनु","मकर","कुम्भ","मीन"]
NAK = ["अश्विनी","भरणी","कृत्तिका","रोहिणी","मृगशिरा","आर्द्रा","पुनर्वसु","पुष्य","अश्लेषा","मघा",
       "पूर्वफाल्गुनी","उत्तरफाल्गुनी","हस्त","चित्रा","स्वाती","विशाखा","अनुराधा","ज्येष्ठा","मूल",
       "पूर्वाषाढा","उत्तराषाढा","श्रवण","धनिष्ठा","शतभिषा","पूर्वभाद्रपद","उत्तरभाद्रपद","रेवती"]
TITHI = ["प्रतिपदा","द्वितीया","तृतीया","चतुर्थी","पञ्चमी","षष्ठी","सप्तमी","अष्टमी","नवमी","दशमी",
         "एकादशी","द्वादशी","त्रयोदशी","चतुर्दशी"]
YOGA = ["विष्कुम्भ","प्रीति","आयुष्मान","सौभाग्य","शोभन","अतिगण्ड","सुकर्मा","धृति","शूल","गण्ड",
        "वृद्धि","ध्रुव","व्याघात","हर्षण","वज्र","सिद्धि","व्यतीपात","वरीयान्","परिघ","शिव",
        "सिद्ध","साध्य","शुभ","शुक्ल","ब्रह्म","इन्द्र","वैधृति"]
VAR = ["आइतबार","सोमबार","मङ्गलबार","बुधबार","बिहीबार","शुक्रबार","शनिबार"]

PLANETS = [
    ("सूर्य","सू",swe.SUN), ("चन्द्र","चं",swe.MOON), ("मङ्गल","मं",swe.MARS),
    ("बुध","बु",swe.MERCURY), ("बृहस्पति","बृ",swe.JUPITER), ("शुक्र","शु",swe.VENUS),
    ("शनि","श",swe.SATURN), ("राहु","रा",swe.TRUE_NODE)
]

def navamsa_idx(rashi_idx0, deg):
    d_in_sign = deg % 30
    pada = int(d_in_sign // (30/9))
    return (rashi_idx0*9 + pada) % 12

@app.route("/api/chart")
def chart():
    try:
        year = int(request.args["year"]); month = int(request.args["month"]); day = int(request.args["day"])
        hour = float(request.args.get("hour", 0)); minute = float(request.args.get("minute", 0))
        tz = float(request.args.get("tz", 5.75))
        lat = float(request.args["lat"]); lon = float(request.args["lon"])
    except (KeyError, ValueError):
        return jsonify({"error": "year, month, day, lat, lon चाहिन्छ"}), 400

    ut_hour = hour + minute/60 - tz
    jd_ut = swe.julday(year, month, day, ut_hour, swe.GREG_CAL)

    flag = swe.FLG_MOSEPH | swe.FLG_SIDEREAL  # Moshier model: no ephemeris data files needed, still high precision

    planet_data = []
    rahu_sid = 0
    for name, short, pid in PLANETS:
        xx, _ = swe.calc_ut(jd_ut, pid, flag)
        sid_lon = xx[0]
        if name == "राहु":
            rahu_sid = sid_lon
        r_idx = int(sid_lon // 30)
        deg_in_r = sid_lon % 30
        nak_idx = int(sid_lon // (360/27))
        planet_data.append({
            "name": name, "short": short, "sidereal_lon": sid_lon,
            "rashi": RASHI[r_idx], "rashi_idx": r_idx,
            "deg": f"{int(deg_in_r)}° {int((deg_in_r % 1)*60)}'",
            "nakshatra": NAK[nak_idx]
        })

    ketu_sid = (rahu_sid + 180) % 360
    k_idx = int(ketu_sid // 30)
    k_nak = int(ketu_sid // (360/27))
    planet_data.append({
        "name": "केतु", "short": "के", "sidereal_lon": ketu_sid,
        "rashi": RASHI[k_idx], "rashi_idx": k_idx, "deg": "0° 0'",
        "nakshatra": NAK[k_nak]
    })

    cusps, ascmc = swe.houses_ex(jd_ut, lat, lon, b'P', flag)
    lagna_sid = ascmc[0]
    lagna_idx = int(lagna_sid // 30)

    sun_trop, _ = swe.calc_ut(jd_ut, swe.SUN, swe.FLG_MOSEPH)
    moon_trop, _ = swe.calc_ut(jd_ut, swe.MOON, swe.FLG_MOSEPH)
    sun_sid = next(p["sidereal_lon"] for p in planet_data if p["name"] == "सूर्य")
    moon_sid = next(p["sidereal_lon"] for p in planet_data if p["name"] == "चन्द्र")

    elong = (moon_trop[0] - sun_trop[0]) % 360
    tithi_num = int(elong // 12) + 1
    paksha = "शुक्ल पक्ष" if tithi_num <= 15 else "कृष्ण पक्ष"
    t_idx = tithi_num if tithi_num <= 15 else tithi_num - 15
    tithi_name = ("पूर्णिमा" if paksha == "शुक्ल पक्ष" else "औंसी") if t_idx == 15 else TITHI[t_idx-1]

    yoga_idx = int(((sun_sid + moon_sid) % 360) // (360/27))
    moon_nak_idx = int(moon_sid // (360/27))
    moon_pada = int((moon_sid % (360/27)) // ((360/27)/4)) + 1

    import datetime
    weekday = datetime.date(year, month, day).weekday()  # Mon=0..Sun=6
    vaar_idx = (weekday + 1) % 7  # convert to Sun=0..Sat=6

    d1_houses = {h: [] for h in range(1, 13)}
    d1_houses[1].append("लग्न")
    d9_lagna_idx = navamsa_idx(lagna_idx, lagna_sid)
    d9_houses = {h: [] for h in range(1, 13)}
    d9_houses[1].append("ल")
    d1_rashis, d9_rashis = {}, {}
    for h in range(1, 13):
        d1_rashis[h] = ((lagna_idx + h - 1) % 12) + 1
        d9_rashis[h] = ((d9_lagna_idx + h - 1) % 12) + 1

    for p in planet_data:
        house = ((p["rashi_idx"] - lagna_idx + 12) % 12) + 1
        d1_houses[house].append(p["short"])
        d9i = navamsa_idx(p["rashi_idx"], p["sidereal_lon"])
        d9house = ((d9i - d9_lagna_idx + 12) % 12) + 1
        d9_houses[d9house].append(p["short"])

    return jsonify({
        "ayanamsa": swe.get_ayanamsa_ut(jd_ut),
        "lagna_rashi": RASHI[lagna_idx],
        "moon_rashi": RASHI[int(moon_sid // 30)],
        "vaar": VAR[vaar_idx],
        "tithi": f"{paksha} - {tithi_name}",
        "nakshatra": f"{NAK[moon_nak_idx]} (पाद {moon_pada})",
        "yoga": f"{YOGA[yoga_idx]} योग",
        "planets": planet_data,
        "d1_houses": {str(k): v for k, v in d1_houses.items()},
        "d1_rashis": {str(k): v for k, v in d1_rashis.items()},
        "d9_houses": {str(k): v for k, v in d9_houses.items()},
        "d9_rashis": {str(k): v for k, v in d9_rashis.items()},
    })

@app.route("/api/geocode")
def geocode():
    q = request.args.get("q", "").strip()
    if not q:
        return jsonify({"error": "खोज्ने ठाउँको नाम (q) चाहिन्छ"}), 400
    try:
        r = pyrequests.get(
            "https://nominatim.openstreetmap.org/search",
            params={"q": q, "countrycodes": "np", "format": "json", "limit": 8},
            headers={"User-Agent": "NepaliKundaliApp/1.0 (personal use)"},
            timeout=8
        )
        r.raise_for_status()
        results = [
            {"name": item.get("display_name"), "lat": float(item["lat"]), "lon": float(item["lon"])}
            for item in r.json()
        ]
        return jsonify({"results": results})
    except Exception as e:
        return jsonify({"error": f"Geocoding सर्भरमा समस्या: {e}"}), 502

@app.route("/")
def home():
    return jsonify({"status": "ok", "use": "/api/chart?year=1994&month=5&day=14&hour=6&minute=30&tz=5.75&lat=28.0548&lon=82.3016"})

if __name__ == "__main__":
    app.run(debug=True)

import swisseph as swe
import requests as pyrequests

app = Flask(__name__)
CORS(app)  # allows your HTML (any origin) to call this API

swe.set_sid_mode(swe.SIDM_LAHIRI, 0, 0)  # Vedic sidereal zodiac, Lahiri ayanamsa

RASHI = ["मेष","वृष","मिथुन","कर्कट","सिंह","कन्या","तुला","वृश्चिक","धनु","मकर","कुम्भ","मीन"]
NAK = ["अश्विनी","भरणी","कृत्तिका","रोहिणी","मृगशिरा","आर्द्रा","पुनर्वसु","पुष्य","अश्लेषा","मघा",
       "पूर्वफाल्गुनी","उत्तरफाल्गुनी","हस्त","चित्रा","स्वाती","विशाखा","अनुराधा","ज्येष्ठा","मूल",
       "पूर्वाषाढा","उत्तराषाढा","श्रवण","धनिष्ठा","शतभिषा","पूर्वभाद्रपद","उत्तरभाद्रपद","रेवती"]
TITHI = ["प्रतिपदा","द्वितीया","तृतीया","चतुर्थी","पञ्चमी","षष्ठी","सप्तमी","अष्टमी","नवमी","दशमी",
         "एकादशी","द्वादशी","त्रयोदशी","चतुर्दशी"]
YOGA = ["विष्कुम्भ","प्रीति","आयुष्मान","सौभाग्य","शोभन","अतिगण्ड","सुकर्मा","धृति","शूल","गण्ड",
        "वृद्धि","ध्रुव","व्याघात","हर्षण","वज्र","सिद्धि","व्यतीपात","वरीयान्","परिघ","शिव",
        "सिद्ध","साध्य","शुभ","शुक्ल","ब्रह्म","इन्द्र","वैधृति"]
VAR = ["आइतबार","सोमबार","मङ्गलबार","बुधबार","बिहीबार","शुक्रबार","शनिबार"]

PLANETS = [
    ("सूर्य","सू",swe.SUN), ("चन्द्र","चं",swe.MOON), ("मङ्गल","मं",swe.MARS),
    ("बुध","बु",swe.MERCURY), ("बृहस्पति","बृ",swe.JUPITER), ("शुक्र","शु",swe.VENUS),
    ("शनि","श",swe.SATURN), ("राहु","रा",swe.TRUE_NODE)
]

def navamsa_idx(rashi_idx0, deg):
    d_in_sign = deg % 30
    pada = int(d_in_sign // (30/9))
    return (rashi_idx0*9 + pada) % 12

@app.route("/api/chart")
def chart():
    try:
        year = int(request.args["year"]); month = int(request.args["month"]); day = int(request.args["day"])
        hour = float(request.args.get("hour", 0)); minute = float(request.args.get("minute", 0))
        tz = float(request.args.get("tz", 5.75))
        lat = float(request.args["lat"]); lon = float(request.args["lon"])
    except (KeyError, ValueError):
        return jsonify({"error": "year, month, day, lat, lon चाहिन्छ"}), 400

    ut_hour = hour + minute/60 - tz
    jd_ut = swe.julday(year, month, day, ut_hour, swe.GREG_CAL)

    flag = swe.FLG_MOSEPH | swe.FLG_SIDEREAL  # Moshier model: no ephemeris data files needed, still high precision

    planet_data = []
    rahu_sid = 0
    for name, short, pid in PLANETS:
        xx, _ = swe.calc_ut(jd_ut, pid, flag)
        sid_lon = xx[0]
        if name == "राहु":
            rahu_sid = sid_lon
        r_idx = int(sid_lon // 30)
        deg_in_r = sid_lon % 30
        nak_idx = int(sid_lon // (360/27))
        planet_data.append({
            "name": name, "short": short, "sidereal_lon": sid_lon,
            "rashi": RASHI[r_idx], "rashi_idx": r_idx,
            "deg": f"{int(deg_in_r)}° {int((deg_in_r % 1)*60)}'",
            "nakshatra": NAK[nak_idx]
        })

    ketu_sid = (rahu_sid + 180) % 360
    k_idx = int(ketu_sid // 30)
    k_nak = int(ketu_sid // (360/27))
    planet_data.append({
        "name": "केतु", "short": "के", "sidereal_lon": ketu_sid,
        "rashi": RASHI[k_idx], "rashi_idx": k_idx, "deg": "0° 0'",
        "nakshatra": NAK[k_nak]
    })

    cusps, ascmc = swe.houses_ex(jd_ut, lat, lon, b'P', flag)
    lagna_sid = ascmc[0]
    lagna_idx = int(lagna_sid // 30)

    sun_trop, _ = swe.calc_ut(jd_ut, swe.SUN, swe.FLG_MOSEPH)
    moon_trop, _ = swe.calc_ut(jd_ut, swe.MOON, swe.FLG_MOSEPH)
    sun_sid = next(p["sidereal_lon"] for p in planet_data if p["name"] == "सूर्य")
    moon_sid = next(p["sidereal_lon"] for p in planet_data if p["name"] == "चन्द्र")

    elong = (moon_trop[0] - sun_trop[0]) % 360
    tithi_num = int(elong // 12) + 1
    paksha = "शुक्ल पक्ष" if tithi_num <= 15 else "कृष्ण पक्ष"
    t_idx = tithi_num if tithi_num <= 15 else tithi_num - 15
    tithi_name = ("पूर्णिमा" if paksha == "शुक्ल पक्ष" else "औंसी") if t_idx == 15 else TITHI[t_idx-1]

    yoga_idx = int(((sun_sid + moon_sid) % 360) // (360/27))
    moon_nak_idx = int(moon_sid // (360/27))
    moon_pada = int((moon_sid % (360/27)) // ((360/27)/4)) + 1

    import datetime
    weekday = datetime.date(year, month, day).weekday()  # Mon=0..Sun=6
    vaar_idx = (weekday + 1) % 7  # convert to Sun=0..Sat=6

    d1_houses = {h: [] for h in range(1, 13)}
    d1_houses[1].append("लग्न")
    d9_lagna_idx = navamsa_idx(lagna_idx, lagna_sid)
    d9_houses = {h: [] for h in range(1, 13)}
    d9_houses[1].append("ल")
    d1_rashis, d9_rashis = {}, {}
    for h in range(1, 13):
        d1_rashis[h] = ((lagna_idx + h - 1) % 12) + 1
        d9_rashis[h] = ((d9_lagna_idx + h - 1) % 12) + 1

    for p in planet_data:
        house = ((p["rashi_idx"] - lagna_idx + 12) % 12) + 1
        d1_houses[house].append(p["short"])
        d9i = navamsa_idx(p["rashi_idx"], p["sidereal_lon"])
        d9house = ((d9i - d9_lagna_idx + 12) % 12) + 1
        d9_houses[d9house].append(p["short"])

    return jsonify({
        "ayanamsa": swe.get_ayanamsa_ut(jd_ut),
        "lagna_rashi": RASHI[lagna_idx],
        "moon_rashi": RASHI[int(moon_sid // 30)],
        "vaar": VAR[vaar_idx],
        "tithi": f"{paksha} - {tithi_name}",
        "nakshatra": f"{NAK[moon_nak_idx]} (पाद {moon_pada})",
        "yoga": f"{YOGA[yoga_idx]} योग",
        "planets": planet_data,
        "d1_houses": {str(k): v for k, v in d1_houses.items()},
        "d1_rashis": {str(k): v for k, v in d1_rashis.items()},
        "d9_houses": {str(k): v for k, v in d9_houses.items()},
        "d9_rashis": {str(k): v for k, v in d9_rashis.items()},
    })

@app.route("/api/geocode")
def geocode():
    q = request.args.get("q", "").strip()
    if not q:
        return jsonify({"error": "खोज्ने ठाउँको नाम (q) चाहिन्छ"}), 400
    try:
        r = pyrequests.get(
            "https://nominatim.openstreetmap.org/search",
            params={"q": q, "countrycodes": "np", "format": "json", "limit": 8},
            headers={"User-Agent": "NepaliKundaliApp/1.0 (personal use)"},
            timeout=8
        )
        r.raise_for_status()
        results = [
            {"name": item.get("display_name"), "lat": float(item["lat"]), "lon": float(item["lon"])}
            for item in r.json()
        ]
        return jsonify({"results": results})
    except Exception as e:
        return jsonify({"error": f"Geocoding सर्भरमा समस्या: {e}"}), 502

@app.route("/")
def home():
    return jsonify({"status": "ok", "use": "/api/chart?year=1994&month=5&day=14&hour=6&minute=30&tz=5.75&lat=28.0548&lon=82.3016"})

if __name__ == "__main__":
    app.run(debug=True)
