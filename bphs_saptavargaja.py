"""
BPHS Chapter 27.2-4: Saptavargaja Bala component.

Input is the output of app.build_vargas().
This module calculates only Saptavargaja Bala.
It does not calculate or certify complete Shadbala.

Sign indexes: Aries=0 ... Pisces=11.
"""

import math

from bphs_relationships import (
    PLANETS,
    SIGN_LORDS,
    resolve_bphs_relationships,
)
from shadbala_bphs import saptavargaja_bala


VARGA_DIVISIONS = {
    "rasi": 1,
    "hora": 2,
    "drekkana": 3,
    "saptamsa": 7,
    "navamsa": 9,
    "dwadasamsa": 12,
    "trimsamsa": 30,
}

VARGA_KEYS = tuple(VARGA_DIVISIONS)

OWN_SIGNS = {
    "Sun": (4,),
    "Moon": (3,),
    "Mars": (0, 7),
    "Mercury": (2, 5),
    "Jupiter": (8, 11),
    "Venus": (1, 6),
    "Saturn": (9, 10),
}

# BPHS Chapter 3.51-54.
# Ranges are lower-inclusive and upper-exclusive.
MOOLATRIKONA_RANGES = {
    "Sun": (4, 0.0, 20.0),
    "Moon": (1, 4.0, 30.0),
    "Mars": (0, 0.0, 12.0),
    "Mercury": (5, 16.0, 20.0),
    "Jupiter": (8, 0.0, 10.0),
    "Venus": (6, 0.0, 15.0),
    "Saturn": (10, 0.0, 20.0),
}

RELATIONSHIP_TO_DIGNITY = {
    "extreme_friend": "extreme_friend",
    "friend": "friend",
    "neutral": "neutral",
    "enemy": "enemy",
    "extreme_enemy": "extreme_enemy",
}

STATUS = "SAPTAVARGAJA_COMPONENT_ONLY_NOT_FULL_SHADBALA"


def _validate_chart(varga_charts):
    if not isinstance(varga_charts, dict):
        raise ValueError("varga_charts must be a dictionary")

    required_chart_names = {
        f"D{division}" for division in VARGA_DIVISIONS.values()
    }

    missing_charts = sorted(required_chart_names - set(varga_charts))
    if missing_charts:
        raise ValueError(
            f"Missing required varga charts: {missing_charts}"
        )

    for division in VARGA_DIVISIONS.values():
        chart_name = f"D{division}"
        chart = varga_charts[chart_name]

        if not isinstance(chart, dict):
            raise ValueError(f"{chart_name} must be a dictionary")

        for planet in PLANETS:
            if planet not in chart:
                raise ValueError(
                    f"{chart_name} missing classical planet: {planet}"
                )

            placement = chart[planet]
            if not isinstance(placement, dict):
                raise ValueError(
                    f"{chart_name}.{planet} placement must be a dictionary"
                )

            sign = placement.get("sign_index")
            degree = placement.get("degree_in_sign")

            if (
                isinstance(sign, bool)
                or not isinstance(sign, int)
                or not 0 <= sign <= 11
            ):
                raise ValueError(
                    f"{chart_name}.{planet} has invalid sign_index"
                )

            if (
                isinstance(degree, bool)
                or not isinstance(degree, (int, float))
                or not math.isfinite(degree)
                or not 0 <= degree < 30
            ):
                raise ValueError(
                    f"{chart_name}.{planet} has invalid degree_in_sign"
                )

            # Optional exact natal degree; legacy fixtures remain supported.
            if chart_name == "D1" and "source_degree_in_sign_exact" in placement:
                exact_degree = placement["source_degree_in_sign_exact"]
                if (
                    isinstance(exact_degree, bool)
                    or not isinstance(exact_degree, (int, float))
                    or not math.isfinite(exact_degree)
                    or not 0 <= exact_degree < 30
                ):
                    raise ValueError(
                        f"{chart_name}.{planet} has invalid "
                        "source_degree_in_sign_exact"
                    )


def _is_moolatrikona(planet, sign_index, degree_in_sign):
    moola_sign, lower, upper = MOOLATRIKONA_RANGES[planet]

    return (
        sign_index == moola_sign
        and lower <= degree_in_sign < upper
    )


