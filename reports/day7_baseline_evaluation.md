# Day 7 baseline evaluation

**Generated:** 2026-12-07  
**Evaluation:** `data_sources/baseline_evaluation_v1.json`  
**Reference:** `annotations/batch_01/batch.json`

## Metric interpretation

This is **agreement with a provisional agent-assisted review**, not human
accuracy.

- The reference saw the baseline before review.
- The reference is not independent.
- The reference is not human gold.
- The pilot contains only 8 documents and 40 document-field comparisons.

## Overall result

| Measure | Result |
| --- | ---: |
| Documents | 8 |
| Document-field comparisons | 40 |
| Exact agreements | 12 |
| Exact agreement rate | 30.0% |
| Macro-average field agreement | 30.0% |
| Cohen's kappa | 0.1642 |
| Baseline specific labels | 4 |
| Provisional reference specific labels | 25 |
| Baseline abstentions missing a reference label | 21 |
| Conflicting specific labels | 1 |
| Abstention-state mismatches | 6 |

The low agreement is a real pilot result. It should not be tuned away by
relabeling or by rewriting the rule table after seeing this reference.

## Per-field agreement

| Field | Agreements | Rate | Kappa | Baseline specific | Reference specific |
| --- | ---: | ---: | ---: | ---: | ---: |
| `market_stance` | 1 / 8 | 12.5% | 0.10 | 2 | 8 |
| `inflation_focus` | 2 / 8 | 25.0% | 0.16 | 1 | 7 |
| `rate_direction` | 2 / 8 | 25.0% | 0.16 | 1 | 7 |
| `risk_appetite` | 2 / 8 | 25.0% | 0.00 | 0 | 0 |
| `horizon` | 5 / 8 | 62.5% | 0.00 | 0 | 3 |

`risk_appetite` has no directional labels in either artifact. Its two exact
agreements are both `not_mentioned`; the remaining six differ only between
`unclear` and `not_mentioned`.

## Confidence strata

### Provisional-reference confidence

| Reference confidence | Comparisons | Agreements | Agreement rate |
| --- | ---: | ---: | ---: |
| High | 11 | 0 | 0.0% |
| Medium | 19 | 5 | 26.3% |
| Low | 10 | 7 | 70.0% |

The most actionable failure is that **none of the reference high-confidence
judgments agree exactly with the deterministic baseline**. Most occur because
the baseline abstains where the source makes a clear statement.

### Baseline confidence

| Baseline confidence | Comparisons | Agreements | Agreement rate |
| --- | ---: | ---: | ---: |
| High | 0 | 0 | 0.0% |
| Medium | 7 | 4 | 57.1% |
| Low | 33 | 8 | 24.2% |

## Error taxonomy

| Category | Count | Meaning |
| --- | ---: | --- |
| `baseline_abstention_missed_reference_label` | 21 | Baseline abstained; provisional review assigned a specific label |
| `abstention_state_mismatch` | 6 | Both abstained, but one used `unclear` and the other `not_mentioned` |
| `conflicting_specific_labels` | 1 | Both assigned specific but different labels |
| `baseline_specific_label_against_reference_abstention` | 0 | Baseline forced a label where review abstained |

The one specific conflict is `ECB_FSR_202511 / market_stance`: the baseline
used a phrase about the probability of recession declining, while the reference
treated the report's overall financial-stability outlook as `risk_off`. This
illustrates the difference between a local economic datapoint and a
document-level market stance.

## Interpretation

1. The baseline is too conservative relative to the provisional review.
2. Exact equality overstates practical disagreement for `risk_appetite`, where
   both sides abstain but choose different abstention states.
3. A document-level review can use broader context than the short candidate
   excerpts used by the baseline.
4. The result is a pilot diagnostic, not an extraction-accuracy estimate.
5. No baseline rewrite is permitted in this step.

## Provenance

- Baseline SHA-256:
  `01a71de4ce8ef7a29f394e6cad9292f77fc5634e49c617ae8e60a1902c3f3423`
- Provisional reference SHA-256:
  `7e8f359e74d64a51402f9a3702d884ab5592b2e690409999c5eabd6887e2d5af`
- Evaluation SHA-256:
  `e19c2af87b0cedaa7d700db033f468100072172e4b72082b0d57cd715d2a6d26`

No LLM was called and no market prices, weights, returns or PnL were used.

