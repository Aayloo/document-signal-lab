# Day 4 candidate-evidence catalog

**Generated:** 2026-12-02  
**Catalog:** `data_sources/evidence_catalog.json`  
**Keyword config:** `configs/evidence_keywords_v1.json`

## Scope

Day 4 builds a concise set of short quotations that may support later field
annotation. It does not assign any of the five field values, call an LLM or run a
backtest.

- Selection is deterministic keyword and sentence-window matching.
- Each excerpt is at most 360 characters.
- Each excerpt retains document, URL, availability time, block ID, locator,
  section/page and exact character offsets within the extracted block.
- Exact duplicate quotes are excluded across the catalog.
- Full report text remains local and gitignored.

## Summary

| Measure | Result |
| --- | ---: |
| Documents considered | 16 |
| Documents with candidates | 16 |
| Short excerpts | 77 |
| Maximum excerpt length | 359 characters |
| Minimum excerpts per document | 2 |
| Maximum excerpts per document | 5 |
| Excerpt duplicates | 0 |
| Assignments to field labels | 0 |

Topic candidate counts overlap because one excerpt can be relevant to multiple
fields:

| Candidate topic | Excerpts tagged |
| --- | ---: |
| `market_stance` | 38 |
| `inflation_focus` | 37 |
| `rate_direction` | 26 |
| `risk_appetite` | 7 |
| `horizon` | 36 |

`risk_appetite` is materially sparser than the other topics. This is a known
evidence limitation and must not be hidden by forcing excerpts or labels.

## Per-document coverage

| Document | Excerpts | Topics with candidate evidence |
| --- | ---: | --- |
| FED_FOMC_20250129 | 5 | 4 |
| FED_MPR_20250620 | 5 | 5 |
| FED_FOMC_20260429 | 2 | 2 |
| FED_MPR_20260710 | 5 | 5 |
| ECB_FSR_202505 | 5 | 5 |
| ECB_FSR_202511 | 5 | 5 |
| ECB_FSR_202605 | 5 | 5 |
| ECB_FSR_202611 | 5 | 5 |
| BOC_MPR_20250129 | 5 | 4 |
| BOC_MPR_20250416 | 5 | 4 |
| BOC_MPR_20251029 | 5 | 3 |
| BOC_MPR_20260429 | 5 | 3 |
| RBA_MPD_20250708 | 5 | 4 |
| RBA_MPD_20250930 | 5 | 4 |
| RBA_MPD_20260203 | 5 | 4 |
| RBA_MPD_20260811 | 5 | 4 |

The April 2026 Federal Reserve statement yields only two unique excerpts because
several otherwise relevant passages are boilerplate repeated in the January
2025 statement. Duplicate boilerplate is excluded rather than counted as
independent evidence.

## Provenance

- Source manifest SHA-256:
  `1e2d8d4d4789e13cb26a1e3c75ea2eaf794fdaa793b62e4cb3ce71c3e694d871`
- Extraction manifest SHA-256:
  `b0bfa293c1cf728820fc06a82948871cb8df54db8d05917377dbec93197333c0`
- Keyword config SHA-256:
  `a16ee4b3ec71865d05fa73b4c7b149b4901963cd83f2954d9c4a92759d42e2cd`

Every quote hash, block offset and locator can be checked against the local
extracted blocks.

## Explicit non-claims

- A keyword hit is not a field label.
- A candidate excerpt is not proof that the full document expresses a single
  coherent view.
- The catalog does not establish extraction accuracy.
- The catalog contains no portfolio weights, market returns or PnL.

