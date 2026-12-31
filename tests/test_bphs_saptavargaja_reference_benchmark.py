"""Independent manual BPHS Chapter 27 Saptavargaja reference.

This is a synthetic seven-planet longitude fixture.
Expected varga signs and scores are manually reconstructed from
the BPHS varga conventions and BPHS Chapter 27 score ladder.

The divisional Moolatrikona sign-only policy remains provisional.
"""

from bphs_saptavargaja import calculate_saptavargaja


PLANETS = (
    "Sun",
    "Moon",
    "Mars",
    "Mercury",
    "Jupiter",
    "Venus",
    "Saturn",
)

VARGAS = (
    "rasi",
    "hora",
    "drekkana",
    "saptamsa",
    "navamsa",
    "dwadasamsa",
    "trimsamsa",
)

CHARTS = ("D1", "D2", "D3", "D7", "D9", "D12", "D30")

# Synthetic D1 longitudes in absolute zodiac degrees.
# They are calculation inputs, not a published BPHS horoscope.
D1_LONGITUDES = {
    "Sun": 126.0,       # Leo 6 degrees
    "Moon": 32.0,       # Taurus 2 degrees
    "Mars": 5.5,        # Aries 5 degrees 30 minutes
    "Mercury": 62.0,    # Gemini 2 degrees
    "Jupiter": 245.0,   # Sagittarius 5 degrees
    "Venus": 100.0,     # Cancer 10 degrees
    "Saturn": 190.0,    # Libra 10 degrees
}

# Zero-based sign indexes:
# Aries=0, Taurus=1, Gemini=2, Cancer=3, Leo=4, Virgo=5,
# Libra=6, Scorpio=7, Sagittarius=8, Capricorn=9,
# Aquarius=10, Pisces=11.
#
# D30 uses the BPHS Chapter 6 odd/even Trimsamsa table.
EXPECTED_SIGNS = {
    "Sun":     (4, 4, 4, 5, 1, 6, 10),
    "Moon":    (1, 3, 1, 7, 9, 1, 1),
    "Mars":    (0, 4, 0, 1, 1, 2, 10),
    "Mercury": (2, 4, 2, 2, 6, 2, 0),
    "Jupiter": (8, 4, 8, 9, 1, 10, 10),
    "Venus":   (3, 3, 7, 11, 6, 7, 5),
    "Saturn":  (6, 4, 10, 8, 9, 10, 8),
}

EXPECTED_SIGN_LORDS = {
    "Sun":     ("Sun", "Sun", "Sun", "Mercury", "Venus", "Venus", "Saturn"),
    "Moon":    ("Venus", "Moon", "Venus", "Mars", "Saturn", "Venus", "Venus"),
    "Mars":    ("Mars", "Sun", "Mars", "Venus", "Venus", "Mercury", "Saturn"),
    "Mercury": ("Mercury", "Sun", "Mercury", "Mercury", "Venus", "Mercury", "Mars"),
    "Jupiter": ("Jupiter", "Sun", "Jupiter", "Saturn", "Venus", "Saturn", "Saturn"),
    "Venus":   ("Moon", "Moon", "Mars", "Jupiter", "Venus", "Mars", "Mercury"),
    "Saturn":  ("Venus", "Sun", "Saturn", "Jupiter", "Saturn", "Saturn", "Jupiter"),
}

EXPECTED_RELATIONSHIPS = {
    "Sun": (
        "own", "own", "own", "friend", "neutral", "neutral", "neutral",
    ),
    "Moon": (
        "friend", "own", "friend", "friend", "enemy", "friend", "friend",
    ),
    "Mars": (
        "own", "neutral", "own", "friend", "friend", "neutral", "enemy",
    ),
    "Mercury": (
        "own", "extreme_friend", "own", "own",
        "extreme_friend", "own", "friend",
    ),
    "Jupiter": (
        "own", "neutral", "own", "friend",
        "extreme_enemy", "friend", "friend",
    ),
    "Venus": (
        "neutral", "neutral", "friend", "enemy",
        "own", "friend", "extreme_friend",
    ),
    "Saturn": (
        "extreme_friend", "neutral", "own", "friend",
        "own", "own", "friend",
    ),
}

