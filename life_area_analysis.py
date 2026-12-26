"""Evidence-led D1 life-area grouping.

Consumes bhava_analysis facts; does not recalculate planetary positions,
strength, dashas, or make guaranteed predictions.
"""

LIFE_AREAS = [
    {
        "key": "personality",
        "title": "व्यक्तित्व र स्वभाव",
        "houses": [1],
        "reading": "लग्नभावले शरीर, व्यक्तित्व र जीवनप्रतिको आधारभूत दृष्टिकोण देखाउँछ।",
    },
    {
        "key": "wealth_family",
        "title": "धन, वाणी र परिवार",
        "houses": [2],
        "reading": "दोस्रो भावलाई धनसञ्चय, वाणी, कुटुम्ब र पारिवारिक मूल्यसँग जोडेर हेरिन्छ।",
    },
    {
        "key": "siblings_skills",
        "title": "सहजता, साहस र दाजुभाइ-दिदीबहिनी",
        "houses": [3],
        "reading": "तेस्रो भावले प्रयास, साहस, सीप, सञ्चार र सहोदर सम्बन्धका संकेत दिन्छ।",
    },
    {
        "key": "home_property",
        "title": "घर, माता र सम्पत्ति",
        "houses": [4],
        "reading": "चौथो भाव घर, मातृसुख, शिक्षा, भूमि तथा आन्तरिक सुरक्षासँग सम्बन्धित छ।",
    },
    {
        "key": "education_children",
        "title": "शिक्षा, बुद्धि र सन्तान",
        "houses": [5],
        "reading": "पाँचौँ भावलाई अध्ययन, विवेक, सिर्जनशीलता, मन्त्र र सन्तानका विषयमा हेरिन्छ।",
    },
    {
        "key": "service_health",
        "title": "सेवा, प्रतिस्पर्धा र स्वास्थ्य-सङ्केत",
        "houses": [6],
        "reading": "छैटौँ भावले सेवा, ऋण, प्रतिस्पर्धा, विवाद र परम्परागत स्वास्थ्य-सङ्केत जनाउँछ।",
    },
    {
        "key": "marriage_partnership",
        "title": "विवाह र साझेदारी",
        "houses": [7],
        "reading": "सातौँ भाव विवाह, जीवनसाथी, साझेदारी र सार्वजनिक सम्बन्धको प्रमुख भाव हो।",
    },
    {
        "key": "transformation",
        "title": "परिवर्तन, अनुसन्धान र साझा स्रोत",
        "houses": [8],
        "reading": "आठौँ भावलाई आयु-विषयक परम्परा, अनुसन्धान, गोप्य विषय र साझा स्रोतसँग जोडिन्छ।",
    },
    {
        "key": "fortune_higher_learning",
        "title": "भाग्य, धर्म र उच्च अध्ययन",
        "houses": [9],
        "reading": "नवौँ भाव धर्म, गुरु, भाग्य, सिद्धान्त, तीर्थ र उच्च अध्ययनसँग सम्बन्धित छ।",
    },
    {
        "key": "career",
        "title": "कर्म, पेशा र प्रतिष्ठा",
        "houses": [10],
        "reading": "दशौँ भाव कर्म, पेशा, जिम्मेवारी, सामाजिक भूमिका र प्रतिष्ठाको मुख्य आधार हो।",
    },
    {
        "key": "gains_network",
        "title": "लाभ, आम्दानी र सामाजिक सञ्जाल",
        "houses": [11],
        "reading": "एघारौँ भाव लाभ, लक्ष्यपूर्ति, आम्दानी र मित्र-सञ्जालसँग सम्बन्धित छ।",
    },
    {
        "key": "foreign_spirituality",
        "title": "व्यय, विदेश र आध्यात्मिकता",
        "houses": [12],
        "reading": "बाह्रौँ भाव व्यय, एकान्त, निद्रा, विदेश, त्याग र आध्यात्मिक अभ्याससँग जोडिन्छ।",
    },
]


def build_life_area_analysis(bhava_analysis):
    """Group existing D1 bhava evidence into readable life areas."""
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
        if isinstance(item, dict) and isinstance(item.get("house"), int)
    }

    results = []
    for definition in LIFE_AREAS:
        supporting_houses = []
        evidence = []

        for number in definition["houses"]:
            house = by_number.get(number)
            if not house:
                continue

            supporting_houses.append(house)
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

        available = len(supporting_houses) == len(definition["houses"])
        results.append({
            "key": definition["key"],
            "title": definition["title"],
            "available": available,
            "houses": definition["houses"],
            "evidence": evidence,
            "traditional_basis": definition["reading"],
            "conditional_reading": (
                "यस विषयको मूल्याङ्कन गर्दा सम्बन्धित भाव, भावेशको अवस्था, "
                "त्यहाँ रहेका ग्रह, दृष्टि र अन्य सम्बन्धित कुण्डली संकेत "
                "एकसाथ विचार गर्नुपर्छ।"
            ),
            "limitations": [
                "यो भाव-आधारित प्रारम्भिक विश्लेषण हो; स्वतन्त्र पूर्ण फलादेश होइन।",
                "ग्रहबल, षड्बल, दशा-अन्तर्दशा र गोचर यहाँ गणना गरिएको छैन।",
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
