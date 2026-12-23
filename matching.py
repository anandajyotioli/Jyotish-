"""
NEPALI JYOTISH
ASHTAKOOTA MARRIAGE MATCHING ENGINE

Traditional Ashtakoota - 36 Guna

Backward compatible with existing app.py.

Inputs:
    boy_moon_nak: 0-26
    boy_moon_sign: 0-11
    girl_moon_nak: 0-26
    girl_moon_sign: 0-11

Optional:
    boy_moon_degree: 0-30
    girl_moon_degree: 0-30
"""

import math


# =========================================================
# VALIDATION
# =========================================================

def _validate_index(value, minimum, maximum, name):
    if isinstance(value, bool):
        raise ValueError(f"{name} गलत छ।")

    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{name} संख्या हुनुपर्छ।")

    if not math.isfinite(number) or not number.is_integer():
        raise ValueError(f"{name} पूर्ण संख्या हुनुपर्छ।")

    number = int(number)

    if number < minimum or number > maximum:
        raise ValueError(
            f"{name} {minimum} देखि {maximum} बीच हुनुपर्छ।"
        )

    return number


def _validate_degree(value, name):
    if value is None:
        return None

    try:
        degree = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{name} गलत छ।")

    if not math.isfinite(degree) or not 0 <= degree < 30:
        raise ValueError(f"{name} 0 देखि 30 बीच हुनुपर्छ।")

    return degree


# =========================================================
# VARNA
# =========================================================

# Aries to Pisces
# 1 = Shudra
# 2 = Vaishya
# 3 = Kshatriya
# 4 = Brahmin

VARNA = [
    3, 2, 1, 4,
    3, 2, 1, 4,
    3, 2, 1, 4
]


def calculate_varna(boy_sign, girl_sign):

    boy = VARNA[boy_sign]
    girl = VARNA[girl_sign]

    score = 1 if boy >= girl else 0

    return {
        "score": score,
        "max_score": 1,
        "boy_varna": boy,
        "girl_varna": girl
    }


# =========================================================
# VASHYA
# =========================================================

# 5 traditional Vashya groups:
# chatushpada, manava, jalachara,
# vanachara, keeta

VASHYA_GROUP = {
    0: "chatushpada",
    1: "chatushpada",
    2: "manava",
    3: "jalachara",
    4: "vanachara",
    5: "manava",
    6: "manava",
    7: "keeta",
    8: "manava",
    9: "chatushpada",
    10: "manava",
    11: "jalachara"
}


# Common directional influence convention.
VASHYA_CONTROL = {
    ("vanachara", "chatushpada"),
    ("chatushpada", "manava"),
    ("jalachara", "keeta")
}


def _get_vashya_group(sign, degree=None):

    # Sagittarius:
    # 0-15 degrees = Manava
    # 15-30 degrees = Chatushpada

    if sign == 8 and degree is not None:
        return "manava" if degree < 15 else "chatushpada"

    # Capricorn:
    # 0-15 degrees = Chatushpada
    # 15-30 degrees = Jalachara

    if sign == 9 and degree is not None:
        return "chatushpada" if degree < 15 else "jalachara"

    return VASHYA_GROUP[sign]


def calculate_vashya(
    boy_sign,
    girl_sign,
    boy_degree=None,
    girl_degree=None
):

    boy = _get_vashya_group(boy_sign, boy_degree)
    girl = _get_vashya_group(girl_sign, girl_degree)

    if boy == girl:
        score = 2

    elif (boy, girl) in VASHYA_CONTROL:
        score = 1

    elif (girl, boy) in VASHYA_CONTROL:
        score = 1

    elif {boy, girl} == {"manava", "jalachara"}:
        score = 0.5

    else:
        score = 0

    return {
        "score": score,
        "max_score": 2,
        "boy_group": boy,
        "girl_group": girl,
        "degree_based": (
            boy_degree is not None and
            girl_degree is not None
        )
    }


# =========================================================
# TARA / DINA
# =========================================================

