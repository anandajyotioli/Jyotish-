"""Evidence-led, differentiated D1 life-area interpretation.

Uses only facts supplied by bhava_analysis. Does not recalculate
planetary positions, strength, dashas, or make guaranteed predictions.
"""

PLANET_THEMES = {
    "Sun": "नेतृत्व, आत्मविश्वास, अधिकार, प्रतिष्ठा र पितृसम्बन्ध",
    "Moon": "मन, भावना, माता, पोषण र मानसिक अनुकूलन",
    "Mars": "साहस, ऊर्जा, प्रतिस्पर्धा, भूमि र प्राविधिक कार्य",
    "Mercury": "बुद्धि, अध्ययन, लेखन, संवाद, व्यापार र विश्लेषण",
    "Jupiter": "ज्ञान, गुरु, नीति, सन्तान, विस्तार र संरक्षण",
    "Venus": "सम्बन्ध, कला, सौन्दर्य, सुविधा र सम्झौता",
    "Saturn": "अनुशासन, श्रम, जिम्मेवारी, ढिलाइ र दीर्घकालीन संरचना",
    "Rahu": "महत्त्वाकाङ्क्षा, नवीनता, असामान्य चाहना र तीव्र आकर्षण",
    "Ketu": "वैराग्य, अनुसन्धान, सूक्ष्मता, अलगाव र आध्यात्मिक खोज",
}

PLANET_NP = {
    "Sun": "सूर्य", "Moon": "चन्द्र", "Mars": "मंगल",
    "Mercury": "बुध", "Jupiter": "बृहस्पति", "Venus": "शुक्र",
    "Saturn": "शनि", "Rahu": "राहु", "Ketu": "केतु",
}

HOUSE_TOPICS = {
    1: "व्यक्तित्व, शरीर र जीवनदृष्टि",
    2: "धन, वाणी र परिवार",
    3: "साहस, सीप र सञ्चार",
    4: "घर, माता र आन्तरिक सुख",
    5: "शिक्षा, बुद्धि र सिर्जना",
    6: "सेवा, प्रतिस्पर्धा र ऋण",
    7: "विवाह, साझेदारी र सार्वजनिक सम्बन्ध",
    8: "अनुसन्धान, परिवर्तन र साझा स्रोत",
    9: "धर्म, गुरु र उच्च शिक्षा",
    10: "पेशा, कर्म र प्रतिष्ठा",
    11: "आम्दानी, लाभ र सामाजिक सञ्जाल",
    12: "व्यय, विदेश, एकान्त र आध्यात्मिकता",
}

HOUSE_LORD_LINKS = {
    1: "आत्मपहिचान र व्यक्तिगत प्रयास",
    2: "धन, परिवार र वाणी",
    3: "सीप, सञ्चार र आफ्नै प्रयास",
    4: "घर, भूमि र पारिवारिक आधार",
    5: "शिक्षा, सिर्जना र सन्तान",
    6: "सेवा, प्रतिस्पर्धा र दैनिक जिम्मेवारी",
    7: "साझेदारी, सम्झौता र अरूसँगको व्यवहार",
    8: "अनुसन्धान, परिवर्तन र साझा स्रोत",
    9: "उच्च ज्ञान, सिद्धान्त र लामो यात्रा",
    10: "कर्म, पेशा र सार्वजनिक जिम्मेवारी",
    11: "लाभ, लक्ष्य र सामाजिक सम्बन्ध",
    12: "व्यय, एकान्त, विदेश र त्याग",
}