EXPECTED_DIGNITIES = {
    "Sun": (
        "moolatrikona", "moolatrikona", "moolatrikona",
        "friend", "neutral", "neutral", "neutral",
    ),
    "Moon": (
        "friend", "own", "moolatrikona", "friend",
        "enemy", "moolatrikona", "moolatrikona",
    ),
    "Mars": (
        "moolatrikona", "neutral", "moolatrikona",
        "friend", "friend", "neutral", "enemy",
    ),
    "Mercury": (
        "own", "extreme_friend", "own", "own",
        "extreme_friend", "own", "friend",
    ),
    "Jupiter": (
        "moolatrikona", "neutral", "moolatrikona",
        "friend", "extreme_enemy", "friend", "friend",
    ),
    "Venus": (
        "neutral", "neutral", "friend", "enemy",
        "moolatrikona", "friend", "extreme_friend",
    ),
    "Saturn": (
        "extreme_friend", "neutral", "moolatrikona",
        "friend", "own", "moolatrikona", "friend",
    ),
}

EXPECTED_VIRUPAS = {
    "Sun":     (45, 45, 45, 15, 10, 10, 10),
    "Moon":    (15, 30, 45, 15, 4, 45, 45),
    "Mars":    (45, 10, 45, 15, 15, 10, 4),
    "Mercury": (30, 20, 30, 30, 20, 30, 15),
    "Jupiter": (45, 10, 45, 15, 2, 15, 15),
    "Venus":   (10, 10, 15, 4, 45, 15, 20),
    "Saturn":  (20, 10, 45, 15, 30, 45, 15),
}

EXPECTED_TOTALS = {
    "Sun": 180,
    "Moon": 199,
    "Mars": 144,
    "Mercury": 175,
    "Jupiter": 147,
    "Venus": 119,
    "Saturn": 180,
}


def _build_reference_charts():
    charts = {chart_name: {} for chart_name in CHARTS}

    for planet in PLANETS:
        longitude = D1_LONGITUDES[planet]
        natal_degree = longitude % 30.0

        for index, chart_name in enumerate(CHARTS):
            placement = {
                "sign_index": EXPECTED_SIGNS[planet][index],
                # The calculator requires this field in every chart.
                # Divisional scoring uses the occupied sign, not this
                # schema-only placeholder degree.
                "degree_in_sign": (
                    natal_degree if chart_name == "D1" else 0.0
                ),
            }

            if chart_name == "D1":
                placement["source_degree_in_sign_exact"] = natal_degree

            charts[chart_name][planet] = placement

    return charts


def test_manual_bphs_reference_matches_all_49_scores_and_seven_totals():
    result = calculate_saptavargaja(_build_reference_charts())

    assert result["status"] == (
        "SAPTAVARGAJA_COMPONENT_ONLY_NOT_FULL_SHADBALA"
    )

    for planet in PLANETS:
        planet_result = result["planets"][planet]
        actual_total = 0

        for index, varga in enumerate(VARGAS):
            row = planet_result["per_varga"][varga]

            assert row["sign_index"] == EXPECTED_SIGNS[planet][index], (
                planet, varga, "sign_index",
                row["sign_index"], EXPECTED_SIGNS[planet][index],
            )
            assert row["sign_lord"] == EXPECTED_SIGN_LORDS[planet][index], (
                planet, varga, "sign_lord",
                row["sign_lord"], EXPECTED_SIGN_LORDS[planet][index],
            )
            assert (
                row["relationship_to_sign_lord"]
                == EXPECTED_RELATIONSHIPS[planet][index]
            ), (
                planet, varga, "relationship",
                row["relationship_to_sign_lord"],
                EXPECTED_RELATIONSHIPS[planet][index],
            )
            assert row["dignity"] == EXPECTED_DIGNITIES[planet][index], (
                planet, varga, "dignity",
                row["dignity"], EXPECTED_DIGNITIES[planet][index],
            )
            assert row["virupas"] == EXPECTED_VIRUPAS[planet][index], (
                planet, varga, "virupas",
                row["virupas"], EXPECTED_VIRUPAS[planet][index],
            )

            actual_total += row["virupas"]

        assert actual_total == EXPECTED_TOTALS[planet]
        assert (
            planet_result["bala"]["total_virupas"]
            == EXPECTED_TOTALS[planet]
        )