def calculate_tara(boy_nak, girl_nak):

    boy_to_girl = ((girl_nak - boy_nak) % 27) + 1
    girl_to_boy = ((boy_nak - girl_nak) % 27) + 1

    boy_remainder = boy_to_girl % 9
    girl_remainder = girl_to_boy % 9

    # Vipat = 3
    # Pratyari = 5
    # Vadha = 7

    inauspicious = {3, 5, 7}

    boy_good = boy_remainder not in inauspicious
    girl_good = girl_remainder not in inauspicious

    score = (
        (1.5 if boy_good else 0) +
        (1.5 if girl_good else 0)
    )

    return {
        "score": score,
        "max_score": 3,
        "boy_to_girl_count": boy_to_girl,
        "girl_to_boy_count": girl_to_boy,
        "boy_tara_favourable": boy_good,
        "girl_tara_favourable": girl_good
    }


# =========================================================
# YONI
# =========================================================

# Ashwini=0 through Revati=26.
#
# Animal mapping:
# 0 Horse
# 1 Elephant
# 2 Sheep
# 3 Serpent
# 4 Dog
# 5 Cat
# 6 Rat
# 7 Cow
# 8 Buffalo
# 9 Tiger
# 10 Deer
# 11 Monkey
# 12 Mongoose
# 13 Lion

YONI = [
    "horse",       # Ashwini
    "elephant",    # Bharani
    "sheep",       # Krittika
    "serpent",     # Rohini
    "serpent",     # Mrigashira
    "dog",         # Ardra
    "cat",         # Punarvasu
    "sheep",       # Pushya
    "cat",         # Ashlesha
    "rat",         # Magha
    "rat",         # Purva Phalguni
    "cow",         # Uttara Phalguni
    "buffalo",     # Hasta
    "tiger",       # Chitra
    "buffalo",     # Swati
    "tiger",       # Vishakha
    "deer",        # Anuradha
    "deer",        # Jyeshtha
    "dog",         # Mula
    "monkey",      # Purva Ashadha
    "mongoose",    # Uttara Ashadha
    "monkey",      # Shravana
    "lion",        # Dhanishtha
    "horse",       # Shatabhisha
    "lion",        # Purva Bhadrapada
    "cow",         # Uttara Bhadrapada
    "elephant"     # Revati
]


YONI_NAMES = {
    "horse": "घोडा",
    "elephant": "हात्ती",
    "sheep": "भेडा",
    "serpent": "सर्प",
    "dog": "कुकुर",
    "cat": "बिरालो",
    "rat": "मुसा",
    "cow": "गाई",
    "buffalo": "भैँसी",
    "tiger": "बाघ",
    "deer": "मृग",
    "monkey": "बाँदर",
    "mongoose": "न्याउरी मुसा",
    "lion": "सिंह"
}


# Seven commonly listed natural enemy pairs.

YONI_ENEMIES = {
    frozenset(("horse", "buffalo")),
    frozenset(("elephant", "lion")),
    frozenset(("sheep", "monkey")),
    frozenset(("serpent", "mongoose")),
    frozenset(("dog", "deer")),
    frozenset(("cat", "rat")),
    frozenset(("cow", "tiger"))
}


def calculate_yoni(boy_nak, girl_nak):

    boy = YONI[boy_nak]
    girl = YONI[girl_nak]

    if boy == girl:
        score = 4
        relation = "same"

    elif frozenset((boy, girl)) in YONI_ENEMIES:
        score = 0
        relation = "enemy"

    else:
        # Neutral score.
        # Regional friendship grades are not assumed.
        score = 2
        relation = "neutral"

    return {
        "score": score,
        "max_score": 4,
        "boy_yoni": boy,
        "girl_yoni": girl,
        "boy_yoni_nepali": YONI_NAMES[boy],
        "girl_yoni_nepali": YONI_NAMES[girl],
        "relationship": relation
    }


# =========================================================
# GRAHA MAITRI
# =========================================================