LIFE_AREAS = [
    {
        "key": "personality",
        "title": "व्यक्तित्व र स्वभाव",
        "houses": [1],
        "reading": "लग्नभावले शरीर, व्यक्तित्व र जीवनप्रतिको आधारभूत दृष्टिकोण देखाउँछ।",
        "focus": "लग्नेशको अवस्था र लग्नमा रहेका ग्रहले व्यक्तिको आत्मप्रस्तुति, व्यवहार र जीवनशैलीका परम्परागत संकेत दिन्छन्।",
    },
    {
        "key": "wealth_family",
        "title": "धन, वाणी र परिवार",
        "houses": [2],
        "reading": "दोस्रो भावलाई धनसञ्चय, वाणी, कुटुम्ब र पारिवारिक मूल्यसँग जोडेर हेरिन्छ।",
        "focus": "द्वितीयेश र यस भावका ग्रहबाट आम्दानीभन्दा पनि सञ्चित धन, पारिवारिक वातावरण र वाणीको प्रवृत्ति अध्ययन गरिन्छ।",
    },
    {
        "key": "siblings_skills",
        "title": "सहजता, साहस र दाजुभाइ-दिदीबहिनी",
        "houses": [3],
        "reading": "तेस्रो भावले प्रयास, साहस, सीप, सञ्चार र सहोदर सम्बन्धका संकेत दिन्छ।",
        "focus": "तृतीयेश र यस भावका ग्रहले आफ्नै प्रयास, सीप विकास, सञ्चार तथा सहोदर सम्बन्धका विषयलाई जोड्छन्।",
    },
    {
        "key": "home_property",
        "title": "घर, माता र सम्पत्ति",
        "houses": [4],
        "reading": "चौथो भाव घर, मातृसुख, शिक्षा, भूमि तथा आन्तरिक सुरक्षासँग सम्बन्धित छ।",
        "focus": "चतुर्थेश र यस भावका ग्रहबाट घरपरिवार, मातृसम्बन्ध, भूमि, वाहन र मानसिक स्थिरताका संकेत हेरिन्छन्।",
    },
    {
        "key": "education_children",
        "title": "शिक्षा, बुद्धि र सन्तान",
        "houses": [5],
        "reading": "पाँचौँ भावलाई अध्ययन, विवेक, सिर्जनशीलता, मन्त्र र सन्तानका विषयमा हेरिन्छ।",
        "focus": "पञ्चमेशको अवस्था र ग्रहस्थितिले अध्ययन शैली, बौद्धिक सिर्जना, निर्णय क्षमता तथा सन्तानसम्बन्धी परम्परागत विषयलाई जोड्छन्।",
    },
    {
        "key": "service_health",
        "title": "सेवा, प्रतिस्पर्धा र स्वास्थ्य-सङ्केत",
        "houses": [6],
        "reading": "छैटौँ भावले सेवा, ऋण, प्रतिस्पर्धा, विवाद र परम्परागत स्वास्थ्य-सङ्केत जनाउँछ।",
        "focus": "षष्ठेश र यस भावका ग्रहबाट दैनिक काम, सेवा, प्रतिस्पर्धा, ऋण व्यवस्थापन तथा परम्परागत स्वास्थ्य-सङ्केत अध्ययन गरिन्छ।",
    },
    {
        "key": "marriage_partnership",
        "title": "विवाह र साझेदारी",
        "houses": [7],
        "reading": "सातौँ भाव विवाह, जीवनसाथी, साझेदारी र सार्वजनिक सम्बन्धको प्रमुख भाव हो।",
        "focus": "सप्तमेश, सप्तमभावका ग्रह र तिनका सम्बन्धबाट विवाह, साझेदारी, सम्झौता तथा सार्वजनिक व्यवहारका संकेत हेरिन्छन्।",
    },
    {
        "key": "transformation",
        "title": "परिवर्तन, अनुसन्धान र साझा स्रोत",
        "houses": [8],
        "reading": "आठौँ भावलाई आयु-विषयक परम्परा, अनुसन्धान, गोप्य विषय र साझा स्रोतसँग जोडिन्छ।",
        "focus": "अष्टमेश र यस भावका ग्रहबाट परिवर्तनसँग जुध्ने शैली, अनुसन्धान, गोप्य विषय र साझा सम्पत्तिका संकेत अध्ययन गरिन्छन्।",
    },
    {
        "key": "fortune_higher_learning",
        "title": "भाग्य, धर्म र उच्च अध्ययन",
        "houses": [9],
        "reading": "नवौँ भाव धर्म, गुरु, भाग्य, सिद्धान्त, तीर्थ र उच्च अध्ययनसँग सम्बन्धित छ।",
        "focus": "नवमेश र यस भावका ग्रहले गुरु, उच्च शिक्षा, जीवनदर्शन, धर्म-अभ्यास तथा लामो यात्राका विषयलाई जोड्छन्।",
    },
    {
        "key": "career",
        "title": "कर्म, पेशा र प्रतिष्ठा",
        "houses": [10],
        "reading": "दशौँ भाव कर्म, पेशा, जिम्मेवारी, सामाजिक भूमिका र प्रतिष्ठाको मुख्य आधार हो।",
        "focus": "दशमेशको स्थान र दशमभावका ग्रहबाट काम गर्ने शैली, पेशागत जिम्मेवारी, अधिकार र सार्वजनिक भूमिकाका संकेत हेरिन्छन्।",
    },
    {
        "key": "gains_network",
        "title": "लाभ, आम्दानी र सामाजिक सञ्जाल",
        "houses": [11],
        "reading": "एघारौँ भाव लाभ, लक्ष्यपूर्ति, आम्दानी र मित्र-सञ्जालसँग सम्बन्धित छ।",
        "focus": "एकादशेश र यस भावका ग्रहबाट लाभका माध्यम, लक्ष्य, मित्रता, समूह तथा सामाजिक सञ्जालका संकेत अध्ययन गरिन्छन्।",
    },
    {
        "key": "foreign_spirituality",
        "title": "व्यय, विदेश र आध्यात्मिकता",
        "houses": [12],
        "reading": "बाह्रौँ भाव व्यय, एकान्त, निद्रा, विदेश, त्याग र आध्यात्मिक अभ्याससँग जोडिन्छ।",
        "focus": "द्वादशेश र यस भावका ग्रहबाट खर्चको प्रवृत्ति, एकान्त, विदेशसम्बन्ध, निद्रा र आध्यात्मिक अभ्यासका संकेत हेरिन्छन्।",
    },
]


