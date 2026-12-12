"""BPHS Graha Yuddha eligibility and winner assessment.

Eligibility/winner: BPHS Vol. II, Ch.79, v.9 (five tara grahas, within 1°;
Venus wins if involved, otherwise northern ecliptic latitude wins).
Strength transfer: BPHS Vol. I, Ch.27, v.20. No transfer is made here because
validated Shadbala totals are a prerequisite.
"""
from __future__ import annotations

PARTICIPANTS = {"Mars", "Mercury", "Jupiter", "Venus", "Saturn"}


def angular_separation(a: float, b: float) -> float:
    a, b = float(a), float(b)
    if not (0 <= a < 360 and 0 <= b < 360):
        raise ValueError("longitudes must be in [0, 360)")
    return abs((a - b + 180.0) % 360.0 - 180.0)


def assess_graha_yuddha(planet_a: str, longitude_a: float, latitude_a: float,
                         planet_b: str, longitude_b: float, latitude_b: float) -> dict:
    """Assess a pair; refuses to infer a victor without astronomical latitude."""
    separation = angular_separation(longitude_a, longitude_b)
    result = {
        "planet_a": planet_a, "planet_b": planet_b,
        "longitude_separation_degrees": separation,
        "eligible_pair": planet_a in PARTICIPANTS and planet_b in PARTICIPANTS and planet_a != planet_b,
        "war": False, "winner": None, "loser": None,
        "winner_rule": None, "strength_transfer": "not_calculated_shadbala_required",
    }
    if not result["eligible_pair"] or separation > 1.0:
        result["status"] = "no_war"
        return result
    result["war"] = True
    if planet_a == "Venus" or planet_b == "Venus":
        winner, loser = (planet_a, planet_b) if planet_a == "Venus" else (planet_b, planet_a)
        rule = "BPHS Vol II Ch79 v9: Venus prevails"
    else:
        if latitude_a is None or latitude_b is None:
            result["status"] = "war_winner_unresolved_missing_latitude"
            return result
        la, lb = float(latitude_a), float(latitude_b)
        if la == lb:
            result["status"] = "war_winner_unresolved_equal_latitude"
            return result
        winner, loser = (planet_a, planet_b) if la > lb else (planet_b, planet_a)
        rule = "BPHS Vol II Ch79 v9: greater north ecliptic latitude"
    result.update({"winner": winner, "loser": loser, "winner_rule": rule, "status": "war_winner_identified"})
    return result


def apply_shadbala_war_transfer(winner_total: float, loser_total: float) -> tuple[float, float]:
    """BPHS Ch.27 v.20: transfer absolute pre-war Shadbala difference."""
    winner_total, loser_total = float(winner_total), float(loser_total)
    if winner_total < 0 or loser_total < 0:
        raise ValueError("Shadbala totals must be non-negative")
    difference = abs(winner_total - loser_total)
    return winner_total + difference, loser_total - difference