# Planet IDs:
# Sun=0, Moon=1, Mars=2, Mercury=3,
# Jupiter=4, Venus=5, Saturn=6

SIGN_LORDS = [
    2, 5, 3, 1, 0, 3,
    5, 2, 4, 6, 6, 4
]


PLANET_NAMES = {
    0: "Sun",
    1: "Moon",
    2: "Mars",
    3: "Mercury",
    4: "Jupiter",
    5: "Venus",
    6: "Saturn"
}


# Common natural friendship relationships.

FRIENDS = {
    0: {1, 2, 4},
    1: {0, 3},
    2: {0, 1, 4},
    3: {0, 5},
    4: {0, 1, 2},
    5: {3, 6},
    6: {3, 5}
}


ENEMIES = {
    0: {5, 6},
    1: set(),
    2: {3},
    3: {1},
    4: {3, 5},
    5: {0, 1},
    6: {0, 1, 2}
}


def _relationship(planet_a, planet_b):

    if planet_a == planet_b:
        return "friend"

    if planet_b in FRIENDS[planet_a]:
        return "friend"

    if planet_b in ENEMIES[planet_a]:
        return "enemy"

    return "neutral"


# Matrix convention:
# Rows = Girl / Bride sign lord
# Columns = Boy / Groom sign lord
#
# Boy is supplied first in this engine.

GRAHA_MAITRI_TABLE = [
    [5, 5, 5, 4, 5, 0, 0],
    [5, 5, 4, 1, 4, 0.5, 0.5],
    [5, 4, 5, 0.5, 5, 3, 0.5],
    [4, 1, 0.5, 5, 0.5, 5, 4],
    [5, 4, 5, 0.5, 5, 0.5, 3],
    [0, 0.5, 3, 5, 0.5, 5, 5],
    [0, 0.5, 0.5, 4, 3, 5, 5]
]


def calculate_graha_maitri(boy_sign, girl_sign):

    boy_lord = SIGN_LORDS[boy_sign]
    girl_lord = SIGN_LORDS[girl_sign]

    relation_a = _relationship(boy_lord, girl_lord)
    relation_b = _relationship(girl_lord, boy_lord)

    score = GRAHA_MAITRI_TABLE[girl_lord][boy_lord]

    return {
        "score": score,
        "max_score": 5,
        "boy_sign_lord": boy_lord,
        "girl_sign_lord": girl_lord,
        "boy_sign_lord_name": PLANET_NAMES[boy_lord],
        "girl_sign_lord_name": PLANET_NAMES[girl_lord],
        "boy_to_girl_relation": relation_a,
        "girl_to_boy_relation": relation_b
    }


# =========================================================
# GANA
# =========================================================

# 0 = Deva
# 1 = Manushya
# 2 = Rakshasa

# Nakshatra order:
# Ashwini through Revati.

GANA = [
    0, 1, 2, 1, 0, 1, 0, 0, 2,
    2, 1, 1, 0, 2, 0, 2, 0, 2,
    2, 1, 1, 0, 2, 2, 1, 1, 0
]


GANA_NAMES = {
    0: "Deva",
    1: "Manushya",
    2: "Rakshasa"
}


GANA_NAMES_NEPALI = {
    0: "देव",
    1: "मनुष्य",
    2: "राक्षस"
}


# Rows = Boy / Groom
# Columns = Girl / Bride
#
# Transposed from the commonly used bride-row table.

GANA_SCORE_TABLE = [
    [6, 6, 0],
    [5, 6, 0],
    [1, 0, 6]
]


def calculate_gana(boy_nak, girl_nak):

    boy = GANA[boy_nak]
    girl = GANA[girl_nak]

    score = GANA_SCORE_TABLE[boy][girl]

    return {
        "score": score,
        "max_score": 6,
        "boy_gana": GANA_NAMES[boy],
        "girl_gana": GANA_NAMES[girl],
        "boy_gana_nepali": GANA_NAMES_NEPALI[boy],
        "girl_gana_nepali": GANA_NAMES_NEPALI[girl]
    }


