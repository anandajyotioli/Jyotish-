# BPHS Chapter 26 / Graha Yuddha Audit — 2026-12-12

## Source review

Primary edition: R. Santhanam, *Brihat Parasara Hora Sastra*, Vol. I, Ranjan Publications, 1984. Online PDF:
https://storage.yandexcloud.net/j108/library/hr6fkynz/Maharishi_Parashara_-_Brihat_Parasara_Hora_Sastra_%28Vol._1%29.pdf

Chapter 26 prose and rule discussion, printed pp.254–258; computerized speculum table, printed pp.258–263:
- All planets have full 7th aspect.
- Ordinary graded aspects: 3rd/10th = 1/4; 5th/9th = 1/2; 4th/8th = 3/4.
- Special aspects: Saturn 3rd/10th; Jupiter 5th/9th; Mars 4th/8th.
- The chapter gives longitude-based Drishti Kona and a computerized speculum, plus separate special adjustments for Saturn, Mars and Jupiter.
- Bhava aspect calculations use the bhava cusp as the target longitude.

Implementation boundary: ordinary sign-count fractions are encoded in `bphs_aspects.py`. The quantitative helper remains experimental. OCR review of the Santhanam printed pages 256–258 confirms several prose rules and simple angular increments. A separate OCR cross-check of the computerized speculum table on printed pp.258–263 now provides substantial corroboration of the ordinary formula values. This does not resolve the longitude-direction instruction, overlapping special-rule conditions, OCR-ambiguous cells, or exact endpoint semantics. The helper must not be treated as a complete BPHS quantitative Drishti implementation or used to calculate production Drik Bala from chart longitudes. Drik Bala aggregation from chart-derived aspects remains unimplemented.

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
- Computerized ordinary speculum table/formula cross-check: substantial OCR corroboration recorded; image-level checks of ambiguous cells and endpoint semantics remain pending. Full BPHS quantitative Drik Bala validation remains pending.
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

### Computerized speculum table: printed pp.258–263

The computerized table headed "Speculum of Aspectual Values
(Computerized)" continues across printed pp.258–263. The corresponding
PDF pages are:

- PDF p.257 = printed p.258
- PDF p.258 = printed p.259
- PDF p.259 = printed p.260
- PDF p.260 = printed p.261
- PDF p.261 = printed p.262
- PDF p.262 = printed p.263

The table begins at 30° and proceeds in 0.5° increments. Its final
printed entry is 299°30′ = 0.25. Printed p.263 then proceeds to
Chapter 27. There is no printed 300° row. A value of zero at 300°
is the mathematical result of the ordinary expression, not a
transcribed table entry.

OCR passes using Tesseract PSM 3, 6 and 11, together with extracted
PDF text and 300-dpi page scans, provide substantial corroboration
that the computerized table follows the six ordinary speculum
expressions already documented above. Representative transition
values recovered from the table include:

- 60° = 15
- 90° = 45
- 120° = 30
- 150° = 0
- 180° = 60
- 270° = 15
- 299°30′ = 0.25

The half-degree entries across the table are consistent with the
piecewise formula progression: the ordinary values rise or fall at
the rates specified in the six formula intervals. The table therefore
provides useful same-edition corroboration of the ordinary formula
transcription.

This is not an independent textual witness: all OCR passes and
extracted text derive from the same Santhanam edition. OCR artifacts
remain possible, and ambiguous cells still require direct image
inspection before being treated as exact readings. The table cross-check
does not settle the longitude-direction translation, the detailed
planetary procedures on printed p.256, the precedence of overlapping
special conditions, or the complete Drik Bala algorithm. Continuity
of the ordinary table values at shared boundaries does not by itself
establish the endpoint conventions for every special planetary rule.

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
5. Inspect OCR-ambiguous table cells directly in the page images and verify exact interval endpoint semantics; the ordinary table/formula cross-check is now documented.
6. Reconcile the detailed p.256 procedures with the p.258 simple
   increments before accepting a complete algorithm.
7. Keep the Chapter 27 Drik Bala aggregation dependency blocked until
   the Chapter 26 quantitative inputs are independently validated.

No executable astrology rule or production calculation is authorized
by this documentation update.


## Provisional Sanskrit Cross-Text Comparison — Special Rules

### Scope and status

This addendum records a provisional comparison of the special planetary
aspect rules in Chapter 26, verses 9–12, with particular attention to the
Santhanam Vol. I printed page 256 translation and the computerized
speculum table on printed pages 258–263.

This is a source-comparison note, not an implementation approval.
The printed page image still requires direct visual inspection at
sufficient resolution. No executable rule is authorized by this addendum.

### 1. Saturn — verses 9–10

The parallel Sanskrit readings include:

- `एकभे नवभे` — first and ninth sign positions.
- `द्विभे` — second sign position.
- `अष्टभे` — eighth sign position.
- `भागा भुक्ता भोग्या द्विसंगुणाः` — the elapsed and remaining
  portions are doubled.

The consulted parallel translations interpret these as:
- first/ninth sign positions: elapsed or remaining degrees doubled;
- second sign position: 60 less half the degrees;
- eighth sign position: degrees plus 30.

This differs materially from the Santhanam English rendering, whose
phrasing uses threshold-like expressions such as "above 1 sign",
"above 9 signs", "above 2 signs", and "exceeds 8 signs".

The Sanskrit ordinal expressions should not silently be converted into
those overlapping numerical thresholds. The precise relationship
between elapsed/remaining degrees, direction of separation, and the
base speculum calculation remains unresolved.

### 2. Mars — verse 11

The parallel Sanskrit reading includes:

- `त्रिसप्तभे` — third and seventh sign positions;
- `द्विभे` — second sign position;
- `अङ्गभे` — sixth sign position.

The commonly corroborated interpretation is:
- third/seventh: 60 minus the degrees;
- second: one and a half times the degrees, plus 15;
- sixth: one full Rupa (60 Virupas).

The Santhanam English wording "above 2 Rasis" does not transparently
match the discrete `द्विभे` reading. The ordinal reading is a strong
textual lead, but the printed witness and the exact computational
reference frame still require inspection.

### 3. Jupiter — verse 12

The parallel Sanskrit reading includes:

- `त्रिसप्तभे` — third and seventh sign positions;
- `चतुरष्टभे` — fourth and eighth sign positions;
- `भागार्धं शरवेदयुक्` — half the degrees plus the
  number encoded by `शरवेद`;
- `द्विगुणैस्तु लवैश्चोनाः` — subtract twice the degrees.

The KALKAISA and Vedic Pupil translations interpret the third/seventh
positions as half the degrees plus 45, and the fourth/eighth positions
as 60 minus twice the degrees.

A conflicting Siva.sh English translation gives +15 for the
third/seventh case. This is not adopted: the Sanskrit expression
`शरवेद` and the other consulted translations support 45, but the
printed Santhanam page must still be checked directly.

### 4. Cross-text evidence and limitations

Consulted references:

1. Santhanam, Brihat Parashara Hora Shastra, Vol. I, Chapter 26,
   printed page 256, together with the same chapter's printed
   speculum table on pages 258–263. The PDF text extraction and
   page OCR are not equivalent to a verified visual transcription.
2. KALKAISA, Chapter 26, verses 9–12:
   https://kalkaisa.com/en/shodh/granth/brihat-parashara-hora/26
   The site states that its Sanskrit and verse numbering were checked
   against the Santhanam edition, while also warning that some printed
   readings in verses 9–12 remain unclear.
3. Vedic Pupil, Chapter 26:
   https://vedicpupil.in/library/books/brihat-parashara-hora-shastra/chapter-26
4. Enjoy Learning Sanskrit, Chapter 26:
   https://enjoylearningsanskrit.com/scriptures/parashara/chapter-26/
5. Siva.sh, Chapter 26, verses 11–12:
   https://www.siva.sh/brihat-parashara-hora-shastra/26/11
   https://www.siva.sh/brihat-parashara-hora-shastra/26/12

These are digital transcriptions and translations, not independent
manuscript witnesses. Agreement among websites does not establish
independent textual authority.

### 5. Relationship to the printed speculum table

The special rules on printed page 256 and the computerized speculum
table on printed pages 258–263 must be reconciled before implementation.

The table's ordinary increments and the special planetary procedures
must not be assumed to be interchangeable merely because some
numerical adjustments appear similar. In particular, the Saturn
elapsed/remaining-degree wording needs an explicit mapping to the
table's angle convention.

No new formula, endpoint, sign interval, or aggregation behavior is
approved here.

### 6. Implementation boundary

- Keep the existing experimental aspect helper unchanged.
- Do not enable production Drik Bala from this addendum.
- Do not infer threshold intervals from the Santhanam English wording.
- Do not silently resolve the Jupiter +45/+15 translation conflict.
- Do not populate `CLASSICAL_RULES`.
- Do not add deterministic chart interpretation or prediction rules.

### 7. Required next verification

Before any implementation proposal:

1. Inspect the 600-dpi or higher scan of Santhanam printed page 256.
2. Transcribe the Sanskrit lines directly from the printed image.
3. Compare the printed reading with the parallel digital readings,
   recording every variant rather than silently normalizing it.
4. Establish the exact angular direction and whether the verse's
   sign positions count completed signs plus the residual degrees.
5. Reconcile each special rule with the printed speculum table,
   including boundaries and endpoint behavior.
6. Only then prepare independent hand-calculated test vectors.

Until those checks are complete, the special rules remain
source-audit evidence only and are not production-validated.


## Corrective Textual Variant Audit — Verses 9–12

### Purpose

This section supplements the provisional comparison above. It records
additional disagreements between Sanskrit digital transcriptions,
their translations, and the Santhanam English rendering extracted
from printed page 256.

The earlier provisional interpretations must not be treated as
settled where this section records a textual or translation conflict.

### 1. Verse 26.9 — `द्वयाप्ताः`

The Sanskrit reading available in the consulted digital witnesses is:

`रूपाधिके विना राशिं भागा द्वयाप्ताश्च दृग् भवेत्`

Nithin Palal translates the relevant expression as degrees divided
by two. The Santhanam page-256 OCR English rendering instead says
that the degrees are multiplied by two.

This is a material arithmetic reversal, not a stylistic difference.

The preceding verse 26.6–8 establishes a directional calculation
from the aspected planet and aspecting planet, with special treatment
when the separation exceeds six signs. However, that context alone
does not authorize silently changing the Santhanam translation.

Status: unresolved translation conflict. No executable multiplier
or divisor is approved for Saturn from this verse.

### 2. Verse 26.10 — Saturn textual variant

Two digital readings have been encountered:

A. `भागा भुक्ता भोग्या द्विसंगुणाः`

B. `भागा युक्ता द्विगुणाः`

Reading A explicitly contains the paired terms `भुक्ता` and `भोग्या`,
which Nithin Palal interprets as degrees already traversed and
degrees yet to be traversed.

Reading B, shown by KALKAISA, has `युक्ता द्विगुणाः` and does not
contain that same explicit paired wording.

The readings therefore cannot be merged into one normalized
transcription without consulting the printed witness.

The shared portions include:
- `एकभे नवभे` — first and ninth sign positions;
- `द्विभे` — second sign position;
- `अष्टभे` — eighth sign position.

The precise first/ninth rule is not considered settled until the
printed Sanskrit is visually transcribed and the relevant degrees
are mapped to the directional separation defined by the preceding
verses.

The second-sign reading is commonly translated as 60 less half
the residual degrees. The eighth-sign expression is commonly
translated as degrees plus 30, but the number-word and its exact
application still require source-level verification.

### 3. Verse 26.11 — Mars and `अङ्गभे`

The Sanskrit reading includes:

`त्रिसप्तभे तु भौमस्य षष्टिरत्र लवोनिता ।
सार्धांशास्तिथिसंयुक्ता द्विभे रूपं सदाऽङ्गभे ॥`

The consulted translations from Nithin Palal and KALKAISA identify:
- `त्रिसप्तभे` as third and seventh sign positions;
- `द्विभे` as the second sign position;
- `अङ्गभे` as the sixth sign position.

The Enjoy Learning Sanskrit English rendering has an apparent
translation error where it says "first (body) house" for `अङ्गभे`.
That rendering conflicts with the sixth-sign interpretation in the
other consulted sources and must not be adopted as the rule.

The +15 expression is represented by `तिथि` in
`सार्धांशास्तिथिसंयुक्ता`; Santhanam PSM 11 OCR independently reads
"15", while PSM 3/6 produce the OCR artifact "I35".

The sixth-sign rule is commonly translated as one full Rupa,
i.e. 60 Virupas. This remains a textual interpretation pending
direct visual confirmation of the printed Sanskrit.

### 4. Verse 26.12 — Jupiter

The consulted Sanskrit readings substantially agree on:

`त्रिसप्तभे तु जीवस्य भागार्धं शरवेदयुक् ।
द्विगुणैस्तु लवैश्चोनाः खरसाश्चतुरष्टभे ॥`

The common interpretation is:
- third/seventh sign positions: half the residual degrees plus 45;
- fourth/eighth sign positions: 60 less twice the residual degrees.

Santhanam's page-256 English translation agrees with +45 and
the doubled subtraction. The conflicting +15 English rendering
found on one digital page is not accepted as a reliable translation
of this verse.

The exact number-word interpretation and the printed reading
still require direct verification.

### 5. Direction and sign-count framework

Chapter 26 verse 6 states the subtraction order as the aspected
planet minus the aspecting planet. For a separation greater than
six signs, it describes reduction from ten signs and halving
the degrees.

Verses 7–9 then describe further intervals and transformations.
This context is important: the special rules in verses 10–12
must be applied to the residual degrees in the correct directional
framework, not to an arbitrary absolute longitude difference.

However, a complete mapping of every verse 9–12 case to the
printed speculum table has not yet been independently established.

No interval implementation should be inferred merely from
English phrases such as "above two signs" where the Sanskrit
uses ordinal sign expressions.

### 6. Source comparison register

- Santhanam Vol. I, printed page 256: primary edition under audit;
  current evidence includes PDF text extraction and 300-dpi OCR.
- Nithin Palal, Chapter 26: Sanskrit transcription and translation;
  explicitly marks some working as uncertain.
- KALKAISA, Chapter 26: Sanskrit checked by its editor against
  the Santhanam edition according to its own note; it also says
  printed readings of verses 9–12 are unclear in places.
- Karma Sakha, Chapter 26: digital Sanskrit transcription.
- Enjoy Learning Sanskrit, Chapter 26: useful lexical and
  morphological aid, but its English rendering of `अङ्गभे`
  conflicts with the sixth-sign readings.
- Siva.sh, Chapter 26: digital transcription and translation;
  its English rendering of verse 10 does not preserve all
  the Sanskrit distinctions visible in other transcriptions.

These websites are not independent manuscript witnesses.
Their agreement is corroborative digital evidence, not proof
of the Santhanam printed reading.

### 7. Revised implementation boundary

Until the printed page is visually transcribed and the variants
are resolved:

- Do not implement the Saturn verse 26.9 multiplier/divisor.
- Do not select one verse 26.10 reading silently.
- Do not interpret `अङ्गभे` as the first sign.
- Do not enable Mars or Jupiter special rules in production.
- Do not infer the special rules solely from the simple increments
  in the computerized speculum table.
- Keep the experimental aspect helper unchanged.
- Keep production Drik Bala blocked.
- Keep `CLASSICAL_RULES` empty.

### 8. Next verification tasks

1. Inspect the 600-dpi printed page 256 image.
2. Transcribe the complete Sanskrit text of verses 9–12,
   preserving conjuncts, visarga, anusvara and word boundaries.
3. Compare the exact printed readings of `द्वयाप्ताः`,
   `भुक्ता भोग्या` / `युक्ता`, and `अङ्गभे`.
4. Verify the number-words and residual-degree units.
5. Map each rule against verses 6–8 and the printed speculum table.
6. Construct independent numerical examples only after the
   textual and directional interpretation is stable.

No production calculation or deterministic interpretation
is authorized by this corrective audit.

## Section 29 — Verse 26.6 Directional Convention Audit

### 29.1 Purpose

This section isolates the directional convention used to calculate
the longitude difference for quantitative Drishti in BPHS Chapter 26.
It does not authorize a code change. The Sanskrit wording, the
Santhanam English prose, and the existing experimental helper must
be evaluated separately.

### 29.2 Sanskrit wording and grammatical reading

Verse 26.6 is transcribed in the consulted digital Sanskrit text as:

`दृश्याद् विशोध्य द्रष्टारं षड्राशिभ्योऽधिकान्तरम् ।
दिगभ्यः संशोध्य तद्भागा द्विभक्ता दृक् स्फुटा भवेत् ॥`

The expression `दृश्यात्` is an ablative form, while `द्रष्टारम्`
is the accusative object of `विशोध्य`. On the ordinary grammatical
reading, the subtraction is therefore:

`longitude of the seen/aspected body − longitude of the seeing/aspecting body`

In this context, that reading corresponds to:

`aspected_longitude - aspector_longitude`

The grammatical reading is evidence about the Sanskrit sentence;
it does not, by itself, settle whether the printed table or its
accompanying English explanation follows the same direction.

### 29.3 Translation and edition-level conflict

The consulted Enjoy Learning Sanskrit rendering of verse 26.6
describes subtracting the aspecting planet's longitude from the
aspected planet's longitude. This agrees with the grammatical
reading above.

The Santhanam English explanatory prose associated with the
printed Chapter 26 discussion has been read as directing the
opposite subtraction: subtract the aspected planet's longitude
from the aspecting planet's longitude.

The Siva.sh English rendering also reflects the opposite direction
in its translation of verse 26.6. This agreement between English
renderings does not resolve the Sanskrit grammar, and the online
transcriptions are not independent manuscript witnesses.

Accordingly, the available evidence contains a genuine directional
conflict. It must not be silently normalized into one convention.

### 29.4 Existing helper behavior

The current experimental implementation in `bphs_aspects.py` is:

`drishti_angle(aspector_longitude, aspected_longitude)`

It validates both longitudes and returns:

`(aspector_longitude - aspected_longitude) % 360.0`

Its docstring explicitly calls this the aspector-minus-aspected
direction. `quantitative_drishti()` passes that result directly
to `_base_speculum()` and then applies the experimental named-planet
increments.

The current implementation therefore follows the opposite
direction from the ordinary grammatical reading of the Sanskrit
phrase. It is consistent with the direction attributed above to
the Santhanam English explanatory prose.

The repository inspection found no separate production call-site
for `drishti_angle()` beyond its use inside `quantitative_drishti()`.
The existing test checks that the result remains experimental and
that Drik Bala aggregation is not calculated; it does not assert
the directional convention or a reference-validated numerical
speculum result.

### 29.5 Why reversing the helper is not yet authorized

Changing the subtraction direction changes the directed angle.
Since the speculum is piecewise and the special planetary
increments are angle-range dependent, reversing the direction
can change both the base Virupas and the applicable special
increment.

A direction change must therefore not be treated as a harmless
sign correction. Before any implementation change, the following
must be reconciled against the printed edition:

- the exact Sanskrit reading and its grammatical construction;
- the Santhanam English prose defining the longitude subtraction;
- the direction and angle convention implicit in the computerized
  speculum table on printed pages 258–263;
- the detailed special rules and their sign-count interpretation;
- boundary behavior at 0°, 30°, 60°, 90°, 120°, 150°, 180°,
  210°, 240°, 270° and 300°;
- numerical test cases whose expected values are independently
  derived from the selected printed convention.

The table's 30°–299°30′ rows must not be used to infer a direction
without first establishing how the table's angle is defined.

### 29.6 Current decision

No code or test change is authorized by this section.

- Keep `drishti_angle()` unchanged for now.
- Keep `quantitative_drishti()` marked experimental.
- Keep `drik_bala_aggregation` as `not_calculated`.
- Keep production Drik Bala blocked.
- Keep `CLASSICAL_RULES` empty.
- Do not describe the existing helper's direction as conclusively
  established by the Sanskrit verse.
- Record the Sanskrit-versus-English directional conflict as
  unresolved until the printed table and prose are reconciled.

### 29.7 Sources and evidence status

- BPHS, Chapter 26, verse 6: Sanskrit wording as transcribed in
  the consulted Wikisource chapter.
- Enjoy Learning Sanskrit, BPHS Chapter 26, verse 6: grammatical
  and translation aid; secondary digital source.
- R. Santhanam, BPHS Vol. I, Chapter 26: printed English
  explanatory prose and computerized speculum table; primary
  edition under audit.
- Siva.sh, BPHS Chapter 26: digital transcription and English
  translation; secondary digital source.

These digital sources are not independent manuscript witnesses.
The printed Santhanam page remains the edition-level evidence
to be checked against the Sanskrit text. No claim of manuscript
consensus is made here.

### 29.8 Next verification tasks

1. Reinspect the printed page containing verse 26.6 and its
   English explanatory paragraph together.
2. Establish the exact table heading, angle definition, and
   direction used to generate the computerized speculum.
3. Compare one or more asymmetric longitude pairs in both
   directions against the printed table.
4. Reconcile the general direction with the Mars, Jupiter,
   and Saturn special-rule ranges.
5. Only after that reconciliation, decide whether the helper
   or its documentation and tests require modification.

Until these checks are complete, the directional convention
remains unresolved and no production Drishti calculation is
authorized.

## Section 30 — Printed Page 257: Directional Prose and Rule 1–6 Cross-check

### 30.1 Source and page identification

The Santhanam/Ranjan Volume I source PDF was extracted with `pdftotext -f 256 -l 256 -layout`. PDF page 256 corresponds to printed page 257. The extracted page heading identifies Chapter 26; the printed page number itself is imperfectly encoded in the text extraction.

This section records the page-level evidence separately from the Sanskrit grammatical analysis in Section 29. The extracted text is useful evidence, but spacing and character recognition/encoding defects mean that it must not be treated as a diplomatic transcription.

### 30.2 Explicit direction in the printed English explanation

The printed explanation identifies the aspecting planet as the aspector and the planet receiving the aspect as the aspected. Its decisive instruction is:

> “The longitude of 'the aspected' is to be deducted from that of the aspector.”

The following sentence instructs the reader to add 360 degrees to the aspected longitude when it is less than the aspector longitude, so that the subtraction can be performed.

Accordingly, the direction explicitly described by this English prose is:

`(aspector_longitude - aspected_longitude) mod 360`

This is not an inference from the computerized table. It is stated directly in the explanatory prose on printed page 257.

### 30.3 Printed Rules 1–6 and base-speculum comparison

The same page describes the following base transformations. The formulas below express the prose algebraically; they are not a new independent Sanskrit rule.

| Printed rule | Printed angular interval | Algebraic expression for the stated value |
|---|---:|---|
| Rule 1 | 30°–60° | `(angle - 30) / 2` |
| Rule 2 | above 60° and below 90° | `angle - 45` |
| Rule 3 | above 90° and below 120° | `(120 - angle) / 2 + 30` |
| Rule 4 | 120°–150° | `150 - angle` |
| Rule 5 | 150°–180° | `(angle - 150) * 2` |
| Rule 6 | above 180° and below 300° | `(300 - angle) / 2` |

The prose also states that there is no aspectual value for angles between 300° and 30°.

These six transformations agree algebraically with the corresponding branches of the existing `_base_speculum()` helper. The printed interval wording uses terms such as “between”, “above” and “below”; exact endpoint semantics should continue to be checked against the computerized table rather than silently generalized from prose alone.

### 30.4 Special-planet additions visible on this page

The extracted page begins the special additions section and states for Mars that 15 Virupas are added when the aspect angle is 90°–120° or 210°–249°.

This is consistent with the existing Mars special-rule range in broad terms. The printed integer endpoint `249°` must not, without further evidence, be treated as proof of a particular half-degree or continuous-interval endpoint convention.

The Jupiter and Saturn additions are continued on the following printed page and remain documented in the earlier source audit. This section does not replace that evidence.

### 30.5 Relationship to the computerized table

The computerized speculum table on printed pages 258–263 supplies tabulated values, but its rows do not independently label which planet's longitude is subtracted from which. The directional convention on printed page 257 therefore comes from the explanatory prose, not from the table heading or numerical rows alone.

The table and the six printed transformations can be compared for numerical consistency, but neither removes the conflict between the English direction on page 257 and the ordinary grammatical reading of Sanskrit verse 26.6 discussed in Section 29.

### 30.6 Evidence status and implementation boundary

The page-level finding is now explicit:

- Santhanam's printed English prose specifies `aspector - aspected`.
- The existing `drishti_angle()` helper uses that same direction.
- The printed Rules 1–6 algebraically support the existing base-speculum transformations.
- The Sanskrit verse 26.6 still presents a contrary ordinary grammatical reading.
- The computerized table does not independently resolve that directional conflict.
- The exact interpretation of interval endpoints, especially the Mars 249° endpoint, remains subject to further source/table verification.

No production calculation change is authorized by this section. Keep `quantitative_drishti()` experimental, keep `drik_bala_aggregation="not_calculated"`, do not enable production Drik Bala aggregation, and leave `CLASSICAL_RULES` unchanged.

### 30.7 Source record

Primary source examined: Bṛhat Parāśara Horā Śāstra, Santhanam/Ranjan English edition, Volume I, Chapter 26, printed page 257 (source PDF page 256). Local source file: `BPHS-Santhanam-Vol-1.pdf`. Extraction method: `pdftotext -layout`.

The source is an edition-level printed witness for its English explanatory prose. It does not, by itself, establish that the English directional instruction correctly represents the Sanskrit verse.


## Section 31 — Printed Speculum Table: Final Rows and Endpoint Evidence

### 31.1 Scope

This section records the final rows of the computerized speculum table in the Santhanam/Ranjan Volume I edition. It checks the printed 249°–250° rows on printed page 262 and the final available rows on printed page 263.

The purpose is to establish what the table actually prints. It does not infer an unprinted row, resolve the Sanskrit-versus-English directional conflict, or authorize a production calculation change.

### 31.2 Source pages and extraction

The source examined is the local Santhanam/Ranjan Volume I PDF, `BPHS-Santhanam-Vol-1.pdf`.

- PDF page 261 corresponds to printed page 262.
- PDF page 262 corresponds to printed page 263.

The printed page images were rendered from the source PDF. The images were OCR-processed using Tesseract page segmentation modes 6 and 11. The PDF text was also extracted with `pdftotext -layout`.

OCR and text extraction are supporting transcription aids. The printed page images remain the visual source for the table.

### 31.3 Printed page 262: 249°–250° values

The two OCR passes on printed page 262 agree on these rows:

