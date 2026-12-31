"""Regression test for the 49 published Sripatipaddhati varga placements.

Source:
Sripatipaddhati, V. Subrahmanya Sastri, 1937.
Sample longitudes: printed page 27.
Published placement table: printed page 29.

The expected signs are transcribed as one-based zodiac sign numbers.
Production varga_sign() returns zero-based sign indexes.
This test verifies placements only; it does not validate Shadbala scores
or establish a BPHS Shadbala scoring convention.
"""

import unittest
from fractions import Fraction

from app import varga_sign


PLANET_ORDER = (
    "Sun",
    "Moon",
    "Mars",
    "Mercury",
    "Jupiter",
    "Venus",
    "Saturn",
)

# (zero-based occupied sign, degrees, minutes, seconds)
SOURCE_LONGITUDES_DMS = {
    "Sun": (0, 17, 43, 30),
    "Moon": (9, 14, 29, 39),
    "Mars": (11, 27, 53, 9),
    "Mercury": (11, 24, 13, 44),
    "Jupiter": (8, 1, 25, 1),
    "Venus": (0, 14, 2, 56),
    "Saturn": (0, 27, 55, 41),
}

# Published one-based sign numbers, in PLANET_ORDER.
PUBLISHED_PLACEMENTS = {
    1:  (1, 10, 12, 12, 9, 1, 1),
    2:  (4, 4, 5, 5, 5, 5, 4),
    3:  (5, 2, 8, 8, 9, 5, 9),
    7:  (5, 7, 12, 11, 9, 4, 7),
    9:  (6, 2, 12, 11, 1, 5, 9),
    12: (8, 3, 11, 9, 9, 6, 12),
    30: (9, 12, 8, 10, 1, 9, 7),
}


def source_longitude_decimal(planet):
    sign, degree, minute, second = SOURCE_LONGITUDES_DMS[planet]
    within_sign = Fraction(
        degree * 3600 + minute * 60 + second,
        3600,
    )
    return float(Fraction(sign * 30) + within_sign)


class SripatipaddhatiVargaPlacementTests(unittest.TestCase):
    def test_all_49_published_placements(self):
        self.assertEqual(tuple(SOURCE_LONGITUDES_DMS), PLANET_ORDER)
        self.assertEqual(len(PUBLISHED_PLACEMENTS) * len(PLANET_ORDER), 49)

        for division, published_signs in PUBLISHED_PLACEMENTS.items():
            with self.subTest(division=division):
                actual_signs = tuple(
                    varga_sign(source_longitude_decimal(planet), division) + 1
                    for planet in PLANET_ORDER
                )
                self.assertEqual(actual_signs, published_signs)


if __name__ == "__main__":
    unittest.main()