# =========================================================
# BHAKOOT
# =========================================================

def calculate_bhakoot(boy_sign, girl_sign):

    distance = (girl_sign - boy_sign) % 12

    # 2/12, 5/9 and 6/8 relationships.
    #
    # With zero-based signs:
    # 2/12 = 1 and 11
    # 5/9  = 4 and 8? 
    #
    # Standard sign offsets for dosha:
    # 2/12, 5/9, 6/8 counted inclusively.

    dosha_distances = {1, 4, 5, 7, 8, 11}

    has_dosha = distance in dosha_distances

    score = 0 if has_dosha else 7

    return {
        "score": score,
        "max_score": 7,
        "distance": distance,
        "dosha": has_dosha,
        "possible_cancellation": False,
        "cancellation_note": (
            "भकूट दोषभङ्गका परम्परागत नियम छुट्टै परीक्षण गर्नुपर्छ।"
            if has_dosha else
            "आधारभूत भकूट दोष देखिएको छैन।"
        )
    }


# =========================================================
# NADI
# =========================================================

# 0 = Adi
# 1 = Madhya
# 2 = Antya

# Correct 27 Nakshatra classification.
#
# Adi:
# Ashwini, Ardra, Punarvasu, Uttara Phalguni,
# Hasta, Jyeshtha, Mula, Shatabhisha,
# Purva Bhadrapada
#
# Madhya:
# Bharani, Mrigashira, Pushya, Purva Phalguni,
# Chitra, Anuradha, Purva Ashadha, Dhanishtha,
# Uttara Bhadrapada
#
# Antya:
# Krittika, Rohini, Ashlesha, Magha, Swati,
# Vishakha, Uttara Ashadha, Shravana, Revati

NADI = [
    0, 1, 2, 2, 1, 0, 0, 1, 2,
    2, 1, 0, 0, 1, 2, 2, 1, 0,
    0, 1, 2, 2, 1, 0, 0, 1, 2
]


NADI_NAMES = {
    0: "Adi",
    1: "Madhya",
    2: "Antya"
}


NADI_NAMES_NEPALI = {
    0: "आदि",
    1: "मध्य",
    2: "अन्त्य"
}


def calculate_nadi(boy_nak, girl_nak):

    boy = NADI[boy_nak]
    girl = NADI[girl_nak]

    same_nadi = boy == girl

    score = 0 if same_nadi else 8

    return {
        "score": score,
        "max_score": 8,
        "boy_nadi": NADI_NAMES[boy],
        "girl_nadi": NADI_NAMES[girl],
        "boy_nadi_nepali": NADI_NAMES_NEPALI[boy],
        "girl_nadi_nepali": NADI_NAMES_NEPALI[girl],
        "dosha": same_nadi
    }