| Printed angle | Printed Virupas |
|---|---:|
| 248°00′ | 26.00 |
| 248°30′ | 25.75 |
| 249°00′ | 25.50 |
| 249°30′ | 25.25 |
| 250°00′ | 25.00 |
| 250°30′ | 24.75 |

The 249°00′, 249°30′, and 250°00′ entries are supported by both OCR passes and are consistent with the extracted PDF text.

These are base computerized-table values. They do not include any separate Mars, Jupiter, or Saturn special-planet addition.

### 31.4 Printed page 263: final available rows

The printed page 263 table continues through these final entries:

| Printed angle | Printed Virupas |
|---|---:|
| 298°00′ | 1.00 |
| 298°30′ | 0.75 |
| 299°00′ | 0.50 |
| 299°30′ | 0.25 |

Both OCR passes identify 299°00′ = 0.50 and 299°30′ = 0.25. The page's table ends after the 299°30′ entry. No 300°00′ row is printed on this page. The PDF text extraction independently reaches the same last angle and value.

The next printed page begins Chapter 27, rather than continuing the Chapter 26 computerized speculum table.

This establishes the final printed table entry as 299°30′. It does not establish a separately tabulated value at 300°.

### 31.5 Comparison with the existing base-speculum branch

The existing implementation contains:

```python
if 180.0 < angle < 300.0:
    return (300.0 - angle) / 2.0
```

For the final printed rows, the formula gives:

- 299°00′ → 0.50 Virupas.
- 299°30′ → 0.25 Virupas.

These values agree with the printed table.

The implementation returns zero outside its defined piecewise intervals. The absence of a 300° row is consistent with the printed prose that gives no aspectual value between 300° and 30°, but the table does not itself supply a 300° endpoint row. No additional endpoint convention should be claimed from an absent row.

### 31.6 Mars 249° endpoint: unresolved precision

Printed page 257 describes the Mars addition using the integer endpoint 249° for the second angular interval. The computerized base table, however, prints half-degree entries, including 249°00′ and 249°30′, followed by 250°00′.

The base table values do not identify whether the separate Mars addition continues through 249°30′. The integer wording 210°–249° does not by itself establish whether the upper endpoint means:

- only through exactly 249°00′;
- through the end of the integer degree, 249°59′; or
- another convention defined by the source's calculation procedure.

No such convention is established by the base-table rows alone. Consequently, the existing implementation's condition `210.0 <= angle < 250.0` remains an unverified interpretation of the integer endpoint. It must not be described as conclusively validated for half-degree or continuous angles.

### 31.7 Evidence-based implementation decision

The following findings are supported:

- The printed base table gives 249°00′ = 25.50, 249°30′ = 25.25, and 250°00′ = 25.00.
- The last printed table row is 299°30′ = 0.25.
- The existing base-speculum formula for angles above 180° and below 300° agrees with the checked final rows.
- The table does not settle the exact upper endpoint of the separate Mars addition.
- The table's numerical rows do not independently settle the Sanskrit-versus-English subtraction-direction conflict documented in Section 29.

No production code or test change is authorized by this evidence alone. Continue to:

- keep `quantitative_drishti()` experimental;
- keep `drik_bala_aggregation="not_calculated"`;
- block production Drik Bala aggregation;
- leave `CLASSICAL_RULES` unchanged; and
- avoid claiming that the Mars 249° endpoint is validated for half-degree or continuous inputs.

### 31.8 Source and evidence record

Primary edition: Bṛhat Parāśara Horā Śāstra, Santhanam/Ranjan English edition, Volume I, Chapter 26, printed pages 262–263.

Local source: `BPHS-Santhanam-Vol-1.pdf`.

Evidence methods:

- rendered printed page images;
- Tesseract OCR, PSM 6 and PSM 11; and
- `pdftotext -layout` extraction.

The OCR passes agree on the key 249°–250° values and on the final 299°–299°30′ entries. OCR remains a transcription aid and is not represented as an independent printed witness.

## Section 32 — Printed Page 258: Jupiter and Saturn Special Drishti Increments

### 32.1 Source passage

Santhanam/Ranjan, BPHS Volume I, Chapter 26, printed page 258, describes these special additions to the speculum value:

- Jupiter: aspect angle 120°–150° or 240°–270°; add 30 Virupas.
- Saturn: aspect angle 60°–90° or 270°–300°; add 45 Virupas.

These additions are separate from the base computerized speculum table.

### 32.2 Transcription evidence

The source PDF page was rendered to:

`$HOME/tmp/bphs_source_check/ch26_special_ranges_20270101/printed_page_258.png`

Two Tesseract OCR passes were run on that same image:

- PSM 6 reads Jupiter's intervals as 120–150° and 240–270°, with 30 Virupas added.
- PSM 11 reproduces the same Jupiter intervals and increment.
- PSM 6 reads Saturn's intervals as 60–90° and 270–300°, with 45 Virupas added.
- PSM 11 reproduces the same Saturn intervals and increment.

The `pdftotext -layout` extraction is also consistent with these readings, although it contains recognition and layout defects.

These are multiple transcription methods applied to one printed page, not independent textual witnesses. The OCR agreement supports the transcription but does not replace direct examination of the printed page image.

### 32.3 Comparison with current implementation

The current `bphs_aspects.py` implementation uses half-open intervals:

- Jupiter: `[120°, 150°)` and `[240°, 270°)`; increment 30 Virupas.
- Saturn: `[60°, 90°)` and `[270°, 300°)`; increment 45 Virupas.

At the level of the stated degree ranges and increment magnitudes, the current implementation agrees with the OCR and PDF text extraction of printed page 258.

### 32.4 Endpoint limitation

The printed ranges identify degree intervals, but the evidence recorded here does not establish whether their endpoints are inclusive or exclusive, nor does it establish a continuous interpolation convention for fractional-degree values.

The current half-open Python intervals are implementation conventions. They must not be described as proven endpoint semantics from the printed source.

### 32.5 Tests and implementation decision

The existing quantitative-drishti test confirms that the calculation remains marked experimental and that Drik Bala aggregation is not calculated. The currently reviewed test does not independently validate every Jupiter and Saturn interval endpoint.

No production code or test change is made by this source-audit entry. The special increments remain part of the experimental calculation only.

### 32.6 Evidence record and boundary

Evidence recorded for this section:

- Santhanam/Ranjan, BPHS Volume I, Chapter 26, printed page 258.
- Rendered page image: `ch26_special_ranges_20270101/printed_page_258.png`.
- Tesseract OCR passes using PSM 6 and PSM 11 on the same rendered image.
- `pdftotext -layout` extraction of the corresponding PDF page.

The OCR passes and PDF text extraction are transcription aids, not independent editions or independent manuscript witnesses. Direct visual confirmation of the printed page remains outstanding in this audit record.

Decision: retain the existing experimental Jupiter and Saturn increment logic without claiming that its endpoint convention has been established. Keep `quantitative_drishti()` experimental, keep `drik_bala_aggregation` as `not_calculated`, and do not promote these calculations into production Drik Bala or `CLASSICAL_RULES`.

## Section 33 — Special Increment Addition and the 60-Virupa Cap

### 33.1 Question under review

The experimental `quantitative_drishti()` helper calculates the
ordinary speculum value, adds a planet-specific special increment,
and then applies a maximum of 60 Virupas:

`min(60.0, base_virupas + increment)`

This section distinguishes the textual support for addition from
the separate question of whether a 60-Virupa cap is authorized.

### 33.2 Evidence for adding the special increment

The Santhanam/Ranjan English edition, Volume I, Chapter 26,
printed page 258, describes the simple special planetary values
as additions to the value obtained from the speculum.

The source-audit transcription recorded in Sections 30 and 32
identifies these increments:

- Mars: add 15 Virupas in the stated special angular ranges.
- Jupiter: add 30 Virupas in the stated special angular ranges.
- Saturn: add 45 Virupas in the stated special angular ranges.

The OCR passes and PDF text extraction are transcription aids
from the same printed edition, not independent textual witnesses.
Direct visual confirmation of the printed page remains outstanding.

At the level of this simple page-258 procedure, adding the
planet-specific increment to the ordinary speculum value is
supported by the recorded English text.

### 33.3 Relationship to the detailed rules on printed page 256

The detailed planetary procedures on printed page 256 are not
demonstrated to be interchangeable with the simple additions
on printed page 258.

The Sanskrit cross-text comparison and textual-variant audit
in earlier sections record unresolved readings and differences
in the Saturn, Mars and Jupiter procedures. In particular,
the detailed procedures refer to sign positions and residual
degrees, while the page-258 simple formulas are expressed as
angular ranges and fixed additions.

No complete reconciliation has yet established whether the
simple additions replace, supplement, or serve a different
computational purpose from every detailed procedure.

Accordingly, the page-258 addition must not be treated as proof
that the complete planetary quantitative algorithm has been
reconstructed.

### 33.4 The 60-Virupa cap is not established

The source passages reviewed in this audit state the special
increments but do not establish a general instruction to cap
the resulting sum at 60 Virupas.

The fact that 60 Virupas constitute one Rupa does not, by itself,
prove that every combined speculum value must be limited to
one Rupa. A unit conversion or named magnitude is not sufficient
evidence for a universal maximum.

No verified source passage has been identified in the material
reviewed here that directs the calculator to apply:

`min(60.0, base_virupas + increment)`

Therefore:

- The addition of the page-258 special increment has textual
  support in the Santhanam English rendering.
- The universal 60-Virupa cap remains unsupported by the
  evidence recorded in this audit.
- The current cap is an implementation choice, not an
  established BPHS rule.
- No claim is made that the cap is necessarily wrong; its
  source basis remains to be investigated.

### 33.5 Test status

The focused test command completed successfully:

`python -m pytest --import-mode=importlib -q tests/test_bphs_aspects.py`

Result: 34 passed.

This verifies the current focused test suite only. It does not
independently validate the source interpretation, special-rule
precedence, interval endpoints, or the 60-Virupa cap.

### 33.6 Implementation decision

No code or test change is authorized by this audit entry.

Continue to:

- retain `quantitative_drishti()` as experimental;
- retain `drik_bala_aggregation="not_calculated"`;
- do not promote the calculation into production Drik Bala;
- leave `CLASSICAL_RULES` empty;
- do not describe the 60-Virupa cap as source-verified; and
- keep the page-256 detailed-rule reconciliation open.

### 33.7 Required next verification

1. Inspect the printed page-258 image directly at readable resolution.
2. Verify the exact wording that relates each special increment to
   the speculum value.
3. Search the relevant BPHS chapter and other explicitly identified
   source passages for any general maximum or capping instruction.
4. Keep the cap question separate from the fact that 60 Virupas
   constitute one Rupa.
5. Reconcile the page-256 detailed procedures with the page-258
   simple additions before proposing a complete algorithm.

Until these checks are complete, the addition is supported only
as the page-258 simple experimental procedure, while the
60-Virupa cap remains unverified.

## Section 34 — Sanskrit Cross-Text Reconciliation of BPHS 26.9–12

### 34.1 Scope and evidence boundary

This section records a comparison between the Sanskrit readings available
in digital transcriptions and the English rendering on printed page 256
of the R. Santhanam edition.

The local printed-page image
`ch26_special_rules_p256/printed_p256_600dpi.png`
has not been visually inspected by the assistant. The available local OCR
outputs (`psm3.txt`, `psm6.txt`, `psm11.txt`, and `pdf_text.txt`) primarily
recover the English translation; they do not provide a reliable Sanskrit
transcription.

Digital Sanskrit pages are useful textual comparison aids, not independent
manuscript witnesses. Agreement among websites does not establish manuscript
independence or settle the printed-edition reading.

### 34.2 Digital Sanskrit witnesses and transcription variants

The following online transcriptions were compared:

- Sanskrit Wikisource, BPHS Chapter 26:
  https://sa.wikisource.org/wiki/बृहत्पाराशरहोराशास्त्रम्/अध्यायः_२६_(ग्रहस्फुटदृष्टिकथनाध्ययाः)
- Enjoy Learning Sanskrit, Chapter 26 verses 9–12:
  https://enjoylearningsanskrit.com/scriptures/parashara/chapter-26/
- Siva.sh, Chapter 26 verses 11–12:
  https://www.siva.sh/brihat-parashara-hora-shastra/26/11-15
- KALKAISA, Chapter 26:
  https://kalkaisa.com/en/shodh/granth/brihat-parashara-hora/26
- Karma Sakha, Chapter 26:
  https://karmasakha.com/texts/brihat-parashara-hora-shastra/26

These are digital textual resources. Their agreement is not counted as
multiple independent manuscript witnesses.

A material variant occurs in verse 26.10:
- Wikisource and several transcriptions read:
  `भागा भुक्ता भोग्या द्विसंगुणाः`
- KALKAISA displays a different arrangement/reading:
  `भागा युक्ता द्विगुणाः द्विभे`

This difference must remain recorded rather than silently harmonized.

### 34.3 Saturn — verses 26.9–10

The commonly displayed Sanskrit text is:

`रूपाधिके विना राशिं भागा द्वयाप्ताश्च दृग् भवेत् ।
एवं राश्यादिके शेषे शनौ द्रष्टरि भो द्विज ॥`

`एकभे नवभे भागा भुक्ता भोग्या द्विसंगुणाः ।
द्विभेंऽशार्धोनिताः षष्टिरष्टभे खाग्नियुग् लवाः ॥`

Textual observations:
1. Verse 26.9 contains `रूपाधिके`, `विना राशिं`, and `द्वयाप्ताः`.
   The digital grammatical aid interprets the residual degrees as divided
   by two, but the full operational scope still requires reconciliation
   with verses 6–8 and the printed edition.
2. Verse 26.10 contains the locative expressions `एकभे`, `नवभे`,
   `द्विभे`, and `अष्टभे`.
3. `भुक्ता` and `भोग्या` are represented in some digital readings as
   elapsed and remaining degrees. This interpretation is plausible but
   must not be substituted for direct printed-text verification.
4. The compound `खाग्नियुग्` has not been assigned a production numeric
   value. Digital explanations do not provide a sufficiently stable,
   independently verified interpretation for this audit.
5. Santhanam's English phrases "above 1 sign", "above nine signs",
   "above 2 signs", and "exceeds 8 signs" are not automatically equivalent
   to the Sanskrit locatives in verse 26.10.

Decision: Saturn's detailed special procedure remains unresolved.
No precedence or executable branch ordering is authorized.

### 34.4 Mars — verse 26.11

Common digital Sanskrit reading:

`त्रिसप्तभे तु भौमस्य षष्टिरत्र लवोनिता ।
सार्धांशास्तिथिसंयुक्ता द्विभे रूपं सदाऽङ्गभे ॥`

Textual observations:
1. `त्रिसप्तभे` identifies the third and seventh signs.
2. `षष्टिः` and `लवोनिता` indicate a sixty-based quantity reduced
   by lavas/degrees; the exact operational unit must follow the
   chapter's measurement conventions.
3. `तिथि` has the conventional numerical value fifteen.
   `सार्धांशास्तिथिसंयुक्ताः` therefore supports a half-degree
   component joined with fifteen in the context of `द्विभे`.
4. `द्विभे` identifies the second sign.
5. The phrase `रूपं सदाऽङ्गभे` is not settled. Digital explanations
   differ over whether `अङ्गभे` identifies the first/body sign or
   encodes a six-sign condition. The Santhanam English rendering
   ("If the sum is 6 signs, one Rupa is the value") and some modern
   lexical explanations do not agree.
6. The local OCR disagreement `15` versus `135` is materially clarified
   by the Sanskrit word `तिथि`, which supports fifteen rather than
   one hundred thirty-five. This is a cross-text inference, not direct
   visual confirmation of the printed numeral.

Decision: the value fifteen has stronger textual support than OCR's
`135`, but the complete Mars branch conditions and `अङ्गभे` remain
unresolved. No production rule is authorized.

### 34.5 Jupiter — verse 26.12

Common digital Sanskrit reading:

`त्रिसप्तभे तु जीवस्य भागार्धं शरवेदयुक् ।
द्विगुणैस्तु लवैश्चोनाः खरसाश्चतुरष्टभे ॥`

Textual observations:
1. `त्रिसप्तभे` identifies the third and seventh signs.
2. `भागार्धम्` denotes half a degree/part.
3. `शरवेदयुक्` encodes forty-five: `शर` = five and `वेद` = four.
   This supports the forty-five reading in the Santhanam English
   rendering and conflicts with the fifteen in the Siva.sh English
   translation.
4. `द्विगुणैः` explicitly carries the sense of doubled/twofold.
5. `लवैः ... ऊन्नाः खरसाः` supports sixty diminished by doubled
   lavas in the fourth and eighth signs.
6. Santhanam's English translation says that degrees are subtracted
   from sixty but does not explicitly preserve the Sanskrit
   `द्विगुणैः` (double) qualification.

Decision: the Sanskrit supports the presence of a doubling operation
for the fourth/eighth-sign Jupiter condition. The exact unit conversion,
endpoint behavior, and relation to the page-258 simple increment
procedure remain unverified.

### 34.6 Comparison with the page-258 simple increments

The page-256 Sanskrit procedures and the page-258 simple additions
must not be assumed to be interchangeable.

The page-256 verses describe planet-specific procedures in terms of
sign positions, residual degrees/lavas, and special numerical operations.
The page-258 English procedure describes adding planet-specific
increments to a speculum value over stated angular ranges.

No source passage examined so far establishes whether page 258:
- summarizes the detailed procedures;
- supplements the detailed procedures;
- replaces them for a separate calculation;
- or presents a distinct simplified method.

Do not add both procedures together, select one as a universal replacement,
or combine their conditions without further source evidence.

### 34.7 Implementation boundary

No production code or test change is authorized by this section.

Continue to:
- retain `quantitative_drishti()` as experimental;
- retain `drik_bala_aggregation="not_calculated"`;
- leave `CLASSICAL_RULES` empty;
- avoid deterministic Drik Bala output;
- keep the 60-Virupa cap unverified;
- preserve the page-256/page-258 reconciliation as open work.

### 34.8 Required next verification

1. Obtain a reliable visual reading of the printed page 256, especially
   the Sanskrit lines for verses 9–12.
2. Resolve the verse 26.10 reading and the numeric meaning of
   `खाग्नियुग्`.
3. Resolve the meaning of `अङ्गभे` in verse 26.11, including the
   first-sign versus six-sign interpretation.
4. Verify the Sanskrit number words and unit conventions against
   the edition's explanatory notes and relevant surrounding verses.
5. Reconcile the detailed rules with the page-258 simple increments
   without assuming they are additive or interchangeable.
6. Only after source stabilization, construct hand-calculated test
   vectors independently of the existing implementation.

Until these checks are complete, verses 26.9–12 remain a textual and
mathematical research item, not an executable production specification.

## Section 35 — `खाग्नियुग्` and the Bhūtasaṃkhyā Hypothesis

### 35.1 Scope

This section examines whether the expression `खाग्नियुग्` in BPHS
26.10 can safely be assigned a numerical value through the
Bhūtasaṃkhyā word-numeral system.

The purpose is to test the hypothesis, not to force a numerical
interpretation. No value is authorized for production use.

### 35.2 The BPHS reading under examination

The digital Sanskrit transcriptions examined in Section 34 display:

`द्विभेंऽशार्धोनिताः षष्टिरष्टभे खाग्नियुग् लवाः ॥`

The expression occurs in the eighth-sign clause. The word `लवाः`
follows `खाग्नियुग्`, but this sequence alone does not establish
whether the preceding expression is a place-value numeral, a
different numerical construction, or another grammatical expression.

The printed Sanskrit on Santhanam's page 256 has not yet been
visually verified. Digital transcriptions remain secondary textual
comparison aids.

### 35.3 Relevant word-numeral evidence

O. Neugebauer and D. Pingree's edition of the
*Pañcasiddhāntikā* includes a Bhūtasaṃkhyā list on printed
page 185. In that particular list:

- `kha` is listed for zero;
- `agni` is listed for three;
- `yuga` is listed for four.

These entries establish conventional associations in that
specific astronomical word-numeral list. They do not by
themselves establish that every occurrence of a similar-looking
word in another text carries the same numerical function.

Sreeramula Rajeswara Sarma's 2009 study discusses `yuj` as
a word numeral for two in its account of symbolic number words
used in Piṅgala's *Chandaḥsūtra*. This is a different textual
context from the Bhūtasaṃkhyā list in the
*Pañcasiddhāntikā*.

Sarma also notes that a `yuga` occurring in Yajus recension 25
of the *Vedāṅgajyotiṣa* denotes a five-year period, not the
number twelve sometimes assigned to it in earlier literature.
This is a further warning that lexical form and context matter.

Accordingly, the forms `yuj`, `yuga`, and BPHS `युग्` must not
be silently treated as interchangeable. Neither study directly
decodes the BPHS compound `खाग्नियुग्`.

Sources:

- O. Neugebauer and D. Pingree, *The Pañcasiddhāntikā of
  Varāhamihira*, Part I (1970), section 4, printed page 185:
  https://publ.royalacademy.dk/backend/web/uploads/2019-07-23/AFL%202/SH_6_00_00_1970-1973_6473/SH_6_01_01_1970_742.pdf

- Sreeramula Rajeswara Sarma, “On the Rationale of the Maxim
  Aṅkānāṃ Vāmato Gatiḥ,” *Gaṇita Bhāratī* 31 (2009),
  especially the discussion of Piṅgala's word numerals and
  the Yajus recension:
  https://srsarma.in/pdf/articles/2009_On_the_Rationale.pdf

### 35.4 Why a direct numerical decoding is not yet justified

The available evidence raises, but does not resolve, several
questions:

1. Can the BPHS form `युग्` be established grammatically and
   textually as the Bhūtasaṃkhyā word `yuga` listed as four
   in the *Pañcasiddhāntikā*?
2. Is the distinct `yuj` listed in Sarma's discussion of
   Piṅgala's *Chandaḥsūtra* relevant at all to the BPHS form,
   or is the similarity only superficial?
3. Is `खाग्नियुग्` intended as a place-value sequence at all?
4. If it is a place-value sequence, is the right-to-left
   convention applicable to this exact compound and context?
5. What is the precise grammatical relationship between
   `खाग्नियुग्` and `लवाः`?
6. What angular unit does `लव` carry in this particular
   procedure? The term and its conversion must be established
   from the relevant textual context, not borrowed from an
   unrelated metrological system.

A hypothetical digit sequence must not be promoted into a result
until the lexical identity, compound structure, place-value
convention, and unit are independently established.

### 35.5 Modern translation differences

The currently located digital translations do not agree:

- Enjoy Learning Sanskrit renders the eighth-sign clause as
  thirty minutes being applicable.
- Siva.sh renders it as adding a figure of thirty to the degrees
  or related quantity.
- Eternal Evals renders the expression as forty-three parts.

These are modern translations or explanations, not independent
Sanskrit manuscript witnesses. Their disagreement is evidence that
the numerical interpretation is unsettled; it is not proof for
any one value.

References:

- https://enjoylearningsanskrit.com/scriptures/parashara/chapter-26/
- https://www.siva.sh/brihat-parashara-hora-shastra/26/10
- https://eternalevals.com/texts/bphs/26.10

### 35.6 Provisional decision

The word-numeral hypothesis is worth investigating, because
`kha` and `agni` have established numerical associations and
astronomical Sanskrit literature uses Bhūtasaṃkhyā.

However, the available evidence does not establish the exact
reading or numerical function of `युग्` in this BPHS compound.
It also does not establish the intended unit or the complete
eighth-sign operation.

Therefore:

- Do not assign `खाग्नियुग्` the value 30, 43, 230, or 430.
- Do not infer a Saturn eighth-sign formula from a modern
  translation alone.
- Do not change `_base_speculum()` or any quantitative Drishti
  implementation on this evidence.
- Keep `quantitative_drishti()` experimental.
- Keep `drik_bala_aggregation="not_calculated"`.
- Keep `CLASSICAL_RULES` empty.

### 35.7 Required next verification

1. Verify the exact printed Sanskrit reading on Santhanam's
   page 256, including the final compound and its sandhi.
2. Check whether the relevant edition supplies a commentary,
   footnote, or glossary explaining `खाग्नियुग्`.
3. Establish the lexical and grammatical identity of `युग्`
   in this compound before assigning a number.
4. Establish the angular meaning of `लव` in the same textual
   procedure.
5. Compare any proposed reading against the complete Saturn
   procedure and its surrounding verses.
6. Only after these checks, test a numerical interpretation
   against independently calculated examples.

Until then, `खाग्नियुग्` remains unresolved and is not an
executable numerical specification.

## Section 36 — BPHS 26.10 `लवाः`: Lexical Range and Unit Identification

### 36.1 Scope

This section investigates the meaning and possible angular unit of `लवाः`
in BPHS 26.10. It distinguishes lexical possibilities from a contextually
verified technical meaning.

The central question is not whether Sanskrit sources ever use `lava`
as an angular measure. They do. The question is whether that meaning,
and a specific magnitude, can be established for this exact BPHS passage.

No executable rule or numerical interpretation is authorized by this section.

### 36.2 BPHS 26.10 textual context

The commonly available digital Sanskrit reading is:

`एकभे नवभे भागा भुक्ता भोग्या द्विसंगुणाः ।
द्विभेंऽशार्धोनिताः षष्टिरष्टभे खाग्नियुग् लवाः ॥`

The final expression contains `लवाः`, but its precise syntactic and
quantitative relationship to `खाग्नियुग्` remains unresolved.

Digital transcriptions are comparison aids, not independent manuscript
witnesses. The printed Sanskrit page 256 of the Santhanam edition has
not yet received direct visual confirmation in this audit.

Reference:
- Enjoy Learning Sanskrit, BPHS 26.10:
  https://enjoylearningsanskrit.com/scriptures/parashara/chapter-26/
- Karma Sakha, BPHS Chapter 26:
  https://karmasakha.com/texts/brihat-parashara-hora-shastra/26

### 36.3 Lexical evidence: more than one meaning of `lava`

The Apte and Monier-Williams dictionary material available through
Kosha lists several meanings of `लव`:

- a small portion, fragment or particle;
- a minute division of time;
- a degree in astronomy.

The astronomical meaning is therefore lexically attested. However,
the same dictionary entry also preserves non-angular meanings. A
dictionary entry establishes semantic possibility, not the intended
meaning in every occurrence.

Reference:
https://kosha.sanskrit.today/word/sa/%E0%A4%B2%E0%A4%B5

The dictionary evidence does not establish that BPHS 26.10 uses
`लव` as a degree, minute, second, Virupa or Shashtiamsa.

### 36.4 Angular usage in a later astronomical source

