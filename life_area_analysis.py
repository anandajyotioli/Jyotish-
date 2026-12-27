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



def _lord_placement_analysis(house_number, lord, lord_state,
                             houses_by_number, area_by_house):
    """Link a bhava lord to its calculated D1 placement house; no prediction."""
    if not isinstance(lord_state, dict):
        return {
            "available": False,
            "status": "lord_placement_unavailable",
            "facts": {},
            "interpretation": None,
        }

    placement = lord_state.get("house")
    if type(placement) is not int or not 1 <= placement <= 12:
        return {
            "available": False,
            "status": "lord_placement_unavailable",
            "facts": {
                "planet": lord_state.get("planet") or lord,
                "from_house": house_number,
            },
            "interpretation": None,
        }

    target = houses_by_number.get(placement)
    area = area_by_house.get(placement)

    return {
        "available": True,
        "status": "calculated_placement_fact_only",
        "planet": lord_state.get("planet") or lord,
        "planet_np": _planet_name(lord_state.get("planet") or lord),
        "from_house": house_number,
        "to_house": placement,
        "to_sign": target.get("sign") if target else None,
        "to_house_lord": target.get("lord") if target else None,
        "to_life_area_key": area[0] if area else None,
        "to_life_area_title": area[1] if area else None,
        "target_house_available": target is not None,
        "interpretation": None,
        "limitations": [
            "यो भावेशको गणनात्मक स्थान-सम्बन्ध मात्र हो।",
            "यसबाट स्वतः शुभ-अशुभ वा जीवनफल निष्कर्ष निकालिएको छैन।",
        ],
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




def _d1_planet_evidence(
    lord, lord_state, occupants, aspects=None, conjunctions=None
):
    """Preserve D1 lord, occupant, aspect and conjunction facts only."""
    output = []
    fact_keys = (
        "planet", "planet_np", "sign", "sign_index",
        "degree_in_sign", "degree", "house", "dignity",
        "retrograde", "combust", "nakshatra", "pada",
    )

    def get_record(name):
        return next(
            (record for record in output if record["planet"] == name),
            None,
        )

    def add_planet(name, role, facts=None):
        if not isinstance(name, str) or not name:
            return None

        facts = facts or {}
        record = get_record(name)

        if record is None:
            record = {
                "planet": name,
                "planet_np": _planet_name(name),
                "roles": [],
                "available": bool(facts),
                "facts": {},
                "relations": [],
            }
            output.append(record)

        if role not in record["roles"]:
            record["roles"].append(role)

        record["facts"].update(facts)
        record["available"] = bool(record["facts"])
        return record

    if isinstance(lord_state, dict) and lord_state.get("available") is not False:
        name = lord_state.get("planet") or lord
        facts = {
            key: lord_state.get(key)
            for key in fact_keys
            if lord_state.get(key) is not None
        }
        add_planet(name, "house_lord", facts)

    for item in occupants if isinstance(occupants, list) else []:
        if isinstance(item, dict):
            name = item.get("planet") or item.get("name")
            facts = {
                key: item.get(key)
                for key in fact_keys
                if item.get(key) is not None
            }
        else:
            name = item
            facts = {}

        add_planet(name, "occupant", facts)

    for item in aspects if isinstance(aspects, list) else []:
        if not isinstance(item, dict):
            continue

        name = item.get("planet")
        if not isinstance(name, str) or not name:
            continue

        facts = {
            "aspect_number": item.get("aspect_number"),
            "source_sign": item.get("source_sign"),
            "source_house": item.get("source_house"),
            "source_dignity": item.get("source_dignity"),
        }
        facts = {key: value for key, value in facts.items() if value is not None}
        add_planet(name, "aspect_source", facts)

    for item in conjunctions if isinstance(conjunctions, list) else []:
        if not isinstance(item, dict):
            continue

        planet_a = item.get("planet_a")
        planet_b = item.get("planet_b")

        if not isinstance(planet_a, str) or not isinstance(planet_b, str):
            continue
        if not planet_a or not planet_b or planet_a == planet_b:
            continue

        relation_facts = dict(item)

        for name, other in ((planet_a, planet_b), (planet_b, planet_a)):
            record = add_planet(name, "conjunction_member")
            relation = {
                "type": "conjunction",
                "other_planet": other,
                "facts": relation_facts,
            }
            if relation not in record["relations"]:
                record["relations"].append(relation)

            record["available"] = bool(
                record["facts"] or record["relations"]
            )

    return output



def _d1_chart_planet_evidence(varga_analysis, planet_name, lord_state=None):
    """Compare D1 lord_state with D1 chart evidence without inference."""
    unavailable = {
        "available": False,
        "division": "D1",
        "planet": planet_name,
        "status": "d1_chart_evidence_unavailable",
        "facts": {},
        "consistency": {
            "status": "unavailable",
            "checks": [],
            "mismatches": [],
        },
        "message": "D1 वर्गीय ग्रह-विश्लेषण वा सम्बन्धित ग्रहको विवरण उपलब्ध छैन।",
        "interpretation": None,
    }

    if not isinstance(varga_analysis, dict):
        return unavailable

    d1 = varga_analysis.get("D1")
    if not isinstance(d1, dict) or d1.get("available") is not True:
        return unavailable

    raw_planets = d1.get("planet_analysis")
    if not isinstance(raw_planets, list):
        return unavailable

    matches = [
        item for item in raw_planets
        if isinstance(item, dict) and item.get("planet") == planet_name
    ]

    if not matches:
        return unavailable

    if len(matches) > 1:
        return {
            **unavailable,
            "status": "duplicate_d1_planet_records",
            "consistency": {
                "status": "unavailable",
                "checks": [],
                "mismatches": [],
            },
            "message": "D1 विश्लेषणमा एउटै ग्रहका एकभन्दा बढी अभिलेख भेटिए; स्वतः छनोट गरिएको छैन।",
        }

    item = matches[0]
    keys = (
        "planet", "planet_np", "sign", "sign_index", "house",
        "dignity", "owned_houses", "aspects_given",
        "aspects_received", "conjunctions", "relationships",
        "dispositor", "evidence", "limitations",
    )
    facts = {
        key: item.get(key)
        for key in keys
        if item.get(key) is not None
    }

    state = lord_state if isinstance(lord_state, dict) else {}
    checks = []

    comparisons = (
        ("planet", state.get("planet"), item.get("planet")),
        ("sign", state.get("sign"), item.get("sign")),
        ("house", state.get("house"), item.get("house")),
    )

    for field, left, right in comparisons:
        if left is None or right is None:
            status = "unavailable"
        elif left == right:
            status = "match"
        else:
            status = "mismatch"

        checks.append({
            "field": field,
            "status": status,
            "lord_state": left,
            "d1_planet_analysis": right,
        })

    mismatches = [
        check for check in checks
        if check["status"] == "mismatch"
    ]

    if mismatches:
        consistency_status = "mismatch"
    elif any(check["status"] == "unavailable" for check in checks):
        consistency_status = "unavailable"
    else:
        consistency_status = "consistent"

    return {
        "available": True,
        "division": "D1",
        "planet": planet_name,
        "status": "factual_chart_analysis_only",
        "facts": facts,
        "consistency": {
            "status": consistency_status,
            "checks": checks,
            "mismatches": mismatches,
        },
        "interpretation": None,
        "limitations": [
            "भावेशको अंश, नक्षत्र, पाद, वक्री र अस्त अवस्था मूल D1 lord_state बाट अलग सुरक्षित राखिएको छ।",
            "स्वामित्व, दृष्टि, युति, ग्रहसम्बन्ध र डिस्पोजिटर गणनात्मक विवरण मात्र हुन्।",
            "D1 का स्रोतबीच तथ्य बाझिएमा कुनै स्रोतलाई स्वतः सही मानिएको छैन।",
            "यी तथ्यबाट स्वतः शुभ-अशुभ वा जीवनफल निष्कर्ष निकालिएको छैन।",
        ],
    }


def _d9_planet_evidence(varga_analysis, relevant_planets):
    """Return identity-checked D9 facts without silently selecting duplicates."""
    unavailable = {
        "available": False,
        "division": "D9",
        "comparison_method": "planet_identity_only",
        "planets": [],
        "status": "d9_unavailable",
        "interpretation": None,
    }

    if not isinstance(varga_analysis, dict):
        return unavailable

    d9 = varga_analysis.get("D9")
    if not isinstance(d9, dict) or d9.get("available") is not True:
        return unavailable

    raw_planets = d9.get("planet_analysis")
    if not isinstance(raw_planets, list):
        return unavailable

    selected = []
    seen = set()

    for name in relevant_planets:
        if not isinstance(name, str) or name in seen:
            continue
        seen.add(name)

        matches = [
            item for item in raw_planets
            if isinstance(item, dict) and item.get("planet") == name
        ]

        if not matches:
            selected.append({
                "planet": name,
                "available": False,
                "status": "unavailable",
                "message": "यस ग्रहको D9 स्थिति उपलब्ध छैन।",
            })
            continue

        if len(matches) > 1:
            selected.append({
                "planet": name,
                "available": False,
                "status": "duplicate_records",
                "message": "D9 विश्लेषणमा एउटै ग्रहका एकभन्दा बढी अभिलेख भेटिए; स्वतः छनोट गरिएको छैन।",
            })
            continue

        fact = matches[0]
        keys = (
            "planet", "planet_np", "sign", "sign_index", "house",
            "dignity", "owned_houses", "aspects_given",
            "aspects_received", "conjunctions", "dispositor",
        )
        facts = {
            key: fact.get(key)
            for key in keys
            if fact.get(key) is not None
        }

        selected.append({
            "planet": name,
            "available": True,
            "status": (
                "identity_match"
                if fact.get("planet") == name
                else "identity_mismatch"
            ),
            "identity_check": {
                "requested_planet": name,
                "d9_planet": fact.get("planet"),
                "status": (
                    "match"
                    if fact.get("planet") == name
                    else "mismatch"
                ),
            },
            "facts": facts,
        })

    return {
        "available": True,
        "division": "D9",
        "ascendant_sign": d9.get("ascendant_sign"),
        "comparison_method": "planet_identity_only",
        "planets": selected,
        "status": "factual_comparison_only",
        "interpretation": None,
        "limitations": [
            "D1 र D9 मा एउटै ग्रहको पहिचान मात्र तुलना गरिएको छ; राशि र भाव समान हुनुपर्ने अपेक्षा गरिएको छैन।",
            "D9 मा duplicate अभिलेख भेटिए स्वतः कुनै अभिलेख छनोट गरिएको छैन।",
            "D9 तथ्यलाई D1 को समान भावसँग स्वतः समान अर्थ दिइएको छैन।",
            "D9 स्थिति मात्रबाट D1 को फल पुष्टि वा रद्द गरिएको छैन।",
            "स्रोत, सर्त र अपवाद प्रमाणित नभएसम्म कुनै फलादेश नियम लागू हुँदैन।",
        ],
    }

def build_life_area_analysis(bhava_analysis, varga_analysis=None):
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

    area_by_house = {
        number: (key, title)
        for key, title, number in LIFE_AREAS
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
                "lord_placement": {
                    "available": False,
                    "status": "house_data_unavailable",
                    "facts": {},
                    "interpretation": None,
                },
                "occupant_analysis": [],
                "aspect_analysis": [],
                "conjunction_analysis": [],
                "d9_evidence": _d9_planet_evidence(varga_analysis, []),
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
        lord_result["d1_chart_evidence"] = _d1_chart_planet_evidence(
            varga_analysis,
            house.get("lord"),
            house.get("lord_state"),
        )
        lord_placement = _lord_placement_analysis(
            number,
            house.get("lord"),
            house.get("lord_state"),
            by_number,
            area_by_house,
        )
        occupants = _occupant_analysis(evidence["occupants"])
        aspects = _aspect_analysis(evidence["aspects"])
        conjunctions = _conjunction_analysis(evidence["conjunctions"])

        d1_planet_evidence = _d1_planet_evidence(
            house.get("lord"),
            house.get("lord_state"),
            evidence["occupants"],
            evidence["aspects"],
            evidence["conjunctions"],
        )
        relevant_planets = [
            item["planet"] for item in d1_planet_evidence
        ]
        d9_evidence = _d9_planet_evidence(
            varga_analysis, relevant_planets
        )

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
            "lord_placement": lord_placement,
            "occupant_analysis": occupants,
            "aspect_analysis": aspects,
            "conjunction_analysis": conjunctions,
            "d1_planet_evidence": d1_planet_evidence,
            "d9_evidence": d9_evidence,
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
            "D9 उपलब्ध भएमा सम्बन्धित ग्रहका तथ्य मात्र तुलना गरिएको छ; फलादेश गरिएको छैन।",
            "यो प्रतिवेदनमा bhava_analysis बाट प्राप्त गणनात्मक तथ्य मात्र समूहबद्ध गरिएको छ।",
            "दृष्टि वा युतिको सूचीकरणलाई स्वतः शुभ-अशुभ फल मानिएको छैन।",
            "स्रोत र नियम प्रमाणित नभएसम्म कुनै वैकल्पिक वा अनुमानित फलादेश लागू हुँदैन।",
        ],
    }
