# BPHS Chapter 26 / Graha Yuddha Audit — 2026-12-12

## Source review

Primary edition: R. Santhanam, *Brihat Parasara Hora Sastra*, Vol. I, Ranjan Publications, 1984. Online PDF:
https://storage.yandexcloud.net/j108/library/hr6fkynz/Maharishi_Parashara_-_Brihat_Parasara_Hora_Sastra_%28Vol._1%29.pdf

Chapter 26, printed pp.254–258:
- All planets have full 7th aspect.
- Ordinary graded aspects: 3rd/10th = 1/4; 5th/9th = 1/2; 4th/8th = 3/4.
- Special aspects: Saturn 3rd/10th; Jupiter 5th/9th; Mars 4th/8th.
- The chapter gives longitude-based Drishti Kona and a computerized speculum, plus separate special adjustments for Saturn, Mars and Jupiter.
- Bhava aspect calculations use the bhava cusp as the target longitude.

Implementation boundary: ordinary sign-count fractions are encoded in `bphs_aspects.py`. The quantitative helper remains experimental. OCR review of the Santhanam printed pages 256–258 confirms several prose rules and simple angular increments, but does not resolve the longitude-direction instruction, overlapping special-rule conditions, or complete table-level validation. The helper must not be treated as a complete BPHS quantitative Drishti implementation or used to calculate production Drik Bala from chart longitudes. Drik Bala aggregation from chart-derived aspects remains unimplemented.

## Graha Yuddha source findings

BPHS Vol. I, Ch.27, v.20 (printed p.284) says the Shadbala difference is added to the victor and deducted from the defeated planet. It does not itself identify eligibility or the victor.

Santhanam's Vol. I notes to Ch.11, printed p.125, refer the reader to Vol. II, Ch.79. BPHS Vol. II, Ch.79, v.9 text available online states:
- Participants: Mars, Mercury, Jupiter, Venus and Saturn.
- War if they are together within one degree.
- Venus wins if involved, irrespective of north/south.
- Otherwise the northern planet wins over the southern planet.

Online Ch.79 text:
https://www.astroneemo.net/index.php/2016-08-07-05-21-50/2016-09-26-02-29-18/52-english/717-brihat-parasara-hora-sastra.html?showall=&start=76

`bphs_graha_yuddha.py` excludes Sun, Moon, Rahu and Ketu; applies <=1 degree longitude separation; applies Venus precedence; otherwise compares signed ecliptic latitude; and does not guess when latitude is missing/equal. Ch.27 strength transfer is a separate helper and is not integrated.

Edition/commentary caveat: Santhanam's commentary p.125 also records a lower-longitude winner convention and C.G. Rajan's latitude interpretation. The implementation follows explicit Ch.79 v.9 north/south rule. This divergence is documented rather than silently merged.

## Files added
- `bphs_aspects.py`
- `bphs_graha_yuddha.py`
- `tests/test_bphs_aspects.py`
- `tests/test_bphs_graha_yuddha.py`

## Tests
- Focused tests: 11 passed.
- Python compileall: passed.
- Full test collection blocked: Flask absent. Installing Flask, Flask-CORS, timezonefinder and sambat was attempted, but package index DNS/network access failed. No API regression claim is made.

## Not complete
- BPHS full Shadbala engine: not implemented.
- Sripati Shadbala engine: not implemented.
- Full BPHS quantitative Drik Bala and speculum table validation: pending.
- Shadbala-based Yuddha strength transfer integration: pending until validated Shadbala totals exist.
- 42/42 BPHS and 42/42 Sripati reference comparisons: not run.
- No API integration; `strength.py` unchanged.

## Quantitative Drishti OCR reconciliation

### Source and OCR scope

Primary source remains R. Santhanam, *Brihat Parasara Hora Sastra*,
Vol. I, Ranjan Publications, 1984, Chapter 26, printed pp.254–258.

The local scan was transcribed with `pdftotext` and checked using Tesseract
PSM 3, PSM 6 and PSM 11 on 300-dpi page images. The relevant PDF-page
mapping in this scan is:

- PDF p.254 = printed p.255.
- PDF p.255 = printed p.256.
- PDF p.256 = printed p.257.
- PDF p.257 = printed p.258.

This is OCR corroboration from one printed edition, not independent
manuscript or edition collation. OCR agreement does not resolve a
translation ambiguity in the underlying prose.

### Printed p.257: ordinary speculum rules

The three OCR modes consistently recover the six piecewise rules:

1. 30°–60°: `(angle - 30) / 2`.
2. Above 60° and below 90°: `(angle - 60) + 15`.
3. Above 90° and below 120°: `(120 - angle) / 2 + 30`.
4. 120°–150°: `150 - angle`.
5. 150°–180°: `(angle - 150) * 2`.
6. Above 180° and below 300°: `(300 - angle) / 2`.