The CBSE textbook *Knowledge Traditions & Practices of India* reproduces
an angular-measurement convention from Śaṅkara Varman's
*Sadratnamālā*:

- 60 liptikās = 1 lava;
- 1 lava is identified with 1 bhāga (degree);
- 30 lavas = 1 rāśi.

This is useful evidence that `lava` can denote a degree in an
astronomical context.

It is not direct evidence for the exact unit intended in BPHS 26.10.
The source is a later astronomical work and its convention must not
silently be projected onto the BPHS passage.

Reference:
https://cbseacademic.nic.in/web_material/Circulars/2012/68_KTPI/Module_1.pdf

### 36.5 Distinguishing `lava` from `Virupa`

Santhanam's commentary on printed page 257 states:

`Virupa` denotes `Shashtiamsas` or `Kalas`, and 60 such units make
one `Rupa`.

This is an explicit statement about `Virupa`.

It does not state that `lava` and `Virupa` are interchangeable.
Nor does it establish that every occurrence of `लव` in Chapter 26
must be converted into a Virupa quantity.

The simple special-aspect additions on printed page 258 separately
use the English term `Virupas`. This terminology must remain distinct
from the Sanskrit `लवाः` in verse 26.10 until a source explicitly
connects them.

Primary edition reference:
R. Santhanam, *Brihat Parasara Hora Sastra*, Vol. I,
Ranjan Publications, Chapter 26, printed pp. 256–258.
Available PDF:
https://storage.yandexcloud.net/j108/library/hr6fkynz/Maharishi_Parashara_-_Brihat_Parasara_Hora_Sastra_%28Vol._1%29.pdf

### 36.6 Internal Chapter 26 comparison: verse 26.11

The digital reading of verse 26.11 contains:

`षष्टिरत्र लवोनिता`

The compound `लवोनिता` is relevant because it appears in another
quantitative rule in the same chapter.

However, available English renderings differ in their treatment of
the quantity and its unit. Santhanam's printed English rendering
uses the broader expression "degrees etc." in the Mars rule, while
some modern digital translations render the expression using
minutes.

This disagreement prevents verse 26.11 from serving as an
unambiguous conversion key for `लवाः` in verse 26.10.

A shared chapter context is useful evidence, but it does not by
itself prove that every occurrence has an identical technical
magnitude or grammatical function.

### 36.7 Evidence assessment

Established:

1. `lava` has an attested astronomical meaning of degree in
   Sanskrit lexicographical material.
2. A later astronomical convention explicitly equates one lava
   with one bhāga (degree).
3. Santhanam explicitly defines `Virupa` as Shashtiamsa or Kala
   and gives 60 such units per Rupa.
4. The available Santhanam commentary does not explicitly equate
   `lava` with `Virupa`.
5. BPHS 26.10's final expression remains textually and
   quantitatively unresolved.

Not established:

1. That BPHS 26.10 uses `लवाः` specifically as degrees.
2. That `लवाः` means minutes or seconds in this verse.
3. That `लवाः` and `Virupa` are equivalent.
4. That the later Sadratnamālā degree convention applies unchanged
   to this BPHS passage.
5. That a particular numerical conversion can be used in code.

### 36.8 Open verification questions

1. What is the exact printed Sanskrit reading on Santhanam page 256?
2. Does the edition provide a commentary or note specifically
   identifying the unit `लव` in verse 26.10?
3. Can an earlier or independent commentary identify the unit
   without relying on a modern English translation?
4. Does the grammatical construction connect `खाग्नियुग्` directly
   with `लवाः`, and what quantity does that construction describe?
5. Can the same unit be independently established from the
   relevant Sanskrit astronomical tradition used by this passage?

### 36.9 Implementation boundary

No unit conversion is authorized.

Do not equate `लवाः` with degrees, minutes, Kalas, Shashtiamsas
or Virupas in production code on the basis of this section.

Keep the quantitative Drishti implementation experimental.
Keep `drik_bala_aggregation` as `not_calculated`.
Keep `CLASSICAL_RULES={}`.

The next source task is to establish the exact printed reading,
commentarial explanation and grammatical relationship of
`खाग्नियुग् लवाः` before assigning a numerical value.

### 36.10 Cross-source angular-unit relationship: lava, liptikā and kalā

A more specific later-source comparison is available in the CBSE
textbook *Knowledge Traditions & Practices of India*, in its account
of Śaṅkara Varman's *Sadratnamālā* 2.4.

The published unit sequence is:

- 60 pratatparās = 1 tatparā;
- 60 tatparās = 1 viliptikā;
- 60 viliptikās = 1 liptikā (also called kalā);
- 60 liptikās = 1 lava (also called bhāga, a degree);
- 30 lavas = 1 rāśi.

This is explicit evidence that in the cited Sadratnamālā angular
system, one lava is one degree and one liptikā/kalā is one sixtieth
of a degree.

The same textbook identifies Śaṅkara Varman as a late eighteenth-
century astronomer and attributes the sequence to Sadratnamālā 2.4.
This is a later astronomical convention, not a BPHS commentary.

A conditional cross-source comparison is possible:

- Sadratnamālā: 1 lava = 60 liptikās; liptikā is also called kalā.
- Santhanam's BPHS commentary, printed page 257: Virupa is described
  as Shashtiamsa or Kala, with 60 such units making one Rupa.

If the word `kalā` is being used with the same angular-unit meaning
in both passages, the two descriptions would make one Sadratnamālā
lava equal to 60 Santhanam Virupas.

That is a comparison between two source conventions. It does not
prove that BPHS 26.10 uses `lava` in this exact sense, nor that the
BPHS verse intends the same conversion.

The conditional relationship must therefore not be implemented as
a BPHS conversion rule.

Source:
CBSE, *Knowledge Traditions & Practices of India*, Module 1,
“Astronomy in India”, section quoting Śaṅkara Varman,
*Sadratnamālā* 2.4:
https://cbseacademic.nic.in/web_material/Circulars/2012/68_KTPI/Module_1.pdf

### 36.11 Verse 26.11 does not independently settle the unit

The phrase `षष्टिरत्र लवोनिता` in BPHS 26.11 is an important
internal comparison, but its translations are not uniform.

For example:
- Enjoy Learning Sanskrit renders the relevant quantity using
  “minutes” in its English translation.
- Siva.sh uses “degrees etc.” in its English rendering.
- Vedic Pupil presents its own translation of the Sanskrit rule.

These are modern translations of the same textual tradition, not
independent manuscript witnesses. Their disagreement cannot decide
the unit by vote.

The dictionary evidence and the later Sadratnamālā convention make
an angular reading of `lava` plausible. The exact BPHS usage still
requires grammatical and source-context verification.

References:
- Enjoy Learning Sanskrit, BPHS 26.11:
  https://enjoylearningsanskrit.com/scriptures/parashara/chapter-26/
- Siva.sh, BPHS 26.11:
  https://www.siva.sh/brihat-parashara-hora-shastra/26/11
- Vedic Pupil, BPHS Chapter 26:
  https://vedicpupil.in/library/books/brihat-parashara-hora-shastra/chapter-26

## Section 37 — खाग्नियुग्: Conservative Text and Grammar Assessment

### 37.1 Transmitted reading

The commonly available digital Sanskrit reading is:

`खाग्नियुग् लवाः`

The corresponding transliteration is:

`khāgniyug lavāḥ`

This audit retains the transmitted reading as found in the
available digital text. It does not silently change `ग्` to `क्`.

Direct visual confirmation of the Sanskrit printed on Santhanam
page 256 remains outstanding.

### 37.2 Lexical distinction: युग and युज्

The following possibilities must be kept distinct:

1. `युग` is a nominal form with meanings including yoke, pair
   and age. Some Bhūtasaṃkhyā lists also assign it the value four.
2. `युज्` is a verbal root meaning to join or yoke. Its forms
   and compound-final behavior are governed by Sanskrit grammar.

The existence of both lexical entries does not establish that
the final element of `खाग्नियुग्` is derived from either one.

### 37.3 What the grammatical example actually establishes

Pāṇini 7.1.71, `युजेरसमासे`, distinguishes the behavior of
`युज्` outside a compound from its behavior inside a compound.

The Kāśikā explanation gives the compound forms:

`अश्वयुक्, अश्वयुजौ, अश्वयुजः`

The first form is particularly relevant: the compound-final
form is `युक्`, with `क्`, not `युग्`, with `ग्`.

This is positive evidence for the actual grammatical form
illustrated by the cited rule. It does not support treating
the transmitted `युग्` in `खाग्नियुग्` as automatically
equivalent to compound-final `युक्`.

No emendation from `युग्` to `युक्` is authorized by this
comparison.

### 37.4 Reassessment of the proposed युज् interpretation

A previous hypothesis proposed segmenting the expression as
`ख-अग्नि-युज्`, treating `ख` and `अग्नि` as numerical words
and the final element as a joining expression.

That hypothesis is not established.

The grammatical example `अश्वयुक्` shows that the expected
compound-final form cited for `युज्` is `युक्`, not the
transmitted `युग्`.

Without a documented textual variant, a specific grammatical
derivation, or an independent commentary explaining this
reading, the proposed `युज्` analysis cannot be used to derive
the number 30.

It is therefore classified as an unsupported alternative,
not as a plausible established explanation.

### 37.5 Bhūtasaṃkhyā evidence does not settle the compound

The Pañcasiddhāntikā study records `ख` among words for zero,
`अग्नि` among words for three, and `युग` among words for four.

These lexical attestations show that the words can carry
numerical values in appropriate Bhūtasaṃkhyā contexts.

They do not prove that `खाग्नियुग्` is a sequence of three
independent numerical words, nor do they establish the
syntactic relationship among its elements.

The convention `अङ्कानां वामतो गतिः` must not be applied
until the numerical-word analysis itself is established.

### 37.6 Comparison with Santhanam's English explanation

The digital text extraction of Santhanam's English explanation
for the Saturn rule on printed page 256 reports an addition
of 30 to the degrees etc. when the stated sign-difference
condition is met.

This English explanation is relevant contextual evidence.

It does not, by itself, prove that the Sanskrit compound
`खाग्नियुग्` encodes 30, or establish a grammatical derivation
for that value.

The extracted PDF text is not a substitute for direct
inspection of the printed Sanskrit and English page.

### 37.7 Evidence still required

1. Direct visual confirmation of the Sanskrit reading on
   Santhanam printed page 256.
2. Confirmation whether the printed reading is `युग्`,
   `युक्`, or another form.
3. An independently attested textual variant, if one exists.
4. A grammatical derivation that accounts for the actual
   transmitted consonants.
5. An independent Sanskrit commentary explaining the compound
   and its numerical significance.
6. Reconciliation of the Sanskrit explanation with Santhanam's
   English rendering.

### 37.8 Current conclusion and implementation boundary

The proposed `ख-अग्नि-युज्` derivation is unsupported by the
grammatical example presently examined. It must not be used
to establish the value 30.

The Bhūtasaṃkhyā reading involving `युग` is also unproven
for this compound.

The exact meaning and numerical value of `खाग्नियुग्` remain
unresolved.

Do not emend the transmitted reading.
Do not assign 30, 43, or another numerical value from this
section.
Do not implement a numerical value or conversion from this
unresolved passage.

Keep quantitative Drishti experimental.
Keep `drik_bala_aggregation` as `not_calculated`.
Keep `CLASSICAL_RULES={}`.

### 37.9 References

- Pāṇini 7.1.71, `युजेरसमासे`, with Kāśikā explanation
  showing `अश्वयुक्, अश्वयुजौ, अश्वयुजः`:
  https://sanskritvidya.com/panini/7/1/71

- Alternate presentation of Pāṇini 7.1.71 and its
  compound forms:
  https://www.ashtadhyayi.com/vasu_english/26

- Neugebauer and Pingree, *The Pañcasiddhāntikā of Varāhamihira*,
  Part I, Bhūtasaṃkhyā discussion:
  https://publ.royalacademy.dk/backend/web/uploads/2019-07-23/AFL%202/SH_6_00_00_1970-1973_6473/SH_6_01_01_1970_742.pdf

- R. Santhanam, *Brihat Parasara Hora Sastra*, Vol. I,
  Chapter 26, printed page 256:
  https://storage.yandexcloud.net/j108/library/hr6fkynz/Maharishi_Parashara_-_Brihat_Parasara_Hora_Sastra_%28Vol._1%29.pdf

## Section 38 — BPHS 26.10: Digital Text Comparison and Khemraj Variant Lead

### 38.1 Purpose and evidence boundary

This section compares accessible digital Sanskrit transcriptions of
BPHS Chapter 26, verse 10. It records transmitted readings and
reported edition relationships.

A website transcription is not automatically an independent
manuscript witness. A source's statement that it consulted a printed
edition is not equivalent to direct inspection of that edition.

### 38.2 Common reading in the digital transcriptions examined

The following sources display the first pāda as:

`एकभे नवभे भागा भुक्ता भोग्या द्विसंगुणाः`

The second pāda is displayed as:

`द्विभेंऽशार्धोनिताः षष्टिरष्टभे खाग्नियुग् लवाः`

Sources examined include:

- Sanskrit Wikisource, BPHS Chapter 26.
- TransLiteral Foundations, BPHS Chapter 26.
- SanskritDocuments, BPHS Chapters 21–30.
- Pramāṇa, Bṛhatparāśarahorāśāstra 26.
- Enjoy Learning Sanskrit, Chapter 26.
- Siva.sh, Chapter 26.
- Karma Sakha, Chapter 26.
- Arshavela, Chapter 26.

These sources provide evidence for the circulation of this digital
reading. Their textual independence and underlying printed or
manuscript sources have not been established.

### 38.3 KALKAISA report of the Khemraj Shrikrishnadas edition

KALKAISA states that its Sanskrit base text and chapter-verse
numbering were checked against R. Santhanam's edition (Ranjan
Publications, Volume I), and that the Khemraj Shrikrishnadas edition
(1989) places the corresponding passage in the earlier section,
Chapter 15.

Its displayed first pāda is:

`एकभे नवभे भागा युक्ता द्विगुणाः द्विभे`

Its displayed second pāda is:

`अंशार्धोनिताः षष्टिरष्टभे खाग्नियुग् लवाः`

This differs from the common digital first-pāda reading recorded in
Section 38.2. The final expression `खाग्नियुग् लवाः` is nevertheless
retained in the displayed second pāda.

KALKAISA also states that the printed text of verses 9–12 is unclear
in some places and that textual checking is ongoing.

### 38.4 Status of the reported variant

The KALKAISA presentation is a useful lead to a possible
edition-level variant in the first pāda of verse 26.10.

However, the page does not provide a page image, a page number for
the Khemraj edition, a diplomatic transcription protocol, or a
manuscript apparatus for this verse.

Therefore:

1. The displayed first-pāda difference is recorded as a reported digital variant.
2. It is not yet verified against the printed Khemraj edition.
3. It does not establish a variant in the final expression
   `खाग्नियुग्`.
4. It does not establish the numerical value or grammatical
   derivation of `खाग्नियुग्`.

The KALKAISA statement that it checked the Santhanam and Khemraj
editions is attributed to that website; it is not treated here as
direct independent verification.

### 38.5 Commentary and independent-witness search

The searches conducted for this section did not locate an
independent Sanskrit commentary that explicitly explains the
compound `खाग्नियुग्` or derives its numerical value.

The accessible sources mainly provide the verse, a transcription,
or a modern translation. Repetition of the same reading across
digital websites cannot establish independent manuscript agreement.

No commentary-based derivation is therefore available for
implementation.

### 38.6 Evidence required to advance the textual question

1. Direct inspection of the relevant printed Santhanam page.
2. Direct inspection of the corresponding Khemraj Shrikrishnadas
   1989 printed page.
3. Exact page and chapter mapping for both editions.
4. Identification of the source edition used by each digital
   transcription, where possible.
5. An independently sourced Sanskrit commentary or manuscript
   reading that explains `खाग्नियुग्`.

### 38.7 Current conclusion and implementation boundary

A reported first-pāda variant has been identified in the KALKAISA
presentation. The final expression `खाग्नियुग्` remains unchanged
in the displayed readings examined for this section.

The Khemraj edition variant remains unverified against its printed
source. No independent Sanskrit commentary explaining
`खाग्नियुग्` has been located in this search.

The meaning and numerical value of `खाग्नियुग्` remain unresolved.

Do not use this reported variant to derive a numerical value.
Do not emend the transmitted final expression.
Do not implement a numerical value or conversion from this evidence.

Keep quantitative Drishti experimental.
Keep `drik_bala_aggregation` as `not_calculated`.
Keep `CLASSICAL_RULES={}`.

### 38.8 References

- KALKAISA, BPHS Chapter 26, including its stated comparison with
  the Santhanam and Khemraj Shrikrishnadas editions:
  https://kalkaisa.com/hi/shodh/granth/brihat-parashara-hora/26

- Sanskrit Wikisource, BPHS Chapter 26:
  https://sa.wikisource.org/wiki/बृहत्पाराशरहोराशास्त्रम्/अध्यायः_२६_(ग्रहस्फुटदृष्टिकथनाध्ययाः)

- SanskritDocuments, BPHS Chapters 21–30:
  https://sanskritdocuments.org/doc_z_misc_sociology_astrology/par2130.html

- TransLiteral Foundations, BPHS Chapter 26:
  https://www.transliteral.org/pages/z110720153702/view

- Pramāṇa, Bṛhatparāśarahorāśāstra 26:
  https://indike.org/pramana/in.astro.hora.yavana.brhatparasara.26

- Enjoy Learning Sanskrit, BPHS Chapter 26:
  https://enjoylearningsanskrit.com/scriptures/parashara/chapter-26/

- Siva.sh, BPHS Chapter 26:
  https://www.siva.sh/brihat-parashara-hora-shastra/26/10

- Karma Sakha, BPHS Chapter 26:
  https://karmasakha.com/texts/brihat-parashara-hora-shastra/26

- Arshavela, BPHS Chapter 26:
  https://arshavela.com/text/j-bphs/26

## Section 39 — Khemraj 1989: Special Drishti Increments in Uttara Khanda Chapter 6

### 39.1 Edition identification and limits of the available copy

The archive OCR search-text file identifies the edition as:

- Title: *Bṛhatpārāśarahorāśāstram*.
- Text attribution in the OCR: Paṇḍit Tārā Chandra Śāstrī.
- Hindi commentary attribution: Paṇḍit Kāmākhyā Prasād Śarmā.
- Publisher: Khemraj Shrikrishnadas Prakashan, Bombay.
- Edition statement: 1989 CE / Vikrama Saṃvat 2046.

These details appear in the OCR title matter. The archive item is catalogued at:

https://archive.org/details/SxHs_brihat-parashara-hora-shastram-of-pt.-tara-chandra-shastri-with-hindi-tika-by-pt

The text examined for this section is the archive's OCR search-text extraction, not a direct visual reading of the printed leaves. The title-page and relevant body-page images have not been independently inspected here. OCR errors, line segmentation, and uncertain character recognition therefore remain possible.

The OCR pagination around the relevant passage includes printed page numbers 546–548. The chapter heading identifies the passage as Uttara Khanda, Chapter 6 (`उत्तरखण्डे षष्ठोऽध्यायः`), under the topic of planetary strength.

### 39.2 Sanskrit passage and the accompanying Hindi explanation

The OCR at lines 5823–5825 contains Sanskrit verses 3–7 of the chapter's Drishti calculation passage. The OCR reading of verse 7 includes:

`शनिदेबेज्यभौमानामादौ दृष्टिःस्फुटा भवेत्`

The forms `देबेज्य` and `दृष्टिः` are retained here only as OCR output; they may represent recognition errors. They are not silently emended into a critical Sanskrit text.

The Hindi commentary at OCR line 5836 explicitly explains the special additions. Its operative wording is:

- For Saturn, add 45 to the obtained Drishti for the third and tenth positions.
- For Jupiter, add 30 for the fifth and ninth positions.
- For Mars, add 15 for the fourth and eighth positions.

The OCR wording reads:

`शनि, गरु, मंगल की दृष्टि का विशेष प्रकार कहा जाता है। पहने कटी हई रीति से यदि शनि की दष्ट सिद्ध करनाहो तो शणनिसे ३ ओर दसवें भाव की प्राप्त टष्टिमे ४५ ओौर मिलाना। गुर से पंचम, नवम भाव की दृष्टिहो तो ३० ओर मिलाना। मंगल से चौथे, आयवे भावकीदृष्टिहो तो १५ ओर मिलाना तो स्पष्ट दृष्टि होती है।।`

This is a Hindi-commentary statement in the scanned edition's OCR. It is not a claim that the Sanskrit verse 7, as currently OCR-read, independently spells out all three numerical increments.

### 39.3 Comparison with the Santhanam simple-increment procedure

The increments recorded in this Khemraj edition's Hindi commentary agree in substance with the simple special-increment procedure previously documented from Santhanam's printed page 258:

| Planet | Special positions stated in the commentary | Addition |
|---|---|---:|
| Saturn | Third and tenth | 45 |
| Jupiter | Fifth and ninth | 30 |
| Mars | Fourth and eighth | 15 |

This agreement is useful corroborative evidence that the three planet-specific increments occur in both edition-level evidence streams examined in this audit.

The evidential qualifications remain important:

1. The present Khemraj evidence is OCR-derived; direct visual inspection of the printed pages remains outstanding.
2. The Hindi commentary is not itself an independent Sanskrit manuscript witness.
3. Agreement on the three increments does not establish every detail of the underlying calculation, including interval endpoints, inclusive boundaries, normalization, or any upper cap.
4. This passage belongs to Uttara Khanda Chapter 6 in the identified Khemraj edition. It must not be conflated with the edition's separate Pūrva Khanda Chapter 4 discussion of general Drishti distinctions.
5. This passage does not identify or explain the compound `खाग्नियुग्` in BPHS 26.10.

### 39.4 Relationship to `खाग्नियुग् लवाः`

The Khemraj OCR passage supports the existence of the special additions 45, 30, and 15 in the Hindi commentary's explanation of planetary Drishti calculation.

It does not establish:

- a grammatical segmentation or numerical decoding of `खाग्नियुग्`;
- that `खाग्नियुग्` means 30, 43, or any other number;
- the metrological value of `लव`;
- a conversion between `लव`, virūpa, ṣaṣṭy-aṃśa, or another unit;
- that the special additions in this commentary are the same textual or computational quantity as the unresolved expression in BPHS 26.10.

The unresolved textual and unit questions in Sections 35–38 therefore remain unresolved.

### 39.5 Implementation boundary

This evidence strengthens the documentation for the three planet-specific special increments, but it does not authorize a broader implementation change.

Until the printed pages and the complete computational procedure are verified:

- Do not infer unresolved interval endpoints or boundary inclusivity.
- Do not infer a 60-virūpa cap from this passage.
- Do not derive a value or unit for `खाग्नियुग् लवाः` from these increments.
- Keep quantitative Drishti experimental.
- Keep `drik_bala_aggregation` as `not_calculated`.
- Keep `CLASSICAL_RULES={}`.
- No executable code change is made by this section.

### 39.6 References and evidence locations

- Internet Archive item, *Bṛhatpārāśarahorāśāstram* with Hindi commentary, attributed in the OCR to Tārā Chandra Śāstrī and Kamākhyā Prasād Śarmā; Khemraj Shrikrishnadas Prakashan, Bombay; edition statement 1989 / Vikrama Saṃvat 2046:
  https://archive.org/details/SxHs_brihat-parashara-hora-shastram-of-pt.-tara-chandra-shastri-with-hindi-tika-by-pt
- Local OCR extraction examined: `khemaraja_hocr_searchtext.txt`, title matter lines 1–12; Drishti calculation passage lines 5823–5825; Hindi commentary on special increments line 5836. These are OCR line references, not printed-page line numbers.
- Earlier Santhanam evidence: Section 33 of this audit, concerning the simple special-increment procedure on printed page 258.

## Section 40 — Parallel Subodhini Commentary Evidence for Special Drishti Increments

### 40.1 Scope and source identity

A publicly accessible Wikisource transcription of
*Śrīmad Bṛhatpārāśarāhorāśāstram (Subodhinīṭīkāsahitam)*
contains Sanskrit commentary and Hindi explanation concerning the
special Drishti increments associated with Saturn, Jupiter, and Mars.

This is a parallel published edition/commentarial witness. It is
not the same bibliographical edition as the Khemraj Shrikrishnadas
1989 edition attributed to Pt. Tara Chandra Shastri with Hindi
commentary by Pt. Kamakhya Prasad Sharma.

It must not be represented as direct visual confirmation of the
Khemraj printed page or as an independent manuscript witness.

### 40.2 Sanskrit commentary evidence

The Wikisource digital transcription records the following readings:

- `शरवेदाः ४५` associated with Saturn.
- `खरामाः ३०` associated with Jupiter.
- `तिथयः १५` associated with Mars.

The surrounding commentary associates these increments with:

- Saturn: third and tenth places.
- Jupiter: fifth and ninth places.
- Mars: fourth and eighth places.

The transcription contains imperfect or uncertain characters.
The readings are recorded as digital evidence, not silently
normalized into a new diplomatic transcription.

### 40.3 Hindi commentary evidence

The same digital page contains Hindi explanatory commentary
describing the special increments for Saturn, Jupiter, and Mars.
Its recoverable text supports adding 45, 30, and 15 respectively
to the previously described ordinary Drishti calculation.

This is parallel commentary evidence. It does not establish
identical wording or editorial history in the Khemraj edition.

### 40.4 Relationship to Khemraj 1989

Section 39 records the Khemraj archive OCR commentary:

- Saturn: +45 for the third and tenth places.
- Jupiter: +30 for the fifth and ninth places.
- Mars: +15 for the fourth and eighth places.

The Subodhini transcription provides a separate published
commentarial parallel for this pattern.

The Khemraj record remains OCR-derived evidence. The Subodhini
record remains a digital transcription. Neither should be
misrepresented as a newly verified manuscript collation.

### 40.5 Evidentiary conclusion

The recorded evidence now includes:

1. Santhanam/Ranjan Vol. I digital text and its recorded English
   explanation.
2. Khemraj 1989 archive OCR of the Hindi commentary, documented
   in Section 39.
3. The parallel Subodhini commentary transcription on Wikisource.

Together these sources strengthen the evidence for the simple
planet-specific increment pattern:

- Saturn: +45.
- Jupiter: +30.
- Mars: +15.

They do not resolve every computational detail of the procedure.

### 40.6 Unresolved computational questions

This evidence does not authorize assumptions about:

- inclusion or exclusion of interval endpoints;
- continuous angular boundary conventions;
- normalization or wraparound;
- upper caps or clipping;
- conversion between degrees, kalā, virūpa, or other units;
- the interpretation or numerical derivation of `खाग्नियुग्`;
- equivalence between the simple increment procedure and every
  detailed rule elsewhere in the chapter.

No unresolved value or boundary is inferred from this
commentarial agreement.

### 40.7 Implementation boundary

No executable Drishti rule is added by this section.

Preserve the existing safeguards:

- `CLASSICAL_RULES = {}`
- `drik_bala_aggregation = "not_calculated"`
- quantitative Drishti remains experimental;
- no unverified endpoint, unit, normalization, or cap is implemented.

### 40.8 Source reference

Wikisource, *Śrīmadbṛhatpārāśarahorāśāstram
(Subodhinīṭīkāsahitam)*, digital transcription, commentary around
the special Drishti discussion and verse 6.

https://sa.wikisource.org/wiki/श्रीमद्बृहत्पाराशरहोराशास्त्रम्_(सुबोधिनीटीकासहितम्)

This is a secondary digital access point. Its edition identity
must remain distinct from the Khemraj 1989 edition discussed
in Section 39.

## Section 41 — BPHS 26.10: Digital Translation Disagreement and the Unresolved Reading of Khāgniyug

### 41.1 Common digital Sanskrit reading

The following reading is displayed by multiple digital sources:

`एकभे नवभे भागा भुक्ता भोग्या द्विसंगुणाः ।
द्विभेंऽशार्धोनिताः षष्टिरष्टभे खाग्नियुग् लवाः ॥ १०॥`

The Wikisource chapter transcription and Enjoy Learning Sanskrit
display this reading. Their agreement establishes a common digital
reading, not independent manuscript agreement.

### 41.2 Translation assigning thirty

Enjoy Learning Sanskrit translates the eighth-sign expression as
thirty minutes being applicable.

Siva.sh also gives an English explanation that adds a figure of
thirty in the eighth-sign condition.

These are modern translations of the same Sanskrit passage.
They do not independently establish the lexical derivation of
`खाग्नियुग्`, nor do they establish the historical unit intended
by `लवाः`.

### 41.3 Conflicting digital interpretation assigning forty-three

Eternal Evals presents the eighth-sign expression as forty-three
parts.

The accessible page does not provide a textual apparatus,
manuscript reading, commentary citation, or derivation supporting
this interpretation.

Therefore, forty-three is recorded as a conflicting modern
digital interpretation only. It is not accepted as an established
reading or numerical rule.

### 41.4 Additional digital textual variant

KALKAISA displays a variant first pāda:

`एकभे नवभे भागा युक्ता द्विगुणाः द्विभे`

Its second pāda retains:

`अंशार्धोनिताः षष्टिरष्टभे खाग्नियुग् लवाः`

This is a reported digital variant. It has not been verified
against a printed page or an independently collated manuscript.

It must not be silently substituted for the common digital
reading recorded in Section 38 and this section.

### 41.5 Translation and grammatical limitations

The expression `खाग्नियुग्` remains unresolved.

The available digital translations do not demonstrate:

- a defensible compound analysis of `खाग्नियुग्`;
- a source-based derivation of thirty or forty-three;
- the precise metrological meaning of `लवाः`;
- whether the translated numerical value is expressed in degrees,
  minutes, kalā, virūpa, or another unit;
- whether the eighth-sign instruction is an additive operation
  on the same quantity described in the preceding pāda.

The phrase `द्विभेंऽशार्धोनिताः षष्टि` also requires careful
grammatical and computational analysis. A modern translation
alone cannot settle the exact operation or unit.

### 41.6 Evidence classification

The current evidence should be classified as follows:

1. Common digital Sanskrit transcription: established as a
   frequently reproduced digital reading, not as a critical edition.
2. Thirty interpretation: present in modern digital translations.
3. Forty-three interpretation: present in one located modern
   digital presentation, without a displayed derivation.
4. KALKAISA first-pāda variant: a digital variant report awaiting
   printed-source verification.
5. Exact lexical and metrological derivation: unresolved.

No source located in this comparison supplies a sufficient
critical apparatus to settle these disagreements.

### 41.7 Implementation boundary

Neither thirty nor forty-three is authorized as an executable
value by this section.

Do not change:

- `CLASSICAL_RULES = {}`
- `drik_bala_aggregation = "not_calculated"`
- the experimental status of quantitative Drishti.

No unit conversion, numerical substitution, compound emendation,
or boundary rule is introduced.

### 41.8 Digital source references

- Sanskrit Wikisource, BPHS Chapter 26, verse 10:
  https://sa.wikisource.org/wiki/बृहत्पाराशरहोराशास्त्रम्/अध्यायः_२६_(ग्रहस्फुटदृष्टिकथनाध्ययाः)

- Enjoy Learning Sanskrit, Chapter 26:
  https://enjoylearningsanskrit.com/scriptures/parashara/chapter-26/

- Siva.sh, BPHS 26.10:
  https://www.siva.sh/brihat-parashara-hora-shastra/26/10

- Eternal Evals, BPHS 26.10:
  https://eternalevals.com/texts/bphs/26.10

- KALKAISA, BPHS Chapter 26:
  https://kalkaisa.com/en/shodh/granth/brihat-parashara-hora/26

These are digital access and translation sources, not a set of
independent manuscript witnesses.

## Section 42 — BPHS 26.9–13: Planet-Specific Scope and Grammatical Continuity

### 42.1 Scope of the passage

The digital Sanskrit chapter presents the following sequence:

- Verse 26.9 ends with `शनौ द्रष्टरि`.
- Verse 26.10 gives additional positional rules without repeating
  the name of the aspecting planet.
- Verse 26.11 explicitly introduces `भौमस्य`.
- Verse 26.12 explicitly introduces `जीवस्य`.
- Verse 26.13 concludes with `रव्यादिखेटानाम्`.

This sequence must be read as a continuous passage rather than
as five unrelated computational instructions.

### 42.2 Grammatical construction in verse 26.9

The relevant ending is:

`एवं राश्यादिके शेषे शनौ द्रष्टरि भो द्विज`

The expressions `शनौ` and `द्रष्टरि` are both locative
singular forms.

The construction identifies Saturn as the aspecting planet
in the stated remainder-based calculation.

The phrase therefore provides the planetary context for the
following special rules. It is not merely an isolated mention
of Saturn.

The exact syntactic classification may be described cautiously
as a locative construction; the available grammatical evidence
does not require introducing an unsupported alternative reading.

### 42.3 Verse 26.10 inherits Saturn as the aspecting planet

Verse 26.10 begins:

`एकभे नवभे भागा भुक्ता भोग्या द्विसंगुणाः`

It does not independently name a planet.

Its position immediately after the Saturn qualification in
verse 26.9, together with the translations consulted, supports
reading verse 26.10 as the continuation of Saturn's special
aspect rules.

This is a contextual and grammatical scope conclusion.
It does not settle the disputed lexical or numerical meaning
of `खाग्नियुग्`.

### 42.4 Explicit transition to Mars in verse 26.11

Verse 26.11 begins:

`त्रिसप्तभे तु भौमस्य`

The genitive form `भौमस्य` explicitly identifies Mars.

The particle `तु` can carry a contrastive or continuative
force. The planetary transition, however, is established here
primarily by the explicit genitive `भौमस्य` and the sequence
of the verses, not by the particle alone.

Accordingly, verse 26.11 introduces the Mars-specific
calculation rather than continuing Saturn's rule.

### 42.5 Explicit transition to Jupiter in verse 26.12

Verse 26.12 begins:

`त्रिसप्तभे तु जीवस्य`

The genitive form `जीवस्य` identifies Jupiter.

The repeated construction with `तु` and the explicit
planetary name confirms a further transition in the sequence.

Verse 26.12 therefore gives Jupiter-specific rules.

### 42.6 General conclusion in verse 26.13

The concluding expression is:

`एवं रव्यादिखेटानां स्फुटा दृष्टिः प्रजायते`

`रव्यादिखेटानाम्` refers broadly to the planets beginning
with the Sun.

This concluding verse summarizes the exact planetary
aspect calculation described in the preceding passage.

It does not, by itself, supply missing numerical units,
boundary conventions, or a new computational formula.

### 42.7 Evidence comparison

The following sources support the contextual reading:

1. Sanskrit Wikisource displays the continuous sequence
   of verses 26.9–13.
2. VedicPupil explicitly labels verse 26.10 as Saturn's
   continuation and verses 26.11 and 26.12 as Mars and Jupiter.
3. Nithin Palal also presents the same planetary
   sequence and explicitly marks the working of the numerical
   rules as uncertain.
4. Enjoy Learning Sanskrit identifies `शनौ` and `द्रष्टरि`
   as locative singular forms in its grammatical analysis.

These are digital textual and explanatory sources.
They are not independent manuscript witnesses or a critical
edition.

### 42.8 Established scope and unresolved calculation

The evidence supports this limited classification:

- Verse 26.9: Saturn is the aspecting planet.
- Verse 26.10: continuation of Saturn's special rules.
- Verse 26.11: Mars-specific rules.
- Verse 26.12: Jupiter-specific rules.
- Verse 26.13: general conclusion for the planets.

This classification does not establish:

- the exact derivation of `खाग्नियुग्`;
- the metrological value of `लव`;
- the unit represented by the numerical expressions;
- exact continuous angular boundaries;
- inclusion or exclusion of boundary points;
- normalization or upper-cap conventions.

No numerical formula is authorized by this section.

### 42.9 Implementation boundary

Do not change:

- `CLASSICAL_RULES = {}`
- `drik_bala_aggregation = "not_calculated"`
- the experimental status of quantitative Drishti.

This section documents planetary scope and grammatical
continuity only. It introduces no executable rule.

### 42.10 Digital references

- Sanskrit Wikisource, BPHS Chapter 26:
  https://sa.wikisource.org/wiki/बृहत्पाराशरहोराशास्त्रम्/अध्यायः_२६_(ग्रहस्फुटदृष्टिकथनाध्ययाः)

- VedicPupil, BPHS Chapter 26:
  https://vedicpupil.in/library/books/brihat-parashara-hora-shastra/chapter-26

- Nithin Palal, BPHS Chapter 26:
  https://nithinpalal.com/granthalaya/horashastra/26

- Enjoy Learning Sanskrit, BPHS Chapter 26, verse 9:
  https://enjoylearningsanskrit.com/scriptures/parashara/chapter-26/verse-9/

These references support the contextual and grammatical
classification, not a final numerical implementation.

## Section 43 — Refinement of the Locative Construction in BPHS 26.9

### 43.1 The expression under review

The relevant expression is:

`शनौ द्रष्टरि`

Both forms are locative singular:

- `शनौ`: locative singular of `शनि`.
- `द्रष्टरि`: locative singular of the agent noun `द्रष्टृ`,
  meaning a seer, beholder, or aspecting agent in this context.

The morphology identifies the case forms. It does not, by
itself, determine the full syntactic construction.

### 43.2 Possible omitted copula

Whitney's Sanskrit Grammar, Section 303, discusses the locative
as a case of condition or accompanying circumstance and its
development into an absolute construction.

Section 303(d) specifically notes that the participle may be
omitted, with a copula such as `सति` understood.

On that grammatical basis, `शनौ द्रष्टरि` can plausibly be
understood as a nominal locative absolute with an omitted
copula:

`शनौ द्रष्टरि [सति]`

A cautious contextual rendering is:

"When Saturn is the aspecting planet."

This is a grammatical interpretation, not an explicit
additional word in the transmitted verse.

### 43.3 Limits of the grammatical conclusion

The proposed expansion with `[सति]` is explanatory and must
not be inserted into the Sanskrit text.

The two locative forms support the proposed construction,
but the grammar reference does not specifically discuss this
BPHS expression.

Therefore, the classification is plausible rather than
demonstrated by a direct traditional commentary on this verse.

The contextual interpretation is also supported by the
following verse sequence:

- Verse 26.10 continues without naming another planet.
- Verse 26.11 explicitly names `भौमस्य`.
- Verse 26.12 explicitly names `जीवस्य`.

The explicit planetary names and verse sequence provide
stronger evidence for the scope transitions than the particle
`तु` considered by itself.

### 43.4 Correction to the evidence description in Section 42

The phrase "Nithin Palal independently presents" has been
revised to "Nithin Palal also presents".

The latter describes another digital presentation without
implying an independent manuscript witness or independent
textual recension.

Digital presentations and translations must not be counted
as independent manuscript witnesses without evidence of
their textual genealogy.

### 43.5 Implementation boundary

This grammatical refinement does not authorize any numerical
Drishti formula.

Do not change:

- `CLASSICAL_RULES = {}`
- `drik_bala_aggregation = "not_calculated"`
- the experimental status of quantitative Drishti.

### 43.6 Grammar reference

- William Dwight Whitney, Sanskrit Grammar, Section 303(b-d):
  https://en.wikisource.org/wiki/Sanskrit_Grammar/Chapter_IV

The reference supports the general grammatical possibility
of an omitted copula in a locative absolute. It does not
constitute a direct commentary on BPHS 26.9.

## Section 44 — Separation of Exact Drishti Calculation and Drik Bala

### 44.1 Why the opening question requires a chapter-boundary check

BPHS 26.1 asks:

`भगवान् कतिधा दृष्टिर्बलं कतिविधं तथा ।`

The question mentions both the kinds of `दृष्टि` and the kinds of `बल`.

The chapter heading, however, is:

`अथ ग्रहस्फुटदृष्टिकथनाध्ययाः`

The chapter's verses 2–13 discuss sign-based and exact planetary aspects, the aspect intervals, and the special rules for Saturn, Mars and Jupiter.

Verse 26.13 concludes:

`एवं रव्यादिखेटानां स्फुटा दृष्टिः प्रजायते ।
तद्वशादेव भावानां जातकस्य फलं वदेत् ॥`

This conclusion concerns the production and application of exact planetary aspects. It does not itself state the complete sixfold planetary-strength calculation.

### 44.2 The following chapter explicitly introduces planetary strength

The next chapter is headed:

`अथ स्पष्टबलाध्यायः ॥ २७ ॥`

Its opening verse begins:

`अथ स्पष्टबलं वक्ष्ये स्थानकालादिसम्भवम् ।`

This is a clear chapter-level transition from the exact-aspect discussion in Chapter 26 to the calculation of planetary strength in Chapter 27.

### 44.3 Chapter 27.19: aspectual contribution to planetary strength

The Sanskrit text of verse 27.19 is:

`पापदृक्पादहीनं तच्छुभदृक्पादयुक् तथा ।
बलैक्यं ज्ञेज्यदृक्युक्तमेवं खेटबलं भवेत् ॥`

The verse describes the aspectual contribution to planetary strength:

- A quarter associated with malefic aspect is deducted.
- A quarter associated with benefic aspect is added.
- The aspect of Mercury and Jupiter is additionally mentioned in the resulting planetary-strength calculation.

The exact operational interpretation still requires careful examination of the syntax, the antecedent of `तत्`, the scope of `ज्ञेज्यदृक्`, the aspect quantities being used, and the unit conventions.

This verse is direct textual evidence that aspect contributes to planetary strength. It is not sufficient by itself to settle every implementation detail.

### 44.4 Chapter 27.25 identifies the six kinds of planetary strength

Verse 27.25 states:

`भागीकृतं त्रिभिर्भक्तं लब्धं चेष्टाबलं त्विति ।
स्थानदिक्कालदृक्चेष्टानिसर्गोत्थं च षड्विधम् ॥`

The six sources named are:

1. `स्थान` — positional strength.
2. `दिक्` — directional strength.
3. `काल` — temporal strength.
4. `दृक्` — aspectual strength.
5. `चेष्टा` — motional strength.
6. `निसर्ग` — natural strength.

Thus, the text explicitly places `दृक्` within the sixfold planetary-strength scheme.

### 44.5 Do not conflate planetary Drik Bala and Bhava Bala

Verses 27.28–29 discuss the calculation of `भावबल`, or house strength.

Verse 27.28 includes:

`सद्दृष्टिपादयुक्पापपापदृष्टिपादविवर्जितम्`

Verse 27.29 continues:

`ज्ञेज्यदृष्टियुतं तच्च स्वस्वस्वामिबलान्वितम्`

These verses concern the aspectual contribution to house strength. They must not be treated as interchangeable with verse 27.19's planetary-strength calculation.

The following distinctions must be retained:

- Chapter 26: exact planetary aspect calculation.
- Chapter 27.19 and 27.25: aspectual contribution to planetary strength and its place within Shadbala.
- Chapter 27.28–29: aspectual contribution to Bhava Bala.

### 44.6 Source limitations

The Sanskrit text consulted for Chapter 26 is the Wikisource digital transcription. The Chapter 27 Sanskrit text is also available in the Sanskrit Documents digital transcription.

VedicPupil provides a modern verse-by-verse presentation and translation of Chapter 27, including verses 19 and 25. These online presentations are useful for locating and comparing readings, but they are not independent manuscript witnesses merely because they are hosted on different websites.

The following source distinctions remain important:

- A digital Sanskrit transcription is not automatically a critical edition.
- An English translation is not a substitute for grammatical analysis.
- A modern explanatory summary cannot independently establish a traditional textual reading.
- No executable formula should be inferred from a translation without checking the Sanskrit and the relevant calculation conventions.

### 44.7 Implementation boundary

This chapter-boundary clarification does not authorize implementation of Drik Bala.

Before any implementation, separately verify:

- The exact Sanskrit construction and scope of verse 27.19.
- The meaning and computational scope of `पाद` in this context.
- The aspect values to which the quarter adjustments apply.
- The treatment of benefic and malefic aspects.
- The role of Mercury and Jupiter in the final expression.
- The unit and normalization conventions.
- Whether the calculation is intended for all seven visible planets and how other bodies are treated.
- The relationship between the aspect values in Chapter 26 and the strength calculation in Chapter 27.

Keep the existing implementation boundaries:

- `CLASSICAL_RULES = {}`
- `drik_bala_aggregation = "not_calculated"`
- Quantitative Drishti and Drik Bala remain experimental and unimplemented.

### 44.8 References

- BPHS Chapter 26, Sanskrit digital transcription:
  https://sa.wikisource.org/wiki/बृहत्पाराशरहोराशास्त्रम्/अध्यायः_२६_(ग्रहस्फुटदृष्टिकथनाध्ययाः)
- BPHS Chapters 21–30, Sanskrit digital transcription; Chapter 27 verses 19 and 25–29:
  https://sanskritdocuments.org/doc_z_misc_sociology_astrology/par2130.html
- BPHS Chapter 27, modern verse-by-verse presentation:
  https://vedicpupil.in/library/books/brihat-parashara-hora-shastra/chapter-27

The evidence supports a clear separation between exact aspect calculation and the later planetary-strength calculation. It does not yet authorize a Drik Bala implementation.
## Section 45: BPHS 27.19 — Pada, Tat, Balaikya, and Jñejya-dṛk

### 45.1 Sanskrit text and digital reading

The verse is transcribed in the consulted digital sources as:

`पापदृक्पादहीनं तच्छुभदृक्पादयुक् तथा ।
बलैक्यं ज्ञेज्यदृक्युक्तमेवं खेटबलं भवेत् ॥`

The same or substantially identical reading appears in Wikisource,
Sanskrit Documents, Enjoy Learning Sanskrit, and other modern
digital presentations. These are useful transcription comparisons,
not independent manuscript witnesses.

### 45.2 Preliminary padaccheda

A conservative segmentation is:

- `पाप-दृक्-पाद-हीनम्`
- `तत्`
- `शुभ-दृक्-पाद-युक्`
- `तथा`
- `बल-ऐक्यम्`
- `ज्ञ-इज्य-दृक्-युक्तम्`
- `एवम्`
- `खेट-बलम्`
- `भवेत्`

The segmentation identifies likely compound members but does
not, by itself, settle every compound relation or the antecedent
of `तत्`.

### 45.3 The lexical range of pāda

Monier-Williams records `पाद` with meanings including a foot,
a quarter or fourth part, and a part in general.

Therefore, the quarter interpretation in 27.19 is lexically
well supported. More importantly, the printed Santhanam
translation, under its heading "19. DRIG BALA (ASPECTUAL
STRENGTH)", explicitly identifies the base as the Drishti Pinda:
one fourth is deducted for malefic aspects and one fourth is
added for benefic aspects.

This is direct evidence for the translated computational base.
It is stronger than an inference from the dictionary meaning
alone. However, the Sanskrit wording and the precise aggregation
of multiple aspects still require grammatical and procedural
verification.

The translation does not by itself settle every unit,
normalization, or limiting convention.

### 45.4 Internal comparison with Bhava Bala verses 27.28–29

The same chapter uses the expressions:

`सद्दृष्टिपादयुक्पापपापदृष्टिपादविवर्जितम्`

and:

`ज्ञेज्यदृष्टियुतं तच्च स्वस्वस्वामिबलान्वितम्`

These occur in the Bhava Bala discussion, not in the planetary
Drik Bala verse 27.19.

Their use supports an association between `पाद` and an
aspectual contribution. It does not prove that the computational
scope, inputs, or aggregation procedure of Bhava Bala and
planetary Drik Bala are identical.

The two procedures must remain separate.

### 45.5 The demonstrative tat

The form `तत्` is neuter singular and may refer to a previously
mentioned or contextually understood strength quantity.

Enjoy Learning Sanskrit parses the phrase as `tat` and translates
it as “that [strength]”. This is a useful modern grammatical aid,
not an independent traditional commentary.

The precise antecedent remains unresolved. In particular, the
textual sequence does not by itself establish whether `तत्`
refers to:
- a previously calculated total;
- the aspectual quantity under adjustment; or
- a broader strength aggregate.

An implementation must not silently choose one antecedent.

### 45.6 Bala-aikya

The compound `बलैक्यम्` can be read as `बल + ऐक्यम्`.

Sanskrit dictionary evidence gives `ऐक्य` meanings including
oneness, unity, aggregate, and sum. Thus “aggregate of strength”
or “total strength” is lexically plausible.

The same chapter supplies useful internal parallels.
Verse 27.33 uses `रव्यादीनां बलैक्यश्चेत्`, in the context
of the combined strength of the Sun and other planets.
Verse 27.37 uses `एवं कृत्वा बलैक्यम्`, after the preceding
strength calculations and before considering results.

The Indike digital presentation translates 27.33 as the sum
of the strength of the Sun and the other planets. The Siva.sh
presentation translates 27.37 as gathering the various sources
of strength together. These are modern translation aids, not
independent manuscript witnesses.

This internal usage supports reading `बलैक्यम्` in 27.19 as
an aggregate or total-strength expression, rather than relying
only on the dictionary range of `ऐक्य`.

However, these parallel occurrences do not establish exactly
which components are included at the point of 27.19, nor whether
`बलैक्यम्` names an intermediate quantity or the final result
of that verse. The compound is not a complete computational
specification.

### 45.7 Jñejya-dṛk

The compound `ज्ञेज्यदृक्` is commonly interpreted as referring
to the aspects of Mercury (`ज्ञ`) and Jupiter (`इज्य`).

The printed Santhanam translation explicitly states:
"Super add the entire aspect of Mercury and Jupiter to get the
net strength of a planet." This supports the conventional
interpretation that the Mercury and Jupiter aspect contributions
are added in full.

The Sanskrit compound itself identifies the planets and their
aspect; the explicit scope "entire" is supplied by the translator's
interpretation. The distinction between the Sanskrit wording and
the printed translation must be retained.

Accordingly, the full-contribution reading is supported by the
consulted printed translation. What remains open is independent
commentarial confirmation and the precise Sanskrit syntactic
relation, not whether Santhanam's translation says "entire".

### 45.8 Translation and commentary limitations

Enjoy Learning Sanskrit supplies separated compounds, an
anvaya-oriented presentation, and a modern translation. It is a
secondary grammatical aid.

The searchable digital text of the Santhanam printed translation
contains a clear Chapter 27, item 19 explanation under the heading
"DRIG BALA (ASPECTUAL STRENGTH)". It specifies the Drishti Pinda
as the base for the quarter adjustments and says to add the entire
Mercury and Jupiter aspect.

This is evidence from a printed translation, not an independent
Sanskrit manuscript witness or a critical edition. Its explicit
translation must nevertheless be recorded rather than dismissed
as merely a repeated modern website explanation.

Other digital translations are corroborative aids, not independent
manuscript witnesses merely because they appear on separate sites.

### 45.9 Conservative interpretation

The verse supports the following limited conclusions:

- Malefic aspect is associated with a reduction expressed using
  `पाद`.
- Benefic aspect is associated with an addition expressed using
  `पाद`.
- Mercury and Jupiter aspects are explicitly mentioned.
- The verse concerns the planetary-strength calculation in
  Chapter 27.

The following remain unresolved:

- The exact antecedent and syntactic role of `तत्`.
- The precise compound relation and computational scope of
  `बलैक्यम्`.
- The exact Sanskrit grammatical relation that yields the
  translated Drishti Pinda base.
- Whether the full Mercury/Jupiter contribution stated by the
  Santhanam translation is independently confirmed by a
  traditional Sanskrit commentary or another printed edition.
- The treatment and aggregation of multiple benefic and malefic
  aspects.
- The interaction with Chapter 26 aspect values and their units.
- The order of aggregation and any normalization or limiting rule.

### 45.10 Implementation boundary

This analysis does not authorize a Drik Bala formula.

Keep:

- `CLASSICAL_RULES = {}`
- `drik_bala_aggregation = "not_calculated"`
- Quantitative Drishti and Drik Bala experimental and unimplemented.

No executable condition, numeric coefficient, aggregation order,
or normalization rule may be inferred solely from a modern
translation.

### 45.11 References

- BPHS Chapter 27, Wikisource Sanskrit transcription:
  https://sa.wikisource.org/wiki/बृहत्पाराशरहोराशास्त्रम्/अध्यायः_२७_(स्पष्टबलाध्यायः)
- BPHS Chapters 21–30, Sanskrit Documents, verses 27.19 and
  27.28–29:
  https://sanskritdocuments.org/doc_z_misc_sociology_astrology/par2130.html
- Enjoy Learning Sanskrit, Chapter 27, verse 19, separated
  compounds and modern translation:
  https://enjoylearningsanskrit.com/scriptures/parashara/chapter-27/
- Monier-Williams dictionary entry for `पाद`:
  https://tripura.io/word/pada/
- Sanskrit dictionary entry for `ऐक्यम्`:
  https://sanskritdictionary.com/?q=aikyam
