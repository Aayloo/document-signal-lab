# Integration with the existing multi-asset project

## Reuse, not duplication

`l1-multi-asset-shadow` remains the source of truth for:

- public-price preparation and HKD translation;
- monthly return simulation and transaction costs;
- static SAA and trend-TAA comparators;
- risk contribution and concentration;
- return-attribution reconciliation;
- artifact hashes and `cairn-results-v3`.

Document Signal Lab will not copy that simulation code. It produces a monthly
signal artifact and a deterministic overlay-request artifact. A later adapter
will apply the request to the L1 baseline and pass the result back through the
existing metric and attribution functions.

## Contract boundary

```text
Document Signal Lab                    L1 / Cairn
---------------------                  ---------
document annotations
    -> monthly_signals.json
    -> overlay_requests.csv
                                      policy_v1.json
                                      performance_history.csv
                                      results.json
    <- overlay_result.json            metrics + attribution
```

## Required timing semantics

- Signal values are information available by a monthly decision cutoff.
- Default cutoff: **17:00 HKT** on the decision date.
- Only documents with `available_at_utc` at or before the cutoff enter that
  month's signal.
- The overlay applies to the next monthly return interval.
- A late document can change a future decision; it cannot be backfilled into a
  past month.
- `human_override` and both original and override values must be retained.

## Overlay request

The future request file will contain:

| Field | Meaning |
| --- | --- |
| `decision_date` | Month-end decision date |
| `baseline_strategy` | `L1 SAA` by default |
| `source_signal_ids` | Documents supporting the row |
| `asset_deltas` | Signed weight changes, sum to zero |
| `gross_overlay` | `sum(abs(asset_deltas))`, bounded to 3%-5% |
| `confidence` | Pre-registered aggregate confidence bucket |
| `mapping_version` | Frozen mapping rule |

## Pre-registration requirements

Before seeing overlay performance:

1. Freeze the document-to-categorical-signal decision rule.
2. Freeze the categorical-to-asset mapping.
3. Freeze the minimum document count and staleness threshold.
4. Freeze the 3%-5% gross overlay rule.
5. Freeze the primary comparator as `L1 SAA`.
6. Freeze transaction costs and reporting windows.

Any post-result change creates a new experiment version. It does not overwrite
the original.

## Reporting interface

The final comparison must show:

- return, volatility, drawdown, turnover and cost for baseline and overlay;
- contribution by sleeve and cost reconciliation;
- weight changes and supporting document locators;
- extraction quality and abstention;
- source-to-signal delay and analyst time;
- explicit failure cases and the count of independent decision periods.

The project will not call a difference statistically significant without an
appropriate test and enough non-overlapping observations.

