# Shadbala source reconciliation — 2026-12-12

## Scope
This is a source-rule reconciliation note, not an implementation or validation certificate. It deliberately separates the BPHS Volume I, Chapter 27 system from Sripati Paddhati, 1937, Chapter III (Baladhyaya).

## Source access status

### BPHS Volume 2
- eLibrary catalogue identifies a distinct `BPHS-Santhanam-Vol-2.pdf` file, 11.32 MB, under the Ranjan Publication record.
- Direct download attempted from this environment; DNS resolution of `elibraryofyoga.com` failed (`curl: (6) Could not resolve host`). No PDF bytes were obtained.
- A searchable third-party transcription is available, but it is not a substitute for the original PDF or edition title-page verification.
- Chapter 79 is *Yogas Leading to Ascetism*, not Graha Yuddha. Volume 2 is not the primary Shadbala source. BPHS Shadbala is in Volume I, Chapter 27.

### Sripati Paddhati
- Searchable PDF text is accessible at the 1937 revised/enlarged V. Subrahmanya Sastri edition. Contents identify Chapter III, Baladhyaya, printed pp.22–56, and Chapter IV begins at p.57.
- The source's searchable PDF text was examined for rules and the worked example. The PDF raster/screenshot operation failed in this environment; therefore original page images are **not visually verified**.
- Printed p.52 contains the seven-planet summary table and is transcribed in `tests/fixtures/sripati_1937_baladhyaya_reference.json`.

## Sripati — Chapter III rules extracted from searchable source text

