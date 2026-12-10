# Day 10 full provisional-reference evaluation

**Date:** 2026-12-10  
**Reference:** `annotations/provisional_reference_v1.json`  
**Evaluation:** `data_sources/baseline_evaluation_full_v1.json`

## Metric status

The combined 16-document reference remains provisional:

- `human_reviewed = false`;
- `independent_of_baseline = false`;
- baseline visible during review;
- all figures measure **agreement**, not human accuracy.

## Overall result

| Measure | Result |
| --- | ---: |
| Documents | 16 |
| Document-field comparisons | 80 |
| Exact agreements | 24 |
| Agreement rate | 30.0% |
| Macro-average field agreement | 30.0% |
| Cohen's kappa | 0.2131 |
| Baseline specific labels | 11 |
| Reference specific labels | 56 |
| Baseline abstention missed reference label | 45 |
| Conflicting specific labels | 5 |
| Abstention-state mismatches | 6 |

The full result matches the directional signal from the first pilot: the frozen
baseline is materially too conservative.

## Per-field result

| Field | Agreements | Rate | Kappa |
| --- | ---: | ---: | ---: |
| `market_stance` | 2 / 16 | 12.5% | 0.09 |
| `inflation_focus` | 4 / 16 | 25.0% | 0.15 |
| `rate_direction` | 2 / 16 | 12.5% | 0.05 |
| `risk_appetite` | 10 / 16 | 62.5% | 0.00 |
| `horizon` | 6 / 16 | 37.5% | 0.02 |

`risk_appetite` appears strongest only because both artifacts overwhelmingly
abstain. Ten of 16 exact matches are merely both having no directional appetite
label.

## Confidence strata

| Reference confidence | Comparisons | Agreements | Agreement rate |
| --- | ---: | ---: | ---: |
| High | 25 | 2 | 8.0% |
| Medium | 42 | 14 | 33.3% |
| Low | 13 | 8 | 61.5% |

The inverse confidence relationship is a warning: the baseline agrees more where
the provisional review is least certain.

## Five specific-label conflicts

- `BOC_MPR_20250129 / horizon`
- `BOC_MPR_20250416 / inflation_focus`
- `BOC_MPR_20250416 / rate_direction`
- `ECB_FSR_202511 / market_stance`
- `RBA_MPD_20250930 / rate_direction`

## Interpretation

1. The low agreement is not a first-pilot accident.
2. The frozen phrase-rule baseline misses explicit policy and inflation language.
3. Short candidate excerpts do not reliably encode document-level context.
4. The reference remains non-human; this is a diagnostic, not a performance claim.
5. The baseline remains unchanged to avoid post-reference tuning.

## Provenance

- Combined reference SHA-256:
  `747fe33ffe278d0ecda1762b10a1afd0bb15a7ce94a5b56a3e206939edf514ba`
- Full evaluation SHA-256:
  `2757d1e2e911a4a5d901e2af34b1b2eae6784273cfb3c169895782872cf3176b`

No real model was called and no market prices, weights, returns or PnL were used.

