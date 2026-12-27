"""Evidence-only D1 life-area report.

This module groups facts calculated by bhava_analysis.
It does not invent or infer astrological results.
A classical interpretation is withheld until its source, conditions,
exceptions and applicability are verified.
"""

PLANET_NP = {
    "Sun": "सूर्य",
    "Moon": "चन्द्र",
    "Mars": "मंगल",
    "Mercury": "बुध",
    "Jupiter": "बृहस्पति",
    "Venus": "शुक्र",
    "Saturn": "शनि",
    "Rahu": "राहु",
    "Ketu": "केतु",
}

LIFE_AREAS = [
    ("personality", "व्यक्तित्व र स्वभाव", 1),
    ("wealth_family", "धन, वाणी र परिवार", 2),
    ("siblings_skills", "सहजता, साहस र दाजुभाइ-दिदीबहिनी", 3),
    ("home_property", "घर, माता र सम्पत्ति", 4),
    ("education_children", "शिक्षा, बुद्धि र सन्तान", 5),
    ("service_health", "सेवा, प्रतिस्पर्धा र स्वास्थ्य-सङ्केत", 6),
    ("marriage_partnership", "विवाह र साझेदारी", 7),
    ("transformation", "परिवर्तन, अनुसन्धान र साझा स्रोत", 8),
    ("fortune_higher_learning", "भाग्य, धर्म र उच्च अध्ययन", 9),
    ("career", "कर्म, पेशा र प्रतिष्ठा", 10),
    ("gains_network", "लाभ, आम्दानी र सामाजिक सञ्जाल", 11),
    ("foreign_spirituality", "व्यय, विदेश र आध्यात्मिकता", 12),
]


def _planet_name(value):
    if isinstance(value, dict):
        value = value.get("planet") or value.get("name")
    return PLANET_NP.get(value, str(value or "अज्ञात ग्रह"))


def _lord_analysis(house_number, lord, state):
    if not isinstance(state, dict) or state.get("available") is False:
        return {
            "available": False,
            "facts": {},
            "text": "भावेशको गणनात्मक विवरण उपलब्ध छैन।",
        }

    facts = {
        key: state.get(key)
        for key in (
            "planet", "house", "sign", "degree_in_sign", "dignity",
            "retrograde", "combust", "nakshatra", "pada",
        )
        if state.get(key) is not None
    }

    name = _planet_name(lord)
    parts = [f"{house_number}औँ भावका स्वामी: {name}।"]

    if facts.get("sign") is not None:
        parts.append(f"राशि: {facts['sign']}।")
    if facts.get("house") is not None:
        parts.append(f"स्थिति: {facts['house']}औँ भाव।")
    if facts.get("dignity") is not None:
        parts.append(f"गणना गरिएको राशि-अवस्था: {facts['dignity']}।")
    if facts.get("retrograde") is not None:
        parts.append(f"वक्री: {'हो' if facts['retrograde'] else 'होइन'}।")
    if facts.get("combust") is not None:
        parts.append(f"अस्त: {'हो' if facts['combust'] else 'होइन'}।")

    return {
        "available": bool(facts),
        "facts": facts,
        "text": " ".join(parts) if facts else
                "भावेशको वास्तविक ग्रहस्थिति उपलब्ध छैन।",
    }


def _occupant_analysis(occupants):
    output = []
    for item in occupants if isinstance(occupants, list) else []:
        if isinstance(item, dict):
            planet = item.get("planet") or item.get("name")
            facts = {
                key: item.get(key)
                for key in ("sign", "house", "degree", "degree_in_sign", "dignity",
                            "retrograde", "combust", "nakshatra", "pada")
                if item.get(key) is not None
            }
        else:
            planet = item
            facts = {}

        output.append({
            "planet": planet,
            "planet_np": _planet_name(planet),
            "facts": facts,
            "interpretation": (
                f"{_planet_name(planet)} यस भावमा रहेको गणनात्मक तथ्य "
                "हो; यसबाट एक्लै शुभ-अशुभ फल निकालिएको छैन।"
            ),
        })

    if not output:
        return [{
            "planet": None,
            "planet_np": None,
            "facts": {},
            "interpretation": (
                "उपलब्ध तथ्यमा यस भावमा ग्रह सूचीकृत छैन। "
                "ग्रह नहुनुलाई भाव निष्फल भएको निष्कर्ष मानिएको छैन।"
            ),
        }]
    return output


def _aspect_analysis(aspects):
    output = []
    for item in aspects if isinstance(aspects, list) else []:
        if not isinstance(item, dict):
            continue
        planet = item.get("planet")
        if not planet:
            continue
        output.append({
            "planet": planet,
            "planet_np": item.get("planet_np") or _planet_name(planet),
            "facts": dict(item),
            "interpretation": (
                f"{_planet_name(planet)} को दृष्टि यस भावमा सूचीकृत "
                "गणनात्मक तथ्य हो; फलादेश गरिएको छैन।"
            ),
        })

    if not output:
        return [{
            "planet": None,
            "planet_np": None,
            "facts": {},
            "interpretation": (
                "उपलब्ध दृष्टि विवरणमा यस भावका लागि ग्रह सूचीकृत छैन। "
                "यसबाट स्वतः शुभ वा अशुभ निर्णय गरिएको छैन।"
            ),
        }]
    return output