### Sthana Bala
Five parts:
1. Uchcha Bala.
2. Saptavargaja Bala: Rasi, Hora, Drekkana, Saptamsa, Navamsa, Dwadasamsa, Trimsamsa. Uses natural and temporary planetary friendship; the text explains alternative ways to determine temporary friendship and adopts one in its worked example. The source's worked commentary gives graded relationship values and caveats for Moolatrikona versus other vargas.
3. Yugmayugma Bala: Moon and Venus gain 15 Virupas in even sign and 15 in even Navamsa; other planets gain 15 in odd sign and 15 in odd Navamsa.
4. Kantakadi/Kendradi Bala: Kendra 1 Rupa, Panapara 1/2, Apoklima 1/4.
5. Bhantyamadhyamukha/Drekkana Bala: gender-class planet placed in corresponding end/middle/initial Drekkana gets 1/2 Rupa (edition's commentary compares a Parashari variant). The exact adopted planet gender table must be source-locked before coding.

### Dig Bala
Uses Sripati Bhava Sphutas, not simply sign-house indices:
- Sun/Mars: subtract 4th Bhava.
- Jupiter/Mercury: subtract 7th Bhava.
- Venus/Moon: subtract 10th Bhava.
- Saturn: subtract Lagna Bhava.
- If difference > 180°, subtract from 360°. Convert to minutes and divide by 10,800 for Rupas.

### Kala Bala
- Natonnata: Sun/Jupiter/Venus use Unnata; Moon/Mars/Saturn use Nata; Mercury receives 1 Rupa at all times. Divide palas/vighatikas by 1,800 for Rupas.
- Paksha: derived from Moon-Sun elongation; the text gives a benefic/malefic waxing/waning assignment. It separately quotes the Parashari formula (Moon, Mercury, Venus, Jupiter versus Sun, Mars, Saturn). The adopted Sripati rule and Mercury's benefic status must remain explicit.
- Tribhaga: divide day and night into three equal portions; sequence lords Mercury, Sun, Saturn, Moon, Venus, Mars; Jupiter gets 1 Rupa at all times.
- Varsha/Masa/Dina/Hora: 1/4, 1/2, 3/4, 1 Rupa respectively for the lords. The text uses a Srishti-based 350-day year and 30-day month arithmetic, with a specific epoch; Hora calculation has two views and the worked example uses a Lagna-Sun based rule.

### Ayana Bala
- The text describes declination-based calculation, with planet-specific north/south sign handling; Mercury always adds 90 degrees and Sun's result is doubled.
- It also presents a shorter Kesava rule. The worked table includes Ayana as its own row.
- This is not interchangeable with a generic modern declination formula until the historical zero-point and correction convention are fixed.

### Cheshta Bala
- For Mars–Saturn: derive Sighrocca from mean/true motion (the text describes adjusting Sighrocca by half the mean/true difference), subtract mean longitude, fold values above 180°, convert to minutes and divide by 10,800 for Rupas.
- Sun and Moon are handled in the following chapter's Cheshtakendra discussion; do not silently substitute BPHS's Sun=Ayana/Moon=Paksha rule.
- The text's worked example uses Ketakar's tabulated Sighrakendras for the five planets; a reproducible engine must use a documented astronomical equivalent, not copy only the example outputs.

### Naisargika Bala
- Sripati sloka 19: Saturn through Sun receive 1,2,3,4,5,6,7 divided by 7 Rupas respectively.
- The printed table gives 1.000, .857, .285, .428, .571, .714, .142. Mars's .285 conflicts with the exact 2/7 rounding (.286); preserve printed and exact values separately pending raster check.

### Drik Bala
- Sripati sloka 20: aggregate the five balas (Sthana, Dig, Kala, Cheshta, Naisargika), add one-fourth benefic aspect and subtract one-fourth malefic aspect. Ayanabala is included within the prose description of Cheshta but the worked table prints it separately; for the six-component presentation, keep Kala and Cheshta/Ayana mapping explicit and do not double count.
- The quantitative aspect input comes from Sripati Adhyaya II, not simple Parashari aspect flags. Mercury's benefic status is treated as always benefic by this commentary.

## BPHS — Volume I, Chapter 27 system

1. Sthana: Uchcha, Saptavargaja, Ojhayugma Rasi/Amsa, Kendradi, Drekkana.
2. Dig: directional point/cusp formula; Sun/Mars use 4th, Jupiter/Mercury 7th, Venus/Moon 10th, Saturn Lagna.
3. Kala: Nathonnatha, Paksha, Tribhaga, Varsha/Masa/Dina/Hora, Ayana, Yuddha.
4. Cheshta: Sun and Moon special handling; Mars–Saturn use mean/true longitude and Seeghrocca-derived Cheshta Kendra.
5. Naisargika: fixed values from BPHS tradition.
6. Drik: quarter benefic/malefic aspect adjustment, with the full Mercury/Jupiter aspect added per the chapter's instructions.

Do not transplant Sripati's Bhava Sphuta Dig Bala, time-lord method, declination rules, or quantitative aspect calculation into BPHS. Do not treat a binary aspect flag as Sripati Drik Bala.

## Validation status

- Sripati searchable source text: reviewed; not raster-verified.
- BPHS Vol.2 original PDF: not downloaded due DNS failure; Chapter 79 correction established from searchable contents.
- Sripati printed-page-52 fixture: 42 component values transcribed; four fixture tests pass across Sripati and Acharane candidate fixture tests, and 15 focused tests pass when invoked as `python -m pytest`.
- These tests validate fixture structure/arithmetic and existing aspect/war helper behavior only. They do not validate either Shadbala engine.
- No BPHS or Sripati six-bala engine has been implemented or independently compared 42/42 in this update.
- No Shadbala API integration has been made. `strength.py` remains untouched (Ashtakavarga).
- Full API regression remains blocked in this runtime because Flask and timezonefinder dependencies are unavailable; prior install attempt failed due DNS/network access.

## Immediate blockers to a defensible implementation
1. Obtain BPHS Vol.2 bytes from the primary repository or a verified mirror and inspect its title/edition pages. Note: it is not the source of BPHS Shadbala itself; Volume I Ch.27 is.
2. Obtain Sripati PDF bytes locally or a functioning raster-capable PDF reader to visually inspect pp.22–56, especially the Saptavargaja, Drik, Cheshta and p.52 tables.
3. Lock the edition-specific lookup tables/conventions: planetary friendship, drekkana gender classes, hora/year epoch, sunrise/day-night handling, quantitative Drishti, and mean/true/Sighrocca inputs.
4. Build independent BPHS and Sripati calculation modules with complete explicit inputs and provenance for every subcomponent.
5. Run both engines against complete independent reference datasets with unrounded inputs. Do not use the Sripati book's own worked example as an independent software benchmark.
6. Only after 42/42 acceptance for each system, add a separate `/api/shadbala` endpoint. Keep `/api/strength` and `strength.py` for Ashtakavarga.
