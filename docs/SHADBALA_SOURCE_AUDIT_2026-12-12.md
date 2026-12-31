# Shadbala source audit — update 2026-12-12

## Scope and source access

### BPHS Volume 2
- The eLibrary of Yoga catalogue identifies a separate `BPHS-Santhanam-Vol-2.pdf` file (11.32 MB) in the R. Santhanam / Ranjan Publication record.
- The eLibrary catalogue lists a separate 11.32 MB Volume 2 file. The direct download endpoint is known, but the current execution environment cannot resolve `elibraryofyoga.com` (DNS failure), so the original PDF bytes were **not** downloaded here.
- A third-party transcription of the same titled Volume 2 is accessible and its contents list chapters 46–97. It confirms Chapter 79 is **Yogas Leading to Ascetism**, not Graha Yuddha.
- Edition/translator warning: although the repository catalogue attributes the bundle to R. Santhanam, the Volume 2 transcription preface says Santhanam was unavailable and another translator undertook this volume; its OCR signature appears to read Goud Subba Krishna. Do not silently attribute Volume 2 to Santhanam until the title page/physical edition is verified.
- Volume 2 chapters 66–72 cover Ashtakavarga and its shodhana/interpretation; Chapter 73 covers planetary rays. These are adjacent project references, not the primary Shadbala source.
- Shadbala and Graha Yuddha rules relevant to this project are in BPHS Volume 1, Chapter 27 (Evaluation of Strengths), especially verses 19–20 for Drik Bala and planetary war. Do not cite Volume 2 Chapter 79 as the Graha Yuddha source.

Catalogue: https://elibraryofyoga.com/items/13b2600f-95fd-4bb5-86b4-a18396c68993/full
Direct PDF: https://elibraryofyoga.com/bitstreams/c4881ae4-af7a-4952-8194-71e42f2c7a5e/download
Third-party Volume 2 transcription: https://doczz.net/doc/2038218/brihat-parashar-hora-shastram--translation-by-santhanam-v...

## Sripati source

- Accessible PDF: `Sripatipaddhati`, V. Subrahmanya Sastri, revised/enlarged edition, V. B. Soobbiah and Sons, Bangalore, 1937.
- Contents identify Chapter III, Baladhyaya, beginning at printed page 22 and Chapter IV at page 57.
- Text extraction covers the Baladhyaya rules and the worked sample. Raster inspection of the original page images has **not** been completed because the PDF screenshot route failed. Thus this is OCR/text-extraction review, not a claim of visual source verification.
- Sample birth data printed in the text: 30 April 1853; latitude 10°38′ N; birth 30 Vighatikas before sunrise; day length 30 Ghatikas 55 Vighatikas; Ayanamsa 21°47′38″.
- The text provides seven planetary longitudes and a complete Shadbala summary table on printed page 52. The transcribed 42 grouped component values are stored in `tests/fixtures/sripati_1937_baladhyaya_reference.json`.
- The six-value grouping follows the prose that Cheshtabala includes Ayanabala, so the separately tabulated Ayanabala and Cheshtabala rows are combined into one `cheshta_including_ayana` component. The printed table retains them as separate lines.
- The Jupiter final total differs from the sum of the 3-decimal grouped values by 0.001 Rupa, consistent with source rounding.

PDF: https://www.ebharatisampat.in/pdfs/ebharati-pdf-1621321809Sripatipadhati.pdf

## Method separation: do not merge the two traditions

### BPHS (Volume 1, Chapter 27)
1. Sthana Bala: Uchcha, Saptavargaja, Ojhayugma Rasi/Amsa, Kendradi, Drekkana.
2. Dig Bala.
3. Kala Bala, inclusive of Ayana Bala; subdivisions include Nathonnata, Paksha, Tribhaga, Varsha/Masa/Dina/Hora, Ayana and Yuddha as set out in the edition.
4. Cheshta Bala: special treatment for Sun and Moon; mean/true longitude and Seeghrocha-derived Cheshta Kendra for Mars–Saturn.
5. Naisargika Bala.
6. Drik Bala: quarter adjustment for benefic/malefic aspects, with full Mercury/Jupiter aspect added per the text.

### Sripati (1937, Chapter III)
1. Sthana Bala: Uchcha, Saptavargaja, Yugmayugma, Kendradi, Drekkana.
2. Dig Bala: calculated using the relevant Bhava Sphuta and the planet-specific direction.
3. Kala Bala: Nathonnata, Paksha, Tribhaga, Varsha, Masa, Dina and Hora.
4. Cheshta Bala, with Ayanabala included in the prose description; the worked table prints Ayana and Cheshta separately.
5. Naisargika Bala.
6. Drik Bala: quantitative longitude-derived Drishti, not a simple Parashari aspect flag; benefic and malefic quarters are adjusted as described in the text.