- R. Santhanam, *Brihat Parasara Hora Sastra*, Vol. I,
  Chapter 27, printed page 269, item 19, "DRIG BALA
  (ASPECTUAL STRENGTH)", Ranjan Publications. Searchable
  digital copy of the printed translation:
  https://storage.yandexcloud.net/j108/library/hr6fkynz/Maharishi_Parashara_-_Brihat_Parasara_Hora_Sastra_%28Vol._1%29.pdf
- BPHS 27.33, digital Sanskrit text and English translation
  (used only as a modern translation aid):
  https://indike.org/pramana/in.astro.hora.yavana.brhatparasara.27
- BPHS 27.37, digital Sanskrit text and English translation
  (used only as a modern translation aid):
  https://www.siva.sh/brihat-parashara-hora-shastra/27/37

The evidence supports a quarter-related aspect adjustment and
the inclusion of Mercury and Jupiter aspects. It does not yet
establish the complete numerical procedure or authorize
implementation.

## 46. 1923 Khemraj Archive Candidate: Parallel Shadbala and Bhava Bala Commentary

### 46.1 Source identity and page-control limitations

The Internet Archive item
`reoo-brihat-parashara-hora-shastra-subodhini-commentary`
is catalogued as a 1923 Khemaraj Shrikrishnadas edition with
Subodhini commentary attributed to Shridhara. The inspected scans
carry the running heading `बृहत्पाराशरहोरासारांशः` and the
Uttarakhanda heading `षड्बलादिवर्णनाध्यायः`.

The catalogue title and printed running title are not identical.
This audit therefore identifies the evidence by archive item and
scanned leaf. It does not assume that the catalogue title alone
establishes the exact textual recension.

BookReader manifest page labels are not treated as reliable printed
page identifiers. The scanned images take priority. OCR page-number
recognition is inconsistent, particularly for leaf 514.

### 46.2 Inspected scans and OCR method

The inspected files were:

- `leaf_511.jpg`: Shadbala verse 32 and commentary.
- `leaf_512.jpg`: continuation of verse 32 and a worked Sun example.
- `leaf_513.jpg`: verse 33 and Bhava Bala commentary.
- `leaf_514.jpg`: verse 34, its commentary, and verse 35.

Each image was OCR-processed with Tesseract using `hin+nep` and
page-segmentation modes 4, 6, 11, and 12. These are OCR observations,
not diplomatic transcriptions. Sanskrit compounds, conjuncts, and
numerals remain error-prone.

### 46.3 Verse 32: planetary Shadbala

The verse and commentary on leaf 511 concern adjustment of the five
previously described strengths by Drishti Bala. Although the verse
OCR is damaged, the commentary repeatedly preserves recognisable
fragments:

- `उक्तानां पंचविधानामपि बलानां दृष्टिबलेन संस्कारम्`
- `पूर्वोक्तानि स्थानादिपंचविधानि बलानि`
- `चतुर्थांशः`

The Hindi explanation describes combining the five strengths,
assessing benefic and malefic aspects, taking a quarter-related
amount, and adjusting the combined strength according to the
relative aspect contribution.

Leaf 512 continues the explanation with a worked Sun example.
The OCR preserves:

- `अस्य चतुर्थांशः`
- `जातमेतत् सूर्यषड्बलम्`
- `एवं सर्वत्र नेयम्`
- `इति ग्रहाणां षड्बलविचारः`

#### Numerical detail recovered from the Khemraj DJVU text layer

A targeted extraction of the downloaded 1923 edition's DJVU text
layer (lines 21323–21350) provides a more detailed, but still
provisional, record of the worked Sun example.

The OCR appears to preserve the following sequence:

- Five-strength aggregate: `९।४०।९`.
- Aspect-related amount: `०।४।२२`.
- Amount identified by the commentary OCR as its quarter:
  `०।१।५`.
- Resulting Sun Shadbala: `९।४१।१४`.

The displayed addition is internally consistent in sexagesimal
notation:

`९।४०।९ + ०।१।५ = ९।४१।१४`

This is an arithmetic check of the OCR readings, not independent
verification of every printed numeral. The OCR of the individual
five-strength components on lines 21333–21335 is visibly unstable;
those component values are therefore not transcribed as established
readings.

A fractional discrepancy remains. If the OCR reading
`०।४।२२` is exact and the fields are sexagesimal, its mathematical
quarter is `०।१।५.५`, whereas the OCR gives `०।१।५`. The available
text layer does not establish whether this difference is due to
OCR error, a printed numeral that has been misread, truncation,
rounding, or another convention. No rounding or truncation rule is
inferred from this single example.

The surrounding commentary OCR describes the five prior strengths,
benefic and malefic aspect contributions, and a quarter-related
adjustment according to their relative contribution. This is
consistent in broad outline with the parallel quarter-aspect
explanations documented in Section 47. It does not, by itself,
prove that `०।४।२२` is specifically the net benefic-minus-malefic
aspect total.

Evidence status:

- The line-numbered DJVU text layer is an OCR/searchable-text
  observation, not a diplomatic transcription.
- The displayed aggregate, quarter amount, and final total are
  provisional OCR readings.
- The arithmetic addition is reproducible from those readings.
- The individual component values, the exact interpretation of
  the aspect amount, and the fractional convention remain unresolved.

This numerical example does not identify the antecedent or full
computational scope of `ज्ञेज्यदृक्` in BPHS 27.19. It also does not
resolve whether Mercury/Jupiter aspects are added in full, replace
a quarter adjustment, or have another role in that verse.

The exact Sanskrit wording and all numerical readings still require
direct verification against the printed image. The available
evidence supports a quarter-related aspect adjustment in the
planetary Shadbala discussion, but does not establish a complete
formula, units, normalisation, caps, or aggregation order.

### 46.4 Verse 33: Bhava Bala

Leaf 513 moves from planetary Shadbala to Bhava Bala. The Hindi
explanation describes taking the previously obtained strength of
the relevant house lord and adjusting it by the difference between
benefic and malefic aspect contributions using a quarter-related
amount.

The commentary OCR also preserves `बुधगुरुदृष्टयः`, indicating
that Mercury and Jupiter are discussed in this Bhava Bala passage.
The exact Sanskrit verse and its syntax are not sufficiently clear
in OCR to be quoted as a verified reading.

This passage is distinct from verse 32: verse 32 concerns planetary
Shadbala, whereas verse 33 concerns Bhava Bala.

### 46.5 Verse 34: special Bhava Bala adjustment

Leaf 514 contains verse 34 and its commentary. Across the OCR modes,
the Hindi explanation consistently conveys this distinction:

- Association of the relevant bhava with Jupiter or Mercury: add one
  full unit to the previously obtained Bhava Bala.
- Association with Saturn or Mars: subtract one full unit.

The Sanskrit verse and commentary are not sufficiently stable in
OCR to certify every compound or inflection. This is therefore an
OCR-supported paraphrase of the Hindi explanation, not a verified
Sanskrit quotation.

This special Bhava Bala adjustment is distinct from the
quarter-related aspect adjustments discussed in verses 32–33. It
does not establish the precise meaning or scope of `ज्ञेज्यदृक्`
in Santhanam's BPHS 27.19.

### 46.6 Relationship to BPHS 27.19

The inspected archive candidate provides parallel commentary on:

1. Quarter-related benefic/malefic aspect adjustments in planetary
   Shadbala (verse 32).
2. A related but distinct Bhava Bala adjustment (verse 33).
3. A special full-unit Bhava Bala adjustment associated in the
   Hindi explanation with Jupiter/Mercury versus Saturn/Mars
   (verse 34).

It does not provide a verified direct witness for the Santhanam
27.19 wording:

`पापदृक्‌पादहीनं तच्छुभदृक्‌पादयुक् तथा।
बलैक्यं ज्ञेज्यदृक्‌युक्तमेवं खेटबलं भवेत्‌॥`

OCR searches of the downloaded text did not reliably locate the
target expressions. OCR non-detection does not prove that the verse
is absent from the entire volume. The inspected leaves show a
differently numbered Shadbala/Bhava Bala sequence; this alone does
not establish a separate recension.

The parallel passages make the quarter-adjustment concept
contextually relevant, but they do not resolve the target verse's
antecedent, the exact scope of `ज्ञेज्यदृक्`, or the numerical
conventions needed for implementation.

### 46.7 Evidence classification and implementation boundary

- **Observed scan evidence:** page images for leaves 511–514 and
  their visible running headings.
- **OCR-supported reading:** Hindi explanations of verses 32–34,
  subject to the limitations described above.
- **Not established:** diplomatic Sanskrit transcriptions, a
  critical-edition comparison, or a direct printed witness for the
  exact Santhanam 27.19 reading.
- **Not authorised:** conversion of these parallel passages into
  executable Drishti Bala or Bhava Bala rules.

No code or rule registry change follows from this inspection.
`CLASSICAL_RULES` remains empty, and
`drik_bala_aggregation = "not_calculated"` remains unchanged.
Quantitative Drishti and Drik Bala remain unimplemented pending
resolution of the primary-text reading, grammatical scope, units,
aggregation sequence, and calculation conventions.
## 47. Cross-textual comparison: Sripati 3.20 and Keshava's Drik Bala commentary

### 47.1 Sources examined

Two additional printed textual sources were examined for the quarter-aspect
adjustment associated with planetary strength:

1. **Sripatipaddhati**, Chapter III, *Baladhyaya*, Sloka 20, printed
   page 51, in the 1937 revised and enlarged English edition translated
   and annotated by V. Subrahmanya Sastri.
   The translator states in the preface that the Benares edition of the
   text and Ballalakrishna Daivagna's commentary were his principal
   textual bases. He also acknowledges assistance from Diwakara
   Daivagna's commentary on Kesava Daivagna's Jataka Paddhati.

2. **Jataka Paddhati**, attributed on its title page to
   Sri Kesavadeva, with Sanskrit explanation and Hindi commentary,
   edited by Acharya Chandrama Pandeya and published by Varanaseya
   Sanskrit Sansthan. The relevant discussion occurs in the
   *Yuddhadibala* section, printed pages 117–119.

Digital source copies:

- Sripatipaddhati:
  https://www.ebharatisampat.in/pdfs/ebharati-pdf-1621321809Sripatipadhati.pdf
- Jataka Paddhati / Kesaviya Jataka Paddhati:
  https://sanskrit.nic.in/DigitalBook/K/KeshviyaJatakpadhti.pdf

The searchable text layer is useful for locating passages, but it is not
a substitute for a diplomatic transcription checked against the printed
page image. The readings below are therefore attributed to the editions
and their searchable text, with uncertain OCR not promoted to verified
Sanskrit.

### 47.2 Sripatipaddhati, Chapter III, Sloka 20

The searchable text layer gives the following Sanskrit verse after
its discussion and table of Naisargika Bala. The reading remains
provisional until checked against the printed page image:

`सौम्यैर्दृष्टे घटितांशांशयुक्तं वीर्यं पापालोकिते तद्विहीनम् ।`

The searchable text continues the verse on the same page. Its English
translation identifies the operation as follows:

- Add one fourth of the benefic aspect to the five previously
  enumerated planetary strengths.
- Deduct one fourth of the malefic aspect from their aggregate.
- The resulting strength is called Virya or Shadbala.

The five strengths explicitly named in the translation are
Sthana, Dig, Kala, Cheshta and Naisargika Bala. The printed table on
page 52 separately displays the quarter-benefic-aspect and
quarter-malefic-aspect adjustments and the resulting Shadbala totals.

This is direct evidence that a quarter-of-aspect adjustment to the
five-strength aggregate is present in the Sripati text's exposition.
It is a parallel textual rule, not by itself proof of the exact wording
or scope of BPHS 27.19.

### 47.3 A separate Parashara attribution in the Sripati edition

Immediately after the explanation of Sloka 20, the edition introduces
another verse with the label `Cf. पराशरः`:

`शुभपापग्रहदृष्ट्यंशयुक्तहीनानि तानि च ।
षड्बलानि ग्रहाणां स्युर्वीर्यमेकैकजातानि तु ॥`

The accompanying English translation explains that the five planetary
strengths are aggregated, augmented by one fourth of benefic aspect,
and diminished by one fourth of malefic aspect; the net result is
Shadbala.

Important source limitation:

- The edition labels this as a comparison with Parashara.
- The passage, as located here, does not provide a BPHS chapter-and-verse
  reference.
- Its wording is not identical to the Santhanam BPHS 27.19 reading
  documented in this audit.
- The attribution is useful comparative evidence, but it does not
  establish the precise textual location, recension, or transmission
  history of the quoted verse.

The Sanskrit searchable-text reading should be checked against the
printed image before being treated as a diplomatic transcription.

### 47.4 Kesava's commentary: quarter-aspect calculation

In the *Yuddhadibala* discussion, the Sanskrit commentary explains the
aspect adjustment separately from the planetary-war calculation.

The searchable text at printed page 118 states, in substance, that the
previously obtained strength is to be increased by one fourth of the
benefic-aspect aggregate and decreased by one fourth of the
malefic-aspect aggregate.

It then gives the proportional expression:

`(1 × दृष्टियोग) / 4`

The commentary explains the rationale by treating four full benefic
aspects as the equivalent of one Rupa of positive strength, and four
full malefic aspects as the equivalent of one Rupa of negative strength.
The result is therefore the quarter of the relevant aspect aggregate.

The same commentary identifies the benefic planets as Moon, Jupiter
and Venus, and the malefics as Sun, Mars and Saturn. Mercury's
classification is described as dependent on association with benefic
or malefic planets. This classification belongs to the explanatory
framework of this source and must not be silently generalized to every
BPHS passage.

### 47.5 Kesava's Hindi commentary and the six-strength aggregate

The Hindi commentary on printed page 119 states that the planetary
Shadbala aggregate includes:

- Sthana Bala
- Dig Bala
- Kala Bala
- Naisargika Bala
- Cheshta Bala
- Drik Bala

It also describes adding the quarter of the benefic-aspect aggregate
and subtracting the quarter of the malefic-aspect aggregate.

This is significant because the source explicitly connects the
quarter-aspect adjustment with a six-strength aggregate that includes
Drik Bala. However, the Hindi commentary is explanatory evidence;
it is not a substitute for establishing every Sanskrit reading,
calculation convention, or unit in the underlying text.

### 47.6 Comparison with BPHS 27.19

The Santhanam reading of BPHS 27.19 already documented in this audit
contains the expressions:

- `पापदृक् ... पादहीनम्`
- `शुभदृक् ... पादयुक्`
- `बलैक्यम्`
- `ज्ञेज्यदृक् ... युक्तम्`

The comparison supports a limited set of observations:

1. The quarter-related addition for benefic aspect and subtraction
   for malefic aspect have clear parallels in Sripati's planetary
   Shadbala discussion and in Kesava's commentary.
2. The Sripati edition separately quotes a verse attributed to
   Parashara that also describes quarter-aspect adjustment. Its exact
   BPHS locus remains unidentified in this edition.
3. Kesava's commentary gives an explicit proportional explanation
   of the quarter-aspect operation.
4. These parallels strengthen the contextual plausibility of reading
   `पाद` in BPHS 27.19 as a quarter-related adjustment.
5. They do not independently settle the syntax, antecedent, or exact
   scope of every expression in BPHS 27.19.

A particularly important distinction concerns Mercury and Jupiter.
Sripati's discussion immediately after Sloka 20 says that Bhava
strength is the strength of its lord, to which the entire aspects of
Jupiter and Mercury upon the Bhava are added. That statement concerns
Bhava Bala, not the planetary Shadbala adjustment in Sloka 20.
It must not be merged with BPHS 27.19's `ज्ञेज्यदृक्` expression
without separate grammatical and contextual proof.

Likewise, Kesava's quarter-aspect explanation does not, by itself,
establish that the full Mercury-Jupiter aspect exception in BPHS 27.19
has the same object or computational role.

### 47.7 Evidence classification and implementation boundary

**Supported by the examined editions:**

- A quarter of benefic aspect is added in the planetary-strength
  discussion.
- A quarter of malefic aspect is subtracted.
- Sripati's translation explicitly applies the adjustment to the
  aggregate of five previously described strengths.
- Kesava's commentary explains the quarter as one fourth of the
  relevant aspect aggregate.
- Kesava's Hindi commentary identifies Drik Bala as part of the
  six-strength aggregate.

**Not established by this comparison:**

- That the Sripati or Kesava passages are direct manuscript witnesses
  to the exact BPHS 27.19 wording.
- The precise BPHS textual locus of the verse introduced by
  `Cf. पराशरः` in the Sripati edition.
- The full grammatical scope and antecedent of `तत्` in BPHS 27.19.
- The exact meaning and operation of `ज्ञेज्यदृक्` in BPHS 27.19.
- Whether all editions use identical aspect units, normalization,
  aggregation order, or computational limits.
- A complete executable Drik Bala algorithm for this project.

**Implementation decision unchanged:**

- `CLASSICAL_RULES` remains empty.
- `drik_bala_aggregation = "not_calculated"`.
- No quantitative Drik Bala implementation is authorized by this
  comparative evidence alone.
- The source audit remains separate from executable calculation.

### 47.8 Next source-critical work

The next investigation should:

1. Check the relevant printed page images for Sripati pages 51–52
   and Kesava pages 117–119, especially the Sanskrit verse readings.
2. Identify whether the Parashara-attributed verse in Sripati can be
   located independently in a BPHS edition, and collate its variants.
3. Examine the grammar and context of `ज्ञेज्यदृक्` in BPHS 27.19
   without importing the Bhava Bala rule from Sripati.
4. Keep the planetary Shadbala, Bhava Bala, and planetary-war
   adjustments as separate computational topics.


## 48. Lexical and contextual analysis of ज्ञेज्यदृक् in BPHS 27.19

### 48.1 Digital Sanskrit passages examined

The present investigation examined the Sanskrit text of Chapter 27 in
the following searchable digital transcriptions:

1. Wikisource, *Bṛhatpārāśarahorāśāstram*, Chapter 27,
   verses 11, 17, 19, 29 and 30. The page records an older revision
   dated 22 July 2016 and identifies its source revision.
2. TransLiteral, Chapter 27, Sanskrit text, last-updated date shown
   as 20 July 2011.
3. Enjoy Learning Sanskrit, Chapter 27, with Devanagari, IAST,
   separated-sandhi display and an explanatory translation.
4. Pramāṇa, Chapter 27, IAST Sanskrit text and English machine
   translation.
5. VedicPupil, Chapter 27, Devanagari text and explanatory English.
6. Viśvāsa, Chapter 27, with a separate `मूलम्` display.
7. Maharishi University of Management, Vedic Literature Collection,
   *Bṛhat Pārāśara Horā Śāstram* PDF text layer, printed page labels
   83–85; PDF copies hosted by Peter Freund and Parul University.

These are useful parallel digital transcriptions. They are not,
merely by being separate websites, independent manuscript witnesses
or proof of separate printed recensions. Their shared readings must
not be counted as multiple independent textual witnesses.

**Verse-numbering caution:** The verse numbers used in this section
(27.11, 27.17, 27.19, 27.29 and 27.30) follow the Santhanam-based
numbering used in the working audit. The searchable Wikisource text
as reproduced by Arshavela numbers the corresponding passages
27.12, 27.18, 27.20, 27.30 and 27.31 respectively. These references
must therefore be treated as edition- or transcription-specific
numbering, not as universally stable verse identifiers. Future
collation should identify passages by their opening words as well
as by chapter and verse number.

Digital references:

- Wikisource:
  https://sa.wikisource.org/wiki/बृहत्पाराशरहोराशास्त्रम्/अध्यायः_२७_(स्पष्टबलाध्यायः)
- TransLiteral:
  https://www.transliteral.org/pages/z110720153749/view
- Enjoy Learning Sanskrit:
  https://enjoylearningsanskrit.com/scriptures/parashara/chapter-27/
- Pramāṇa:
  https://indike.org/pramana/in.astro.hora.yavana.brhatparasara.27
- VedicPupil:
  https://vedicpupil.in/library/books/brihat-parashara-hora-shastra/chapter-27

### 48.2 Internal lexical evidence in Chapter 27

The reading of `ज्ञेज्य` as a reference to Mercury and Jupiter is
supported by several passages within the same chapter.

**Verse 27.11** contains the planetary sequence:

`इन्दुज्ञशुक्रेज्यानाम्`

The sequence names Moon, `ज्ञ`, Venus and `इज्य` in a list of
planets receiving the relevant Paksha Bala treatment. The context
is a planetary list, not a grammatical use of `ज्ञ` meaning
"knower" or `इज्य` meaning an act of worship.

**Verse 27.17** contains:

`तथाऽरार्केज्यशुक्राणां व्यस्तं ज्ञस्य सदा धनम्`

Here `इज्य` occurs among the named planets Mars, Sun, Jupiter and
Venus, while `ज्ञ` is separately named in the following genitive
expression. This is further internal evidence that the two elements
are planetary designations.

**Verse 27.30** contains:

`बुधेज्ययुक्तभावस्य बलमेकेन संयुतम्`

The expression `बुध-इज्य` explicitly places Budha and Ijya together
in the rule concerning a house associated with those planets.
This passage supports the identification of `इज्य` as Jupiter
in the chapter's own terminology.

The internal evidence is consistent with the dictionary evidence:

- Monier-Williams records `ज्ञ (jña)` as a name of the planet
  Mercury.
- Apte and other dictionary entries record `इज्य (ijya)` as an
  epithet of Bṛhaspati, the teacher of the gods, and as a name
  of Jupiter.

Dictionary references:

- Monier-Williams, `ज्ञ`:
  https://sanskrit.uohyd.ac.in/SKT/MW/97.html
- Sanskrit dictionary, `इज्य`:
  https://kosha.sanskrit.today/word/sa/ijya

**Lexical conclusion:** In the context of BPHS Chapter 27,
`ज्ञ` denotes Mercury and `इज्य` denotes Jupiter. This identification
is supported by the chapter's own planetary lists and by the
dictionary entries.

### 48.3 Sandhi and word division

The searchable separated-sandhi display for verse 27.19 gives:

`jña-ijya-dṛk-yuktam`

The relevant vowel combination is:

`ज्ञ + इज्य → ज्ञेज्य`

This is consistent with Guna Sandhi: a final `अ` followed by
initial `इ` is represented by `ए`. The cited grammar explains
the rule under Pāṇini 6.1.87, `आद्गुणः`.

Grammar reference:

https://www.arshavidyacenter.org/wp-content/uploads/Sanskrit/SanskritGrammar2Sandhi.pdf

The proposed segmentation is therefore:

- `ज्ञ` — Mercury;
- `इज्य` — Jupiter;
- `दृक्` — aspect or aspectual influence;
- `युक्तम्` — joined or accompanied by.

The digital reading `ज्ञेज्यदृक्युक्तम्` can be segmented
provisionally as `ज्ञेज्य-दृक्-युक्तम्`: Mercury-Jupiter + aspect
+ joined with. This is a contextual compound analysis, not a
manuscript-verified word division.

The checked digital transcriptions display both `दृक्युक्तम्`
(Arshavela/Wikisource and Eternal Evals) and `दृग्युक्तम्`
(Viśvāsa and VedicPupil).

This difference should not automatically be treated as a substantive
lexical variant. The underlying segmentation is plausibly
`दृक् + युक्तम्`. Since `य्` is voiced, consonant sandhi can voice
the preceding final `क्` to `ग्`, producing `दृग्युक्तम्`.
The two displayed forms may therefore represent different
sandhi-writing practices rather than different underlying words.
The Cambridge Introduction to Sanskrit describes the general
voicing of a word-final voiceless consonant before a voiced sound,
including `k` becoming `g`.

For textual collation, preserve each website's displayed spelling
as a transcription fact; record the proposed sandhi explanation
separately. This grammatical explanation does not establish which
spelling appears in any printed BPHS edition.

### 48.4 The syntax and immediate context of BPHS 27.19

The searchable Sanskrit reading is:

`पापदृक्पादहीनं तच्छुभदृक्पादयुक् तथा ।
बलैक्यं ज्ञेज्यदृक्युक्तमेवं खेटबलं भवेत् ॥ १९ ॥`

The verse contains three distinguishable operations or descriptions:

1. `पापदृक्पादहीनम्` — reduced by a quarter associated with
   malefic aspect.
2. `शुभदृक्पादयुक्` — accompanied by a quarter associated with
   benefic aspect.
3. `बलैक्यं ज्ञेज्यदृक्युक्तम्` — in the checked digital reading,
   the aggregate or combined strength is accompanied by the aspect
   of Mercury and Jupiter.

The first two expressions explicitly contain `पाद`. The third expression, `ज्ञेज्यदृक्युक्तम्`, contains no
explicit `पाद` term.
This observation concerns the displayed digital reading; the
precise wording still requires printed-edition collation.

This difference supports distinguishing the quarter adjustment
for benefic and malefic aspects from the separately stated
Mercury-Jupiter aspect contribution. It does not, by itself,
establish the exact numerical unit, aspect aggregation convention,
or normalization of the third contribution.

### 48.5 The parallel expression in BPHS 27.29

Verse 27.29 reads:

`ज्ञेज्यदृष्टियुतं तच्च स्वस्वस्वामिबलान्वितम् ।
इति भावबलं स्पष्टं सामान्यं च पुरोदितम् ॥ २९ ॥`

This verse occurs after the chapter explicitly transitions from
planetary strength to house strength in verse 27.26.

The repeated expression `ज्ञेज्यदृष्टि` in the Bhava Bala passage
supports the same lexical identification: Mercury and Jupiter
are the planets whose aspects are being referred to.

The object and computational context are nevertheless different:

- Verse 27.19 concludes the planetary-strength discussion and
  refers to `खेटबल`.
- Verses 27.26–29 discuss `भावबल`.
- Verse 27.29 additionally refers to the strength of the respective
  house lord.

Therefore, verse 27.29 is strong internal evidence for the identity
of the two planets in `ज्ञेज्य`, but it must not be imported as a
complete planetary Shadbala formula.

### 48.6 The additional confirmation in BPHS 27.30

Verse 27.30 reads:

`बुधेज्ययुक्तभावस्य बलमेकेन संयुतम् ।
मन्दाररवियुक्तस्य बलमेकेन वर्जितम् ॥ ३० ॥`

The expression `बुधेज्य` again places Mercury and Jupiter together.
The verse concerns a house associated with specified planets and
a one-unit adjustment.

This confirms the identity of Budha and Ijya in the chapter.
It does not establish that the one-unit house-occupation adjustment
is the same operation as the aspect adjustment in verse 27.19.

Association or occupation in verse 27.30, aspect in verses 27.19
and 27.29, and the quarter-aspect adjustment must remain distinct.

### 48.7 How far does the expression `ज्ञेज्यदृक्युक्तम्` establish the full aspect?