# Four-language text for marriage matching. Score calculations are unchanged.
MATCHING_LANGUAGE_TEXT = {
    "excellent": [
        "उत्कृष्ट मिलान", "उत्कृष्ट मिलान", "Excellent compatibility", "उत्तमं गुणमेलनम्"
    ],
    "good": [
        "राम्रो मिलान", "अच्छा मिलान", "Good compatibility", "उत्तमं मेलनम्"
    ],
    "average": [
        "सामान्य मिलान", "सामान्य मिलान", "Average compatibility", "मध्यमं मेलनम्"
    ],
    "low": [
        "कम गुण मिलान", "कम गुण मिलान", "Low compatibility score", "न्यूनं गुणमेलनम्"
    ],
    "note1": [
        "गणना चन्द्र राशी र जन्म नक्षत्रमा आधारित छ।",
        "गणना चंद्र राशि और जन्म नक्षत्र पर आधारित है।",
        "The calculation is based on the Moon sign and birth Nakshatra.",
        "गणना चन्द्रराशिं जन्मनक्षत्रं च आधारीकरोति।"
    ],
    "note2": [
        "वर र वधूको क्रमले केही गुणको स्कोर फरक पार्न सक्छ।",
        "वर और वधू के क्रम से कुछ गुणों का स्कोर बदल सकता है।",
        "The order of the groom and bride may affect the score of some Kutas.",
        "वरवध्वोः क्रमपरिवर्तनेन केषाञ्चित् कूटानां गुणाः भिन्नाः भवितुमर्हन्ति।"
    ],
    "note3": [
        "योनि मिलानमा प्राकृतिक शत्रु जोडीलाई शून्य र समान योनिलाई चार गुण दिइएको छ; अन्य जोडीलाई तटस्थ दुई गुण दिइएको छ।",
        "योनि मिलान में प्राकृतिक शत्रु जोड़ी को शून्य और समान योनि को चार गुण दिए गए हैं; अन्य जोड़ियों को तटस्थ दो गुण दिए गए हैं।",
        "In Yoni matching, natural enemy pairs receive zero points and identical Yonis receive four; all other pairs receive a neutral two points.",
        "योनिमेलने स्वाभाविकशत्रुयुग्माय शून्याङ्काः, समानयोनियुग्माय चत्वारोऽङ्काः दीयन्ते; अन्येभ्यः युग्मेभ्यः तटस्थरूपेण द्वौ अङ्कौ दीयन्ते।"
    ],
    "note4": [
        "ग्रह मैत्रीमा प्रयोग गरिएको स्कोर तालिका एक प्रचलित अष्टकूट पद्धतिमा आधारित छ।",
        "ग्रह मैत्री में प्रयुक्त स्कोर तालिका एक प्रचलित अष्टकूट पद्धति पर आधारित है।",
        "The scoring table used for planetary friendship follows a commonly used Ashtakoota method.",
        "ग्रहमैत्र्यां प्रयुक्ता गुणतालिका प्रचलिताम् अष्टकूटपद्धतिम् अनुसरति।"
    ],
    "note5": [
        "भकूट दोषभङ्गका नियम स्वतः लागू गरिएको छैन।",
        "भकूट दोषभंग के नियम स्वतः लागू नहीं किए गए हैं।",
        "Bhakoot dosha-cancellation rules have not been applied automatically.",
        "भकूटदोषभङ्गनियमाः स्वयमेव न प्रयुक्ताः।"
    ],
    "note6": [
        "वश्यमा धनु र मकरको अंशगत विभाजनका लागि चन्द्रमाको राशिभित्रको अंश आवश्यक हुन्छ।",
        "वश्य में धनु और मकर के अंशगत विभाजन के लिए राशि में चंद्रमा की सटीक अंशस्थिति आवश्यक है।",
        "The degree of the Moon within its sign is required to apply the Sagittarius and Capricorn subdivisions in Vashya.",
        "वश्ये धनुःमकरयोः अंशविभागं कर्तुं राशौ चन्द्रस्य सटीका अंशस्थितिः आवश्यकी।"
    ],
    "note7": [
        "यो प्रारम्भिक गुण मिलान हो; पूर्ण विवाह निर्णय होइन।",
        "यह प्रारंभिक गुण मिलान है; विवाह का संपूर्ण निर्णय नहीं।",
        "This is a preliminary compatibility assessment, not a complete marriage decision.",
        "इदं प्रारम्भिकं गुणमेलनम्; विवाहविषये पूर्णनिर्णयः नास्ति।"
    ],
    "note8": [
        "क्षेत्रीय परम्पराअनुसार केही तालिका तथा नियम फरक हुन सक्छन्।",
        "क्षेत्रीय परंपराओं के अनुसार कुछ तालिकाएँ और नियम अलग हो सकते हैं।",
        "Some tables and rules may vary according to regional traditions.",
        "प्रादेशिकपरम्परानुसारं काश्चन तालिकाः नियमाश्च भिन्नाः भवितुमर्हन्ति।"
    ],
    "note9": [
        "हालको API बाट चन्द्रमाको अंश प्राप्त नभएकाले वश्यको धनु र मकर विभाजन पूर्ण रूपमा लागू भएको छैन।",
        "वर्तमान API से चंद्रमा की अंशस्थिति प्राप्त न होने के कारण वश्य में धनु और मकर का विभाजन पूरी तरह लागू नहीं किया गया है।",
        "Because the current API did not provide the Moon's degree, the Sagittarius and Capricorn subdivisions in Vashya have not been fully applied.",
        "वर्तमान API द्वारा चन्द्रस्य अंशस्थितिः न प्राप्ता; अतः वश्ये धनुःमकरयोः विभागः पूर्णतया न प्रयुक्तः।"
    ],
}