The Sripati text also gives planetary-war rules in Adhyaya III, slokas 15½–16½: conjunction within less than one degree; it describes latitude and strength-based transfer, and then quotes a Parashari strength-transfer rule. Preserve this separately from BPHS rules and resolve the stated victory criteria against the original Sanskrit/commentary before implementation.

## Validation status

- **Completed in this update:** source catalogue identification; correction of the chapter-79 misattribution; Sripati PDF text extraction; Baladhyaya section mapping; transcription of the worked example's seven planetary longitudes and six grouped Shadbala components (42 values); arithmetic reconciliation tests for the printed table.
- **Not completed:** BPHS Volume 2 PDF download/page inspection; raster verification of Sripati pages; full BPHS/Sripati executable engines; external independent reference horoscope; 42/42 engine comparison for either system; API integration.
- The Sripati worked example is an in-book worked reference, **not** an external independent software benchmark. The fixture tests only transcription completeness and arithmetic consistency; it does not validate the calculation engine.


## External BPHS-style reference candidate

Acharane publishes a worked reference chart for 22 Oct 1985, 21:41 IST, Bengaluru (12.9716 N, 77.5946 E), Lahiri, with all six component values for all seven planets (42 values). The data is transcribed into `tests/fixtures/acharane_1985_reference_candidate.json`. The site says its engine was cross-validated against Jagannatha Hora; this project's audit has not independently verified that claim.

Important limitations before using it as the BPHS 42/42 acceptance test:
- Its Sun/Moon reference totals use zero additional Cheshta because Ayana/Paksha are counted in Kala; the page separately prints alternative BPHS totals adding 0.52 Rupa for Sun and 1.25 Rupa for Moon. This convention needs resolution against the exact BPHS edition.
- The page gives the 42 component values but not all intermediate astronomical inputs.
- The displayed components are rounded to 0.1 Virupa; displayed component sums differ from the published totals by up to 0.3 Virupa. The raw values and residuals are preserved in the fixture; do not silently normalize them.

Therefore this is a **candidate external benchmark**, not an accepted independent reference yet. It must not be used to announce 42/42.

## Benchmark lane decision — 2027-01-01

The two available 42-value fixtures represent different evidence lanes.
Their equal value count does not make them interchangeable or establish
a BPHS full-engine comparison.

### Lane A — BPHS / Acharane external candidate

`tests/fixtures/acharane_1985_reference_candidate.json` preserves
seven planets and six displayed components per planet from Acharane's
published 1985 chart.

Status: `EXTERNAL_CANDIDATE_NOT_ACCEPTED`.

Reasons acceptance is withheld:

- The site's claim of cross-validation against Jagannatha Hora has
  not been independently verified by this project.
- The published component values are rounded to 0.1 Virupa.
  Displayed component sums differ from published totals by up to
  0.3 Virupa; original values and residuals must remain unchanged.
- Complete intermediate astronomical inputs are not published.
- Its Sun/Moon convention assigns no additional Cheshta when
  Ayana/Paksha are already counted in Kala. The alternative BPHS
  totals printed by the site differ and require source-level resolution.

This candidate may support a documented comparative investigation.
It cannot currently establish 42/42 BPHS engine accuracy.

### Lane B — Sripati 1937 in-book worked example

`tests/fixtures/sripati_1937_baladhyaya_reference.json` preserves
seven planets and six grouped values per planet from the Sripati
worked example and its printed Shadbala table.

Status: `SOURCE_TRANSCRIBED_REFERENCE_NOT_INDEPENDENT_SOFTWARE_VALIDATION`.

Important boundaries:

- This is Sripati's own worked example, not an independent software
  output and not a BPHS worked example.
- The six-component fixture grouping combines the separately printed
  Ayana and Cheshta rows into `cheshta_including_ayana`, following
  the prose description. The original table's separate rows remain
  preserved in `source_rows`.
- The Jupiter 0.001 Rupa residual is retained as a source-rounding
  difference; it must not be silently normalized.
- The original raster page-image verification remains incomplete.
- Its fractional-Rupa values and method must not be merged with the
  BPHS Virupa rules or used to certify the BPHS implementation.

The fixture tests establish transcription shape and arithmetic
reconciliation only. They do not validate a calculation engine.

### Current full-Shadbala acceptance decision

- BPHS core subcomponents: implemented, with explicit limitations.
- BPHS full engine: `NOT ACCEPTED`.
- BPHS 42-value independent comparison: `NOT RUN`.
- Acharane: external candidate only; not accepted as the independent
  BPHS reference.
- Sripati: separate historical worked-example record; not a BPHS
  benchmark.
- API integration: not started.

Next acceptance work must first establish a source-compatible,
independently reproducible BPHS chart with sufficient inputs and
intermediate values for all six Bala components of all seven planets.
Until then, do not claim a 42/42 result, calculate a certified full
Shadbala total, or expose full-engine output through the API.