The text says there is no aspectual value between 300° and 30°.
The current `_base_speculum()` formulas correspond to these six
expressions over their implemented intervals. In particular, Rule 2's
`angle - 45` implementation is algebraically identical to the printed
instruction to subtract 60 and add 15.

This formula correspondence does not independently validate every
endpoint convention or the full computerized table.

### Printed p.256: special detailed prose

The OCR modes consistently recover separate detailed instructions
for Saturn, Mars and Jupiter.

**Saturn (section 9–10):** the prose refers to the difference between
Saturn and the aspected planet and describes several conditional
operations involving differences above one, two, eight and nine signs.
These include doubling degrees, halving the excess beyond two signs
and deducting it from 60, and adding 30 in the condition above eight
signs.

The conditions overlap when read literally. Their precedence, the
meaning of "degrees to elapse", and the intended interval handling
have not been independently established. Do not convert this prose
into a deterministic implementation by guessing the order of operations.

**Mars (section 11):** the text explicitly says to deduct Mars's
longitude from that of the planet aspected by Mars. It describes
special handling for sums of three or seven signs, a condition above
two signs, and a six-sign case equal to one Rupa. PSM 11 reads the
ambiguous OCR fragment as "superadd 15"; the `135` reading from
other OCR modes is therefore treated as an OCR error, not as a
verified source value.

The exact interaction and precedence of these conditions remain
unresolved.

**Jupiter (section 12):** the text says to deduct Jupiter's longitude
from that of the aspected planet. For three or seven signs, halve
the degrees and add 45; for four or eight signs, subtract the degrees
from 60; other sums are processed by the earlier rules.

The detailed prose is not equivalent to simply adding 30 Virupas
to every ordinary speculum result.

### Printed p.257: longitude-direction ambiguity

All three OCR modes recover the same English instruction in substance:

- The aspected longitude is to be deducted from the aspector longitude.
- If the aspected longitude is lesser than the aspector longitude,
  increase the aspected longitude by 360 to facilitate deduction.

Read literally as `aspector - (aspected + 360)`, the second instruction
produces a negative result, while the first instruction and the
ordinary directed-angle interpretation suggest a non-negative
difference. The current code uses `(aspector - aspected) % 360`.

The OCR agreement makes this a persistent reading of the printed
English text, but does not resolve whether the translation, wording,
or intended subtraction order is defective. The current modulo
convention is therefore not certified as the uniquely established
BPHS convention. No direction change is authorized by this audit.

### Printed p.258: simple special increments

The three OCR modes recover the separate "simple formula" additions:

- Mars: add 15 Virupas when the angle is 90°–120° or 210°–249°.
- Jupiter: add 30 Virupas when the angle is 120°–150° or 240°–270°.
- Saturn: add 45 Virupas when the angle is 60°–90° or 270°–300°.

These are described as additions to the value obtained from the
speculum. The Mars upper endpoint is printed/OCR-transcribed as
249°, not 250°.

These simple increments are distinct from the detailed special
prose on printed p.256. Their exact relationship to the detailed
procedures, especially at shared endpoints and overlapping
conditions, must be reconciled before a complete planetary
quantitative algorithm is accepted.

### Current code comparison

`bphs_aspects.py` currently:

- Implements the six ordinary speculum expressions.
- Uses `(aspector_longitude - aspected_longitude) % 360`.
- Adds the printed p.258 simple increments for Mars, Jupiter and Saturn.
- Does not implement the detailed Saturn, Mars and Jupiter procedures
  from printed p.256.
- Returns an experimental validation status and does not aggregate
  Drik Bala.

Consequently, the current helper is a partial experimental
transcription, not a complete implementation of all Chapter 26
quantitative rules. Its existing named-planet increments must not be
interpreted as proof that the detailed special procedures have been
implemented or reconciled.

### Acceptance boundary and next work

1. Preserve the current experimental-only status.
2. Do not use this helper to derive production Drik Bala from chart
   longitudes.
3. Do not change longitude direction until the translation ambiguity
   is resolved from adequate source evidence.
4. Do not implement the overlapping detailed special conditions by
   assumption.
5. Validate the computerized speculum table and exact interval
   boundaries independently.
6. Reconcile the detailed p.256 procedures with the p.258 simple
   increments before accepting a complete algorithm.
7. Keep the Chapter 27 Drik Bala aggregation dependency blocked until
   the Chapter 26 quantitative inputs are independently validated.

No executable astrology rule or production calculation is authorized
by this documentation update.