def _classify_dignity(
    planet,
    sign_index,
    degree_in_sign,
    compound_relationships,
    division,
):
    # D1 uses the actual natal longitude and BPHS Ch.3
    # Moolatrikona degree boundaries.
    if division == 1:
        if _is_moolatrikona(
            planet, sign_index, degree_in_sign
        ):
            return "moolatrikona"

    # In divisional charts, classify the occupied sign itself.
    # Do not apply D30's remapped degree as a natal zodiac degree.
    elif sign_index == MOOLATRIKONA_RANGES[planet][0]:
        return "moolatrikona"

    # Own-sign dignity applies outside the applicable
    # Moolatrikona condition.
    if sign_index in OWN_SIGNS[planet]:
        return "own"

    sign_lord = SIGN_LORDS[sign_index]

    # A planet cannot be its own friend/enemy.
    if sign_lord == planet:
        return "own"

    relationship = compound_relationships[planet].get(sign_lord)

    if relationship not in RELATIONSHIP_TO_DIGNITY:
        raise ValueError(
            f"Unresolved compound relationship: "
            f"{planet} -> {sign_lord}"
        )

    return RELATIONSHIP_TO_DIGNITY[relationship]


def calculate_saptavargaja(varga_charts):
    """
    Calculate Saptavargaja Bala from build_vargas() output.

    Natural and temporary relationships are resolved from D1.
    The D1 compound relationship to each divisional sign lord
    determines friend/neutral/enemy dignity in that varga.

    D1 uses natal Moolatrikona degree boundaries. Divisional
    charts use the occupied Moolatrikona sign without applying
    natal degree bands to transformed divisional degrees.

    This divisional-chart classification is a provisional
    implementation policy, not an independently verified
    interpretation of BPHS. The manual 49-value benchmark
    validates calculations under the declared AllVargas policy;
    it does not resolve the divisional Moolatrikona source question.
    """
    _validate_chart(varga_charts)

    d1_signs = {
        planet: varga_charts["D1"][planet]["sign_index"]
        for planet in PLANETS
    }

    relationship_matrix = resolve_bphs_relationships(d1_signs)

    compound_relationships = {
        planet: relationship_matrix[planet]["compound"]
        for planet in PLANETS
    }

    results = {}

    for planet in PLANETS:
        dignity_by_varga = {}
        per_varga = {}

        for varga_name, division in VARGA_DIVISIONS.items():
            chart_name = f"D{division}"
            placement = varga_charts[chart_name][planet]

            sign_index = placement["sign_index"]
            if division == 1:
                degree = float(
                    placement.get(
                        "source_degree_in_sign_exact",
                        placement["degree_in_sign"],
                    )
                )
            else:
                degree = float(placement["degree_in_sign"])
            sign_lord = SIGN_LORDS[sign_index]

            dignity = _classify_dignity(
                planet,
                sign_index,
                degree,
                compound_relationships,
                division,
            )

            dignity_by_varga[varga_name] = dignity

            per_varga[varga_name] = {
                "division": division,
                "sign_index": sign_index,
                "degree_in_sign": degree,
                "sign_lord": sign_lord,
                "relationship_to_sign_lord": (
                    "own"
                    if sign_lord == planet
                    else compound_relationships[planet][sign_lord]
                ),
                "dignity": dignity,
            }

        bala = saptavargaja_bala(
            planet,
            dignity_by_varga,
        )

        for varga_name in VARGA_KEYS:
            per_varga[varga_name]["virupas"] = {
                "moolatrikona": 45,
                "own": 30,
                "extreme_friend": 20,
                "friend": 15,
                "neutral": 10,
                "enemy": 4,
                "extreme_enemy": 2,
            }[dignity_by_varga[varga_name]]

        results[planet] = {
            "status": STATUS,
            "dignity_by_varga": dignity_by_varga,
            "per_varga": per_varga,
            "bala": bala,
        }

    return {
        "status": STATUS,
        "source": "BPHS Chapter 27.2-4",
        "relationship_source": "BPHS Chapter 3.51-58",
        "vargas": list(VARGA_KEYS),
        "planets": results,
        "limitations": [
            "This is Saptavargaja Bala only, not complete Shadbala.",
            "D1 compound relationships are used for divisional sign lords.",
            "D1 uses natal Moolatrikona degree bands; divisional charts use sign placement.",
            "A manual 49-value Saptavargaja benchmark passes under the declared AllVargas policy; divisional Moolatrikona interpretation remains unresolved.",
        ],
    }
