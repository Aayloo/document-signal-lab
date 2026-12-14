# Day 12 frozen signal-to-asset mapping

**Date:** 2026-12-14  
**Mapping:** `configs/signal_asset_map_v1.json`  
**Requests:** `data_sources/overlay_requests_v1.json`

## Pre-registration status

The mapping was frozen before any market-result calculation:

- baseline: `L1 SAA`;
- gross overlay band: 3%-5%;
- per-asset absolute delta cap: 2%;
- long-only implementation;
- deltas must sum to zero;
- no direct trade instruction;
- no post-result parameter change.

## Mapping design

The mapping uses four directional fields: market stance, inflation focus, rate
direction and risk appetite. Horizon scales the magnitude but does not choose a
direction.

- `risk_on/risk_off` moves equity against bills and duration.
- `above_target/below_target` moves commodities and gold against duration/credit.
- `easing/tightening` moves equity and duration against bills.
- `increase/reduce` risk appetite moves selected equity against bills.
- `mixed`, `unclear`, `not_mentioned`, `neutral`, `hold`, `maintain` and
  `near_target` have zero directional vectors.

Scheduled gross exposure:

| Directional fields with support >= 2 | Scheduled gross overlay |
| --- | ---: |
| 1 | 3% |
| 2 | 4% |
| 3–4 | 5% |

If the 2% single-asset cap makes the scheduled gross exposure infeasible, total
gross exposure is reduced toward 3%-5% without loosening the cap.

## Request summary

| Measure | Result |
| --- | ---: |
| Eligible months | 13 |
| Active requests | 9 |
| No-change requests | 4 |
| Minimum active gross overlay | 3% |
| Maximum active gross overlay | 4% |

No request reached 5% after respecting the per-asset cap. The January 2026
mapping was scheduled at 5% but reduced to 4% because the only strongly positive
asset, IEF, reached its 2% cap.

## Active requests

| Decision date | Gross | Main changes |
| --- | ---: | --- |
| 2026-01-31 | 4% | SPY −0.91%, EEM −0.91%, IEF +2.00%, BIL −0.18% |
| 2026-04-30 | 3% | IEF −0.75%, LQD −0.75%, GLD +0.75%, DBC +0.75% |
| 2026-05-31 | 3% | Same inflation hedge structure |
| 2026-06-30 | 4% | Duration/credit −1% each; gold/commodities +1% each |
| 2026-07-31 | 4% | Same inflation hedge structure |
| 2026-08-31 | 4% | Same inflation hedge structure |
| 2026-09-30 | 4% | Same inflation hedge structure |
| 2026-10-31 | 4% | Same inflation hedge structure |
| 2026-11-30 | 4% | Risk-off equity reduction plus inflation hedge |

Four eligible months produced `no_change`: one `hold` month and three
`near_target` months, because those labels have zero directional vectors.

## Integrity

- Every active request has gross exposure between 3% and 5%.
- Every request delta sums to zero.
- No resulting portfolio weight is negative.
- No single asset delta exceeds 2%.
- Mapping/request provenance links to the monthly table and unchanged L1 policy.
- Request table SHA-256:
  `208e99737b9336458d02fbf1a5ae2c18e3a9e750d03b5174f378dc85fda52b53`

The source reference remains non-human and non-independent. This file contains
paper overlay requests, not orders, expected returns or PnL.

