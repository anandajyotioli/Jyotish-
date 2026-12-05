"""
NEPALI JYOTISH
Ashtakoota Marriage Matching Engine
Traditional 36 Guna Matching

Inputs:
    boy_moon_nak: 0-26
    boy_moon_sign: 0-11
    girl_moon_nak: 0-26
    girl_moon_sign: 0-11

Compatible with existing app.py.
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


# =========================================================
# VARNA
# =========================================================

# Aries to Pisces
# Brahmin=4, Kshatriya=3, Vaishya=2, Shudra=1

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

# Whole-sign grouping.
# Sagittarius and Capricorn degree-based subdivisions
# are not available through the current four-input API.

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

# Traditional directional influence pairs.
VASHYA_CONTROL = {
    ("vanachara", "chatushpada"),
    ("chatushpada", "manava"),
    ("manava", "jalachara"),
    ("jalachara", "keeta")
}


def calculate_vashya(boy_sign, girl_sign):
    boy = VASHYA_GROUP[boy_sign]
    girl = VASHYA_GROUP[girl_sign]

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
        "girl_group": girl
    }


# =========================================================
# TARA / DINA
# =========================================================

def calculate_tara(boy_nak, girl_nak):

    # Inclusive counting from one Nakshatra to another.
    boy_to_girl = ((girl_nak - boy_nak) % 27) + 1
    girl_to_boy = ((boy_nak - girl_nak) % 27) + 1

    boy_remainder = boy_to_girl % 9
    girl_remainder = girl_to_boy % 9

    # Vipat=3, Pratyari=5, Vadha=7
    inauspicious = {3, 5, 7}

    boy_good = boy_remainder not in inauspicious
    girl_good = girl_remainder not in inauspicious

    score = (1.5 if boy_good else 0) + (
        1.5 if girl_good else 0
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

# 27 Nakshatras, Ashwini=0 through Revati=26.
# Animal assignments follow a commonly used
# traditional 14-yoni classification.

YONI = [
    "horse", "elephant", "sheep", "serpent",
    "serpent", "dog", "cat", "sheep", "cat",
    "rat", "rat", "cow", "buffalo", "tiger",
    "buffalo", "tiger", "deer", "deer", "dog",
    "monkey", "mongoose", "monkey", "lion",
    "horse", "lion", "cow", "elephant"
]

# Commonly listed natural enemy pairs.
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
    elif frozenset((boy, girl)) in YONI_ENEMIES:
        score = 0
    else:
        # Neutral compatibility where a detailed
        # regional friendship table is not applied.
        score = 2

    return {
        "score": score,
        "max_score": 4,
        "boy_yoni": boy,
        "girl_yoni": girl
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


def calculate_graha_maitri(boy_sign, girl_sign):

    boy_lord = SIGN_LORDS[boy_sign]
    girl_lord = SIGN_LORDS[girl_sign]

    relation_a = _relationship(boy_lord, girl_lord)
    relation_b = _relationship(girl_lord, boy_lord)

    pair = (relation_a, relation_b)

    scores = {
        ("friend", "friend"): 5,
        ("friend", "neutral"): 4,
        ("neutral", "friend"): 4,
        ("neutral", "neutral"): 3,
        ("friend", "enemy"): 1,
        ("enemy", "friend"): 1,
        ("neutral", "enemy"): 0.5,
        ("enemy", "neutral"): 0.5,
        ("enemy", "enemy"): 0
    }

    score = scores[pair]

    return {
        "score": score,
        "max_score": 5,
        "boy_sign_lord": boy_lord,
        "girl_sign_lord": girl_lord,
        "boy_to_girl_relation": relation_a,
        "girl_to_boy_relation": relation_b
    }


# =========================================================
# GANA
# =========================================================

# 0 = Deva, 1 = Manushya, 2 = Rakshasa

GANA = [
    0, 1, 2, 0, 0, 1, 0, 0, 2,
    2, 1, 1, 0, 2, 2, 2, 2, 2,
    2, 2, 1, 1, 1, 1, 1, 1, 0
]

GANA_NAMES = {
    0: "Deva",
    1: "Manushya",
    2: "Rakshasa"
}

# Directional scoring: boy/groom first, girl/bride second.
GANA_SCORE_TABLE = [
    [6, 6, 1],
    [5, 6, 0],
    [0, 0, 6]
]


def calculate_gana(boy_nak, girl_nak):

    boy = GANA[boy_nak]
    girl = GANA[girl_nak]

    score = GANA_SCORE_TABLE[boy][girl]

    return {
        "score": score,
        "max_score": 6,
        "boy_gana": GANA_NAMES[boy],
        "girl_gana": GANA_NAMES[girl]
    }


# =========================================================
# BHAKOOT
# =========================================================

def calculate_bhakoot(boy_sign, girl_sign):

    distance = (girl_sign - boy_sign) % 12

    # 2/12, 5/9 and 6/8 relationships.
    dosha_distances = {1, 5, 6, 7, 8, 11}

    has_dosha = distance in dosha_distances

    score = 0 if has_dosha else 7

    return {
        "score": score,
        "max_score": 7,
        "distance": distance,
        "dosha": has_dosha
    }


# =========================================================
# NADI
# =========================================================

# 0 = Adi, 1 = Madhya, 2 = Antya

NADI = [
    0, 1, 2, 0, 1, 2, 0, 1, 2,
    0, 1, 2, 0, 1, 2, 0, 1, 2,
    0, 1, 2, 0, 1, 2, 0, 1, 2
]

NADI_NAMES = {
    0: "Adi",
    1: "Madhya",
    2: "Antya"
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
        "dosha": same_nadi
    }


# =========================================================
# MAIN MATCHING FUNCTION
# =========================================================

def calculate_matching(
    boy_moon_nak,
    boy_moon_sign,
    girl_moon_nak,
    girl_moon_sign
):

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

    results = {
        "varna": calculate_varna(
            boy_moon_sign, girl_moon_sign
        ),

        "vashya": calculate_vashya(
            boy_moon_sign, girl_moon_sign
        ),

        "tara": calculate_tara(
            boy_moon_nak, girl_moon_nak
        ),

        "yoni": calculate_yoni(
            boy_moon_nak, girl_moon_nak
        ),

        "graha_maitri": calculate_graha_maitri(
            boy_moon_sign, girl_moon_sign
        ),

        "gana": calculate_gana(
            boy_moon_nak, girl_moon_nak
        ),

        "bhakoot": calculate_bhakoot(
            boy_moon_sign, girl_moon_sign
        ),

        "nadi": calculate_nadi(
            boy_moon_nak, girl_moon_nak
        )
    }

    total_score = sum(
        item["score"] for item in results.values()
    )

    total_score = round(total_score, 1)

    if total_score >= 32:
        suggestion = "उत्कृष्ट मिलान"
    elif total_score >= 24:
        suggestion = "राम्रो मिलान"
    elif total_score >= 18:
        suggestion = "सामान्य मिलान"
    else:
        suggestion = "कम गुण मिलान"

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
        "notes": [
            "गणना चन्द्र राशी र जन्म नक्षत्रमा आधारित छ।",
            "वर र वधूको क्रमले केही गुणको स्कोर फरक पार्न सक्छ।",
            "वश्यमा धनु र मकरको अंशगत विभाजन समावेश छैन।",
            "यो प्रारम्भिक गुण मिलान हो; पूर्ण विवाह निर्णय होइन।",
            "क्षेत्रीय परम्पराअनुसार केही तालिका फरक हुन सक्छन्।"
        ]
  }
