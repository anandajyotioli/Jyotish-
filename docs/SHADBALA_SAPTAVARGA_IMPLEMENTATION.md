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
  - Moon: Taurus 4-30 degrees
  - Mars: Aries 0-12 degrees
  - Mercury: Virgo 16-20 degrees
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

The D1 compound-relationship convention used for divisional sign
lords has direct support in Santhanam's explanatory Notes to
BPHS Volume I, Chapter 27, printed page 265 (Ranjan Publications,
1984). The Notes state that compound relationships are to be
considered in the Rasi chart only, not in the concerned divisional
chart, before finding Saptavargaja strength for each division.

This is translator/editor commentary evidence. It does not mean
that Sanskrit verses 3.55-58 or 27.2-4 explicitly state this
divisional-chart application. Preserve that distinction.

The D1 degree-based and divisional sign-only Moolatrikona
classification remains a provisional implementation policy.
Tests verify implementation consistency, not the correctness of
this divisional-chart interpretation.

The manual 49-value Saptavargaja benchmark has been completed
under the declared AllVargas policy. It checks the implementation
against a separately reconstructed reference, but does not resolve
the source ambiguity around divisional Moolatrikona classification.
Resolve that policy explicitly before full Shadbala integration.

## Safety boundary

- No Rahu or Ketu Saptavargaja score is calculated.
- No unsupported missing value is silently replaced.
- This module does not calculate Drik Bala or total Shadbala.
- No `/api/shadbala` route is added.
- The manual Saptavargaja benchmark covering all 49 per-varga values (7 planets x 7 vargas) and seven totals is recorded in `docs/SAPTAVARGAJA_BENCHMARK_RESEARCH.md`; it passes under the declared AllVargas policy. Divisional Moolatrikona remains unresolved. The separate 42-value full-Shadbala comparison is still pending.
- Full-engine status remains CORE_SUBCOMPONENTS_ONLY_NOT_ACCEPTED_ENGINE.

## Verification required next

### Scope and benchmark size

This verification concerns BPHS Saptavargaja Bala only:
seven classical planets across seven BPHS vargas.

This focused benchmark does not replace the separate D1-D30
varga-placement validation requirement. Record that broader
placement validation as a separate work item; do not imply that
the seven Saptavarga divisions certify every division through D30.

- Planets: Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn.
- Vargas: D1/Rasi, D2/Hora, D3/Drekkana, D7/Saptamsa,
  D9/Navamsa, D12/Dwadasamsa and D30/Trimsamsa.
- Required detailed comparison: 7 planets x 7 vargas = 49
  per-varga dignity and Virupa values.
- Also compare the seven per-planet aggregate totals as a
  secondary arithmetic check.

This 49-value Saptavargaja benchmark is distinct from the
42-value full-Shadbala comparison (7 planets x 6 Bala components).
Neither comparison substitutes for the other.

### A. Required benchmark inputs

Each complete reference chart must preserve:

1. Chart identity and provenance:
   - stable fixture/chart identifier;
   - source publication or independent software name and version;
   - source edition, page/table or calculation profile;
   - calculation settings and any stated conventions.

2. Planetary input:
   - all seven classical planets;
   - unrounded D1 sidereal longitude and degree for each planet;
   - ayanamsa and ephemeris settings where astronomical positions
     are used to derive the placements.

3. Varga placements:
   - independently established occupied sign for every planet
     in D1, D2, D3, D7, D9, D12 and D30;
   - sufficient source precision to reproduce and inspect
     sign-boundary cases;
   - no Rahu or Ketu score in this seven-planet benchmark.

4. Relationship and dignity evidence:
   - D1 natural relationship;
   - D1 temporary relationship;
   - resulting compound relationship, with its rule/source;
   - occupied sign and sign lord for each of the 49 entries;
   - Moolatrikona/own/friendship classification and the rule
     used to reach it.

5. Expected outputs:
   - one independently documented expected dignity per planet
     per varga;
   - one expected Virupa value for each of the 49 entries;
   - seven independently calculated aggregate totals.

A reference containing only final totals, rounded chart positions,
or seven aggregate values is insufficient for detailed acceptance.

### B. Independent reference acceptance

Acceptable evidence must be independent of this repository's
Saptavargaja implementation.

Preferred evidence:

1. A complete published BPHS worked example with enough inputs
   and outputs to reconstruct all 49 per-varga values; or
2. A separately implemented BPHS calculator whose version,
   settings, formula tables and per-varga outputs can be inspected; or
3. A documented manual calculation independently performed
   from the selected BPHS source and its stated conventions.

A complete published BPHS worked example is preferred when one
actually provides sufficient inputs and intermediate results.
Do not assume such a complete 49-entry example exists. If none
can be established, use a documented independent manual
calculation or inspectable independent implementation.

A complete chart is the core numerical benchmark. Add separate
coverage fixtures where needed to exercise dignity categories,
Moolatrikona degree boundaries, sign boundaries and relationship
categories not represented in that chart. Label these as
COVERAGE_FIXTURES, not as additional independent chart references,
unless their inputs and expected results have independent provenance.

