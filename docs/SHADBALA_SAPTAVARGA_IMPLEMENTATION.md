# BPHS Saptavargaja Bala Implementation

## Scope

This implementation calculates the Saptavargaja Bala component only.
It does not certify a complete Shadbala engine and does not create an API route.

## Primary textual basis

- BPHS Chapter 27, verses 2-4:
  - Moolatrikona: 45 Virupas
  - Own sign: 30 Virupas
  - Extreme friend: 20 Virupas
  - Friend: 15 Virupas
  - Neutral: 10 Virupas
  - Enemy: 4 Virupas
  - Extreme enemy: 2 Virupas
  - Seven divisions: Rasi, Hora, Drekkana, Saptamsa,
    Navamsa, Dwadasamsa and Trimsamsa.
- BPHS Chapter 3, verses 51-54:
  - Sun: Leo 0-20 degrees
  - Moon: Taurus 3-30 degrees
  - Mars: Aries 0-12 degrees
  - Mercury: Virgo 15-20 degrees
  - Jupiter: Sagittarius 0-10 degrees
  - Venus: Libra 0-15 degrees
  - Saturn: Aquarius 0-20 degrees
- BPHS Chapter 3, verses 55-58:
  natural, temporary and compound relationships.

## Implementation contract

Input is the dictionary returned by `app.build_vargas()`.
Only D1, D2, D3, D7, D9, D12 and D30 are read.
All seven classical planets must be present in every required chart.

Natural and temporary relationships are resolved from D1.
The resulting compound relationship between a planet and the
lord of its occupied divisional sign is used for the divisional
friend/neutral/enemy classification.

D1 uses the natal Moolatrikona degree boundaries from Chapter 3.
For D2, D3, D7, D9, D12 and D30, the occupied divisional sign is
checked against the planet's Moolatrikona sign. Transformed
divisional degrees are not treated as natal zodiac degrees.

BPHS Chapter 27's commentary in the Santhanam edition says the
compound relationship table is to be consulted from the Rasi chart,
not recalculated from each divisional chart. This implementation
therefore resolves compound relationships from D1.

These interpretation choices still require independent benchmark
validation before full Shadbala integration.

## Safety boundary

- No Rahu or Ketu Saptavargaja score is calculated.
- No unsupported missing value is silently replaced.
- This module does not calculate Drik Bala or total Shadbala.
- No `/api/shadbala` route is added.
- The independent 42-value BPHS reference comparison remains pending.
- Full-engine status remains CORE_SUBCOMPONENTS_ONLY_NOT_ACCEPTED_ENGINE.

## Verification required next

1. Validate D1-D30 placements against independent varga fixtures.
2. Compare all seven Saptavargaja component values against a
   reliable independent BPHS implementation/reference.
3. Resolve any disagreement before API integration.
