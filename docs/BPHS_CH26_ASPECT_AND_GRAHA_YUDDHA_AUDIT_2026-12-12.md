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

Implementation boundary: ordinary sign-count fractions are encoded in `bphs_aspects.py`. A provisional quantitative speculum helper is included, but table transcription and all angular boundaries have NOT been independently validated against the printed table. It is marked experimental and must not be used for production Drik Bala. Drik Bala aggregation remains unimplemented.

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