For every reference, record the exact edition/software version,
page or calculation method, input chart and any interpretation
or rounding convention.

Do not treat this project's own output, a copied output from
another script using the same implementation, or an unexplained
aggregate total as an independent reference.

Keep original Sanskrit verses distinct from translator/editor
commentary. In particular, a commentary-based convention must
not be described as an explicit Sanskrit rule unless the verse
itself supports that reading.

### B.1. PyJHora comparative implementation record

An inspectable third-party implementation was examined as a
comparative software reference. It is not accepted as an independent
BPHS numerical benchmark.

Source provenance:
- Package: PyJHora, version 5.0.8.5.
- Project URL: https://github.com/naturalstupid/pyjhora
- Retrieved source archive:
  `pyjhora-5.0.8.5.tar.gz`.
- SHA256:
  `79bcfd6e9e1dfdf34e080fd64e0098bcb802ea746fd18dfaadc2a5386553bfe5`.
- Inspected source files:
  `src/jhora/const.py`,
  `src/jhora/horoscope/chart/charts.py`,
  `src/jhora/horoscope/chart/strength.py`,
  and related chart/relationship helpers.
- This was source inspection; the package was not installed or
  executed as an independent benchmark.

Public Shadbala call path observed in the inspected source:

1. `shad_bala(jd, place)` calls `_sthana_bala(jd, place)`.
2. `_sthana_bala` calls `_sapthavargaja_bala1(jd, place)`.
3. `_sapthavargaja_bala1` obtains the D1 chart and derives compound
   relationships using
   `house._get_compound_relationships_of_planets(h_to_p)`.
4. It evaluates the seven factors listed in
   `const.sapthavargaja_factors`:
   `[1, 2, 3, 7, 9, 12, 30]`.
5. It uses `_sapthavargaja_bala_2` for the per-varga scores and
   rounds the per-planet aggregate to two decimal places.

The chart methods used by this public Shadbala path are:

| Varga | Method used |
|---|---|
| D1 | Rasi chart; no divisional transformation |
| D2 | Explicit method 2: `TRADITIONA_PARASARA_WITH_Le_Cn_ONLY` |
| D3 | Function default: `PARASARA_UMA_SHAMBU` |
| D7 | Function default: `PARASARA_EVEN_START_7TH_GO_FORWARD` |
| D9 | Function default: `PARASARA_TRADITIONAL` |
| D12 | Function default: `TRADITIONAL_PARASARA` |
| D30 | Function default: `TRADITIONAL_PARASARA` |

The D2 method is explicitly passed as method 2 by the Shadbala
routine. It is not the general D2 default
`PARASARA_UMA_SHAMBU_VARIATION`. For D3, D7, D9, D12 and D30,
the Shadbala routine passes no explicit method, so the corresponding
function defaults apply.

Observed scoring weights differ from the BPHS Chapter 27.2–4
weights recorded in this document:

| Dignity | BPHS source weights | PyJHora public Shadbala path |
|---|---:|---:|
| Moolatrikona | 45 | 45 |
| Own sign | 30 | 30 |
| Extreme friend | 20 | 22.5 |
| Friend | 15 | 15 |
| Neutral | 10 | 7.5 |
| Enemy | 4 | 3.75 |
| Extreme enemy | 2 | 1.875 |

This is a documented implementation difference, not by itself proof
that either implementation is erroneous. Do not rescale, normalize
or silently substitute one table for the other.

The inspected public Shadbala path uses D1 compound relationships
for divisional sign lords, constructing them from natural and
temporary relationship data. This is a software implementation
observation, not primary-source evidence.

Separately, Santhanam's Notes to BPHS Volume I, Chapter 27,
printed page 265 (Ranjan Publications, 1984), support considering
compound relationships in the Rasi chart only, not in the
concerned divisional chart. This is translator/editor commentary
evidence, not an explicit Sanskrit-verse statement.

The source also contains a separate `_sapthavargaja_bala` path using
`_sapthavargaja_bala_1`; the public Shadbala path described above
uses `_sapthavargaja_bala1` and `_sapthavargaja_bala_2`. These
paths must not be conflated.

Acceptance boundary:
- PyJHora is useful for identifying an independently written
  implementation, chart-method choices and possible comparison cases.
- Its observed scoring weights differ from the BPHS weights.
- Therefore, agreement with PyJHora cannot certify BPHS scores.
- Any future numerical comparison must preserve the exact package
  version, source hash, call path, chart methods and scoring table.
- Do not use PyJHora outputs as expected BPHS values unless the
  relevant source-policy differences have first been resolved and
  independently justified.

### C. Source-supported convention and unresolved policy

#### C.1. D1 compound relationships for divisional sign lords

The implementation uses D1 compound relationships when
classifying the relationship to each occupied divisional sign
lord. This convention is supported by Santhanam's Notes to
BPHS Volume I, Chapter 27, printed page 265 (Ranjan Publications,
1984).