def _planet_name(planet):
    if isinstance(planet, dict):
        planet = planet.get("planet") or planet.get("name")
    return PLANET_NP.get(planet, str(planet or "अज्ञात ग्रह"))


def _planet_theme(planet):
    if isinstance(planet, dict):
        planet = planet.get("planet") or planet.get("name")
    return PLANET_THEMES.get(planet, "यस ग्रहको विशिष्ट कारकता उपलब्ध छैन")


def _lord_analysis(house_number, lord, state):
    if (
        not isinstance(state, dict)
        or state.get("available") is False
        or not any(key in state for key in ("house", "sign", "planet"))
    ):
        return {
            "available": False,
            "text": "भावेशको वास्तविक ग्रहस्थिति उपलब्ध छैन। त्यसैले यसको स्थान र अवस्थाबाट थप निष्कर्ष निकालिएको छैन।",
        }

    placement = state.get("house")
    sign = state.get("sign") or "राशि अज्ञात"
    dignity = state.get("dignity") or "अवस्था गणना गरिएको छैन"
    name = _planet_name(lord)

    parts = [
        f"{house_number}औँ भावका स्वामी {name} {sign} राशिमा छन्।",
        f"उनी {dignity} अवस्थामा छन्।",
    ]

    if isinstance(placement, int) and 1 <= placement <= 12:
        link = HOUSE_LORD_LINKS.get(placement)
        parts.append(
            f"भावेश {placement}औँ भावमा रहेकाले "
            f"{HOUSE_TOPICS.get(house_number)} को विषय "
            f"{link} सँग जोडिन्छ।"
        )
    else:
        parts.append("भावेशको भावगत स्थान उपलब्ध नभएकाले स्थानगत सम्बन्ध निर्धारण गरिएको छैन।")

    if dignity == "उच्च":
        parts.append("उच्च अवस्था परम्परागत रूपमा ग्रहको अभिव्यक्ति सहज हुने संकेत मानिन्छ; वास्तविक बलको पूर्ण मापन भने होइन।")
    elif dignity == "नीच":
        parts.append("नीच अवस्था परम्परागत रूपमा ग्रहको अभिव्यक्तिमा चुनौती वा समायोजन आवश्यक हुने संकेत मानिन्छ; यसबाट एक्लै नकारात्मक फल निश्चित हुँदैन।")
    elif dignity in ("स्वगृही", "मूलत्रिकोण"):
        parts.append("यो परम्परागत रूपमा ग्रहलाई अनुकूल मानिने राशि-अवस्था हो; पूर्ण ग्रहबलको विकल्प होइन।")
    elif dignity in ("अन्य", "तटस्थ"):
        parts.append("यो विवरणबाट मात्र ग्रहलाई बलवान् वा निर्बल ठहर गरिएको छैन।")

    return {"available": True, "text": " ".join(parts)}


