# Nepali Jyotish — Shadbala Source Audit Package

This package contains source-audit documentation, reference fixtures, and limited standalone BPHS helper modules.

## Important status
This is **not** a completed Shadbala calculation engine and is **not** API-integrated. Do not describe BPHS or Sripati as validated engines. The 42-value Sripati fixture checks validate transcription/arithmetic integrity only, not engine accuracy. The Acharane BPHS candidate is explicitly not accepted as an independent reference.

## Files
- `docs/SHADBALA_SOURCE_AUDIT_2026-12-12.md` — source access and audit status.
- `docs/SHADBALA_RULE_RECONCILIATION_2026-12-12.md` — separate BPHS/Sripati rule notes.
- `docs/BPHS_CH26_ASPECT_AND_GRAHA_YUDDHA_AUDIT_2026-12-12.md` — aspect and planetary-war audit.
- `tests/fixtures/` — Sripati worked-example transcription and BPHS external candidate data.
- `tests/test_*shadbala*.py` — fixture integrity tests only.
- `bphs_aspects.py`, `bphs_graha_yuddha.py` — experimental standalone helpers; not production Shadbala.

## Commit
Extract this ZIP at the repository root, preserving paths. Review the diff, then commit these files. Do not replace `strength.py` or existing API routes with this package.

## Remaining before production
1. Finish source/raster verification and freeze conventions.
2. Implement independent raw-chart BPHS and Sripati engines.
3. Run independent 42/42 comparisons for each engine and resolve every mismatch.
4. Only then integrate `/api/shadbala` and run full Flask/API regression.
