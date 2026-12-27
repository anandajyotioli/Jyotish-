"""BPHS Vol. I, Ch. 26 quantitative graha-drishti utilities.

This module intentionally keeps (a) sign-count aspect fractions and (b)
longitude/speculum Drishti values separate. Values are Virupas (0..60).
Source transcription: R. Santhanam, BPHS Vol. I, Ch.26, pp.254-258.
"""
from __future__ import annotations

CLASSICAL_GRAHAS = (
    "Sun", "Moon", "Mars", "Mercury",
    "Jupiter", "Venus", "Saturn",
)

SPECIAL_ASPECTS = {
    "Mars": {4: 1.0, 8: 1.0},
    "Jupiter": {5: 1.0, 9: 1.0},
    "Saturn": {3: 1.0, 10: 1.0},
}


def _validate_longitude(value: float, name: str) -> float:
    value = float(value)
    if not 0.0 <= value < 360.0:
        raise ValueError(f"{name} must be in [0, 360)")
    return value


def sign_aspect_fraction(planet: str, counted_signs: int) -> float:
    """BPHS Ch.26 aspect fraction for the seven classical grahas."""
    if planet not in CLASSICAL_GRAHAS:
        raise ValueError(
            "BPHS Ch.26 aspect fraction is restricted to seven classical grahas"
        )
    if isinstance(counted_signs, bool):
        raise ValueError("counted_signs must be an integer from 1 to 12")
    try:
        n = int(counted_signs)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError("counted_signs must be an integer from 1 to 12") from exc
    if n != counted_signs or not 1 <= n <= 12:
        raise ValueError("counted_signs must be an integer from 1 to 12")
    if n == 7:
        return 1.0
    if n in SPECIAL_ASPECTS.get(planet, {}):
        return 1.0
    return {3: 0.25, 10: 0.25, 5: 0.5, 9: 0.5, 4: 0.75, 8: 0.75}.get(n, 0.0)


def drishti_angle(aspector_longitude: float, aspected_longitude: float) -> float:
    """Return BPHS directed difference (aspector minus aspected), degrees."""
    a = _validate_longitude(aspector_longitude, "aspector_longitude")
    b = _validate_longitude(aspected_longitude, "aspected_longitude")
    return (a - b) % 360.0


def _base_speculum(angle: float) -> float:
    """Piecewise Ch.26 speculum mapping from directed angle to Virupas."""
    if 30.0 <= angle < 60.0:
        return (angle - 30.0) / 2.0
    if 60.0 <= angle < 90.0:
        return angle - 45.0
    if 90.0 <= angle < 120.0:
        return (120.0 - angle) / 2.0 + 30.0
    if 120.0 <= angle < 150.0:
        return 150.0 - angle
    if 150.0 <= angle <= 180.0:
        return (angle - 150.0) * 2.0
    if 180.0 < angle < 300.0:
        return (300.0 - angle) / 2.0
    return 0.0


def quantitative_drishti(planet: str, aspector_longitude: float,
                          aspected_longitude: float) -> dict:
    """Return BPHS Ch.26 speculum result, with named-planet increments.

    The chapter's Sanskrit/English rules and its tabular speculum are
    convention-sensitive at boundaries; callers should retain raw angle and
    increment separately. No Drik Bala aggregation is performed here.
    """
    angle = drishti_angle(aspector_longitude, aspected_longitude)
    value = _base_speculum(angle)
    increment = 0.0
    if planet == "Mars" and (90.0 <= angle < 120.0 or 210.0 <= angle < 250.0):
        increment = 15.0
    elif planet == "Jupiter" and (120.0 <= angle < 150.0 or 240.0 <= angle < 270.0):
        increment = 30.0
    elif planet == "Saturn" and (60.0 <= angle < 90.0 or 270.0 <= angle < 300.0):
        increment = 45.0
    return {
        "planet": planet,
        "drishti_angle_degrees": angle,
        "base_virupas": value,
        "special_increment_virupas": increment,
        "drishti_virupas": min(60.0, value + increment),
        "source": "BPHS Vol I, Ch 26, pp. 254-258",
        "drik_bala_aggregation": "not_calculated",
        "validation_status": "experimental_only_not_reference_validated",
        "warning": (
            "BPHS pp.254-258 prose and computerized speculum require a full "
            "table-level transcription and boundary verification before production use."
        ),
    }
