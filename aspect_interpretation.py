"""Evidence-only D1 Parashari aspect facts.

This module reports calculated sign-based aspect positions only.
It does not infer auspicious/inauspicious results or predict events.
"""

from astrology.aspect_calculation import ASPECT_RULES

SIGNS = [
    "मेष", "वृष", "मिथुन", "कर्कट", "सिंह", "कन्या",
    "तुला", "वृश्चिक", "धनु", "मकर", "कुम्भ", "मीन",
]


def _valid_int(value, low=0, high=11):
    if isinstance(value, bool):
        return None
    try:
        number = int(value)
    except (TypeError, ValueError, OverflowError):
        return None
    if number != value or not low <= number <= high:
        return None
    return number


def build_aspect_analysis(positions, ascendant_sign_index):
    """Build factual D1 whole-sign aspect positions from supplied chart data."""
    if not isinstance(positions, dict):
        raise ValueError("positions dictionary आवश्यक छ।")

    ascendant = _valid_int(ascendant_sign_index)
    if ascendant is None:
        raise ValueError("लग्न राशि सूचकांक उपलब्ध छैन।")

    output = {}

    for source, source_data in positions.items():
        if source not in ASPECT_RULES or not isinstance(source_data, dict):
            continue

        source_sign_index = _valid_int(source_data.get("sign_index"))
        if source_sign_index is None:
            continue

        entries = []
        for aspect_number in ASPECT_RULES[source]:
            target_index = (source_sign_index + aspect_number - 1) % 12
            target_house = ((target_index - ascendant) % 12) + 1

            entries.append({
                "source_planet": source,
                "aspect": aspect_number,
                "source_sign": source_data.get("sign"),
                "source_sign_index": source_sign_index,
                "source_house": source_data.get("house"),
                "source_degree": source_data.get("degree_in_sign"),
                "target_sign": SIGNS[target_index],
                "target_sign_index": target_index,
                "target_house": target_house,
                "calculation_status": {
                    "aspect_rule": "BPHS अध्याय २६ अनुसार राशि-आधारित दृष्टि स्थान",
                    "house_method": "Whole Sign",
                    "aspect_strength": "यहाँ गणना गरिएको छैन",
                    "फलादेश": "निकालिएको छैन",
                },
            })

        if entries:
            output[source] = entries

    return {
        "method": "D1 Whole Sign; app.py बाट प्राप्त Lahiri sidereal ग्रहस्थिति",
        "items": output,
        "notes": [
            "यो विवरण ग्रहको राशि-आधारित दृष्टि पर्ने स्थानको गणना मात्र हो।",
            "दृष्टिको बल, षड्बल, भावबल वा दृष्टिको शुभाशुभ परिणाम यहाँ गणना गरिएको छैन।",
            "BPHS अध्याय २६ को दृष्टि नियम मात्रबाट व्यक्तिगत फलादेश निष्कर्ष निकालिएको छैन।",
            "राहु–केतुको दृष्टि प्रमाणित आधार नपुगेकाले यस गणनाबाट अलग राखिएको छ।",
        ],
    }
