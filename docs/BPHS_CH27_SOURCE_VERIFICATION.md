# BPHS Volume I, Chapter 27 — source verification and implementation boundary

Date: 2026-12-12  
Edition: R. Santhanam, *Brihat Parasara Hora Sastra*, Vol. I, Ranjan Publications, 1984.  
Primary scan: https://storage.yandexcloud.net/j108/library/hr6fkynz/Maharishi_Parashara_-_Brihat_Parasara_Hora_Sastra_%28Vol._1%29.pdf  
Printed chapter pages: 263–288.

## Source identity and chapter boundary

The scan title page identifies Volume I, English translation/commentary/annotation by R. Santhanam, Ranjan Publications. Its contents place Chapter 27, “Evaluation of Strengths”, at printed p.263; Chapter 28 begins at p.289. The chapter's note explicitly enumerates six bala classes and says they apply to Sun through Saturn; nodes are excluded.

## Rules directly confirmed in the chapter text

| Component | BPHS Ch.27 rule | Printed pages |
|---|---|---|
| Uchcha | Shortest distance from deep debilitation point divided by 3; 0–60 Virupas | 264–265 |
| Saptavargaja | Seven vargas: Rasi, Hora, Drekkana, Saptamsa, Navamsa, Dwadasamsa, Trimsamsa. Per-varga weights: Moolatrikona 45, own 30, extreme friend 20, friend 15, neutral 10, enemy 4, extreme enemy 2 | 265 |
| Ojhayugma | 15 Virupas for the appropriate odd/even Rasi and again for the appropriate Navamsa; Sun/Mars/Jupiter/Mercury/Saturn odd, Moon/Venus even | 266 |
| Kendradi | Kendra 60, Panapara 30, Apoklima 15 | 266 |
| Drekkana | 15 for Sun/Mars/Jupiter in 1st, Moon/Venus in 2nd, Mercury/Saturn in 3rd | 266–267 |
| Dig | From zero-strength cusp: Sun/Mars 4th; Jupiter/Mercury 7th; Venus/Moon 10th; Saturn Ascendant. Shortest angular distance divided by 3 | 267–268 |
| Nathonnatha | Mercury 60; Moon/Mars/Saturn = 2 × Nata ghatis; Sun/Jupiter/Venus = 60 − that value | 268–269 |
| Paksha | Moon−Sun elongation folded to 0–180 and divided by 3 for benefics; malefics get 60 minus benefic value; dark Moon malefic; Mercury treated malefic if conjunct a malefic; Moon's Paksha value doubled | 269 |
| Tribhaga | Jupiter always 60; day thirds Mercury/Sun/Saturn; night thirds Moon/Venus/Mars, one receives 60 according to birth third | 269–270 |
| Varsha/Masa/Dina/Hora | Lords receive 15/30/45/60 respectively. Dina reckoning sunrise-to-sunrise; Hora uses mean local time and sunrise-based planetary hours | 270–272 |
| Naisargika | Exact fractions: Saturn through Sun receive 1/7 through 7/7 of 60 Virupas | 276 |
| Ayana | Source gives declination formula and planet-specific sign; Sun's Ayana is doubled. Ayana is normally included inside Kala Bala | 277–283, 288 |
| Sun/Moon Cheshta | Sun's Cheshta equals Ayana Bala; Moon's Cheshta equals Paksha Bala | 284 |
| Drik | Add 1/4 Drishti Pinda for benefic aspect, subtract 1/4 for malefic aspect, then add full Mercury/Jupiter aspect | 284 |
| Planetary war | Difference between the two planets' Shadbala is transferred to victor/defeated; victor eligibility and source-specific war determination must be resolved separately | 284 |
| Mars–Saturn Cheshta | Average mean and true longitude, subtract from Seeghrocca, fold to shortest arc, divide by 3 | 285 |
| Minimum totals | Sun 390, Moon 360, Mars 300, Mercury 420, Jupiter 390, Venus 330, Saturn 300 Virupas | 287 |

## Implementation produced in this phase

`shadbala_bphs.py` implements source-explicit primitives for Uchcha, Saptavargaja (accepting already-resolved BPHS dignity labels), Ojhayugma, Kendradi, Drekkana, Dig, Nathonnatha, Paksha, Tribhaga, Varsha/Masa/Dina/Hora point assignment, Ayana, Cheshta, Drik aggregation from supplied quantitative inputs, and minimum-strength thresholds. It returns detailed subcomponents and refuses missing required inputs.

## Important unresolved items — no false certification

1. The seven-varga dignity relationship classification must be computed from the BPHS relationship tables and verified independently; this module accepts those resolved labels rather than inventing them.
2. Year/month lord computation depends on the chapter's Ahargana/creation-epoch scheme. The current module accepts the four lords explicitly; it does not silently substitute civil weekday or modern calendar year.
3. Nathonnatha's apparent-time/Nata convention must be connected to a verified local apparent-time routine.
4. Ayana declination frame/epoch and the precise 23°27′ constant are edition-specific. The module's linear formula is source-transcribed but needs comparison against the printed table and independent chart.
5. BPHS Chapter 26 quantitative Drishti Pinda and its special rules/table boundaries must be completed before Drik Bala is calculated from chart longitudes. The present function only aggregates already validated inputs.
6. Kala/Ayana/Cheshta accounting must distinguish source identity from total aggregation. BPHS 27.18 identifies Sun Cheshta with Sun Ayana and Moon Cheshta with Moon Paksha. The core currently exposes Ayana/Paksha under Kala subcomponents and the corresponding values again under `cheshta_bala_virupas`; these are overlapping display representations, not independent quantities to add blindly. This identity alone does not settle the edition-specific six-bala accounting convention. No final Shadbala total is emitted until that convention is resolved and tested.
7. Graha Yuddha winner determination and strength transfer are not applied.
8. No independent BPHS raw-chart reference with complete unrounded inputs has been accepted. No 42/42 claim is made.

## Acceptance status

- Chapter 27 source identification: VERIFIED for the R. Santhanam 1984 Volume I scan.
- Textual rule extraction: VERIFIED at the cited printed-page level from searchable scan text; original page-image spot-check still recommended for OCR-sensitive Sanskrit/table details.
- Core subcomponent code: IMPLEMENTED, with explicit inputs and fail-closed validation.
- BPHS complete engine: NOT ACCEPTED.
- 42-value external comparison: NOT RUN.
- API integration: NOT STARTED.
