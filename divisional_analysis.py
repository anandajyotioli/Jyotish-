"""Evidence-led, varga-specific D1-D60 analysis.

Only uses the sign positions and divisional ascendant already calculated
by build_vargas(). Does not invent divisional degrees, Shadbala, or timing.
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

PLANET_NAMES = {
    "Sun": "सूर्य", "Moon": "चन्द्र", "Mars": "मङ्गल",
    "Mercury": "बुध", "Jupiter": "बृहस्पति", "Venus": "शुक्र",
    "Saturn": "शनि", "Rahu": "राहु", "Ketu": "केतु",
}

# Traditional dignity signs. Rahu/Ketu dignity is deliberately omitted:
# traditions disagree and no single universal scheme is assumed here.
OWN_SIGNS = {
    "Sun": (4,), "Moon": (3,), "Mars": (0, 7),
    "Mercury": (2, 5), "Jupiter": (8, 11),
    "Venus": (1, 6), "Saturn": (9, 10),
}
EXALTATION = {
    "Sun": 0, "Moon": 1, "Mars": 9, "Mercury": 5,
    "Jupiter": 3, "Venus": 11, "Saturn": 6,
}
DEBILITATION = {
    "Sun": 6, "Moon": 7, "Mars": 3, "Mercury": 11,
    "Jupiter": 9, "Venus": 5, "Saturn": 0,
}

HOUSE_THEMES = {
    1: "लग्न, व्यक्तित्व र आधार",
    2: "धन, परिवार र वाणी",
    3: "साहस, प्रयास र सहोदर",
    4: "सुख, घर र सम्पत्ति",
    5: "बुद्धि, प्रतिभा र सिर्जना",
    6: "प्रतिस्पर्धा, ऋण र चुनौती",
    7: "सम्बन्ध, साझेदारी र सम्झौता",
    8: "परिवर्तन, अनुसन्धान र गोप्य विषय",
    9: "धर्म, गुरु र उच्च ज्ञान",
    10: "कर्म, पेशा र जिम्मेवारी",
    11: "लाभ, उपलब्धि र लक्ष्य",
    12: "व्यय, एकान्त र त्याग",
}

VARGA_NAMES = {
    1: "राशि", 2: "होरा", 3: "द्रेष्काण", 4: "चतुर्थांश",
    5: "पञ्चमांश", 6: "षष्ठांश", 7: "सप्तमांश",
    8: "अष्टमांश", 9: "नवमांश", 10: "दशमांश",
    11: "एकादशांश", 12: "द्वादशांश", 16: "षोडशांश",
    20: "विंशांश", 24: "चतुर्विंशांश", 27: "भांश",
    30: "त्रिंशांश", 40: "खवेदांश", 45: "अक्षवेदांश",
    60: "षष्ट्यंश",
}

VARGA_PURPOSES = {
    1: "समग्र जन्मकुण्डली र जीवनका आधारभूत पक्ष",
    2: "धन, सञ्चित स्रोत र आर्थिक प्रवृत्ति",
    3: "सहोदर, साहस, प्रयास र पराक्रम",
    4: "घर, भूमि, सम्पत्ति र आन्तरिक सुख",
    5: "पञ्चमांशको प्रयोगमा परम्परागत मतभेद छन्",
    6: "षष्ठांशको प्रयोगमा परम्परागत मतभेद छन्",
    7: "सन्तान तथा सिर्जनात्मक निरन्तरताको परम्परागत अध्ययन",
    8: "अष्टमांशको प्रयोगमा परम्परागत मतभेद छन्",
    9: "धर्म, भाग्य, वैवाहिक जीवन र ग्रहको नवमांश स्थिति",
    10: "कर्म, पेशा, प्रतिष्ठा र सार्वजनिक भूमिका",
    11: "एकादशांशको प्रयोगमा परम्परागत मतभेद छन्",
    12: "वंश, माता-पिता र पारिवारिक पृष्ठभूमि",
    16: "वाहन, सुविधा, आराम र सुख",
    20: "आध्यात्मिक अभ्यास, उपासना र साधना",
    24: "शिक्षा, अध्ययन, विद्या र ज्ञानार्जन",
    27: "क्षमता, सामर्थ्य र कमजोरीको परम्परागत अध्ययन",
    30: "कठिनाइ तथा अशुभ प्रवृत्तिको परम्परागत अध्ययन",
    40: "शुभ-अशुभ सूक्ष्म वर्गीय अध्ययन",
    45: "चरित्र तथा धर्मसम्बन्धी परम्परागत अध्ययन",
    60: "सूक्ष्म वर्ग; जन्मसमयको सानो फरकले परिणाम बदलिन सक्छ",
}

# Houses receiving greater attention in each commonly used varga.
# These are interpretive focus areas, not claims that other houses are irrelevant.
VARGA_FOCUS = {
    1: (1, 2, 4, 5, 7, 9, 10, 11, 12),
    2: (2, 5, 10, 11),
    3: (3, 6, 11),
    4: (1, 4, 9, 11),
    7: (2, 5, 7, 9, 11),
    9: (1, 5, 7, 9),
    10: (2, 6, 10, 11),
    12: (1, 4, 9, 10),
    16: (1, 4, 11, 12),
    20: (5, 9, 12),
    24: (2, 4, 5, 9),
    27: (1, 3, 6, 10),
    30: (1, 6, 8, 12),
    40: (1, 5, 9, 12),
    45: (1, 5, 9, 10),
    60: (1, 5, 9, 12),
}

VARGA_HOUSE_TOPICS = {
    2: {
        2: "सञ्चित धन, परिवार र वाणी",
        5: "बुद्धि र आर्थिक निर्णय",
        10: "आय आर्जनसँग जोडिने कर्म",
        11: "लाभ, आम्दानी र आर्थिक उपलब्धि",
    },
    3: {
        3: "सहोदर, साहस र व्यक्तिगत प्रयास",
        6: "प्रतिस्पर्धा र प्रयासमा आउने चुनौती",
        11: "प्रयासबाट प्राप्त उपलब्धि",
    },
    4: {
        1: "आन्तरिक स्थिरता र व्यक्तिगत आधार",
        4: "घर, भूमि, मातृसुख र सम्पत्ति",
        9: "गृहसुखसँग जोडिने भाग्य तथा मार्गदर्शन",
        11: "सम्पत्ति र सुखका स्रोतबाट प्राप्त लाभ",
    },
    7: {
        2: "परिवार र सन्तानसम्बन्धी पारिवारिक आधार",
        5: "सन्तान, सिर्जना र बुद्धि",
        7: "सन्तानसम्बन्धी साझेदारी तथा पारिवारिक सम्बन्ध",
        9: "सन्तानको मार्गदर्शन र संस्कार",
        11: "सन्तानसम्बन्धी आशा तथा उपलब्धि",
    },
    9: {
        1: "धार्मिक स्वभाव र जीवनदृष्टि",
        5: "बुद्धि, संस्कार र पूर्वपुण्य",
        7: "वैवाहिक सम्बन्ध र साझेदारी",
        9: "धर्म, भाग्य, गुरु र जीवनमूल्य",
    },
    10: {
        2: "पेशा र कर्मसँग जोडिने आय तथा स्रोत",
        6: "सेवा, प्रतिस्पर्धा र कार्यस्थलका चुनौती",
        10: "पेशा, जिम्मेवारी, अधिकार र सार्वजनिक कर्म",
        11: "व्यावसायिक लाभ र उपलब्धि",
    },
    12: {
        1: "वंशीय प्रभाव र व्यक्तिगत आधार",
        4: "मातृपक्ष तथा पारिवारिक वातावरण",
        9: "पितृपक्ष, संस्कार र परम्परा",
        10: "माता-पितासँग सम्बन्धित कर्म तथा सामाजिक भूमिका",
    },
    16: {
        1: "सुखसुविधा अनुभव गर्ने व्यक्तिगत प्रवृत्ति",
        4: "घर, वाहन, आराम र भौतिक सुविधा",
        11: "सुविधा तथा साधनबाट प्राप्त लाभ",
        12: "सुविधामा हुने खर्च तथा उपभोग",
    },
    20: {
        5: "मन्त्र, एकाग्रता र साधनासम्बन्धी बुद्धि",
        9: "गुरु, धर्म र उपासनाको मार्ग",
        12: "त्याग, एकान्त र आध्यात्मिक अभ्यास",
    },
    24: {
        2: "वाणी, स्मरण र ज्ञान सञ्चय",
        4: "औपचारिक अध्ययनको आधार र शैक्षिक वातावरण",
        5: "बुद्धि, ग्रहण क्षमता र अध्ययन",
        9: "उच्च शिक्षा, गुरु र ज्ञानको मार्ग",
    },
    27: {
        1: "समग्र क्षमता र व्यक्तिगत सामर्थ्य",
        3: "साहस, प्रयास र कार्यक्षमता",
        6: "प्रतिस्पर्धा तथा कमजोरीसँग जुध्ने क्षमता",
        10: "काममा प्रयोग हुने सामर्थ्य",
    },
    30: {
        1: "कठिनाइ सामना गर्ने व्यक्तिगत आधार",
        6: "ऋण, रोग र प्रतिस्पर्धासम्बन्धी चुनौती",
        8: "अचानक परिवर्तन र जटिल परिस्थिति",
        12: "हानि, व्यय र एकान्तका चुनौती",
    },
    40: {
        1: "सूक्ष्म वर्गीय व्यक्तिगत आधार",
        5: "बुद्धि तथा संस्कारसम्बन्धी संकेत",
        9: "धर्म तथा भाग्यसम्बन्धी संकेत",
        12: "त्याग तथा व्ययसम्बन्धी संकेत",
    },
    45: {
        1: "चरित्रको आधार",
        5: "विवेक र नैतिक निर्णय",
        9: "धर्म, आचरण र जीवनमूल्य",
        10: "आचरणको सामाजिक तथा कर्मगत अभिव्यक्ति",
    },
    60: {
        1: "सूक्ष्म वर्गमा लग्न र व्यक्तिगत आधार",
        5: "सूक्ष्म संस्कार तथा बुद्धिसम्बन्धी संकेत",
        9: "धर्म, संस्कार र परम्परागत भाग्य संकेत",
        12: "त्याग तथा सूक्ष्म कर्मफलसम्बन्धी परम्परागत संकेत",
    },
}



# Parashari Naisargika (natural) planetary friendships.
# Rahu and Ketu are intentionally excluded because traditions differ.
NATURAL_RELATIONSHIPS = {
    "Sun": {
        "friend": ("Moon", "Mars", "Jupiter"),
        "enemy": ("Venus", "Saturn"),
        "neutral": ("Mercury",),
    },
    "Moon": {
        "friend": ("Sun", "Mercury"),
        "enemy": (),
        "neutral": ("Mars", "Jupiter", "Venus", "Saturn"),
    },
    "Mars": {
        "friend": ("Sun", "Moon", "Jupiter"),
        "enemy": ("Mercury",),
        "neutral": ("Venus", "Saturn"),
    },
    "Mercury": {
        "friend": ("Sun", "Venus"),
        "enemy": ("Moon",),
        "neutral": ("Mars", "Jupiter", "Saturn"),
    },
    "Jupiter": {
        "friend": ("Sun", "Moon", "Mars"),
        "enemy": ("Mercury", "Venus"),
        "neutral": ("Saturn",),
    },
    "Venus": {
        "friend": ("Mercury", "Saturn"),
        "enemy": ("Sun", "Moon"),
        "neutral": ("Mars", "Jupiter"),
    },
    "Saturn": {
        "friend": ("Mercury", "Venus"),
        "enemy": ("Sun", "Moon", "Mars"),
        "neutral": ("Jupiter",),
    },
}

TEMPORARY_FRIEND_HOUSES = {2, 3, 4, 10, 11, 12}

COMPOUND_RELATIONSHIPS = {
    ("friend", "friend"): "great_friend",
    ("friend", "neutral"): "friend",
    ("friend", "enemy"): "neutral",
    ("neutral", "friend"): "friend",
    ("neutral", "neutral"): "neutral",
    ("neutral", "enemy"): "enemy",
    ("enemy", "friend"): "neutral",
    ("enemy", "neutral"): "enemy",
    ("enemy", "enemy"): "great_enemy",
}

RELATIONSHIP_LABELS = {
    "friend": "मित्र",
    "enemy": "शत्रु",
    "neutral": "सम",
    "great_friend": "अधिमित्र",
    "great_enemy": "अधिशत्रु",
}


def _valid_sign(value):
    if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= 11:
        return None
    return value


def _house_from_sign(sign, ascendant):
    return ((sign - ascendant) % 12) + 1


def _dignity(planet, sign):
    if planet not in OWN_SIGNS:
        return {
            "key": "not_assessed",
            "label": "यस नियमबाट अवस्था निर्धारण गरिएको छैन",
        }
    if sign == EXALTATION[planet]:
        return {"key": "exalted", "label": "उच्च राशि"}
    if sign == DEBILITATION[planet]:
        return {"key": "debilitated", "label": "नीच राशि"}
    if sign in OWN_SIGNS[planet]:
        return {"key": "own", "label": "स्वराशि"}
    return {"key": "other", "label": "अन्य राशि; मित्रता/शत्रुता परीक्षण गरिएको छैन"}


def _planet_fact(name, data, ascendant):
    sign = _valid_sign(data.get("sign_index"))
    if sign is None:
        return None
    dignity = _dignity(name, sign)
    return {
        "planet": name,
        "planet_np": PLANET_NAMES.get(name, name),
        "sign": SIGN_NAMES[sign],
        "sign_index": sign,
        "house": _house_from_sign(sign, ascendant),
        "dignity": dignity,
    }


def _target_sign(source_sign, aspect_number):
    return (source_sign + aspect_number - 1) % 12



def _analyse_planets(planets, ascendant, division):
    """Evidence-led planet-by-planet analysis for a divisional chart."""
    result = []

    for name, fact in planets.items():
        sign = fact["sign_index"]
        house = fact["house"]

        owned_houses = [
            number
            for number in range(1, 13)
            if SIGN_LORDS[(ascendant + number - 1) % 12] == name
        ]

        aspects_given = []
        for aspect_number in ASPECT_RULES.get(name, ()):
            target_sign = _target_sign(sign, aspect_number)
            target_house = _house_from_sign(target_sign, ascendant)
            aspects_given.append({
                "aspect_number": aspect_number,
                "target_sign": SIGN_NAMES[target_sign],
                "target_sign_index": target_sign,
                "target_house": target_house,
            })

        aspects_received = []
        for other_name, other_fact in planets.items():
            if other_name == name:
                continue
            for aspect_number in ASPECT_RULES.get(other_name, ()):
                if _target_sign(other_fact["sign_index"], aspect_number) == sign:
                    aspects_received.append({
                        "planet": other_name,
                        "planet_np": other_fact["planet_np"],
                        "aspect_number": aspect_number,
                        "source_house": other_fact["house"],
                    })

        conjunctions = [
            other_fact["planet_np"]
            for other_name, other_fact in planets.items()
            if other_name != name and other_fact["sign_index"] == sign
        ]

        owned_text = (
            ", ".join(f"{h} औँ" for h in owned_houses) + " भाव"
            if owned_houses else
            "यस लग्नअनुसार परम्परागत स्वामित्व छैन"
        )
        conjunction_text = (
            " र ".join(conjunctions)
            if conjunctions else
            "यस वर्गीय राशिमा अर्को ग्रहसँग युति देखिएको छैन"
        )
        received_text = (
            ", ".join(
                f"{item['planet_np']} को {item['aspect_number']} औँ दृष्टि"
                for item in aspects_received
            )
            if aspects_received else
            "प्रयोग गरिएको नियमअनुसार अन्य ग्रहको दृष्टि देखिएको छैन"
        )

        relationships = []
        for other_name, other_fact in planets.items():
            if other_name == name:
                continue

            natural = None
            for relation, members in NATURAL_RELATIONSHIPS.get(name, {}).items():
                if other_name in members:
                    natural = relation
                    break

            other_sign = other_fact["sign_index"]
            distance = ((other_sign - sign) % 12) + 1
            temporary = (
                "friend" if distance in TEMPORARY_FRIEND_HOUSES
                else "enemy"
            )

            compound = (
                COMPOUND_RELATIONSHIPS.get((natural, temporary))
                if natural else None
            )

            relationships.append({
                "planet": other_name,
                "planet_np": other_fact["planet_np"],
                "distance_house": distance,
                "natural": natural,
                "natural_label": RELATIONSHIP_LABELS.get(natural, "निर्धारण गरिएको छैन"),
                "temporary": temporary,
                "temporary_label": RELATIONSHIP_LABELS[temporary],
                "compound": compound,
                "compound_label": RELATIONSHIP_LABELS.get(compound, "निर्धारण गरिएको छैन"),
            })

        # Sign lord (dispositor) and its relationship with this planet.
        dispositor_name = SIGN_LORDS[sign]
        dispositor_fact = planets.get(dispositor_name)

        if dispositor_name == name:
            dispositor = {
                "available": True,
                "planet": dispositor_name,
                "planet_np": PLANET_NAMES[dispositor_name],
                "relationship": "self_owned",
                "relationship_label": "स्वराशि स्वामित्व",
            }
        elif dispositor_fact:
            relation = next(
                (item for item in relationships
                 if item["planet"] == dispositor_name),
                None,
            )
            dispositor = {
                "available": True,
                "planet": dispositor_name,
                "planet_np": PLANET_NAMES[dispositor_name],
                "sign": dispositor_fact["sign"],
                "house": dispositor_fact["house"],
                "relationship": relation,
            }
        else:
            dispositor = {
                "available": False,
                "planet": dispositor_name,
                "planet_np": PLANET_NAMES[dispositor_name],
                "message": "राशि स्वामीको ग्रहस्थिति यस वर्गमा उपलब्ध छैन।",
            }

        interpretation = (
            f"{fact['planet_np']} D{division} मा {fact['sign']} राशिको "
            f"{house} औँ भावमा छ। यसको राशि-अवस्था: "
            f"{fact['dignity']['label']}। यसले {owned_text} को स्वामित्व "
            f"सम्हाल्छ। एउटै राशिमा रहेका ग्रह: {conjunction_text}। "
            f"यस ग्रहले दिने दृष्टि: "
            + ", ".join(
                f"{item['aspect_number']} औँ दृष्टिबाट "
                f"{item['target_house']} औँ भाव ({item['target_sign']})"
                for item in aspects_given
            )
            + f"। यस ग्रहले पाएका दृष्टि: {received_text}। "
            f"यी तथ्यलाई D{division} को विषय "
            f"({VARGA_PURPOSES.get(division, 'वर्गीय अध्ययन')}) सँग "
            "सम्बन्धित गरेर व्याख्या गर्नुपर्छ।"
        )

        result.append({
            **fact,
            "owned_houses": owned_houses,
            "aspects_given": aspects_given,
            "aspects_received": aspects_received,
            "conjunctions": conjunctions,
            "relationships": relationships,
            "dispositor": dispositor,
            "interpretation": interpretation,
            "evidence": {
                "sign_and_house": True,
                "ownership_method": "Whole Sign — वर्गीय लग्नबाट",
                "aspect_method": "BPHS Ch.26 — सात परम्परागत ग्रहको राशि-आधारित दृष्टि",
                "node_aspect_status": "excluded_insufficient_verified_bphs_basis",
                "excluded_node_planets": [
                    node for node in ("Rahu", "Ketu") if node in planets
                ],
                "conjunction_basis": "एउटै वर्गीय राशि",
            },
            "limitations": [
                "ग्रहको वर्गीय अंश र orb उपलब्ध नभएकाले युति बल निर्धारण गरिएको छैन।",
                "मित्र/शत्रु राशि, षड्बल र भावबलको पूर्ण परीक्षण गरिएको छैन।",
                "यो ग्रहस्थिति-आधारित परम्परागत विश्लेषण हो; निश्चित फलादेश होइन।",
            ],
        })

    return result


def _analyse_chart(chart, division):
    asc_data = chart.get("Ascendant")
    asc = _valid_sign(asc_data.get("sign_index")) if isinstance(asc_data, dict) else None

    if asc is None:
        return {
            "available": False,
            "message": "यस वर्गको लग्न राशि उपलब्ध छैन; भाव विश्लेषण गर्न सकिएन।",
            "houses": [],
        }

    planets = {}
    for name in PLANET_NAMES:
        data = chart.get(name)
        if isinstance(data, dict):
            fact = _planet_fact(name, data, asc)
            if fact:
                planets[name] = fact

    planet_analysis = _analyse_planets(planets, asc, division)

    focus_houses = VARGA_FOCUS.get(division, ())
    topics = VARGA_HOUSE_TOPICS.get(division, {})
    houses = []

    for number in range(1, 13):
        sign_index = (asc + number - 1) % 12
        lord = SIGN_LORDS[sign_index]
        lord_data = planets.get(lord)
        occupants = [
            fact for fact in planets.values()
            if fact["house"] == number
        ]

        aspects = []
        for name, fact in planets.items():
            for aspect_number in ASPECT_RULES.get(name, ()):
                if _target_sign(fact["sign_index"], aspect_number) == sign_index:
                    aspects.append({
                        "planet": name,
                        "planet_np": fact["planet_np"],
                        "aspect_number": aspect_number,
                        "source_sign": fact["sign"],
                        "source_house": fact["house"],
                    })

        occupant_names = [item["planet_np"] for item in occupants]
        if lord_data:
            lord_text = (
                f"भावेश {PLANET_NAMES[lord]} {lord_data['sign']} राशिमा "
                f"यस वर्गको {lord_data['house']} औँ भावमा छ। "
                f"उपलब्ध राशि-अवस्था: {lord_data['dignity']['label']}।"
            )
        else:
            lord_text = "यस भावको स्वामी ग्रहको स्थिति उपलब्ध छैन।"

        if occupants:
            occupant_text = "यस भावमा " + " र ".join(occupant_names) + " छन्।"
        else:
            occupant_text = (
                "यस भावमा ग्रह छैनन्। खाली भावलाई मात्र आधार मानेर "
                "फलादेश गर्नु हुँदैन; भावेश र दृष्टि पनि हेर्नुपर्छ।"
            )

        if aspects:
            aspect_text = "दृष्टि दिने ग्रह: " + "、".join(
                f"{item['planet_np']} ({item['aspect_number']} औँ दृष्टि)"
                for item in aspects
            ) + "।"
        else:
            aspect_text = "प्रयोग गरिएको दृष्टि नियमअनुसार यस भावमा ग्रहदृष्टि देखिएन।"

        theme = topics.get(number, HOUSE_THEMES[number])
        is_focus = number in focus_houses
        focus_text = (
            "यो भाव यस वर्गको मुख्य अध्ययन विषयसँग प्रत्यक्ष सम्बन्धित छ।"
            if is_focus else
            "यो भाव सहायक सन्दर्भका रूपमा हेरिएको छ।"
        )

        interpretation = (
            f"D{division} को विषय — {VARGA_PURPOSES.get(division, 'वर्गीय अध्ययन')}। "
            f"{number} औँ भावले {theme} जनाउँछ। {focus_text} "
            f"{occupant_text} {lord_text} {aspect_text} "
            "यी ग्रहस्थिति र भावसम्बन्धी तथ्यलाई एकसाथ हेरेर मात्र "
            "परम्परागत व्याख्या गर्नुपर्छ; यसबाट निश्चित घटना वा फलको "
            "दाबी गरिएको छैन।"
        )

        conjunctions = []
        if len(occupants) > 1:
            conjunctions.append({
                "planets": occupant_names,
                "basis": "एउटै वर्गीय राशिमा उपस्थिति",
                "limitation": "ग्रहहरूको अंश उपलब्ध नभएकाले युति-अर्ब गणना गरिएको छैन।",
            })

        houses.append({
            "house": number,
            "theme": theme,
            "is_focus": is_focus,
            "sign": SIGN_NAMES[sign_index],
            "sign_index": sign_index,
            "lord": lord,
            "lord_np": PLANET_NAMES[lord],
            "lord_position": lord_data,
            "occupants": occupants,
            "aspects": aspects,
            "conjunctions": conjunctions,
            "interpretation": interpretation,
        })

    focus_details = []
    for number in focus_houses:
        house = houses[number - 1]
        focus_details.append({
            "house": number,
            "theme": house["theme"],
            "sign": house["sign"],
            "lord_np": house["lord_np"],
            "occupants": [p["planet_np"] for p in house["occupants"]],
            "aspecting_planets": [a["planet_np"] for a in house["aspects"]],
        })

    occupied_focus = [
        item for item in focus_details if item["occupants"]
    ]
    summary = (
        f"D{division} को मुख्य अध्ययन भाव: "
        + (", ".join(str(n) for n in focus_houses) if focus_houses else "विशेष प्राथमिकता निर्धारण गरिएको छैन")
        + "। "
    )
    if occupied_focus:
        summary += "मुख्य भावमध्ये ग्रहस्थित भएका भाव: " + ", ".join(
            f"{item['house']} ({', '.join(item['occupants'])})"
            for item in occupied_focus
        ) + "।"
    elif focus_houses:
        summary += "मुख्य भावहरूमा प्रत्यक्ष ग्रहस्थिति देखिएन; भावेश र दृष्टि पनि अध्ययन गर्नुपर्छ।"
    else:
        summary += "यस वर्गको विशिष्ट प्रयोगमा मतभेद भएकाले निष्कर्षलाई सावधानीपूर्वक लिनुपर्छ।"

    return {
        "available": True,
        "ascendant_sign": SIGN_NAMES[asc],
        "ascendant_sign_index": asc,
        "house_method": "Whole Sign — वर्गीय लग्न राशिबाट",
        "planet_count": len(planets),
        "planet_analysis": planet_analysis,
        "focus_houses": list(focus_houses),
        "focus_details": focus_details,
        "summary": summary,
        "houses": houses,
        "limitations": [
            "वर्गीय ग्रहको अंश उपलब्ध छैन; युति-अर्ब र सूक्ष्म युति बल गणना गरिएको छैन।",
            "षड्बल, भावबल, चेष्टाबल तथा अन्य ग्रहबल गणना गरिएको छैन।",
            "उच्च, नीच र स्वराशि मात्र देखाइएको छ; मित्र/शत्रु राशि तथा पूर्ण ग्रहबल होइन।",
            "दृष्टि राशि-आधारित नियमअनुसार देखाइएको छ; ग्रहांश र दृष्टिबल गणना गरिएको छैन।",
            "राहु-केतुको ५/७/९ विशेष दृष्टि परम्पराअनुसार विवादित छ; यसलाई सर्वमान्य नियम मान्नु हुँदैन।",
            "वर्गीय कुण्डलीको शुद्धता जन्मसमय र मूल ग्रहस्थितिको शुद्धतामा निर्भर हुन्छ।",
            "यो गणना उपलब्ध तथ्यमा आधारित परम्परागत अध्ययन हो, निश्चित भविष्यवाणी होइन।",
        ],
    }


def build_varga_analysis(vargas):
    """Build structured, varga-specific house analysis for D1-D60."""
    if not isinstance(vargas, dict):
        raise ValueError("वर्ग कुण्डली dictionary हुनुपर्छ।")

    result = {}
    for division in range(1, 61):
        key = f"D{division}"
        chart = vargas.get(key)
        if not isinstance(chart, dict):
            result[key] = {
                "available": False,
                "message": f"{key} वर्ग कुण्डली उपलब्ध छैन।",
                "houses": [],
            }
            continue

        analysis = _analyse_chart(chart, division)
        analysis.update({
            "division": division,
            "name": VARGA_NAMES.get(division, f"D{division} वर्ग"),
            "purpose": VARGA_PURPOSES.get(
                division,
                "यस वर्गको विशिष्ट परम्परागत प्रयोगमा मतभेद हुन सक्छ।"
            ),
        })
        result[key] = analysis

    return result