def _conjunction_analysis(conjunctions):
    output = []
    for item in conjunctions if isinstance(conjunctions, list) else []:
        if not isinstance(item, dict):
            continue
        a = item.get("planet_a")
        b = item.get("planet_b")
        if not a or not b:
            continue
        output.append({
            "planets": [a, b],
            "facts": dict(item),
            "interpretation": (
                f"{_planet_name(a)} र {_planet_name(b)} बीच युति "
                "सूचीकृत गणनात्मक तथ्य हो; युतिको फलादेश गरिएको छैन।"
            ),
        })

    if not output:
        return [{
            "planets": [],
            "facts": {},
            "interpretation": "उपलब्ध विवरणमा युति सूचीकृत छैन।",
        }]
    return output


def build_life_area_analysis(bhava_analysis):
    """Group D1 facts without applying unverified interpretive rules."""
    unavailable = {
        "available": False,
        "method": "D1 Whole Sign bhava evidence grouping",
        "areas": [],
        "limitations": [
            "भाव विश्लेषण उपलब्ध नभएकाले जीवनक्षेत्रका तथ्य समूहबद्ध गर्न सकिएन।"
        ],
    }

    if not isinstance(bhava_analysis, dict):
        return unavailable

    houses = bhava_analysis.get("houses")
    if not isinstance(houses, list):
        return unavailable

    by_number = {
        item.get("house"): item
        for item in houses
        if isinstance(item, dict) and isinstance(item.get("house"), int)
    }

    results = []
    for key, title, number in LIFE_AREAS:
        house = by_number.get(number)

        if house is None:
            results.append({
                "key": key,
                "title": title,
                "houses": [number],
                "available": False,
                "evidence": [],
                "traditional_basis": None,
                "lord_analysis": {
                    "available": False,
                    "facts": {},
                    "text": "सम्बन्धित भावको विवरण उपलब्ध छैन।",
                },
                "occupant_analysis": [],
                "aspect_analysis": [],
                "conjunction_analysis": [],
                "synthesis": "आवश्यक गणनात्मक प्रमाण उपलब्ध छैन।",
                "conditional_reading": "आवश्यक गणनात्मक प्रमाण उपलब्ध छैन।",
                "rule_status": "insufficient_evidence",
                "applied_rules": [],
                "limitations": ["यस भावको प्रमाण उपलब्ध नभएकाले निष्कर्ष दिइएको छैन।"],
            })
            continue

        evidence = {
            "house": number,
            "sign": house.get("sign"),
            "lord": house.get("lord"),
            "lord_np": house.get("lord_np"),
            "lord_state": house.get("lord_state"),
            "is_empty": house.get("is_empty"),
            "occupants": house.get("occupants", []),
            "aspects": house.get("aspects", []),
            "conjunctions": house.get("conjunctions", []),
        }

        lord_result = _lord_analysis(
            number, house.get("lord"), house.get("lord_state")
        )
        occupants = _occupant_analysis(evidence["occupants"])
        aspects = _aspect_analysis(evidence["aspects"])
        conjunctions = _conjunction_analysis(evidence["conjunctions"])

        synthesis = (
            f"{number}औँ भाव ({house.get('sign') or 'राशि अज्ञात'}): "
            "उपलब्ध गणनात्मक तथ्य तल देखाइएको छ। "
            "यस चरणमा कुनै शास्त्रीय फलादेश नियम लागू गरिएको छैन।"
        )

        results.append({
            "key": key,
            "title": title,
            "houses": [number],
            "available": True,
            "evidence": [evidence],
            "traditional_basis": None,
            "lord_analysis": lord_result,
            "occupant_analysis": occupants,
            "aspect_analysis": aspects,
            "conjunction_analysis": conjunctions,
            "synthesis": synthesis,
            "conditional_reading": synthesis,
            "rule_status": "no_verified_rule_applied",
            "applied_rules": [],
            "limitations": [
                "यो भाग गणनात्मक प्रमाणको प्रस्तुति मात्र हो, फलादेश होइन।",
                "शास्त्रीय नियमको स्रोत, सर्त, अपवाद र लागू हुने अवस्था प्रमाणित भएपछि मात्र फलादेश थपिनेछ।",
                "पूर्ण ग्रहबल, षड्बल तथा आवश्यक वर्गकुण्डलीका नियम यहाँ लागू गरिएको छैन।",
                "दशा-अन्तर्दशा र गोचरको समयगत फलादेश यहाँ गरिएको छैन।",
            ],
        })

    return {
        "available": True,
        "method": "D1 Whole Sign bhava evidence grouping",
        "areas": results,
        "rule_status": "evidence_only_no_unverified_interpretation",
        "limitations": [
            "यो प्रतिवेदनमा bhava_analysis बाट प्राप्त गणनात्मक तथ्य मात्र समूहबद्ध गरिएको छ।",
            "दृष्टि वा युतिको सूचीकरणलाई स्वतः शुभ-अशुभ फल मानिएको छैन।",
            "स्रोत र नियम प्रमाणित नभएसम्म कुनै वैकल्पिक वा अनुमानित फलादेश लागू हुँदैन।",
        ],
    }
