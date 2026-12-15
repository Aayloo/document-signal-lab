# Day 13 L1 SAA versus document overlay

**Date:** 2026-12-15  
**Artifact:** `data_sources/backtest_integration_v1.json`  
**Engine contract:** `cairn-results-v4`

## Method

- Reused the L1 price loading, HKD translation, monthly simulation, cost,
  performance and attribution functions.
- Rebuilt the full-sample L1 SAA and reproduced the existing L1 SAA metrics
  exactly within the published rounding.
- Decision requests apply to the **following monthly return**.
- Both portfolios use monthly rebalancing and 10 bps per unit of one-way
  turnover.
- Both start at policy weights with zero initial entry cost; subsequent turnover
  is charged.
- No mapping parameter was changed after seeing market results.

Evaluation window: **2025-10-31 through 2026-10-31**, 13 monthly returns.

## Applied requests

- Active overlays applied: **7**.
- No-change eligible months in window: **4**.
- Active requests after available market data: **2**, not backtested.
- Applied decisions: January, April, May, June, July, August and September
  2026.

## Results

| Metric | L1 SAA | Document Overlay | Overlay − SAA |
| --- | ---: | ---: | ---: |
| Ending NAV | 1.1131 | 1.1140 | +0.0009 |
| CAGR | 10.40% | 10.48% | +0.08 pp |
| Annual volatility | 7.93% | 7.97% | +0.04 pp |
| Sharpe* | 1.2928 | 1.2947 | +0.0019 |
| Maximum drawdown | −3.71% | −3.71% | 0.00 pp |
| Average monthly turnover | 1.15% | 1.45% | +0.30 pp |
| Total cost | 0.01% | 0.02% | +0.01 pp |

\* L1's zero-risk-free-rate Sharpe convention.

The portfolio increment is economically negligible. The overlay increased
return slightly, but also increased volatility and turnover. It did not improve
the maximum drawdown.

## Monthly return detail

| Month-end | Overlay − SAA | Active overlay |
| --- | ---: | --- |
| 2025-10-31 | 0.00 bps | No |
| 2025-11-30 | 0.00 bps | No |
| 2025-12-31 | 0.00 bps | No |
| 2026-01-31 | 0.00 bps | No |
| 2026-02-28 | +0.18 bps | Yes |
| 2026-03-31 | −0.16 bps | No |
| 2026-04-30 | 0.00 bps | No |
| 2026-05-31 | −5.70 bps | Yes |
| 2026-06-30 | −16.23 bps | Yes |
| 2026-07-31 | +14.90 bps | Yes |
| 2026-08-31 | +15.69 bps | Yes |
| 2026-09-30 | +3.25 bps | Yes |
| 2026-10-31 | −3.85 bps | Yes |

## Attribution

Both strategies reconcile to compounded return with zero identity error.

- L1 SAA gross contribution: 10.2614% annual arithmetic; annual cost: 0.0138%.
- Overlay gross contribution: 10.3394%; annual cost: 0.0174%.
- Equity contribution decreased by about 0.0461 percentage points.
- Duration and credit contribution improved by about 0.0851 percentage points.
- Real-assets contribution increased by about 0.0398 percentage points.

## Interpretation

1. The initial document overlay is implementable within the frozen constraints.
2. The measured increment is small and comes from only seven active decisions.
3. The overlay paid more cost and took marginally more volatility.
4. The sample is far too short for statistical significance.
5. This is evidence about implementation and research discipline, not evidence
   of a profitable signal.

## Integrity

- L1 full-sample SAA metrics reproduce with zero differences.
- All monthly dates match between strategies.
- No short position or leverage exists.
- Mapping and overlay-request hashes are recorded.
- Artifact SHA-256:
  `3370c9a6195dd84cd2b566839d74601b32756f627f69903b600c4319daab701e`

The full history and output describe a public-data paper portfolio. They are not
live PnL, employer experience or investment advice.

