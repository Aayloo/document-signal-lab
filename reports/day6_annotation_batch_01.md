# Day 6 annotation batch 01

**Date:** 2026-12-04  
**Batch:** `batch_01_first_8`  
**Artifact:** `annotations/batch_01/batch.json`

## Review provenance

This batch is a **provisional agent-assisted source review**, not independent
human gold.

- The reviewer inspected the evidence and surrounding extracted blocks.
- The deterministic baseline was visible before review.
- `human_reviewed = false`.
- `independent_of_baseline = false`.
- The records must not be used to claim human annotation accuracy.
- An independent human review remains required before an accuracy claim.

## Coverage

| Measure | Result |
| --- | ---: |
| Documents | 8 |
| Fields per document | 5 |
| Document-field records | 40 |
| Evidence-backed records | 40 |
| Direct trade instructions | 0 |
| High confidence | 11 |
| Medium confidence | 19 |
| Low confidence | 10 |
| Explicit abstention | 15 |

## Label distribution

| Field | Labels |
| --- | --- |
| `market_stance` | `risk_off` 4, `mixed` 3, `risk_on` 1 |
| `inflation_focus` | `above_target` 6, `near_target` 1, `unclear` 1 |
| `rate_direction` | `hold` 4, `easing` 2, `tightening` 1, `unclear` 1 |
| `risk_appetite` | `not_mentioned` 8 |
| `horizon` | `3_12_months` 2, `mixed` 1, `unclear` 5 |

## Documents

1. `FED_FOMC_20250129`
2. `FED_MPR_20250620`
3. `FED_FOMC_20260429`
4. `FED_MPR_20260710`
5. `ECB_FSR_202505`
6. `ECB_FSR_202511`
7. `ECB_FSR_202605`
8. `ECB_FSR_202611`

## Key judgments

- Federal Reserve statements use explicit policy-action and inflation language.
- Federal Reserve reports support higher-confidence inflation and rate-direction
  judgments, but do not state portfolio risk appetite.
- ECB Financial Stability Reviews describe risks and financial conditions, not
  an allocation recommendation. Their market stance is therefore often
  `risk_off`, while portfolio `risk_appetite` remains `not_mentioned`.
- `unclear` is retained where a source discusses a topic without establishing a
  controlled direction or horizon.

## Integrity

- Every non-absence quotation is an exact substring of its located text block.
- Absence records use an explicit `full-document screening` locator.
- Batch SHA-256:
  `7e8f359e74d64a51402f9a3702d884ab5592b2e690409999c5eabd6887e2d5af`.

