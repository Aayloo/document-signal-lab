# Day 11 point-in-time monthly signal table

**Date:** 2026-12-11  
**Table:** `data_sources/monthly_signal_table_v1.json`  
**Reference:** `annotations/provisional_reference_v1.json`

## Timing rule

- Decision frequency: monthly.
- Decision cutoff: **17:00 HKT** on month-end, converted to 09:00 UTC.
- Maximum document age: **120 days**.
- Only documents with `available_at_utc <= cutoff` enter a row.
- A signal is eligible for the later overlay stage only when:
  - at least two documents are in the window; and
  - at least one directional field has at least two documents supporting the
    same non-`mixed` label.
- If no directional support exists, the field abstains.

The source dates were frozen with conservative next-local-midnight availability,
so a document cannot influence an earlier monthly decision.

## Summary

| Measure | Result |
| --- | ---: |
| Monthly rows | 23 |
| Period | 2025-01-31 to 2026-11-30 |
| Rows with any document in window | 23 |
| Rows with no document in window | 0 |
| Overlay-eligible rows | 13 |
| Maximum documents in one window | 4 |
| Risk-appetite directional rows | 0 |

All 23 months are covered because the 120-day window carries forward recent
public documents. This is a carry-forward design, not a claim that every month
contains a new document.

## Eligible months

| Month-end | Documents | Directional fields with support >= 2 |
| --- | ---: | --- |
| 2025-09-30 | 2 | `rate_direction=hold` |
| 2025-10-31 | 3 | `inflation_focus=near_target` |
| 2025-11-30 | 3 | `inflation_focus=near_target` |
| 2025-12-31 | 3 | `inflation_focus=near_target` |
| 2026-01-31 | 2 | `market_stance=risk_off`, `inflation_focus=near_target`, `rate_direction=easing` |
| 2026-04-30 | 3 | `inflation_focus=above_target` |
| 2026-05-31 | 4 | `inflation_focus=above_target` |
| 2026-06-30 | 3 | `inflation_focus=above_target`, `rate_direction=hold` |
| 2026-07-31 | 4 | `inflation_focus=above_target`, `rate_direction=hold` |
| 2026-08-31 | 3 | `inflation_focus=above_target`, `rate_direction=hold` |
| 2026-09-30 | 2 | `inflation_focus=above_target`, `rate_direction=hold` |
| 2026-10-31 | 2 | `inflation_focus=above_target`, `rate_direction=hold` |
| 2026-11-30 | 2 | `market_stance=risk_off`, `inflation_focus=above_target` |

## Important observations

1. The table is computable from the frozen evidence without look-ahead.
2. `risk_appetite` never provides a directional overlay input.
3. The signal mix changes materially when older documents roll out of the
   120-day window.
4. Most early rows are `mixed`, reflecting documents with different policy
   regions and dates.
5. Eligibility does **not** mean profitability or allocation quality. It only
   means the evidence passes the minimum support rule for later mapping.

## Integrity

- Monthly table SHA-256:
  `16a4505b52129072fd82d2d7c1ed14e695f3bed58e77a8eacf9a66e0a3efbe57`.
- Every row has `human_override = false` and
  `direct_trade_instruction = false`.
- The reference remains non-human and non-independent.