Santhanam's English explanation of BPHS 27.19 states that the
entire aspect of Mercury and Jupiter is superadded to obtain the
net planetary strength.

That translation is consistent with the contrast in the Sanskrit
verse: quarter-related terms are expressly attached to the
malefic and benefic aspect clauses, while the Mercury-Jupiter
aspect is stated without an accompanying `पाद`.

However, the Sanskrit expression itself does not explicitly contain
a word meaning "entire", nor does it specify a numerical unit or
normalization in this line.

The following conclusions must therefore be kept separate:

**Strongly supported:**

- `ज्ञ` refers to Mercury.
- `इज्य` refers to Jupiter.
- The digital compound `ज्ञेज्यदृक्युक्तम्` refers contextually to a combination with the aspect of Mercury and Jupiter.
- The Mercury-Jupiter aspect is expressed separately from the
  explicitly quarter-qualified benefic and malefic aspect clauses.

**Explicitly stated in Santhanam's English translation:**

- The entire aspect of Mercury and Jupiter is to be superadded
  when obtaining the net planetary strength.

This is direct evidence for the translator's interpretation.
The Sanskrit line itself does not contain an explicit equivalent
of the English word `entire`. The translation therefore establishes
the Santhanam interpretation, not by itself the exact numerical
implementation or the reading of every printed recension.

**Still unresolved:**

- The exact aspect-value unit to be added.
- The exact conversion of the entire Mercury-Jupiter aspect
  into the numerical unit used in the planetary strength total.
- Whether the aspect value is the same Drishti Pinda described
  elsewhere in the chapter.
- Whether any scaling, cap, normalization or aggregation order
  applies before the final planetary strength is obtained.
- Whether all printed editions preserve the same reading and
  interpretive scope.

Santhanam reference already used in this audit:

https://vedic-astro.s3.amazonaws.com/books/bhrihat_parasara_hora_shastra.pdf

### 48.8 The 1923 Khemraj candidate and limits of OCR evidence

The previously examined 1923 Khemraj candidate did not yield a
reliable OCR match for `ज्ञेज्य`, `ज्ञेज्यदृक्` or the complete
Santhanam verse 27.19 wording in the searched text.

This is a report about the current OCR/search result only.

It does not prove that the expression is absent from the printed
book. OCR can omit, merge or misrecognize Sanskrit compounds,
especially in damaged or low-resolution scans. The candidate's
different chapter/verse sequence also requires careful comparison
before any recension-level conclusion is made.

The 1923 candidate must therefore remain a separately documented
textual candidate. No claim of omission or transmission history
is established by OCR non-detection.

A secondary edition guide, AstroKendra, describes the public-domain
1923 Bombay Khemraj Shrikrishnadas edition with Subodhini commentary
as a shorter recension and states that it uses that print for six
chapters where the corresponding Wikisource pages repeat a
neighbouring chapter. This is a bibliographic characterization
reported by that guide; it is not a critical-edition finding and
must not be presented as a conclusion derived from the OCR search
of the present archive candidate. The identity of the precise
archive scan and the guide's described print should be checked
against their publication metadata before making a stronger claim.

### 48.8.1 Maharishi University PDF text-layer variants

A further digital source was located in a PDF headed
`MAHARISHI UNIVERSITY OF MANAGEMENT — VEDIC LITERATURE COLLECTION`.
The searchable text layer gives the following readings:

- Verse 27.11: `पञ्चजं बलमिन्दुशुक्रेज्यानां तु षष्टितः`,
  omitting `ज्ञ` from the corresponding planetary sequence in the
  Santhanam-based digital text.
- Verse 27.17: `तथार्केन्दुशुक्राणां व्यस्तं यस्य सदा धनम्`,
  differing from the `...अर्केज्यशुक्राणां... ज्ञस्य...` reading
  examined above.
- Verse 27.19:
  `पापदृक्पादहीनं तच्छुभदृक्पादयुक्त तथा ।
  बलैक्यं ज्ञेयदृक्युतमेवं खेटबलं भवेत् ॥`
- Verse 27.29: `जैवदृष्टियुतं तच्च स्वस्वस्वामिबलान्वितम्`,
  rather than the `ज्ञेज्यदृष्टियुतम्` reading in the other
  digital transcription family.

The PDF copies located at Peter Freund and Parul University carry
the same Maharishi University collection heading and substantially
the same searchable text. They are treated here as copies of one
digital source, not as independent witnesses.

**Source limitation:** The searchable PDF text layer has not been
verified against the corresponding page images. Its title page and
bibliographic metadata have not yet established the printed edition,
editor, publisher or publication year. Therefore these readings
must be recorded as PDF text-layer readings, not as verified
printed readings or manuscript variants.

The difference is broader than the `दृक्युक्तम्` / `दृग्युक्तम्`
sandhi-writing discussed in 48.3. The variants at 27.11, 27.17,
27.19 and 27.29 require a separate source-family comparison.
In particular, `ज्ञेयदृक्` must not be silently emended to
`ज्ञेज्यदृक्`, nor interpreted as Mercury-Jupiter, without
independent textual and grammatical evidence.

PDF references:

- Peter Freund-hosted copy:
  https://peterffreund.com/freeservers/jyotish/parashara_hora_shastra.pdf
- Parul University-hosted copy:
  https://www.paruluniversity.ac.in/wp-content/uploads/2025/12/Parashara_Hora_Shastra.pdf

### 48.9 Evidence classification and implementation boundary

**Established to a strong contextual level:**

- In the Santhanam-based digital transcription family examined
  above, the internal Chapter 27 parallels strongly support reading
  `ज्ञ` as Mercury and `इज्य` as Jupiter.
- In that same digital text family, `ज्ञेज्यदृक्युक्तम्` is
  contextually read as referring to Mercury-Jupiter aspects.
- This reading is not established as universal across the
  Maharishi University PDF text layer, which instead reads
  `ज्ञेयदृक्युतम्` at 27.19 and `जैवदृष्टियुतम्` at 27.29.
- The internal parallel between verses 27.19 and 27.29.
- The distinction between planetary strength, house strength,
  and the separate house-association rule in verse 27.30.

**Not established sufficiently for executable calculation:**

- A fully specified numerical rule for the Mercury-Jupiter
  contribution in planetary Drik Bala.
- The exact value and unit to be added.
- The complete Drishti Pinda aggregation and normalization method.
- The correct order of all adjustments.
- A complete, independently collated printed Sanskrit witness
  for the precise verse reading.
- The printed source, edition, editor, publisher and year behind
  the Maharishi University PDF text layer.
- Whether its readings `ज्ञेयदृक्` and `जैवदृष्टि` are faithful
  to the printed page or are text-layer/OCR errors.
- Whether the Maharishi PDF represents a separate recension,
  a reprint, or a corrupted digital transcription.

**Implementation decision unchanged:**

- `CLASSICAL_RULES` remains empty.
- `drik_bala_aggregation = "not_calculated"`.
- No quantitative Drik Bala implementation is authorized by
  this lexical and contextual analysis alone.
- Planetary Shadbala and Bhava Bala remain separate topics.

### 48.10 Next source-critical work

The next investigation should:

1. Locate and compare printed Sanskrit editions of BPHS Chapter 27,
   with publication details and page images, rather than relying
   only on searchable digital transcriptions.
2. Collate the readings of verses 27.11, 27.17, 27.19, 27.29
   and 27.30 across those printed editions.
3. Revisit the 1923 Khemraj scan images directly; OCR non-detection
   must not be treated as proof of absence.
4. Trace the meaning and units of `दृष्टिपिण्ड` in the relevant
   preceding aspect chapter and its relation to the unqualified
   `ज्ञेज्यदृक्` contribution.
5. Keep the planetary Drik Bala formula separate from the
   Bhava Bala formula until each has independent textual and
   computational support.\n
## 49. Maharishi Archive Scan — Chapter 27, Printed Page 84

### 49.1 Scan identification

The Internet Archive item `parashara_hora_shastra_202103` supplied
BookReader JPEG scans downloaded from its JP2 archive.

The two downloaded files were:

- `target_scan_pages/scan_0082`: OCR identifies printed page 83;
  the visible text corresponds to Chapter 27, verses 4–14.
- `target_scan_pages/scan_0083`: OCR identifies printed page 84;
  the visible text corresponds to Chapter 27, verses 15–24.

The second file is therefore the relevant scan for verse 19.
The scan sequence number and printed page number must not be conflated.

### 49.2 OCR runs on the downloaded scans

Tesseract was available with `eng`, `hin`, and `nep`; no Sanskrit
(`san`) traineddata was installed. The scans were processed with both
`nep` and `hin`, using page segmentation modes 6 and 11.

For `scan_0083` (printed page 84), the relevant OCR outputs were:

- `nep`, PSM 6: `बलैक्यं जज्यदृग्युक्तमेर्व`
- `nep`, PSM 11: `बलैक्यं जज्यदृग्युक्तमेर्व`
- `hin`, PSM 6: `बलैक्यं ज्ञेज्यद्ग्यूक्तमेवं`
- `hin`, PSM 11: `बलैक्यं ज्ञेज्यद्ग्यूक्तमेवं`

The Hindi OCR runs converge on a reading beginning `ज्ञेज्य...`,
while the Nepali OCR runs do not reliably preserve the same characters.
These are OCR outputs, not diplomatic transcriptions of the printed page.
The OCR engines are not Sanskrit-specific.

### 49.3 Comparison with the DjVu OCR and PDF text layer

The previously extracted DjVu OCR for the corresponding chapter passage
contains the degraded reading:

`नबलेक्यं ज्ञेज्यदुग्युक्तमेवं`

The Maharishi PDF text layer gives:

`बलैक्यं ज्ञेयदृक्युतमेवं`

A separate text-layer passage at verse 27.29 gives
`जैवदृष्टियुतम्`; the corresponding DjVu OCR instead has the degraded
reading `ज्ञेज्यदृष्टियुतम्`.

The newly run Hindi OCR on the downloaded page 84 scan is more consistent
with the `ज्ञेज्य...` family than with the PDF text-layer reading
`ज्ञेयदृक्...`. This is useful corroboration of the DjVu OCR family,
but it does not establish every akṣara of the printed reading.

### 49.4 Evidence classification and limits

The evidence must remain separated into these classes:

1. Downloaded scan: primary visual source, but its relevant words have
   not yet been manually transcribed from the image in this audit.
2. Tesseract `nep`/`hin` outputs: machine OCR, not independent printed
   witnesses and not Sanskrit-trained recognition.
3. DjVu OCR: machine-generated transcription associated with the same
   Archive item; not an independent manuscript or edition.
4. PDF text layer: a separate digital text representation whose
   `ज्ञेयदृक्...` and `जैवदृष्टि...` readings are not confirmed by the
   OCR runs on the downloaded scan.

Accordingly, the current evidence favours a `ज्ञेज्य...` reading in the
scan/DjVu OCR family over the PDF text-layer `ज्ञेयदृक्...` reading,
but the exact printed wording remains unresolved. OCR agreement cannot
replace direct palaeographic verification, and OCR disagreement cannot
by itself establish a recension or an editorial emendation.

The Archive item date is not a demonstrated print-publication date.
The scan sequence number is not itself a printed page number.

### 49.5 Implementation boundary

No executable Drik Bala rule is established by this scan/OCR comparison.
The verse's exact reading, grammatical construction, and quantitative
interpretation remain separate questions.

Keep `CLASSICAL_RULES = {}` empty and
`drik_bala_aggregation = "not_calculated"`. Do not calculate or infer
planetary aspect-strength contributions from these OCR readings.

## 50. Maharishi Archive Scan — Improved OCR Comparison and Verse Number

### 50.1 Test environment

The scan image `target_scan_pages/scan_0083` was reprocessed using Tesseract 5.5.5 and two separately downloaded models from the official `tessdata_best` repository:

- `san.traineddata`
- `script/Devanagari.traineddata`

The models were kept in a separate test directory; the system-installed language data was not modified.

### 50.2 OCR readings

The Sanskrit model produced:

- PSM 6: `बलैक्यं ज्ञेज्यदृग्ुक्तमेवं खेटबलं भवेत्`
- PSM 11: `बलैक्यं ज्ञेज्यदृग्ुक्तमेवं खेटबलं भवेत्`

The Devanagari script model produced:

- PSM 6: `बलैक्यं ज्ञेज्यदृग्युक्तमेवं खेटबलं भवेत्`
- PSM 11: `बलैक्यं ज्ञेज्यदृग्युक्तमेवं खेटबलं भवेत्`

The Devanagari model preserves the conjunct sequence more fully in this test. Both models support the `ज्ञेज्यदृक्...` reading family on this scan. These are outputs from two models using the same OCR engine and the same image; they are not independent manuscript or print witnesses.

### 50.3 Textual comparison

The readings currently available for comparison include:

- Maharishi archive scan OCR: `ज्ञेज्यदृग्युक्तमेवं` (Devanagari model).
- Sanskrit Wikisource: `ज्ञेज्यदृक्‌युक्तमेवं`.
- Karma Sakha: `ज्ञेज्यदृग्युक्तमेवं`.
- Maharishi PDF text layer: `ज्ञेयदृक्युतमेवं`.

The scan OCR therefore adds support for the `ज्ञेज्य` reading family, while the Maharishi PDF text layer preserves a different `ज्ञेय` reading. OCR output alone does not establish the exact printed conjuncts. The difference remains unresolved pending direct print-image verification or a reliable independent printed witness.

### 50.4 Verse-number discrepancy

The OCR outputs on the scan read the ending numeral as `१६`. This is inconsistent with the surrounding verse sequence and with the consulted digital chapter texts:

- The preceding verse is numbered 18.
- The verse beginning `पापदृक्पादहीनं...` is numbered 19.
- The following verse beginning `अथ तारग्रहाणां...` is numbered 20.

The Sanskrit Wikisource chapter, Karma Sakha transcription, and the Peterfreund-hosted PDF text layer identify this passage as verse 27.19. The OCR reading `१६` is therefore treated as a probable OCR numeral error, not as evidence for an alternative verse sequence. This conclusion is contextual and textual; it is not a claim that the scan's printed numeral has been visually verified.

### 50.5 Evidence boundary

The improved OCR comparison strengthens the documentation of the `ज्ञेज्यदृक्...` reading family but does not resolve the `ज्ञेज्य` versus `ज्ञेय` textual difference. The numeral `१६` is not adopted as the verse number.

No numerical Drik Bala implementation is authorized by this OCR comparison. `CLASSICAL_RULES` must remain empty, and `drik_bala_aggregation` must remain `not_calculated`.

### 50.6 References

- Sanskrit Wikisource, BPHS Chapter 27: https://sa.wikisource.org/wiki/बृहत्पाराशरहोराशास्त्रम्/अध्यायः_२७_(स्पष्टबलाध्यायः)
- Karma Sakha, BPHS Chapter 27: https://karmasakha.com/texts/brihat-parashara-hora-shastra/27
- Peterfreund-hosted Maharishi University of Management PDF: https://peterffreund.com/freeservers/jyotish/parashara_hora_shastra.pdf
- Official Tesseract `tessdata_best` Sanskrit model: https://github.com/tesseract-ocr/tessdata_best/blob/main/san.traineddata
- Official Tesseract `tessdata_best` Devanagari script model: https://github.com/tesseract-ocr/tessdata_best/blob/main/script/Devanagari.traineddata


## 51. Khemraj 1923 — Ishta-Kashta Chapter: Drishti and Bala as Phala Adjustments

### 51.1 Source and scan identification

The Khemraj Shrikrishnadas 1923 archive candidate was examined through its DjVu text layer and OCR file, `bphs_1923_djvu.txt`. The relevant sequence is scans 0530–0535, corresponding to printed-page headers 499–504 in the OCR text.

The chapter heading at scan 0530 identifies the passage as the Uttarakhanda Ishta-Kashta chapter 3. The sequence continues through scans 0531–0534, and scan 0535 begins the following chapter.

This identification is based on the available DjVu OCR/text layer. The printed page images have not been independently verified visually for this passage. OCR readings below must therefore remain labelled as OCR evidence, not as a diplomatic transcription of the printed page.

### 51.2 Verse 14: OCR reading and textual comparison

Scan 0532 contains the following OCR reading for verse 14:

`शुभपापफलाभ्यां च हन्याद् दृष्टिं बलं तथा ।`

`दृष्टी ते शुभपापाख्ये बले स्यातां तदाह्वये ॥`

The OCR contains possible recognition and spacing errors. The wording is compared with the Sanskrit Wikisource transcription of BPHS chapter 28, verse 14, which gives the same reading:

`शुभपापफलाभ्यां च हन्याद् दृष्टिं बलं तथा ।`

`दृष्टी ते शुभपापाख्ये बले स्यातां तदाह्वये ॥`

The Arshavela chapter transcription also preserves this verse in the same textual context. These online transcriptions are useful comparison witnesses, but their agreement does not by itself establish independent manuscript ancestry or prove the exact printed reading in the Khemraj copy.

### 51.3 Context of verses 15–17

The surrounding passage is important for interpretation:

- Verse 14 refers to the benefic/malefic results associated with `दृष्टि` and `बल`.
- Verse 15 moves to the results of houses and their lords.
- Scans 0533–0534 continue the discussion of benefic and malefic outcomes and the application of those results in the Ishta-Kashta context.
- Scan 0535 begins the next chapter, identified in the OCR as the Rashmi Phala chapter.

The location and sequence therefore place verse 14 inside an Ishta-Kashta discussion. The passage concerns the application or combination of benefic/malefic aspect and strength results in the assessment of outcomes. It does not, on the evidence currently available, provide a standalone procedure for calculating the magnitude of Drik Bala.

### 51.4 Distinction from the Khemraj Shadbala and Bhava Bala passages

The earlier Khemraj scans 0511–0515 must be kept separate from this Ishta-Kashta passage:

1. **Planetary Shadbala — scans 0511–0512:** the OCR and commentary describe the aspect-related quarter adjustment in the context of the five previously discussed planetary strengths and the sixfold strength assessment. The commentary identifies the discussion as `ग्रहाणां षड्बळविचारः`.
2. **Bhava Bala — scans 0513–0515:** the commentary begins the Bhava Bala calculation and discusses the strength of the house lord and aspect-related adjustments to the house. Its additional special corrections belong to the Bhava Bala discussion and must not be transferred to planetary Drik Bala.
3. **Ishta-Kashta — scans 0530–0534:** verse 14 and its surrounding verses discuss the use of aspect and strength results in the Ishta-Kashta chapter. This is a phala-application context, not an independently established aspect-strength calculation algorithm.

These three contexts are related but are not interchangeable. In particular, the special Bhava Bala corrections must not be treated as general planetary Drik Bala rules.

### 51.5 Evidence assessment

The Khemraj 1923 OCR sequence provides useful contextual evidence that BPHS chapter 28 discusses `दृष्टि` and `बल` while explaining Ishta-Kashta results. The digital Sanskrit comparison supports the identification of the verse 14 reading, subject to the limitations of OCR and the absence of direct visual verification of the Khemraj printed page.

The evidence does **not** establish:

- an independent numerical Drik Bala formula in this passage;
- an aspect-magnitude calculation method;
- a complete aggregation rule for converting aspects into planetary strength;
- permission to transfer Bhava Bala-specific corrections to planetary Drik Bala;
- a deterministic implementation rule suitable for `CLASSICAL_RULES`.

The earlier Shadbala and Bhava Bala evidence remains separately classified. No formula should be inferred merely because the words `दृष्टि` and `बल` occur together.

### 51.6 Implementation boundary

No new executable rule is authorized by this source comparison.

- `CLASSICAL_RULES` must remain empty.
- `drik_bala_aggregation` must remain `not_calculated`.
- Planetary Shadbala, Bhava Bala, and Ishta-Kashta phala application must remain separate analytical categories.
- The Khemraj OCR evidence must not be promoted to a verified printed reading until the scan image is independently checked.

### 51.7 References

- Sanskrit Wikisource, Brihat Parashara Hora Shastra, chapter 28: https://sa.wikisource.org/wiki/बृहत्पाराशरहोराशास्त्रम्/अध्यायः_२८
- Arshavela, Brihat Parashara Hora Shastra, chapter 28: https://arshavela.com/vedic-astrology/brihat-parashara-hora-shastra/chapter-28/
- Khemraj Shrikrishnadas 1923 archive candidate, local DjVu OCR: `bphs_1923_djvu.txt`, scans 0530–0535; printed-page headers 499–504 as recognized in the OCR text layer.
## 52. BPHS 27.19 — Direct Sanskrit Evidence for Planetary Drik Bala

### 52.1 Source identification

The BPHS chapter titled `अथ स्पष्टबलाध्यायः` (chapter 27 in the recension examined here) contains a distinct verse on aspectual strength at verse 19.

The Sanskrit Wikisource transcription gives:

`पापदृक्‌पादहीनं तच्छुभदृक्‌पादयुक्‌ तथा।`
`बलैक्यं ज्ञेज्यदृक्‌युक्तमेवं खेटबलं भवेत्‌॥ १९॥`

The same core reading is found in the Siva.sh, SanskritDocuments, VedicPupil and other digital transcriptions examined. Agreement among digital transcriptions supports the stability of this reading in the accessible online text tradition, but does not establish independent manuscript ancestry.

### 52.2 Immediate chapter context

The verse occurs after the discussion of the Sun's and Moon's motional strength in verse 18 and before the planetary-war rule in verse 20.

Verse 25 explicitly enumerates the six kinds of planetary strength:

`स्थानदिक्कालदृक्‌चेष्टानिसर्गोत्थं च षड्‌विधम्‌॥`

The sequence identifies `दृक्` as one of the six components of planetary strength. This is direct textual evidence that Drik Bala belongs to the planetary Shadbala framework, rather than being only an Ishta-Kashta result adjustment or a Bhava Bala correction.

### 52.3 Rule stated by verse 27.19

The verse states the following operations:

1. Reduce a quarter of the malefic aspect contribution.
2. Add a quarter of the benefic aspect contribution.
3. Join the result with the aspect of Mercury and Jupiter.
4. The resulting planetary strength is described as `खेटबल`.

Santhanam/Ranjan's English translation under the heading `DRIG BALA (ASPECTUAL STRENGTH)` gives the same broad interpretation: deduct one fourth of the Drishti Pinda for malefic aspects, add one fourth for benefic aspects, and superadd the entire aspect of Mercury and Jupiter.

This translation is useful secondary evidence. The Sanskrit verse remains the primary textual basis.

### 52.4 Relation to chapter 26

Chapter 26 is the preceding discussion of planetary aspects and their calculation. Its aspect values are relevant to the application of the quarter and full-aspect operations in verse 27.19.

The present evidence therefore supports a two-stage textual structure:

- Chapter 26: determine planetary aspect values.
- Chapter 27.19: use benefic and malefic aspect values, with the stated quarter adjustments and the Mercury-Jupiter clause, in planetary strength.

The exact computational treatment must still respect the chapter 26 source and edition-specific readings already documented in this audit. No unverified modern aspect curve or software convention is authorized merely by this verse.

### 52.5 Unresolved Mercury-Jupiter clause

The expression `ज्ञेज्यदृक्‌युक्तम्` directs that the aspect of Mercury and Jupiter be joined to the result.

The verse does not explicitly settle whether:

- Mercury's and Jupiter's full aspects are added in addition to any quarter contribution already counted under the benefic/malefic clause; or
- their full aspects replace the ordinary quarter treatment for those two planets.

The English phrase "super add the entire aspect" supports an additional full contribution as a translation, but does not by itself resolve every possible grammatical and computational reading of the Sanskrit.

This ambiguity must remain explicit. No implementation should silently select one interpretation and label it certain.

### 52.6 Benefic and malefic classification

Verse 27.19 uses the categories `पाप` and `शुभ`, but the verse itself does not restate the complete classification procedure.

Any executable classification would require a separately verified rule and its scope, including the treatment of Mercury and any conditional benefic/malefic status. That classification must not be invented from the Drik Bala verse alone.

### 52.7 Edition and witness limitations

The Sanskrit Wikisource, Siva.sh, SanskritDocuments and VedicPupil pages are digital text witnesses or transcriptions. Their agreement is useful, but they are not automatically independent manuscript witnesses.

The Santhanam/Ranjan Vol. I scan has a printed Drig Bala heading and an English translation on printed page 284. The extracted Sanskrit OCR in this region is badly corrupted. It must not be silently repaired and presented as a verified diplomatic transcription.

The Khemraj 1923 OCR material previously examined does not replace direct verification of the Santhanam printed page or establish the exact Sanskrit reading in that edition.

### 52.8 Evidence assessment

The evidence now establishes the following at the textual-rule level:

- Drik Bala is explicitly included among the six planetary strengths.
- Verse 27.19 specifies a quarter reduction for malefic aspects.
- Verse 27.19 specifies a quarter addition for benefic aspects.
- Verse 27.19 separately names the aspects of Mercury and Jupiter.
- The aspect values needed by the rule belong to the planetary-aspect discussion in chapter 26.

The evidence does not yet settle:

- whether Mercury and Jupiter receive their full aspect in addition to their quarter contribution or instead of it;
- every classification detail for benefic and malefic aspectors;
- all edition-dependent readings and special-aspect conventions;
- whether any particular modern implementation's caps, clamps or defaults are authorized by the Sanskrit.

### 52.9 Implementation boundary

This is stronger evidence than the earlier isolated references to `दृष्टि` and `बल`: BPHS 27.19 directly states a planetary aspect-strength rule.

However, the unresolved Mercury-Jupiter interpretation and classification details prevent treating every implementation choice as fully verified.

Therefore:

- `CLASSICAL_RULES` remains empty until the remaining parameters are verified.
- `drik_bala_aggregation` remains `not_calculated`.
- The quarter-aspect rule may be documented as a directly attested textual rule, not yet as a fully authorized executable implementation.
- Bhava Bala corrections and Ishta-Kashta phala applications remain separate.
- Chapter 26 aspect calculation evidence must be retained as a separate prerequisite.

### 52.10 References

- Sanskrit Wikisource, BPHS chapter 27, `स्पष्टबलाध्यायः`, verses 18–25.
- Siva.sh, BPHS chapter 27, verse 19.
- SanskritDocuments, BPHS chapters 21–30, verse 27.19.
- VedicPupil, BPHS chapter 27, verses 19 and 25.
- R. Santhanam, Brihat Parashara Hora Shastra, Vol. I, Ranjan Publications, printed page 284, section `DRIG BALA (ASPECTUAL STRENGTH)`; OCR limitations noted above.
- Existing chapter 26 source and aspect audit sections in this document.
## 53. BPHS 27.19 — Comparative Translation of the Mercury-Jupiter Clause

