# Day 15 final release audit

**Date:** 2026-12-17  
**Status:** released as a public-data paper-research prototype  
**Completion:** 15 / 15 accepted milestones

## Headline

Document Signal Lab is ready as an interview presentation and reproducible
research artifact. It is not a production trading system and does not claim
successful alpha.

The final answer to the project question:

- **Faster / more auditable:** the evidence, availability, field, mapping,
  portfolio and attribution chain is inspectable.
- **More accurate:** not established; frozen baseline agreement with the
  provisional reference is only 24/80.
- **Better allocation:** not established; 13-month paper CAGR difference is only
  +0.08 percentage points with higher volatility, turnover and cost.

## Required artifacts

- 16 frozen public sources across four official publishers;
- 1,922 structurally located text blocks;
- 77 short, unique evidence excerpts;
- 80 deterministic baseline field records;
- two provisional 8-document review batches and one combined 80-field reference;
- 80-comparison evaluation, confusion matrices and error taxonomy;
- 23-row point-in-time monthly signal table;
- 13 eligible-month overlay requests: nine active and four no-change;
- frozen mapping and 3%-4% implemented gross exposures;
- 13-month costed L1 comparison with reconciled attribution;
- presentation-ready responsive research page;
- disabled LLM extractor contract with mock-only tests;
- 3-minute Chinese, 10-minute Chinese and five-minute English narratives;
- interview Q&A, LICENSE, README, logs and release QA.

## Final QA

- `pytest`: **100 passed**
- Browser QA: **six viewports passed** at 1440, 1024, 768, 390, 375 and
  812×375
- Browser overflow: **0**
- Browser console errors: **0**
- Screenshots: non-blank; dimensions match every tested viewport
- Minimum touch target: **44px**
- Reduced-motion emulation: passed
- Secret-pattern scan: **0 hits**
- Private employer-identifier scan: **0 hits**
  - Test files containing an explicit denylist were excluded from this
    particular scan and are covered by their own absence assertions.
- Forbidden tracked raw/private/tmp paths: **0**
- Missing required artifacts: **0**
- Local training-platform entry: browser menu open and target visible on both
  desktop and mobile; target exists

Machine-readable QA:
`reports/day15_release_qa.json`.

## Presentation assets

- `site/index.html`
- `docs/PRESENTATION_3_MIN_ZH.md`
- `docs/PRESENTATION_10_MIN_ZH.md`
- `docs/PRESENTATION_5_MIN_EN.md`
- `docs/PRESENTATION_QA.md`

Training-platform menu entry:

```text
项目实战 → 03 · Document Signal Lab
```

## Known limitations

- The combined reference is agent-assisted and not independent human gold.
- No real LLM call was made; there is no model-accuracy claim.
- The portfolio comparison has only 13 months and seven active decisions.
- The mapping is a frozen research assumption, not a learned model.
- The market test uses public ETF proxies, monthly closes, flat 10 bps costs and
  no market impact, taxes, financing, security lending or intraday execution.
- The result is a paper portfolio, not live PnL or employer experience.
- GitHub Pages was not enabled; the existing local interview platform links to
  the local presentation page.

## Release decision

Retain as a public research and interview demo. Do not present it as a
validated tactical alpha model. Any further work should start with independent
human review and a longer rolling sample, not with additional LLM or UI scope.
