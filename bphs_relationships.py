"""
BPHS Chapter 3, verses 55-58:
Natural, temporary and compound planetary relationships.

This module calculates relationships only.
It does not claim to calculate complete Shadbala or Saptavargaja dignity.
All sign indexes are zero-based:
Aries=0, Taurus=1, ..., Pisces=11.
"""

PLANETS = (
    "Sun",
    "Moon",
    "Mars",
    "Mercury",
    "Jupiter",
    "Venus",
    "Saturn",
)

# BPHS Chapter 3: each planet's Moolatrikona sign.
MOOLATRIKONA_SIGNS = {
    "Sun": 4,       # Leo
    "Moon": 1,      # Taurus
    "Mars": 0,      # Aries
    "Mercury": 5,   # Virgo
    "Jupiter": 8,   # Sagittarius
    "Venus": 6,     # Libra
    "Saturn": 10,   # Aquarius
}

# Exaltation signs of the seven classical planets.
EXALTATION_SIGNS = {
    "Sun": 0,
    "Moon": 1,
    "Mars": 9,
    "Mercury": 5,
    "Jupiter": 3,
    "Venus": 11,
    "Saturn": 6,
}

SIGN_LORDS = (
    "Mars",       # Aries
    "Venus",      # Taurus
    "Mercury",    # Gemini
    "Moon",       # Cancer
    "Sun",        # Leo
    "Mercury",    # Virgo
    "Venus",      # Libra
    "Mars",       # Scorpio
    "Jupiter",    # Sagittarius
    "Saturn",     # Capricorn
    "Saturn",     # Aquarius
    "Jupiter",    # Pisces
)

# BPHS 3.55:
# Natural friends: 2, 4, 5, 8, 9, 12 from Moolatrikona,
# plus the lord of the exaltation sign.
# Natural enemies: 3, 6, 7, 10, 11 from Moolatrikona.
# If a planet qualifies as both, the relationship is neutral.
NATURAL_FRIEND_HOUSES = (2, 4, 5, 8, 9, 12)
NATURAL_ENEMY_HOUSES = (3, 6, 7, 10, 11)

# BPHS 3.56: temporary friends occupy these relative houses.
TEMPORARY_FRIEND_HOUSES = (2, 3, 4, 10, 11, 12)


def _validate_planet(planet):
    if planet not in PLANETS:
        raise ValueError(f"Unsupported classical planet: {planet}")


def _validate_sign(sign_index):
    if (
        isinstance(sign_index, bool)
        or not isinstance(sign_index, int)
        or not 0 <= sign_index <= 11
    ):
        raise ValueError("sign_index must be an integer from 0 to 11")


def _lords_from_houses(base_sign, houses):
    return {
        SIGN_LORDS[(base_sign + house - 1) % 12]
        for house in houses
    }


def natural_relationship(planet, other_planet):
    """Return friend, neutral or enemy under BPHS 3.55."""
    _validate_planet(planet)
    _validate_planet(other_planet)

    if planet == other_planet:
        raise ValueError("A planet cannot be compared with itself")

    base_sign = MOOLATRIKONA_SIGNS[planet]

    friends = _lords_from_houses(
        base_sign, NATURAL_FRIEND_HOUSES
    )
    friends.add(SIGN_LORDS[EXALTATION_SIGNS[planet]])

    enemies = _lords_from_houses(
        base_sign, NATURAL_ENEMY_HOUSES
    )

    is_friend = other_planet in friends
    is_enemy = other_planet in enemies

    if is_friend and is_enemy:
        return "neutral"
    if is_friend:
        return "friend"
    if is_enemy:
        return "enemy"

    # The seven classical planets are expected to be classified
    # by the BPHS house-lord rule. Fail closed if data changes.
    raise ValueError(
        f"Natural relationship could not be resolved: "
        f"{planet} -> {other_planet}"
    )


def temporary_relationship(planet_sign, other_planet_sign):
    """Return temporary friend or enemy under BPHS 3.56."""
    _validate_sign(planet_sign)
    _validate_sign(other_planet_sign)

    relative_house = (
        (other_planet_sign - planet_sign) % 12
    ) + 1

    if relative_house in TEMPORARY_FRIEND_HOUSES:
        return "friend"

    return "enemy"


def compound_relationship(natural, temporary):
    """Combine natural and temporary relationships under BPHS 3.57-58."""
    allowed = {"friend", "neutral", "enemy"}

    if natural not in allowed or temporary not in allowed:
        raise ValueError("Invalid natural or temporary relationship")

    if natural == "friend" and temporary == "friend":
        return "extreme_friend"

    if natural == "enemy" and temporary == "enemy":
        return "extreme_enemy"

    if natural == "neutral" and temporary == "neutral":
        return "neutral"

    if {natural, temporary} == {"friend", "enemy"}:
        return "neutral"

    if "friend" in (natural, temporary):
        return "friend"

    return "enemy"


def resolve_bphs_relationships(signs_by_planet):
    """
    Resolve the relationship matrix for one chart/divisional chart.

    Input:
        {
            "Sun": 0,
            "Moon": 1,
            ...
            "Saturn": 10
        }

    Output contains natural, temporary and compound relationships.
    This function does not assign Saptavargaja dignity points.
    """
    if not isinstance(signs_by_planet, dict):
        raise ValueError("signs_by_planet must be a dictionary")

    if set(signs_by_planet) != set(PLANETS):
        missing = sorted(set(PLANETS) - set(signs_by_planet))
        extra = sorted(set(signs_by_planet) - set(PLANETS))
        raise ValueError(
            f"Expected exactly seven classical planets; "
            f"missing={missing}, extra={extra}"
        )

    for sign in signs_by_planet.values():
        _validate_sign(sign)

    result = {}

    for planet in PLANETS:
        natural = {}
        temporary = {}
        compound = {}

        for other in PLANETS:
            if other == planet:
                continue

            natural_value = natural_relationship(planet, other)
            temporary_value = temporary_relationship(
                signs_by_planet[planet],
                signs_by_planet[other],
            )

            natural[other] = natural_value
            temporary[other] = temporary_value
            compound[other] = compound_relationship(
                natural_value,
                temporary_value,
            )

        result[planet] = {
            "natural": natural,
            "temporary": temporary,
            "compound": compound,
        }

    return result
