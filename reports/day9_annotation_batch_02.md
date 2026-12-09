# Day 9 annotation batch 02

**Date:** 2026-12-09  
**Batch:** `batch_02_remaining_8`  
**Artifact:** `annotations/batch_02/batch.json`

## Review provenance

This batch uses the same **provisional agent-assisted source review** protocol as
Batch 01:

- baseline visible before review;
- `human_reviewed = false`;
- `independent_of_baseline = false`;
- not human gold;
- not suitable for an accuracy claim.

## Coverage

| Measure | Result |
| --- | ---: |
| Documents | 8 |
| Fields per document | 5 |
| Document-field records | 40 |
| High confidence | 14 |
| Medium confidence | 23 |
| Low confidence | 3 |
| Explicit abstention | 9 |
| Direct trade instructions | 0 |

## Documents

1. `BOC_MPR_20250129`
2. `BOC_MPR_20250416`
3. `BOC_MPR_20251029`
4. `BOC_MPR_20260429`
5. `RBA_MPD_20250708`
6. `RBA_MPD_20250930`
7. `RBA_MPD_20260203`
8. `RBA_MPD_20260811`

## Label distribution

| Field | Labels |
| --- | --- |
| `market_stance` | `mixed` 3, `risk_off` 3, `neutral` 1, `risk_on` 1 |
| `inflation_focus` | `near_target` 4, `above_target` 3, `mixed` 1 |
| `rate_direction` | `hold` 5, `easing` 2, `tightening` 1 |
| `risk_appetite` | `not_mentioned` 8 |
| `horizon` | `over_12_months` 3, `0_3_months` 2, `3_12_months` 2, `unclear` 1 |

## Source interpretation

- Bank of Canada reports provide explicit policy actions and projection horizons.
- RBA statements provide explicit cash-rate decisions and inflation language.
- Both publishers describe economic and financial conditions rather than a
  portfolio risk-appetite preference.
- `risk_appetite` therefore remains `not_mentioned` for every document.

## Integrity

- Every non-absence quotation is an exact substring of the cited text block.
- Every absence record has a full-document screening locator.
- Batch SHA-256:
  `8384592bf3d1953b436dbb18cf201cc7790c425c4513192dac34ea6a35000310`.

