# Day 5 deterministic rule baseline

**Generated:** 2026-12-03  
**Baseline:** `data_sources/deterministic_baseline_v1.json`  
**Rule config:** `configs/rule_table_v1.json`

## Purpose

Create a reproducible, no-LLM baseline for the five controlled fields. This is a
machine baseline for later comparison with human annotations, not ground truth.

Each document-field record contains:

- one controlled label or an explicit abstention;
- confidence bucket;
- one or two candidate-evidence pointers;
- matched rule IDs and deterministic rule scores;
- a rationale code;
- `classification_status = baseline_only_unreviewed`;
- no direct trade instruction.

## Results

| Measure | Result |
| --- | ---: |
| Documents | 16 |
| Document-field records | 80 |
| Non-abstained labels | 11 |
| `unclear` | 55 |
| `not_mentioned` | 14 |
| Medium confidence | 23 |
| Low confidence | 57 |
| High confidence | 0 |
| Linked candidate excerpts | 61 |
| LLM calls | 0 |

### Label distribution

| Field | Labels |
| --- | --- |
| `market_stance` | `risk_on` 2, `risk_off` 1, `unclear` 12, `not_mentioned` 1 |
| `inflation_focus` | `near_target` 4, `unclear` 11, `not_mentioned` 1 |
| `rate_direction` | `easing` 2, `tightening` 1, `unclear` 11, `not_mentioned` 2 |
| `risk_appetite` | `unclear` 6, `not_mentioned` 10 |
| `horizon` | `0_3_months` 1, `unclear` 15 |

## Interpretation

The baseline is deliberately conservative. Most document-field combinations do
not contain a sufficiently explicit statement in the selected evidence excerpts.
The lack of `risk_appetite` labels is especially important: leverage, liquidity
and risk-premium discussions are not automatically equivalent to a stated change
in risk appetite.

The label distribution must not be described as extraction accuracy. Human
annotation has not yet been completed.

## Audit correction before freeze

During evidence review, generic `recession` and `tightening` patterns were
removed from the rule table because they also matched historical narrative or
financial-conditions descriptions. The final rate-direction rules require
policy-action or explicit rate-hike language. This correction occurred before
any human labels or market-result evaluation.

## Provenance

- Evidence catalog SHA-256:
  `7709002b7823de8e825395247622c6ead05c7f4d0df3db7229e23a4894b951f6`
- Rule config SHA-256:
  `241d87a1c21f3dc5d63a4d21e36f71ebab1742d4a61f279a4d610a15d7a79495`

## Boundary

- No LLM was called.
- No full-document classifier was used.
- No human reference exists yet.
- No market prices, weights, returns or PnL were generated.

