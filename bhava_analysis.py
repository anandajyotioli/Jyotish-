"""Evidence-led twelve-bhava fact analysis for the D1 Whole Sign chart.

This module reports chart facts and conditional traditional context. It does
not claim to calculate Shadbala, dasha timing, or guaranteed predictions.
"""

from astrology.aspect_calculation import ASPECT_RULES

SIGN_NAMES = (
    "मेष", "वृष", "मिथुन", "कर्कट", "सिंह", "कन्या",
    "तुला", "वृश्चिक", "धनु", "मकर", "कुम्भ", "मीन",
)
SIGN_LORDS = (
    "Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury",
    "Venus", "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter",
)
PLANET_NAMES_NP = {
    "Sun": "सूर्य", "Moon": "चन्द्र", "Mars": "मंगल",
    "Mercury": "बुध", "Jupiter": "बृहस्पति", "Venus": "शुक्र",
    "Saturn": "शनि", "Rahu": "राहु", "Ketu": "केतु",
}
HOUSE_THEMES = {
    1: "शरीर, व्यक्तित्व, स्वभाव र जीवनदृष्टि",
    2: "धन, परिवार, वाणी र सञ्चित स्रोत",
    3: "साहस, सीप, सञ्चार, प्रयास र सहोदर",
    4: "माता, घर, भूमि, वाहन, शिक्षा र आन्तरिक सुख",
    5: "बुद्धि, अध्ययन, सिर्जना, सन्तान र पूर्वपुण्य",
    6: "ऋण, रोग, प्रतिस्पर्धा, सेवा र दैनिक काम",
    7: "विवाह, साझेदारी, सम्झौता र सार्वजनिक सम्बन्ध",
    8: "आयु, अनुसन्धान, गोप्य विषय, परिवर्तन र साझा सम्पत्ति",
    9: "भाग्य, धर्म, उच्च शिक्षा, गुरु र लामो यात्रा",
    10: "कर्म, पेशा, प्रतिष्ठा, अधिकार र सार्वजनिक भूमिका",
    11: "आय, लाभ, लक्ष्य, मित्र र नेटवर्क",
    12: "व्यय, निद्रा, एकान्त, विदेश, मोक्ष र त्याग",
}
# Natural significators are presented as traditional reference factors,
# not as exclusive or universally agreed rules.
NATURAL_KARAKAS = {
    1: ("Sun", "Mars"),
    2: ("Jupiter", "Mercury"),
    3: ("Mars", "Mercury"),
    4: ("Moon", "Venus"),
    5: ("Jupiter",),
    6: ("Mars", "Saturn"),
    7: ("Venus",),
    8: ("Saturn",),
    9: ("Jupiter", "Sun"),
    10: ("Sun", "Mercury", "Jupiter", "Saturn"),
    11: ("Jupiter",),
    12: ("Saturn", "Ketu"),
}
RELATED_VARGAS = {
    1: (("D1", "समग्र जन्मकुण्डली"), ("D9", "धर्म/विवाह तथा ग्रहधर्म")),
    2: (("D2", "धनसम्बन्धी परम्परागत वर्ग"),),
    3: (("D3", "सहोदर/पराक्रम"),),
    4: (("D4", "सुख/सम्पत्ति"),),
    5: (("D7", "सन्तान"), ("D24", "विद्या")),
    6: (),
    7: (("D9", "विवाह/धर्म"),),
    8: (),
    9: (("D9", "धर्म/भाग्य"),),
    10: (("D10", "कर्म/पेशा"),),
    11: (),
    12: (("D12", "वंश/अभिभावक"), ("D20", "आध्यात्मिक अभ्यास")),
}