The commentary says that compound relationships are to be seen
in the Rasi chart only, not in the concerned divisional chart.
This is translator/editor commentary evidence. It must not be
misrepresented as an explicit Sanskrit-verse instruction.

#### C.2. Divisional Moolatrikona classification — UNRESOLVED

D1 uses natal Moolatrikona degree bands, while divisional charts
currently use occupied-sign Moolatrikona classification without
transforming the natal degree bands. The divisional-chart
treatment remains UNRESOLVED unless a primary-source passage
establishes the convention.

Preserve the supporting source passage and competing readings
for this unresolved policy. Clearly identify whether evidence
comes from a Sanskrit verse, translation or commentary.

A benchmark cannot certify a policy merely by using the same
policy to generate its expected values. If the independent
reference follows a different convention, record the difference
and resolve the source question before accepting the result.

### D. Comparison procedure

For each reference chart:

1. Validate the seven planets and seven required varga placements.
2. Compare all 49 occupied-sign placements against the independent
   placement record.
3. Compare the sign lord and relationship evidence for every entry.
4. Compare all 49 dignity classifications.
5. Compare all 49 per-varga Virupa values.
6. Independently sum the seven per-planet totals and compare them
   with the reference totals.
7. Preserve a machine-readable result showing expected value,
   actual value, match status and evidence for every entry.

Because the BPHS dignity weights are discrete integer Virupas,
the acceptance comparison for each per-varga score is exact:
no tolerance may be used to conceal a differing score.

If a reference publishes rounded astronomical positions, document
its precision and resolve placement-boundary effects separately.
Do not silently round input longitudes to force a match.

### E. Pass/fail criteria

A complete benchmark chart passes only when:

- all 49 required placements match the independent placement data;
- all 49 dignity classifications match the accepted rule profile;
- all 49 Virupa values match exactly;
- all seven aggregate totals match the sum of their seven
  per-varga values and the independent reference;
- every source, convention and rounding difference is explained;
- no unresolved mismatch is hidden or waived.

A single unexplained mismatch means NOT ACCEPTED.

Use separate statuses for:
- PLACEMENT_VALIDATION;
- SOURCE_POLICY_VALIDATION;
- PER_VARGA_SCORE_VALIDATION;
- AGGREGATE_TOTAL_VALIDATION.

Passing internal unit tests or Swiss Ephemeris integration tests
does not count as independent BPHS benchmark validation.

### F. Work order before API integration

1. Collect and inspect a complete independent seven-planet,
   seven-varga reference chart.
2. Verify the source and calculation conventions for all 49 entries.
3. Resolve or explicitly isolate the unresolved divisional
   Moolatrikona policy. The D1 compound-relationship convention
   has Santhanam commentary support; independently benchmark its
   implementation rather than treating source support as
   numerical validation.
4. Build a versioned machine-readable 49-entry reference fixture
   with provenance and intermediate evidence.
5. Add an independent comparison tool that does not generate
   expected values from the production implementation.
6. Run the comparison, investigate every mismatch and retain
   the complete report.
7. Only after acceptance may Saptavargaja be considered
   independently benchmark-validated.

Until these requirements pass, keep the current provisional
status. Do not claim full Shadbala validation, add a Shadbala API,
or expose unverified strength values.

### G. Manual BPHS 49-entry reference fixture

A synthetic seven-planet longitude fixture and a manually
reconstructed BPHS reference have been added in
`tests/test_bphs_saptavargaja_reference_benchmark.py`.

The fixture compares, for all seven planets and all seven BPHS
vargas:

- occupied sign index;
- sign lord;
- D1 compound relationship to that sign lord;
- dignity classification;
- exact integer Virupa value;
- seven per-planet aggregate totals.

The reference uses the BPHS Chapter 6 D30 odd/even Trimsamsa
table and the BPHS Chapter 27.2–4 weights. It does not adopt
Sripatipaddhati's fractional-Rupa scale.

The D1 compound-relationship convention is supported by
Santhanam's explanatory Notes to BPHS Volume I, Chapter 27,
printed page 265. Divisional Moolatrikona sign-only treatment
remains provisional and must not be described as source-resolved.

Vedaksha v9.1.1 is retained only as a software comparator.
Its hand-worked test chart uses a different D30 mapping for
even signs; its Moon total therefore differs from the BPHS
Chapter 6 reconstruction. It is not accepted as a complete
BPHS 49-entry reference.

The fixture deliberately avoids the Moon Taurus and Mercury
Virgo Moolatrikona boundary intervals. Those source-boundary
questions remain separate from this 49-entry score comparison.

Acceptance status:
`MANUAL_REFERENCE_FIXTURE_ADDED_PENDING_TEST_EXECUTION`.

A passing test validates the repository's 49 score calculations
and seven sums for this fixture under the declared policy only.
It does not resolve the Moolatrikona policy or certify complete
Shadbala.