### 53.1 Question revisited

Section 52.5 recorded an unresolved question: does the Mercury-Jupiter aspect clause add their full aspects after the ordinary quarter adjustments, or replace their ordinary quarter treatment?

A further comparison of accessible translations provides stronger evidence for the additive reading.

### 53.2 Sanskrit construction

The verse reads:

`पापदृक्पादहीनं तच्छुभदृक्पादयुक् तथा ।`
`बलैक्यं ज्ञेज्यदृक्युक्तमेवं खेटबलं भवेत् ॥`

The first line specifies reduction by a quarter of malefic aspect and addition by a quarter of benefic aspect.

The second line describes the resulting `बलैक्य` as joined with `ज्ञेज्यदृक्`, the aspect of Mercury and Jupiter.

The sequence supports reading the Mercury-Jupiter clause as an additional operation after the quarter-based adjustment. The Sanskrit does not explicitly use the adjective `पूर्ण` in this clause, so the exact sense of "entire aspect" is partly established through translation and contextual interpretation.

### 53.3 Comparative translation evidence

The following accessible translations explicitly support adding the entire or full Mercury-Jupiter aspect:

1. Siva.sh, BPHS 27.19: "Super add the entire Drishti of Budh and Guru".
2. VedicPupil, BPHS 27.19: the quarter adjustment is followed by adding Mercury's and Jupiter's aspects.
3. R. Santhanam, Vol. I, printed page 284: "Super add the entire aspect of Mercury and Jupiter".
4. Nithin Palal, BPHS 27.19: take the quarter adjustments and add the whole aspect of Mercury and Jupiter.
5. KALKAISA, BPHS 27.19: its translation likewise says to add the whole aspect of Mercury and Jupiter.

These are translation and digital-text witnesses, not five independent manuscript witnesses. Their agreement supports a common interpretive reading, not independent textual ancestry.

### 53.4 Revised interpretation

The best-supported working interpretation is:

- Apply the quarter reduction for malefic aspects.
- Apply the quarter addition for benefic aspects.
- Add the entire Mercury-Jupiter aspect as a further contribution.

The replacement interpretation is not equally supported by the compared translations.

However, because the Sanskrit does not explicitly say `पूर्णदृष्टि`, the phrase "entire aspect" should remain identified as the established translation interpretation rather than a word-for-word quotation.

### 53.5 Remaining unresolved parameters

This clarification does not resolve:

- how Mercury is classified when its benefic or malefic status is conditional;
- the exact classification scope of `शुभ` and `पाप`;
- the precise aspect values and measurement procedure to be imported from chapter 26;
- the units and normalization required for the aspect contribution;
- whether any edition-specific reading changes the operation.

These questions require separate textual and computational verification.

### 53.6 Evidence assessment and implementation boundary

The additive full-aspect reading for Mercury and Jupiter is now the strongest supported interpretation of BPHS 27.19.

This does not authorize a complete executable Drik Bala algorithm. The remaining classification, aspect-measurement and unit questions must be resolved first.

Therefore:

- `CLASSICAL_RULES` remains empty.
- `drik_bala_aggregation` remains `not_calculated`.
- The full Mercury-Jupiter contribution is documented as the best-supported translation reading.
- Chapter 26 aspect calculation and the classification of aspecting planets remain separate prerequisites.
- No Bhava Bala correction is to be imported into planetary Drik Bala.

### 53.7 References

- Siva.sh, BPHS chapter 27, verse 19.
- VedicPupil, BPHS chapter 27, verse 19.
- R. Santhanam, Brihat Parashara Hora Shastra, Vol. I, Ranjan Publications, printed page 284.
- Nithin Palal, Bṛhat Parāśara Horāśāstra 27.19.
- KALKAISA, BPHS chapter 27, verse 19.
- Sanskrit Wikisource, BPHS chapter 27, verse 19.

## 54. BPHS 3.11 and 26.6–13 — Mercury Classification and Aspect-Measurement Direction Audit

### 54.1 Mercury's natural benefic/malefic classification

BPHS 3.11 reads:

`तत्रार्कशनिभूपुत्राः क्षीणेन्दुराहुकेतवः ।`
`क्रूराः शेषग्रहा सौम्याः क्रूरः क्रूरयुतो बुधः ॥`

The accessible Sanskrit transcription and translation identify the Sun, Saturn, Mars, waning Moon, Rahu and Ketu as krura; the remaining planets are saumya. Mercury becomes krura when joined with a krura planet.

This does not support treating Mercury as unconditionally benefic in every context.

### 54.2 Mercury in BPHS 27.19

BPHS 27.19 separately names `ज्ञ` (Mercury) and `इज्य` (Jupiter) in the Drik Bala clause.

The compared translations interpret this as adding the entire or whole aspect of Mercury and Jupiter after the quarter-based malefic and benefic adjustments.

The text therefore presents two questions which must not be silently collapsed:

- Mercury's natural classification can change through association with a malefic.
- The Drik Bala verse separately names Mercury's aspect as an additional contribution.

The available translations do not, by themselves, settle whether the Mercury contribution is always algebraically positive when Mercury is classified as krura, or how a conditional Mercury classification interacts with the ordinary quarter adjustment.

No sign convention for this interaction is authorized yet.

### 54.3 BPHS 26.3–5: general aspect proportions

The chapter describes general planetary aspects by sign distance:

- 3rd and 10th: one quarter.
- 5th and 9th: one half.
- 4th and 8th: three quarters.
- 7th: full.

All planets fully aspect the 7th. Saturn has special full aspects to the 3rd and 10th; Jupiter to the 5th and 9th; Mars to the 4th and 8th.

These are the general sign-distance proportions. They are not, by themselves, the complete degree-based aspect calculation required for Drik Bala.

### 54.4 BPHS 26.6–9: ordinary degree-based aspect calculation

Verses 26.6–9 describe a finer calculation using the exact longitudes of the aspecting and aspected bodies.

The accessible ParasharaHora transcription gives the verse 26.6 reading:

`दृश्याद् विशोध्य द्रष्टारं षड्राशिभ्योऽधिकान्तरम् ।`
`दिग्भ्यः संशोध्य तद्‌भागा द्विभक्ता दृक्‌ स्फुटा भवेत् ॥`

Its accompanying translation says to subtract the aspecting planet from the aspected planet, then apply the stated sign-distance and halving procedure.

However, the Santhanam translation and its explanatory note do not agree internally on the subtraction direction.

### 54.5 Cross-witness and internal commentary direction conflict

The previous correction in Section 55 was itself incomplete. It incorrectly stated that Santhanam's translation and explanatory note agree in their subtraction direction.

The searchable Santhanam Vol. I PDF gives three relevant statements:

1. The translation of verses 6–8 says to deduct the aspected longitude from the aspecting longitude.
2. The first sentence of the explanatory note on printed page 257 repeats that same verbal direction.
3. The next operational sentence says that when the aspected longitude is smaller than the aspector's longitude, 360 degrees must be added to the aspected longitude to facilitate subtraction.

The third instruction is not operationally consistent with the first two statements. Adding 360 degrees to the aspected longitude when it is smaller is the ordinary way to calculate the positive cyclic difference:

`(aspected_longitude + 360°) - aspector_longitude`

That operation is target-minus-aspector modulo 360 degrees, not aspector-minus-target.

Therefore, the Santhanam note contains a genuine internal direction conflict between its verbal subtraction statement and its operational 360-degree instruction. The translation repeats the verbal direction, but the operational instruction points the other way.

The Sanskrit construction:

`दृश्याद् विशोध्य द्रष्टारम्`

is grammatically analysed as subtracting the aspector (`द्रष्टारम्`, accusative) from the aspected point (`दृश्यात्`, ablative). Enjoy Learning Sanskrit gives the same direction.

A numerical consistency check also supports this operational direction. At a 90-degree forward separation from aspector to aspected point, the ordinary aspect table gives 45 Virupas, corresponding to the three-quarter aspect described for the fourth position in BPHS 26.3. Reversing the direction produces a different value.

The relevant Santhanam PDF text extraction has been inspected, but the printed page image has not been visually verified in this audit.

The best-supported working interpretation is therefore target-minus-aspector modulo 360 degrees, followed by the chapter's piecewise aspect-value rules. This remains a source-based assessment, not authorization to implement the complete Drik Bala algorithm.

### 54.6 Special degree-based aspect rules

BPHS 26.10–12 gives separate procedures for Saturn, Mars and Jupiter.

The accessible Santhanam text records:
- Saturn-specific calculations for several sign-distance intervals.
- Mars-specific calculations, including a full value through the interval described in verse 26.11.
- Jupiter-specific calculations for the intervals described in verse 26.12.

These special procedures must not be replaced by the general aspect table or by a single generic interpolation formula without verifying each verse and boundary.

### 54.7 Units and normalization

Santhanam's note in Chapter 26 states that Virupa denotes Shashtiamsa or Kala, and that 60 such units make one Rupa.

The same edition's explanatory material describes the aspect value in the 0–60 Virupa scale.

This establishes a useful unit convention for that translation, but does not independently settle every calculation boundary, direction or special-aspect case.

### 54.8 Evidence assessment and implementation boundary

Current supported conclusions:

- BPHS 3.11 does not treat Mercury as unconditionally benefic.
- BPHS 27.19 separately names Mercury and Jupiter in the Drik Bala clause.
- BPHS 26 distinguishes general sign-based proportions from finer degree-based aspects.
- Saturn, Mars and Jupiter have additional degree-based procedures.
- The accessible translations contain a material disagreement about longitude-subtraction direction.
- The unit convention of 60 Virupas per Rupa is documented in Santhanam's explanatory note.

Still unresolved:

- The exact sign of Mercury's additional Drik Bala contribution when Mercury is krura.
- The subtraction direction in BPHS 26.6–8.
- The exact Sanskrit reading and printed-page verification for the relevant calculation verses.
- Boundary handling and all special-aspect intervals.
- Reconciliation of the general aspect values with the degree-based formula at every interval.

Implementation boundary:

- `CLASSICAL_RULES` remains empty.
- `drik_bala_aggregation` remains `not_calculated`.
- No aspect-angle or Drik Bala formula is to be activated from this section alone.
- No Bhava Bala correction is to be imported into planetary Drik Bala.

### 54.9 References

- BPHS, Chapter 3, verse 11, VedicPupil Sanskrit transcription and translation:
  https://vedicpupil.in/library/books/brihat-parashara-hora-shastra/chapter-3
- BPHS, Chapter 26, verses 1–13, ParasharaHora Sanskrit transcription and translation:
  https://www.parasharahora.app/learn/bphs/read/26
- R. Santhanam, Brihat Parashara Hora Sastra, Vol. I, Ranjan Publications, Chapter 26, printed pages 255–257; PDF text extraction.
- BPHS, Chapter 27, verse 19, KALKAISA translation:
  https://kalkaisa.com/en/shodh/granth/brihat-parashara-hora/27

## 55. Correction Record — BPHS 26.6 Longitude Direction

### 55.1 Earlier statement corrected

Section 54.5 previously described the Santhanam translation and its explanatory note as internally contradictory.

That description was mistaken. The two Santhanam passages give the same subtraction direction.

This correction preserves the audit trail rather than silently erasing the earlier error.

### 55.2 Verified Santhanam wording

The searchable PDF text of R. Santhanam, Vol. I, gives:

- Printed page 255, verses 6–8 translation: deduct the longitude of the aspected planet from that of the aspecting planet.
- Printed page 257, explanatory note: the longitude of the aspected planet is to be deducted from that of the aspector; add 360 degrees to the aspected longitude when it is smaller.

These passages agree with each other.

The same PDF text gives explicit special calculations in verses 26.11 and 26.12 by deducting Mars or Jupiter from the planet aspected by them. These special verses are relevant corroborating context, but they do not independently settle the general verse 26.6 syntax.

### 55.3 Sanskrit grammatical evidence

The transmitted reading is:

`दृश्याद् विशोध्य द्रष्टारं षड्राशिभ्योऽधिकान्तरम् ।`

The accessible grammatical analysis identifies:

- `दृश्यात्` as ablative, referring to the aspected/seen planet.
- `द्रष्टारम्` as accusative, referring to the aspecting planet.
- `विशोध्य` as an absolutive meaning having subtracted.

This construction supports subtracting the aspector from the aspected position.

The Enjoy Learning Sanskrit translation follows this interpretation. Santhanam's English translation and note instead specify subtracting the aspected position from the aspector.

### 55.4 Revised evidence assessment

The actual evidence state is:

1. Santhanam translation and Santhanam explanatory note: internally consistent.
2. Sanskrit grammatical construction and Enjoy Learning Sanskrit translation: support the opposite direction.
3. The disagreement is therefore cross-witness/cross-interpretation, not an internal contradiction in Santhanam.
4. The printed scan image has not yet been visually inspected here; searchable PDF text extraction alone is not equivalent to visual page verification.
5. The precise mathematical convention and any edition-specific textual variant still require reconciliation.

### 55.5 Implementation boundary

- Do not implement either subtraction direction solely from this comparison.
- Verify the relevant printed Sanskrit verse and worked numerical examples.
- Keep general aspect calculation separate from the special Saturn, Mars and Jupiter procedures.
- `CLASSICAL_RULES` remains empty.
- `drik_bala_aggregation` remains `not_calculated`.

### 55.6 References

- R. Santhanam, Brihat Parashara Hora Sastra, Vol. I, Chapter 26, printed pages 255–257; searchable PDF text extraction.
- Enjoy Learning Sanskrit, BPHS Chapter 26, verse 6, Sanskrit text, translation and grammatical analysis.
- Siva.sh, BPHS Chapter 26, verses 6–10, Sanskrit text and translation.
- VedicPupil, BPHS Chapter 26, verse 7 and Chapter 26 overview.

## 56. Second Correction — Santhanam 26.6 Direction and the 360-Degree Instruction

### 56.1 Why Section 55 needed correction

Section 55 correctly withdrew the claim that the Santhanam translation and note were internally contradictory, but it then went too far by declaring that the translation and note agreed.

That conclusion overlooked the operational meaning of the note's 360-degree instruction. This section supersedes that conclusion.

### 56.2 Three Santhanam statements

The searchable PDF text of R. Santhanam, Vol. I, Chapter 26, gives:

- Printed page 255, verses 6–8 translation: deduct the aspected longitude from the aspecting longitude.
- Printed page 257, explanatory note: the aspected longitude is to be deducted from the aspector's longitude.
- The same note: if the aspected longitude is smaller than the aspector's longitude, increase the aspected longitude by 360 degrees to facilitate deduction.

The first two are verbally consistent. The third is not operationally consistent with them.

For example, let the aspector be at 200 degrees and the aspected point at 100 degrees:

- Verbal aspector-minus-aspected operation: 200 - 100 = 100 degrees.
- The note's 360-degree instruction: (100 + 360) - 200 = 260 degrees.

The second operation is aspected-minus-aspector modulo 360 degrees.

### 56.3 Sanskrit grammar

The verse reads:

`दृश्याद् विशोध्य द्रष्टारं षड्राशिभ्योऽधिकान्तरम् ।`

The grammatical analysis identifies:

- `दृश्यात्`: ablative, from the aspected/seen point.
- `द्रष्टारम्`: accusative, the aspecting planet.
- `विशोध्य`: absolutive, having subtracted.

This supports subtracting the aspector from the aspected point. Enjoy Learning Sanskrit's translation follows that reading.

### 56.4 Numerical consistency with the graded aspects

BPHS 26.3 describes the ordinary graded aspects:

- Third/tenth position: one quarter.
- Fifth/ninth position: one half.
- Fourth/eighth position: three quarters.
- Seventh position: full.

For a 90-degree forward separation from aspector to aspected point, the piecewise degree table gives 45 Virupas, or three quarters of 60. Reversing the direction gives a different result.

This consistency check supports the target-minus-aspector direction. It does not by itself establish every boundary, special-planet correction, or textual variant.

### 56.5 The term `दिग्भ्यः`

The verse uses the reading `दिगभ्यः` / `दिग्भ्यः` in available transcriptions. Sanskrit lexicographic sources record `दिक्` both as direction and as the number ten in Bhūta-saṅkhyā usage.

This supports the traditional interpretation of ten (signs), or 300 degrees, in this computational context. The 360-degree interpretation found in one modern translation is not supported by the numerical value of `दिक्` as ten.

The distinction between a lexical numerical value and the contextual interpretation of the verse is retained: the full printed Sanskrit witness still requires visual collation.

### 56.6 Revised evidence assessment

1. Santhanam's translation and the first sentence of its note verbally specify aspector-minus-aspected.
2. Santhanam's 360-degree operational instruction instead specifies the positive cyclic difference, target-minus-aspector modulo 360 degrees.
3. Sanskrit grammar and Enjoy Learning Sanskrit support target-minus-aspector.
4. The 90-degree test agrees with the three-quarter aspect in BPHS 26.3 when target-minus-aspector is used.
5. `दिक्` has the numerical value ten in Bhūta-saṅkhyā usage, supporting 300 degrees rather than 360 degrees in this context.
6. The printed page image has not been visually inspected; the current Santhanam evidence is searchable PDF text extraction.
7. The Sanskrit scan, edition variants, all piecewise boundaries, and special aspects still require a complete source audit.

### 56.7 Implementation boundary

- Do not implement Drik Bala from this partial resolution alone.
- Preserve target-minus-aspector modulo 360 degrees as the best-supported working interpretation for further verification.
- Keep the general aspect curve separate from Saturn, Mars, and Jupiter special procedures.
- Do not infer Mercury's benefic/malefic treatment from this direction audit.
- `CLASSICAL_RULES` remains empty.
- `drik_bala_aggregation` remains `not_calculated`.

### 56.8 References

- R. Santhanam, Brihat Parashara Hora Sastra, Vol. I, Chapter 26, printed pages 255–257; searchable PDF text extraction.
- Enjoy Learning Sanskrit, BPHS Chapter 26, verse 6, Sanskrit text, translation, and grammatical analysis.
- Indike Pramāṇa, BPHS Chapter 26, verses 6–8.
- Nithin Palal, BPHS Chapter 26, verses 6–8.
- Sanskrit dictionary entries for `दिक्`, including its Bhūta-saṅkhyā value ten.
- BPHS 26.3, graded sign-based aspects, used only as a numerical consistency check.

## 57. BPHS 26.6–9 — General Degree-Based Aspect Function and Verse 26.7 Translation Audit

### 57.1 Scope and direction convention

This section reconstructs the ordinary degree-based aspect function from BPHS 26.6–9. It does not include the special Saturn, Mars, or Jupiter procedures in verses 26.10–12.

For this working reconstruction, define:

`d = (aspected_longitude - aspector_longitude) mod 360°`

The direction is the one supported by the grammatical reading `दृश्याद् विशोध्य द्रष्टारम्` and the Sanskrit transcription represented by Enjoy Learning Sanskrit and Indike.

The result is an aspect value on the 0–60 Virupa scale. The reconstruction is for source analysis and numerical checking, not authorization to implement the complete Shadbala calculation.

### 57.2 Piecewise ordinary aspect reconstruction

Let `d` be the forward cyclic separation in degrees, from 0° through 360°.

| Forward separation `d` | Ordinary aspect value | Source operation |
|---|---:|---|
| 0° to below 30° | 0 | No ordinary aspect in this interval |
| 30° to below 60° | `(d - 30°) / 2` | Verse 26.9: remainder after one sign divided by two |
| 60° to below 90° | `d - 45°` | Verse 26.8: remainder after two signs plus 15 |
| 90° to below 120° | `30° + (120° - d) / 2` | Verse 26.8: subtract from four signs, halve, add 30 |
| 120° to below 150° | `150° - d` | Verse 26.7: subtract from five signs |
| 150° to below 180° | `2 × (d - 150°)` | Verse 26.7: double the degrees beyond five signs |
| 180° to 300° | `(300° - d) / 2` | Verse 26.6: subtract from ten signs and halve |
| Above 300° to below 360° | 0 for the ordinary aspect curve | No positive result from the ten-sign construction |

The exact 180-degree point is assigned 60 Virupas by the full seventh-house aspect in BPHS 26.3–4. The neighbouring formula limits approach the same value.

The exact boundary points at 30°, 60°, 90°, 120°, 150°, 180°, and 300° must be tested explicitly. The table expresses the continuous mathematical reconstruction; strict wording such as `adhike` (“in excess of”) does not always state equality cases independently.

### 57.3 Worked checks

These checks use the ordinary aspect curve only:

- `d = 30°`: 0 Virupa.
- `d = 45°`: `(45 - 30) / 2 = 7.5` Virupas.
- `d = 60°`: 15 Virupas.
- `d = 75°`: `75 - 45 = 30` Virupas.
- `d = 90°`: `30 + (120 - 90) / 2 = 45` Virupas.
- `d = 120°`: 30 Virupas.
- `d = 135°`: 15 Virupas.
- `d = 150°`: 0 Virupa.
- `d = 165°`: `2 × (165 - 150) = 30` Virupas.
- `d = 180°`: 60 Virupas by the full seventh-house aspect.
- `d = 210°`: `(300 - 210) / 2 = 45` Virupas.
- `d = 240°`: 30 Virupas.
- `d = 270°`: 15 Virupas.
- `d = 300°`: 0 Virupa.

These checks show why the subtraction direction and the ten-sign complement cannot be treated as interchangeable details.

### 57.4 Verse 26.7: `द्विघ्न` is multiplication, not division

The relevant reading is:

`पञ्चाधिके विना राशिं भागाद्विघ्नाश्च दृक् स्फुटा ।`

The compound `द्विघ्न` denotes multiplication by two. In the interval greater than five signs and below six signs, the degrees remaining after removing five complete signs are doubled.

This is supported by:
- Indike's Chapter 26 translation, which says the degrees are doubled.
- VedicPupil's verse 26.7 translation, which also says to multiply the degrees by two.
- Siva.sh's Chapter 26 translation, which gives the same multiplication operation.

The full-chapter English rendering at Enjoy Learning Sanskrit describes this operation as division by two. That English wording conflicts with the Sanskrit `द्विघ्न` and with the parallel translations above. It must not be used as the computational reading of this clause without further textual evidence.

### 57.5 Distinguish `द्विघ्न` from `द्वयाप्त`

Verse 26.7 uses `द्विघ्न` for doubling.

Verse 26.9 uses `द्वयाप्त` in the expression:

`रूपाधिके विना राशिं भागा द्वयाप्ताश्च दृग् भवेत्`

The latter is interpreted as division by two for the degrees remaining after one complete sign.

These are different operations in different intervals. They must not be normalized to a single multiplier.

### 57.6 Relationship to the sign-based quarter progression

BPHS 26.3 describes the general sign-based progression:
- Third and tenth: one quarter.
- Fifth and ninth: one half.
- Fourth and eighth: three quarters.
- Seventh: full.

The degree-based reconstruction in verses 26.6–9 varies continuously with exact longitude separation. Its values at key separations are consistent with the quarter progression:
- 60°: 15 Virupas.
- 90°: 45 Virupas.
- 120°: 30 Virupas.
- 180°: 60 Virupas.
- 240°: 30 Virupas.
- 270°: 15 Virupas.

This comparison is a consistency check, not proof that every special aspect or boundary has been resolved.

### 57.7 Remaining source questions

1. The printed Sanskrit page in the Santhanam edition still needs visual collation.
2. The direction disagreement between grammatical Sanskrit and Santhanam's verbal translation remains documented in Sections 54–56.
3. Exact equality treatment at every interval boundary needs confirmation from a printed witness or worked example.
4. The ordinary curve must remain separate from Saturn, Mars, and Jupiter special aspect procedures in verses 26.10–12.
5. The meaning and scope of the ten-sign limit must be checked against the complete Sanskrit and commentary context.
6. This reconstruction does not determine how Mercury's conditional benefic/malefic classification is applied in Drik Bala.

### 57.8 Implementation boundary

- This section is a mathematical reconstruction for audit purposes only.
- Do not transfer this ordinary aspect curve into a production Shadbala result until the source and boundary audit is complete.
- Do not combine the special aspect procedures of verses 26.10–12 with the ordinary curve without a separately verified rule.
- `CLASSICAL_RULES` remains empty.
- `drik_bala_aggregation` remains `not_calculated`.

### 57.9 References

- BPHS 26.3–4: ordinary sign-based quarter progression and special full aspects.
- BPHS 26.6–9: degree-based aspect calculation.
- Enjoy Learning Sanskrit, BPHS Chapter 26, verses 6–9, Sanskrit transcription, word analysis, and translation.
- Indike Pramāṇa, BPHS Chapter 26, verses 6–9.
- VedicPupil, BPHS Chapter 26, verses 6–9.
- Siva.sh, BPHS Chapter 26, verses 6–10.
- R. Santhanam, Brihat Parashara Hora Sastra, Vol. I, Chapter 26, printed pages 254–257.

## 58. BPHS 26.10–12 — Special Aspect Rules: Text, Translation, and Internal Consistency Audit

### 58.1 Scope

This section audits the special degree-based aspect passages for Saturn, Mars, and Jupiter in BPHS 26.10–12.

It keeps three separate questions distinct:

1. The special sign-based aspects stated in BPHS 26.4.
2. The degree-based procedures in BPHS 26.10–12.
3. The translation and operational interpretation of those procedures.

No special-aspect formula is approved for production implementation by this section.

### 58.2 Sanskrit text represented across digital witnesses

The following readings are represented in Sanskrit Wikisource, SanskritDocuments, Enjoy Learning Sanskrit, VedicPupil, and other digital transcriptions:

**26.10 — Saturn**

`एकभे नवभे भागा भुक्ता भोग्या द्विसंगुणाः ।`
`द्विभेंऽशार्धोनिताः षष्टिरष्टभे खाग्नियुग् लवाः ॥`

**26.11 — Mars**

`त्रिसप्तभे तु भौमस्य षष्टिरत्र लवोनिता ।`
`सार्धांशास्तिथिसंयुक्ता द्विभे रूपं सदाऽङ्गभे ॥`

**26.12 — Jupiter**

`त्रिसप्तभे तु जीवस्य भागार्धं शरवेदयुक् ।`
`द्विगुणैस्तु लवैश्चोनाः खरसाश्चतुरष्टभे ॥`

Agreement among websites reproducing the same digital text is not proof of independent manuscript agreement. These readings still require collation against printed or manuscript witnesses.

### 58.3 Saturn — verse 26.10 and its operational ambiguity

The digital translations commonly explain verse 26.10 as follows:

- In the first and ninth sign, elapsed or remaining degrees are doubled.
- In the second sign, the value is sixty minus half the degrees.
- In the eighth sign, thirty is added to the degrees.