def _matching_language_text(key, language):
    index = {"ne": 0, "hi": 1, "en": 2, "sa": 3}.get(language, 0)
    return MATCHING_LANGUAGE_TEXT[key][index]


# =========================================================
# MAIN MATCHING FUNCTION
# =========================================================

def calculate_matching(
    boy_moon_nak,
    boy_moon_sign,
    girl_moon_nak,
    girl_moon_sign,
    boy_moon_degree=None,
    girl_moon_degree=None,
    language="ne"
):

    # Validate all required inputs.

    boy_moon_nak = _validate_index(
        boy_moon_nak, 0, 26, "Boy Nakshatra"
    )

    girl_moon_nak = _validate_index(
        girl_moon_nak, 0, 26, "Girl Nakshatra"
    )

    boy_moon_sign = _validate_index(
        boy_moon_sign, 0, 11, "Boy Moon Sign"
    )

    girl_moon_sign = _validate_index(
        girl_moon_sign, 0, 11, "Girl Moon Sign"
    )

    boy_moon_degree = _validate_degree(
        boy_moon_degree, "Boy Moon Degree"
    )

    girl_moon_degree = _validate_degree(
        girl_moon_degree, "Girl Moon Degree"
    )


    # Calculate all eight Kootas.

    results = {

        "varna": calculate_varna(
            boy_moon_sign,
            girl_moon_sign
        ),

        "vashya": calculate_vashya(
            boy_moon_sign,
            girl_moon_sign,
            boy_moon_degree,
            girl_moon_degree
        ),

        "tara": calculate_tara(
            boy_moon_nak,
            girl_moon_nak
        ),

        "yoni": calculate_yoni(
            boy_moon_nak,
            girl_moon_nak
        ),

        "graha_maitri": calculate_graha_maitri(
            boy_moon_sign,
            girl_moon_sign
        ),

        "gana": calculate_gana(
            boy_moon_nak,
            girl_moon_nak
        ),

        "bhakoot": calculate_bhakoot(
            boy_moon_sign,
            girl_moon_sign
        ),

        "nadi": calculate_nadi(
            boy_moon_nak,
            girl_moon_nak
        )

    }


    # Total score.

    total_score = sum(
        item["score"]
        for item in results.values()
    )

    total_score = round(total_score, 1)


    # Score interpretation.

    if total_score >= 32:
        suggestion = _matching_language_text("excellent", language)

    elif total_score >= 24:
        suggestion = _matching_language_text("good", language)

    elif total_score >= 18:
        suggestion = _matching_language_text("average", language)

    else:
        suggestion = _matching_language_text("low", language)


    # Notes are localized independently of the scoring calculations.
    notes = [
        _matching_language_text(f"note{i}", language)
        for i in range(1, 9)
    ]

    if boy_moon_degree is None or girl_moon_degree is None:
        notes.append(_matching_language_text("note9", language))


    return {

        "total_score": total_score,

        "max_score": 36,

        "details": results,

        "suggestion": suggestion,

        "doshas": {

            "bhakoot": results["bhakoot"]["dosha"],

            "nadi": results["nadi"]["dosha"]

        },

        "method": "Ashtakoota 36 Guna",

        "notes": notes

}