def _valid_sign(value):
    if isinstance(value, bool):
        raise ValueError("लग्न राशि सूचकांक गलत छ।")
    try:
        number = int(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError("लग्न राशि सूचकांक गलत छ।") from exc
    if number != value or not 0 <= number <= 11:
        raise ValueError("लग्न राशि सूचकांक ० देखि ११ सम्म हुनुपर्छ।")
    return number


def _planet_fact(name, data):
    return {
        "planet": name,
        "planet_np": PLANET_NAMES_NP.get(name, name),
        "sign": data.get("sign"),
        "sign_index": data.get("sign_index"),
        "degree_in_sign": data.get("degree_in_sign"),
        "house": data.get("house"),
        "dignity": data.get("dignity", "गणना गरिएको छैन"),
        "retrograde": data.get("retrograde"),
        "combust": data.get("combust"),
        "nakshatra": data.get("nakshatra"),
        "pada": data.get("pada"),
    }


def build_bhava_analysis(
    positions,
    ascendant_sign_index,
    conjunction_data=None,
    vargas=None,
):
    """Return all 12 Whole Sign bhavas, including unoccupied houses."""
    if not isinstance(positions, dict):
        raise ValueError("ग्रहस्थिति dictionary हुनुपर्छ।")
    asc = _valid_sign(ascendant_sign_index)
    planet_names = tuple(PLANET_NAMES_NP)

    normalized = {}
    for name in planet_names:
        data = positions.get(name)
        if not isinstance(data, dict):
            continue
        planet_sign = data.get("sign_index")
        if type(planet_sign) is not int or not 0 <= planet_sign <= 11:
            continue

        # Whole Sign house is derived from the ascendant and the planet's
        # sidereal sign. Do not trust a supplied house label that may belong
        # to another house system or contain stale/inconsistent data.
        normalized[name] = {
            **data,
            "house": ((planet_sign - asc) % 12) + 1,
        }

    conjunction_items = (
        conjunction_data.get("items", [])
        if isinstance(conjunction_data, dict)
        else []
    )
    # Accept only structurally valid conjunction records. In particular,
    # list/dict values must not reach set-membership checks below.
    conjunction_items = (
        [
            item for item in conjunction_items
            if isinstance(item, dict)
            and isinstance(item.get("planet_a"), str)
            and isinstance(item.get("planet_b"), str)
            and item.get("planet_a") in planet_names
            and item.get("planet_b") in planet_names
            and item.get("planet_a") != item.get("planet_b")
        ]
        if isinstance(conjunction_items, list) else []
    )

    # Varga chart entries and their planet records must both be dictionaries.
    raw_varga_data = vargas if isinstance(vargas, dict) else {}
    varga_data = {}
    for division_name, chart in raw_varga_data.items():
        if not isinstance(chart, dict):
            continue
        varga_data[division_name] = {
            planet: record
            for planet, record in chart.items()
            if isinstance(record, dict)
        }

    result = []
    for house_number in range(1, 13):
        sign_index = (asc + house_number - 1) % 12
        lord = SIGN_LORDS[sign_index]
        lord_data = normalized.get(lord)
        occupants = []
        for name, data in normalized.items():
            planet_house = data.get("house")
            if planet_house is None:
                planet_house = ((data["sign_index"] - asc) % 12) + 1
            if planet_house == house_number:
                occupants.append(_planet_fact(name, data))

        aspect_sources = []
        for name, data in normalized.items():
            for aspect_number in ASPECT_RULES.get(name, ()):
                target_sign = (data["sign_index"] + aspect_number - 1) % 12
                if target_sign == sign_index:
                    aspect_sources.append({
                        "planet": name,
                        "planet_np": PLANET_NAMES_NP[name],
                        "aspect_number": aspect_number,
                        "source_sign": data.get("sign"),
                        "source_house": data.get("house"),
                        "source_dignity": data.get("dignity", "गणना गरिएको छैन"),
                    })

        occupant_names = {item["planet"] for item in occupants}
        conjunctions = [
            item for item in conjunction_items
            if item.get("planet_a") in occupant_names
            and item.get("planet_b") in occupant_names
        ]

        lord_fact = _planet_fact(lord, lord_data) if lord_data else {
            "planet": lord,
            "planet_np": PLANET_NAMES_NP.get(lord, lord),
            "available": False,
            "message": "भावेशको ग्रहस्थिति उपलब्ध छैन।",
        }

        varga_context = []
        for division_name, description in RELATED_VARGAS.get(house_number, ()):
            chart = varga_data.get(division_name, {})
            asc_varga = chart.get("Ascendant", {})
            lord_varga = chart.get(lord, {})
            varga_context.append({
                "division": division_name,
                "description": description,
                "ascendant_sign": asc_varga.get("sign"),
                "lord_sign": lord_varga.get("sign"),
                "status": "उपलब्ध" if asc_varga and lord_varga else "उपलब्ध छैन वा गणना गरिएको छैन",
            })

        result.append({
            "house": house_number,
            "sign": SIGN_NAMES[sign_index],
            "sign_index": sign_index,
            "theme": HOUSE_THEMES[house_number],
            "lord": lord,
            "lord_np": PLANET_NAMES_NP[lord],
            "lord_state": lord_fact,
            "is_empty": len(occupants) == 0,
            "occupants": occupants,
            "aspects": aspect_sources,
            "conjunctions": conjunctions,
            "natural_karakas": [
                {"planet": p, "planet_np": PLANET_NAMES_NP[p]}
                for p in NATURAL_KARAKAS[house_number]
            ],
            "related_vargas": varga_context,
            "interpretation": (
                f"{house_number}औँ भावको विषय: {HOUSE_THEMES[house_number]}। "
                f"राशि {SIGN_NAMES[sign_index]} र भावेश {PLANET_NAMES_NP[lord]} हुन्। "
                + (
                    "यस भावमा ग्रहस्थित छन्; प्रत्येक ग्रह, युति र दृष्टि संयुक्त रूपमा अध्ययन गर्नुपर्छ।"
                    if occupants else
                    "यो भाव ग्रहविहीन छ; यसको अर्थ निष्फल होइन। भावेश, दृष्टि, कारक र सम्बन्धित वर्ग हेर्नुपर्छ।"
                )
            ),
            "calculation_status": {
                "house_method": "Whole Sign",
                "occupancy": "calculated",
                "aspects": "sign-based Parashari rules",
                "shadbala": "यो विवरण गणना गरिएको छैन",
                "dasha_timing": "यो विवरण गणना गरिएको छैन",
                "prediction_certainty": "निश्चित फलादेश होइन",
            },
        })

    return {
        "method": "D1 Sidereal Whole Sign Bhava Analysis",
        "ascendant_sign": SIGN_NAMES[asc],
        "houses": result,
        "notes": [
            "सबै १२ भाव समावेश छन्; ग्रहविहीन भावलाई निष्फल मानिएको छैन।",
            "भावेश, ग्रहस्थिति, दृष्टि र प्राकृतिक कारक तथ्यका रूपमा देखाइएका छन्।",
            "युति सूची उपलब्ध conjunction_data बाट लिइएको हो; orb सीमा परियोजनाको display setting हो।",
            "सम्बन्धित वर्गको नाम परम्परागत विषयगत सन्दर्भ हो; सबै वर्गीय नियम स्वतन्त्र रूपमा प्रमाणित भएका छैनन्।",
            "षड्बल र दशा-आधारित समयफल यहाँ गणना गरिएको छैन।",
            "फलादेश परम्परागत ज्योतिषीय संकेत हो, निश्चित भविष्यवाणी होइन।",
        ],
    }