This is the interpretation represented by Enjoy Learning Sanskrit and VedicPupil.

The Santhanam Vol. I commentary on printed page 256 gives a different operational exposition for Saturn:

- Above one sign, double the degrees after ignoring the sign.
- Above nine signs, double the degrees to elapse.
- Above two signs, halve the degrees and deduct them from sixty.
- Above eight signs, add thirty to the degrees.
- Other cases are processed by the preceding general rules.

The Santhanam commentary therefore cannot simply be treated as a word-for-word restatement of the short Sanskrit verse. Its operational conditions and the digital translations must be compared clause by clause.

Santhanam's later note on printed page 257 gives a simplified special-aspect addition:
- Saturn: add 45 Virupas for aspect angles from 60° to 90° and from 270° to 300°.

That simplified addition is a commentary-level operational statement. It must not be silently substituted for the Sanskrit verse or treated as independently established by it.

The ordinary aspect curve in Section 57 and this Saturn-specific addition also require a separate numerical consistency analysis. A mechanical addition must not be assumed to remain within the 0–60 Virupa range.

**Current status:** Saturn's special degree procedure remains unresolved. The Sanskrit wording, translation, Santhanam commentary, and simplified note have not yet been reconciled into one verified algorithm.

### 58.4 Mars — verse 26.11 and the sixth-sign issue

The verse contains three important expressions:

- `त्रिसप्तभे` — third and seventh signs.
- `सार्धांशास्तिथिसंयुक्ता द्विभे` — a degree-related expression associated with the second sign and the number fifteen.
- `रूपं सदाऽङ्गभे` — a full Rupa associated with `अङ्गभे`.

The digital translations generally explain the verse as:

- Third and seventh: sixty minus the degrees.
- Second: one and a half times the degrees, plus fifteen.
- Sixth: always one full Rupa.

Santhanam's commentary gives a related operational explanation:

- At three or seven signs, subtract the degrees from sixty.
- Above two signs, add half the degrees and fifteen.
- At six signs, the value is one Rupa.

A separate internal comparison is necessary: BPHS 26.4 identifies Mars's special full aspects with the fourth and eighth positions, whereas the commonly published reading and translation of 26.11 associate `अङ्गभे` with the sixth sign.

This discrepancy must not be silently corrected by changing `अङ्गभे`, replacing the sign number, or assuming that the two passages use an identical counting convention.

**Current status:** The second-sign expression, the sixth-sign full-Rupa clause, and their relationship to the fourth/eighth special aspects in 26.4 require textual and contextual verification.

### 58.5 Jupiter — verse 26.12 and the fifth/ninth issue

The verse contains:

- `त्रिसप्तभे` — third and seventh signs.
- `भागार्धं शरवेदयुक्` — half the degrees with a numerical addition.
- `द्विगुणैस्तु लवैः` — a doubled degree/minute quantity.
- `चतुरष्टभे` — fourth and eighth signs.

The commonly published translations explain the operations as:

- Third and seventh: half the degrees plus forty-five.
- Fourth and eighth: sixty minus twice the degrees.

Santhanam's commentary gives the same broad operational interpretation for these two intervals.

However, BPHS 26.4 identifies Jupiter's special full aspects with the fifth and ninth positions. Verse 26.12's third/seventh and fourth/eighth expressions therefore cannot be relabelled as the fifth/ninth special aspects without a separate textual argument.

The verse's exact degree arithmetic, sign-count convention, and relation to the general curve remain to be checked.

**Current status:** The translation is reasonably consistent across the consulted digital sources, but a complete operational interpretation and reconciliation with 26.4 are not established.

### 58.6 Do not merge the three special procedures

The three special passages are not interchangeable:

- Saturn has its own wording in 26.10 and continuation from 26.9.
- Mars has its own clauses in 26.11.
- Jupiter has its own clauses in 26.12.

The general aspect curve from 26.6–9 must not be modified by an assumed universal bonus or a single generic special-aspect function.

The following must remain distinct during further research:

1. The ordinary aspect value.
2. The planet-specific special-aspect calculation.
3. The sign-based full-aspect statement in 26.4.
4. Any commentary-derived shortcut or correction.

A numerical shortcut in a modern commentary is not automatically a literal Sanskrit rule.

### 58.7 Source quality and remaining verification

1. Sanskrit Wikisource and SanskritDocuments provide useful digital text references, but their agreement does not establish independent manuscript witnesses.
2. Enjoy Learning Sanskrit and VedicPupil provide modern translations and transcriptions, not independent printed editions.
3. Siva.sh reproduces Sanskrit and English commentary material; it must not be counted as an independent manuscript witness.
4. The Santhanam PDF searchable text contains the relevant commentary on printed pages 256–257. Its printed Sanskrit and commentary still require direct visual collation.
5. The exact reading and interpretation of `अङ्गभे` in 26.11 require special attention.
6. The relationship between 26.4 and the special procedures in 26.10–12 remains unresolved.
7. The angle direction must remain consistent with the separately documented direction audit in Sections 54–56; a translation's subtraction wording must not silently override the Sanskrit grammar.
8. Boundary cases and the treatment of exact sign beginnings/endings require separate tests after the textual interpretation is settled.

### 58.8 Implementation boundary

- This section is a source and interpretation audit, not an implementation specification.
- Do not add Saturn, Mars, or Jupiter special-aspect formulas to production code from these translations alone.
- Do not silently alter the ordinary aspect curve in Section 57.
- Do not infer a correction to the Sanskrit text from the expected traditional full-aspect positions.
- Do not combine special aspects with the Drik Bala quarter adjustment until their source and arithmetic are independently verified.
- `CLASSICAL_RULES` remains empty.
- `drik_bala_aggregation` remains `not_calculated`.

### 58.9 References

- BPHS 26.4 and 26.9–12: general special-aspect context and the three special procedures.
- R. Santhanam, Brihat Parashara Hora Sastra, Vol. I, Chapter 26, printed pages 256–257.
- Sanskrit Wikisource, BPHS Chapter 26, verses 9–13.
- SanskritDocuments, BPHS Chapter 26.
- Enjoy Learning Sanskrit, BPHS Chapter 26, verses 10–12.
- VedicPupil, BPHS Chapter 26, verses 10–12.
- Siva.sh, BPHS Chapter 26, verses 10–12.

## 59. Santhanam pp. 256–257 — Correction Record for Section 58

### 59.1 Reason for correction

The online searchable text of the Santhanam Vol. I edition has now been inspected around printed pages 256–257. This reveals that Section 58 omitted important commentary evidence and overstated the completeness of its account.

This section records the correction without silently rewriting the earlier audit.

### 59.2 Printed page 256 — separate procedures for all three planets

The searchable text identifies three consecutive commentary headings:

- 9–10. Special Consideration for Saturn's Aspects.
- 11. Special Consideration for Mars' Aspects.
- 12. Special Consideration for Jupiter's Aspects.

The commentary therefore does not give a Saturn-only special procedure on this page.

The searchable English text describes Saturn's procedure in terms of:
- More than one sign: double the degrees after ignoring the sign.
- More than nine signs: double the elapsed degrees.
- More than two signs: halve the degrees beyond two signs and deduct from sixty.
- More than eight signs: add thirty to the degrees.
- Other cases: use the preceding general procedure.

The exact syntax and interval boundaries still require visual collation with the printed page.

For Mars, the searchable commentary states:
- Subtract Mars's longitude from the aspected planet's longitude.
- At three or seven signs plus degrees, subtract the degrees from sixty.
- In another interval, add half the degrees and fifteen.
- At a further sign interval, one Rupa is the value.

However, the OCR/searchable text has lost the sign-count expression in the latter two clauses. It must not be reconstructed by guessing.

For Jupiter, the searchable commentary states:
- Subtract Jupiter's longitude from the aspected planet's longitude.
- At three or seven signs plus degrees, halve the degrees and add forty-five.
- At four or eight signs plus degrees, subtract the degrees from sixty.
- Other cases follow the preceding general procedure.

This confirms that the Santhanam commentary treats Saturn, Mars, and Jupiter separately. It does not by itself settle every Sanskrit reading or counting convention.

### 59.3 Printed page 257 — all three simplified additions

The searchable text on printed page 257 gives a simplified commentary-level formula for all three planets:

- Mars: add 15 Virupas in the stated 90°–120° and 210°–240° regions. The second interval's final endpoint is OCR-damaged in the searchable copy and requires visual verification.
- Jupiter: add 30 Virupas in the 120°–150° and 240°–270° regions.
- Saturn: add 45 Virupas in the 60°–90° and 270°–300° regions.

This corrects the incomplete statement in Section 58.3, which recorded only Saturn's addition.

These additions are presented by Santhanam as a simple formula following the general speculum rules. They must not be assumed to be literal translations of verses 26.10–12.

The searchable text is also insufficient to decide whether the additions are applied to every point in the stated intervals, how endpoints are handled, or how the result is constrained to the 0–60 Virupa range.

### 59.4 Important distinction: verse procedures versus commentary shortcut

The following are separate evidence layers:

1. Sanskrit verses 26.10–12.
2. Santhanam's planet-specific commentary on printed page 256.
3. Santhanam's simplified additions on printed page 257.
4. Modern digital translations of the Sanskrit verses.
5. Any numerical implementation derived from these materials.

Agreement or disagreement between these layers must be documented rather than resolved by silently choosing one.

### 59.5 Corrections required to Section 58

1. Section 58.3 must not describe the page 257 shortcut as Saturn-only. Mars and Jupiter additions are also present.
2. Section 58.4 must not present the Mars sign-count clause as settled. The searchable commentary loses the relevant sign expression, and the digital translation's interpretation of `अङ्गभे` requires further checking.
3. Section 58.5 must include the separate Santhanam commentary procedure on page 256 and distinguish it from the page 257 shortcut.
4. The apparent tension between BPHS 26.4 and the wording of 26.11 remains unresolved. Neither a Sanskrit emendation nor a changed sign count is authorized.
5. The endpoint and numerical range behaviour of all three page 257 additions remain unverified.

### 59.6 Source limitations

The inspected online Santhanam copy is searchable text hosted by Scribd. Its OCR contains damaged words and missing expressions. It is useful for locating the commentary and identifying questions, but it is not a substitute for visual inspection of the printed pages.

The page 256 Mars interval cannot be restored from the missing OCR words alone. The page 257 Mars endpoint is likewise not accepted as final until visually checked.

### 59.7 Implementation boundary

- This correction record does not authorize implementation of any special-aspect formula.
- Do not treat the page 257 additions as Sanskrit verse text.
- Do not infer missing sign counts from expected traditional aspects.
- Do not combine the three planet-specific procedures into one generic adjustment.
- Keep the general curve, planet-specific commentary, and special full-aspect statements separate.
- `CLASSICAL_RULES` remains empty.
- `drik_bala_aggregation` remains `not_calculated`.

### 59.8 References

- R. Santhanam, Brihat Parashara Hora Sastra, Vol. I, Chapter 26, printed pages 256–257.
- Santhanam Vol. I searchable copy, Chapter 26, aspect evaluation and special considerations:
  https://es.scribd.com/doc/109737377/68036908-BPHS-Santhanam-Vol-1
- Santhanam Vol. I, searchable excerpt of printed pages 257–258:
  https://www.scribd.com/document/1069209816/BPHS-1-RSanthanam-1-16
- Enjoy Learning Sanskrit, BPHS Chapter 26, verses 10–12:
  https://enjoylearningsanskrit.com/scriptures/parashara/chapter-26/
- VedicPupil, BPHS Chapter 26:
  https://vedicpupil.in/library/books/brihat-parashara-hora-shastra/chapter-26

## 60. Santhanam Printed Text — Mars Clause Recovery and Witness Discrepancy

### 60.1 New evidence and reason for correction

A full searchable copy of R. Santhanam, Brihat Parashara Hora Sastra, Vol. I, was located. Its extracted text includes the commentary on printed pages 256–257.

This evidence corrects two statements in Section 59:

1. The searchable commentary on printed page 256 does preserve the Mars sign-count conditions.
2. The searchable page 257 Mars interval is 210°–249°, not 210°–240°.

The extracted PDF text is useful evidence, but it is not a substitute for visual inspection of the printed page.

### 60.2 Mars commentary on printed page 256

The searchable Santhanam commentary states:

- At three or seven signs plus degrees, reduce the degrees from sixty.
- Above two signs, increase the degrees by half of themselves and add fifteen.
- If the sum is six signs, one Rupa is the value.

This recovers the sign-count expression that Section 59.2 had described as missing from the searchable text.

The six-sign clause must be recorded exactly as the commentary states it. It must not automatically be expanded into a whole interval from six to seven signs unless a separate textual witness or explicit commentary establishes that interval.

### 60.3 Mars addition on printed page 257

The searchable Santhanam text states:

`90–120 degrees or 210–249 degrees`

For these stated regions, add 15 Virupas to the value obtained from the speculum.

This corrects Section 59.3, which recorded the second region as 210°–240°.

The value 249° is the reading in the searchable PDF text. Its final printed digit still requires visual collation before it is treated as definitively established from the physical printed page.

### 60.4 Sanskrit witness discrepancy

The Sanskrit verses published by Wikisource, SanskritDocuments, Enjoy Learning Sanskrit, and other digital transcriptions give the Mars verse as:

`त्रिसप्तभे तु भौमस्य षष्टिरत्र लवोनिता ।`
`सार्धांशास्तिथिसंयुक्ता द्विभे रूपं सदाऽङ्गभे ॥`

The searchable Santhanam PDF extraction around the Mars commentary heading also exposes a Sanskrit line in a different form:

`द्विस्थाने तु भोगस्य दृष्टेः स्वाभाविता ।`
`साध्यसिद्धिर्विज्ञेया द्विगुणं स्वदृशोऽन्तरे ॥`

This apparent difference must not be dismissed as an OCR error without inspecting the printed page. It may reflect a different reading, layout/extraction alignment, or a transcription problem.

No emendation is authorized at this stage.

### 60.5 What is and is not resolved

Resolved from the searchable Santhanam commentary:

- The Mars clause above two signs includes adding half the degrees and fifteen.
- The six-sign clause is stated as one Rupa.
- The simplified Mars addition is printed in searchable text as 90°–120° and 210°–249°.

Still unresolved:

1. Whether the Sanskrit line extracted from Santhanam is correctly aligned with the Mars verse on the printed page.
2. Whether the six-sign one-Rupa statement applies only at the exact six-sign point or to a wider interval.
3. Whether the printed page 257 endpoint is unambiguously 249°.
4. How the commentary's planet-specific calculations interact with the ordinary curve and its endpoint rules.
5. Whether the simplified additions can exceed 60 Virupas when mechanically added to the ordinary curve.

### 60.6 Corrections to earlier audit sections

Section 59.2 must be read with this correction: the Mars sign-count conditions are present in the searchable PDF text and are not missing there.

Section 59.3 must be read with this correction: the searchable Mars interval is 210°–249°, not 210°–240°.

Section 58.4 must not treat the sixth-sign one-Rupa clause as evidence that Mars's special sign-based full aspects in BPHS 26.4 are at the sixth sign. The two passages require separate interpretation and may describe different aspects or stages of calculation.

### 60.7 Implementation boundary

- This correction does not authorize production implementation.
- Do not expand the exact six-sign statement into a six-to-seven-sign interval without evidence.
- Do not replace the digital Sanskrit verse with the Santhanam extracted line without visual collation.
- Do not silently change the 249° endpoint to 240°.
- Do not assume that the simple +15 Virupa addition is always bounded by 60.
- `CLASSICAL_RULES` remains empty.
- `drik_bala_aggregation` remains `not_calculated`.

### 60.8 References

- R. Santhanam, Brihat Parashara Hora Sastra, Vol. I, Chapter 26, printed pages 256–257, searchable PDF extraction.
- Santhanam Vol. I PDF, chapter 26, lines corresponding to printed pages 256–258:
  https://storage.yandexcloud.net/j108/library/hr6fkynz/Maharishi_Parashara_-_Brihat_Parasara_Hora_Sastra_%28Vol._1%29.pdf
- Sanskrit Wikisource, BPHS Chapter 26:
  https://sa.wikisource.org/wiki/बृहत्पाराशरहोराशास्त्रम्_26
- SanskritDocuments, BPHS Chapters 21–30:
  https://sanskritdocuments.org/doc_z_misc_sociology_astrology/par2130.html
- Enjoy Learning Sanskrit, BPHS 26.11:
  https://enjoylearningsanskrit.com/scriptures/parashara/chapter-26/verse-11/
- ParasharaHora, BPHS Chapter 26, Mars verse translation:
  https://www.parasharahora.app/learn/bphs/read/26

## 61. Parallel Santhanam Copy — Corroboration and Evidence Limits

### 61.1 Additional searchable copy located

A second online access point for R. Santhanam's Brihat Parashara Hora Sastra, Vol. I, was inspected through a searchable 482-page Scribd copy.

The document identifies:
- Translator/commentator: R. Santhanam.
- Publisher: Ranjan Publications.
- Volume: I.
- Chapter 26: Evaluation of Planetary Aspects.
- Chapter 26 begins at printed page 251.

This is another searchable access point to the same Santhanam edition, not an independently established Sanskrit manuscript witness.

### 61.2 Mars commentary — printed page 256

The Scribd text extraction independently exposes the English Mars commentary heading and its operational statements:

- Three or seven signs plus degrees: reduce the degrees from 60.
- Above two signs: increase the degrees by half of themselves and add 15.
- At six signs: one Rupa is the stated value.

The extracted wording is consistent with the searchable Yandex-hosted Santhanam PDF already recorded in Section 60.

The sign-count text in the Scribd extraction is partially obscured by extraction gaps. It does not supply a clean independent Sanskrit reading for the Mars verse.

### 61.3 Mars simplified interval — printed page 257

The Scribd searchable extraction states the Mars addition as:

`90–120 degrees or 210–249 degrees`

It explicitly places the value 249 in the extracted text, corroborating the same reading in the other searchable Santhanam PDF.

This is useful corroboration of the searchable transcription. It does not constitute visual confirmation of the final printed digit.

### 61.4 Adjacent Jupiter and Saturn notes

The same extraction places the Jupiter and Saturn simplified additions immediately after the Mars statement:

- Jupiter: 120–150 degrees or 240–270 degrees; add 30 Virupas.
- Saturn: 60–90 degrees or 270–300 degrees; add 45 Virupas.

These remain commentary-level simplified additions and must not be confused with the Sanskrit special-aspect verses themselves.

### 61.5 Witness classification

The two searchable access points are:
1. The full Santhanam Vol. I PDF hosted on Yandex storage.
2. The searchable 482-page Santhanam Vol. I copy on Scribd.

Both identify the same translator and publisher. They are not demonstrated to be independent editions, manuscript witnesses, or independent Sanskrit textual traditions.

Therefore:
- Agreement on 210–249 strengthens confidence in the searchable Santhanam reading.
- It does not establish the physical printed glyph beyond doubt.
- It does not resolve the Sanskrit line discrepancy recorded in Section 60.4.
- It does not justify emending the Sanskrit text.

### 61.6 Remaining visual-collation requirements

The following still require direct inspection of the printed page image:

1. The final digit of the Mars interval on printed page 257.
2. The Sanskrit line and its exact alignment under the Mars heading on printed page 256.
3. The exact sign-count expression in the six-sign Mars clause.
4. Whether page layout, line wrapping, or extraction order caused the apparent Sanskrit discrepancy.

No visual inspection is claimed in this section.

### 61.7 Implementation boundary

This additional searchable copy does not authorize implementation.

- `CLASSICAL_RULES` remains empty.
- `drik_bala_aggregation` remains `not_calculated`.
- Do not infer a six-to-seven-sign interval from the exact six-sign statement.
- Do not silently emend either Sanskrit reading.
- Do not treat the 210–249 commentary interval as a verified production algorithm.
- Keep ordinary aspect calculations and planet-specific commentary additions separately documented.

### 61.8 References

- R. Santhanam, Brihat Parashara Hora Sastra, Vol. I, Chapter 26, Scribd searchable copy, printed pages 256–258:
  https://www.scribd.com/doc/133113539/BRIHAT-PARASHARA-HORA-SHASTRA-Vol-1-En-gI-isht-rans-I-a-tion-c-ommenlary-annotation-and-editing-by-R-SANTHANAM
- Santhanam Vol. I, Yandex-hosted searchable PDF:
  https://storage.yandexcloud.net/j108/library/hr6fkynz/Maharishi_Parashara_-_Brihat_Parasara_Hora_Sastra_%28Vol._1%29.pdf
- eLibrary of Yoga, Santhanam Vol. I and Vol. II archive metadata:
  https://elibraryofyoga.com/items/13b2600f-95fd-4bb5-86b4-a18396c68993

## 62. Internet Archive Scan Locator — Printed Pages 256–257

### 62.1 Original scan collection located

An Internet Archive item for R. Santhanam's Brihat Parashara Hora Sastra, Vol. I, was located:

- Internet Archive identifier: `BPHSEnglish`
- Volume file: `BPHS - 1 RSanthanam`
- Translator/commentator: R. Santhanam
- Publisher: Ranjan Publications

The item is a scan-based book collection, providing a route to inspect page images rather than relying only on extracted PDF text.

### 62.2 Page-to-leaf mapping

A separate source catalogue records the mapping for this Santhanam Vol. I scan as:

`printed page = Archive leaf + 2`

Using that mapping:

- Printed page 256 corresponds to Archive leaf `n254`.
- Printed page 257 corresponds to Archive leaf `n255`.

Direct viewer locations:

- Printed page 256:
  https://archive.org/details/BPHSEnglish/page/n254/mode/2up
- Printed page 257:
  https://archive.org/details/BPHSEnglish/page/n255/mode/2up

This is a page locator derived from the catalogue's stated mapping. The two page images have not yet been visually inspected in this audit.

### 62.3 Questions for direct image collation

When the page images are accessible, inspect and record:

1. Whether the Mars Sanskrit verse is actually printed under the Mars heading on page 256.
2. The exact Sanskrit aksharas and line breaks in that passage.
3. Whether the extracted alternative Sanskrit line belongs to Mars, another passage, or a displaced text block.
4. The exact printed digits in the page 257 Mars interval, especially the final digit of `249`.
5. Whether the page layout or table continuation affects interpretation of the stated angular interval.

Record the visible reading separately from OCR and searchable text. Do not silently normalize damaged or ambiguous characters.

### 62.4 Evidence status

The Internet Archive item and page mapping provide a direct route to the scan, but locating a scan is not the same as inspecting it.

Therefore, at this stage:

- No claim is made that page 256 has been visually read.
- No claim is made that page 257 visibly confirms 249.
- The Santhanam searchable-text reading remains `210°–249°`.
- The Sanskrit witness discrepancy in Section 60.4 remains unresolved.
- Sections 60 and 61 remain searchable-text evidence, not visual-collation evidence.

### 62.5 Implementation boundary

The scan locator does not authorize calculation changes.

- `CLASSICAL_RULES` remains empty.
- `drik_bala_aggregation` remains `not_calculated`.
- Do not infer missing Sanskrit from translation.
- Do not promote OCR output to a verified printed reading.
- Do not treat the page-to-leaf mapping as proof of the content of either page.

### 62.6 References

- Internet Archive, BPHSEnglish, Santhanam Vol. I:
  https://archive.org/details/BPHSEnglish
- Printed page 256, leaf n254:
  https://archive.org/details/BPHSEnglish/page/n254/mode/2up
- Printed page 257, leaf n255:
  https://archive.org/details/BPHSEnglish/page/n255/mode/2up
- Source catalogue recording the Santhanam scan page-to-leaf mapping:
  https://acharane.com/sources/

## 63. Chapter 26 Split Copy — Additional Searchable Corroboration

### 63.1 Newly located access point

A separately indexed Scribd document titled `BPHS - 1 RSanthanam (1)-16` was located. Its extracted text contains the end of Chapter 26, including the ordinary aspect rules, special-planet additions, and the beginning of Chapter 27.

The extracted page sequence identifies:
- Printed page 257 at the beginning of the relevant passage.
- Printed page 258 immediately after the Mars addition.
- Printed page 259 onward for the aspect-value table.

This provides a useful page-sequence cross-check against the full Santhanam PDF extraction.

### 63.2 Mars interval reading

The extracted text states:

`Mars: 90–120 degrees or 210–249 degrees, add 15 Virupas`

The first interval is OCR-corrupted in the extraction (`9G120`), but the second interval is rendered as `210-249`.

The passage begins under the printed page 257 heading and continues onto page 258. Therefore, the Mars addition must be understood across the page boundary rather than assigned wholly to one page without checking the printed layout.

### 63.3 Angle-direction instruction

The same extracted passage repeats Santhanam's operational instruction:

- Deduct the aspected longitude from the aspector longitude.
- If the aspected longitude is smaller, increase it by 360 degrees to facilitate deduction.

This is the same operational wording already recorded in Sections 54–56. It does not resolve the grammatical-direction conflict identified there.

Do not silently replace the Sanskrit grammatical reading or the previously documented target-minus-aspector working interpretation.

### 63.4 Source relationship and independence

This Scribd document is another access path to text attributed to the same Santhanam Vol. I edition.

Its uploader, document segmentation, and relationship to the full Internet Archive item do not establish an independent printed edition or Sanskrit manuscript witness.

Accordingly:
- It corroborates the searchable `210–249` reading.
- It helps confirm the printed-page sequence around pages 257–259.
- It does not visually verify the printed digit.
- It does not resolve the Sanskrit Mars verse discrepancy.
- It is not an independent textual witness.

### 63.5 Evidence status

The present evidence hierarchy is:

1. Santhanam full searchable PDF extraction.
2. Santhanam searchable Scribd copy recorded in Section 61.
3. Chapter 26 split Scribd extraction recorded here.
4. Internet Archive scan locator recorded in Section 62, not yet visually inspected in this audit.

The agreement of searchable text strengthens the transcription reading `210–249`, but all searchable copies may ultimately derive from the same edition or digitization lineage.

No claim of direct visual collation is made.

### 63.6 Implementation boundary

- `CLASSICAL_RULES` remains empty.
- `drik_bala_aggregation` remains `not_calculated`.
- Do not treat `210–249` as a verified production algorithm.
- Do not resolve the longitude-direction conflict by majority vote among translations.
- Do not emend the Sanskrit Mars verse from extracted text alone.

### 63.7 Reference

- Scribd, `BPHS - 1 RSanthanam (1)-16`, Chapter 26, extracted printed pages 257–259:
  https://www.scribd.com/document/1069209816/BPHS-1-RSanthanam-1-16