def _occupant_analysis(house_number, occupants):
    output = []
    for item in occupants if isinstance(occupants, list) else []:
        if isinstance(item, dict):
            planet = item.get("planet") or item.get("name")
            dignity = item.get("dignity")
            sign = item.get("sign")
        else:
            planet = item
            dignity = None
            sign = None

        name = _planet_name(planet)
        theme = _planet_theme(planet)
        text = (
            f"{name} यस भावमा रहेको तथ्यले "
            f"{theme} लाई {HOUSE_TOPICS.get(house_number)} सँग जोडेर "
            "परम्परागत रूपमा अध्ययन गर्नुपर्ने देखाउँछ।"
        )
        if sign:
            text += f" ग्रहको राशि {sign} हो।"
        if dignity:
            text += f" ग्रहको अवस्था {dignity} उल्लेख गरिएको छ।"

        output.append({
            "planet": planet,
            "planet_np": name,
            "theme": theme,
            "interpretation": text,
        })

    if not output:
        return [{
            "planet": None,
            "planet_np": None,
            "theme": None,
            "interpretation": (
                f"यस भावमा ग्रह छैनन्। ग्रहविहीन हुनु भाव निष्फल हुनु होइन; "
                f"{HOUSE_TOPICS.get(house_number)} को मूल्याङ्कनमा "
                "भावेश, दृष्टि र प्राकृतिक कारकलाई पनि हेर्नुपर्छ।"
            ),
        }]
    return output


def _aspect_analysis(house_number, aspects):
    output = []
    for item in aspects if isinstance(aspects, list) else []:
        if not isinstance(item, dict):
            continue

        planet = item.get("planet")
        name = item.get("planet_np") or _planet_name(planet)
        theme = _planet_theme(planet)
        ordinal = item.get("aspect_number")

        text = (
            f"{name} को दृष्टि यस भावमा परेको तथ्यले "
            f"{theme} सम्बन्धी विषयलाई "
            f"{HOUSE_TOPICS.get(house_number)} सँग जोड्छ। "
            "दृष्टिको प्रभाव निर्धारण गर्न दृष्टि दिने ग्रहको अवस्था, "
            "भावेश र अन्य सम्बन्धसमेत हेर्नुपर्छ।"
        )
        if ordinal is not None:
            text = f"{ordinal}औँ दृष्टि: " + text

        output.append({
            "planet": planet,
            "planet_np": name,
            "interpretation": text,
        })

    if not output:
        output.append({
            "planet": None,
            "planet_np": None,
            "interpretation": (
                "उपलब्ध तथ्यमा यस भावमाथि कुनै ग्रहदृष्टि सूचीकृत छैन। "
                "यसलाई स्वतः शुभ वा अशुभ निर्णय मानिएको छैन।"
            ),
        })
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
            "interpretation": (
                f"{_planet_name(a)} र {_planet_name(b)} बीच युति "
                "सूचीकृत छ। दुवै ग्रहका कारकता एउटै भावमा जोडिएर "
                "अध्ययन गरिन्छन्; युतिको बल र फल निर्धारण गर्न "
                "अंशान्तर, ग्रहबल र अन्य सम्बन्ध पनि आवश्यक हुन्छ।"
            ),
        })

    if not output:
        return [{
            "planets": [],
            "interpretation": "यस भावका लागि उपलब्ध तथ्यमा युति सूचीकृत छैन।",
        }]
    return output


def _build_synthesis(
    definition,
    evidence,
    lord_analysis,
    occupant_analysis,
    aspect_analysis,
    conjunction_analysis,
):
    """Build a domain-specific synthesis from the available D1 evidence."""
    house = evidence["house"]
    parts = [
        definition["reading"],
        definition["focus"],
        lord_analysis["text"],
    ]

    occupied = [
        item for item in occupant_analysis
        if item.get("planet") is not None
    ]
    if occupied:
        parts.append("भावमा रहेका ग्रहहरूको छुट्टाछुट्टै संकेत:")
        parts.extend(item["interpretation"] for item in occupied)
    else:
        parts.append(occupant_analysis[0]["interpretation"])

    active_aspects = [
        item for item in aspect_analysis
        if item.get("planet") is not None
    ]
    if active_aspects:
        parts.append("भावमाथि परेका दृष्टिहरू:")
        parts.extend(item["interpretation"] for item in active_aspects)
    else:
        parts.append(aspect_analysis[0]["interpretation"])

    active_conjunctions = [
        item for item in conjunction_analysis
        if item.get("planets")
    ]
    if active_conjunctions:
        parts.append("भावमा सूचीकृत युतिहरू:")
        parts.extend(item["interpretation"] for item in active_conjunctions)

    parts.append(
        f"{house}औँ भावको यो विश्लेषणलाई सम्बन्धित भावेश, ग्रहहरूको अवस्था, "
        "समग्र कुण्डली र प्रमाणित दशा-गोचरको सन्दर्भमा मात्र अन्तिम रूपमा "
        "मूल्याङ्कन गर्नुपर्छ। यहाँबाट एक्लै निश्चित घटना वा समय तोकिएको छैन।"
    )
    return " ".join(part for part in parts if part)



def build_life_area_analysis(bhava_analysis):
    """Group existing D1 bhava evidence into differentiated life readings."""
    if not isinstance(bhava_analysis, dict):
        return {
            "available": False,
            "areas": [],
            "limitations": ["भाव विश्लेषण उपलब्ध नभएकाले जीवनक्षेत्र विश्लेषण गर्न सकिएन।"],
        }

    houses = bhava_analysis.get("houses")
    if not isinstance(houses, list):
        return {
            "available": False,
            "areas": [],
            "limitations": ["१२ भावको प्रमाणित विवरण उपलब्ध छैन।"],
        }

    by_number = {
        item.get("house"): item
        for item in houses
        if isinstance(item, dict)
        and isinstance(item.get("house"), int)
    }

    results = []
    for definition in LIFE_AREAS:
        evidence = []
        for number in definition["houses"]:
            house = by_number.get(number)
            if not house:
                continue

            evidence.append({
                "house": number,
                "sign": house.get("sign"),
                "lord": house.get("lord"),
                "lord_np": house.get("lord_np"),
                "lord_state": house.get("lord_state"),
                "is_empty": house.get("is_empty"),
                "occupants": house.get("occupants", []),
                "aspects": house.get("aspects", []),
                "conjunctions": house.get("conjunctions", []),
            })

        available = len(evidence) == len(definition["houses"])
        if not available:
            results.append({
                "key": definition["key"],
                "title": definition["title"],
                "available": False,
                "houses": definition["houses"],
                "evidence": evidence,
                "traditional_basis": definition["reading"],
                "conditional_reading": "आवश्यक भावको प्रमाण उपलब्ध छैन।",
                "limitations": ["सम्बन्धित भावको तथ्य अपूर्ण छ।"],
            })
            continue

        area_evidence = evidence[0]
        lord_result = _lord_analysis(
            area_evidence["house"],
            area_evidence["lord"],
            area_evidence["lord_state"],
        )
        occupants = _occupant_analysis(
            area_evidence["house"], area_evidence["occupants"]
        )
        aspects = _aspect_analysis(
            area_evidence["house"], area_evidence["aspects"]
        )
        conjunctions = _conjunction_analysis(
            area_evidence["conjunctions"]
        )

        synthesis = _build_synthesis(
            definition,
            area_evidence,
            lord_result,
            occupants,
            aspects,
            conjunctions,
        )

        results.append({
            "key": definition["key"],
            "title": definition["title"],
            "available": True,
            "houses": definition["houses"],
            "evidence": evidence,
            "traditional_basis": definition["reading"],
            "lord_analysis": lord_result,
            "occupant_analysis": occupants,
            "aspect_analysis": aspects,
            "conjunction_analysis": conjunctions,
            "synthesis": synthesis,
            "conditional_reading": synthesis,
            "limitations": [
                "यो भाव-आधारित परम्परागत व्याख्या हो; निश्चित फलादेश होइन।",
                "ग्रहबल र षड्बलको पूर्ण मूल्याङ्कन यहाँ गरिएको छैन।",
                "दशा-अन्तर्दशा र गोचरको समयगत प्रभाव यहाँ समावेश छैन।",
                "स्वास्थ्यसम्बन्धी संकेत चिकित्सकीय निदान होइनन्।",
                "विवाह, सन्तान, आयु वा भविष्यबारे निश्चित निष्कर्ष निकालिएको छैन।",
            ],
        })

    return {
        "available": True,
        "method": "D1 Whole Sign bhava evidence grouping",
        "areas": results,
        "limitations": [
            "विश्लेषणमा bhava_analysis बाट प्राप्त तथ्य मात्र प्रयोग गरिएको छ।",
            "राहु-केतुको विशेष दृष्टि परम्पराअनुसार विवादित हुन सक्छ।",
            "समय-आधारित फलादेशका लागि प्रमाणित दशा र गोचर विश्लेषण आवश्यक छ।",
        ],
    }
