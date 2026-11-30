# Document Signal Lab: complete project framework

## 1. Objective

Build a narrow, auditable demo that converts a fixed set of 10-20 public
documents into five categorical fields, records when each field became usable,
aggregates a monthly signal table, and applies a 3%-5% tactical allocation
overlay to the existing L1 multi-asset engine.

The project must answer one decision question:

> Does the document workflow make one allocation decision faster, better
> evidenced, or more consistent, after extraction errors, source latency,
> transaction costs, and reporting limitations are counted?

It is successful when an interviewer can inspect one displayed allocation
change, follow it to the exact source evidence and release timestamp, and
understand why the final conclusion is or is not economically useful.

## 2. Explicit non-goals

- No large-corpus RAG, vector database, chatbot, or multimodal stack.
- No LLM-generated buy/sell orders or free-text trading conclusions.
- No paid, leaked, copyrighted or employer-internal reports.
- No employer systems, business fields, internal processes, or PnL.
- No OCR when HTML or a PDF text layer is usable.
- No live trading, real-money claim, or paper result presented as live.
- No invented extraction accuracy, statistical significance, or alpha.
- No broad macro-forecasting model beyond the five requested fields.
- No attempt to compensate for a small document sample with elaborate models.
- No all-at-once build; one accepted step per workday.
- No weekend runs.

## 3. Data-source candidates

Day 1 freezes 16 **candidate slots** across:

- central-bank decisions and policy reports;
- financial-stability reports;
- multilateral macro and fiscal outlooks;
- one regional macro forecast.

The exact documents, release times and URLs are frozen on Day 2. The selection
must occur before reviewing overlay returns. Only public HTML and PDFs with a
clear publication time are eligible.

The final evidence set should remain 12-16 usable documents after rejecting
broken, restricted, duplicate, or time-unverifiable sources. The allowed final
scope remains 10-20 documents.

## 4. Architecture

```text
Official public source
  |
  +-- metadata / rights / release time ledger
  +-- local text route: HTML -> text PDF -> OCR only if needed
  |
Document annotation
  +-- five fields
  +-- evidence locator and exact short quote
  +-- extraction confidence and abstention
  +-- human review state
  |
Availability-aware monthly aggregation
  +-- only documents available before 17:00 HKT
  +-- support, coverage, disagreement, staleness
  |
Deterministic signal-to-asset mapping
  +-- frozen before performance review
  +-- 3%-5% gross tactical overlay
  +-- neutral default when evidence is insufficient
  |
L1 adapter
  +-- L1 SAA baseline
  +-- L1 TAA and 60/40 references
  +-- costs, risk, drawdown and attribution
  |
Evaluation and communication
  +-- extraction quality
  +-- evidence and timing quality
  +-- decision-speed measure
  +-- descriptive portfolio increment
  +-- static audited research page
```

The LLM, if used after the baseline, is only a typed extractor. It cannot compute
or choose portfolio weights.

## 5. Directory design

```text
document-signal-lab/
  README.md
  pyproject.toml
  configs/                 Project and L1 integration contracts
  data_sources/            Candidate manifest, collection policy
  schemas/                 Annotation and monthly-signal schemas
  annotations/             Human baseline labels and adjudication
  data/raw/                Local-only third-party documents (gitignored)
  data/processed/          Text extracts, page maps, evidence index (gitignored)
  data/market/             Local market downloads (gitignored)
  src/document_signal_lab/ Validation, parsing, aggregation, overlay adapter
  scripts/                 One command per accepted workflow step
  tests/                   Contract, timing, extraction and backtest tests
  reports/                 Versioned evidence and decision reports
  site/                    Single static research page
  logs/                    Daily accepted-step log
```

## 6. Field schema

Every document receives exactly five source-grounded fields:

| Field | Values | Decision use |
| --- | --- | --- |
| `market_stance` | `risk_on`, `neutral`, `risk_off`, `mixed`, `unclear`, `not_mentioned` | Directional macro risk stance |
| `inflation_focus` | `above_target`, `near_target`, `below_target`, `mixed`, `unclear`, `not_mentioned` | Inflation regime attention |
| `rate_direction` | `easing`, `hold`, `tightening`, `mixed`, `unclear`, `not_mentioned` | Expected policy-rate direction |
| `risk_appetite` | `increase`, `maintain`, `reduce`, `mixed`, `unclear`, `not_mentioned` | Stated portfolio risk preference |
| `horizon` | `0_3_months`, `3_12_months`, `over_12_months`, `mixed`, `unclear`, `not_mentioned` | Expected validity window |

Each field must carry:

- one to three evidence objects;
- page, section, paragraph or HTML anchor locator;
- a short exact quote or a full-document absence locator;
- confidence `high`, `medium` or `low`;
- a short rationale that does not introduce unsupported information.

The record also carries source URL, publication time, source timezone, UTC
availability, retrieval time, SHA-256, text route, human-review state, and
`direct_trade_instruction = false`.

## 7. Availability ledger

For every document:

1. capture the publisher's release timestamp and timezone;
2. convert to UTC without silently assuming local time;
3. distinguish publication time from retrieval time;
4. reject if the exact time cannot be established conservatively;
5. route by HTML, PDF text layer, then OCR only as a last resort;
6. record parser version and extraction timestamp;
7. keep original and corrected labels;
8. make any late correction future-effective, not retrospective.

Monthly aggregation uses a **17:00 HKT cutoff**. Documents arriving after the
cutoff belong to the next decision. If fewer than two usable documents exist,
the default is `no_change`.

## 8. Evaluation

### 8.1 Extraction quality

- field-level macro F1 and exact-match agreement versus human labels;
- confusion matrices for all five fields;
- evidence-locator validity: the cited page/section exists and supports the
  label;
- exact-quote validity and overlong-quote rejection;
- abstention rate for `unclear` and `not_mentioned`;
- unsupported-label rate;
- error taxonomy: missing evidence, polarity inversion, wrong horizon,
  document-level versus asset-level confusion, table context loss.

No accuracy number is reported before annotation. A keyword baseline is measured
first; the LLM is optional and must beat or complement that baseline on the
same locked sample.

### 8.2 Timing and workflow

- publication-to-retrieval delay;
- retrieval-to-valid-signal delay;
- minutes per document for manual review;
- correction/rework rate;
- number of decisions whose evidence arrives before versus after cutoff;
- time from evidence set to a consistent monthly signal.

This measures whether the workflow makes a decision **faster**.

### 8.3 Decision consistency

- agreement between document labels and human adjudication;
- disagreement across documents in the same month;
- stability under source substitution;
- sensitivity to cutoff time and staleness;
- number of overrides and their reasons.

This measures whether the workflow makes a decision **more consistent with
evidence**, not whether it predicts markets.

### 8.4 Portfolio increment

For the primary comparator L1 SAA and relevant references:

- annualized return, volatility, Sharpe, maximum drawdown;
- turnover and total cost;
- contribution by asset and sleeve;
- attribution identity error;
- distribution across regimes and calendar years;
- number of non-neutral decision periods and effective independent tests.

Because the document set is sparse, portfolio results are descriptive. No
significance or alpha claim is allowed unless sample size and testing support
it.

## 9. Backtest interface

Document Signal Lab outputs a monthly overlay request:

```text
decision_date, baseline_strategy, asset_deltas, gross_overlay,
confidence, mapping_version, source_signal_ids
```

Rules:

- baseline: `L1 SAA`;
- references: `L1 TAA` and `60/40`;
- deltas sum to zero and preserve full investment;
- `sum(abs(asset_deltas))` stays between 3% and 5%;
- no single asset tilt exceeds the frozen per-asset cap;
- no shorting unless a later approved experiment explicitly allows it;
- apply to the next monthly return interval;
- use the existing 10 bps turnover charge;
- return the result through L1 metrics and attribution reconciliation.

## 10. Visualization page

A single static page reuses the existing investment-office visual language:

1. **Decision** - the current overlay/no-change decision and why.
2. **Evidence tape** - document, release time, field support, source locator.
3. **Field coverage** - five fields with support and disagreement.
4. **Timing** - publication, availability, cutoff and signal date.
5. **Portfolio increment** - baseline versus overlay weights, return, risk,
   cost and drawdown.
6. **Attribution** - return contribution and reconciliation.
7. **Failure review** - negative results, missing documents and overrides.
8. **Interview Q&A** - what the project proves and what it does not.

There is no chat box. Every displayed number links to a code or artifact field.

## 11. Interview narrative

The central story is:

> I built a small evidence-to-allocation test around one decision. The
> unstructured-document work ends at a typed, time-stamped signal with a source
> locator. The portfolio work begins there and is deterministic. I show whether
> the document workflow improves decision speed or consistency, then charge
> costs and report the allocation increment without hiding weak or negative
> results.

Positioning for an insurance multi-asset or Quantamental role:

- problem framing: source latency and decision relevance;
- research hygiene: pre-registration, point-in-time logic, human baseline;
- investment implementation: bounded overlay, cost, risk and attribution;
- engineering: schemas, tests, logs, reproducible artifacts;
- communication: one-page evidence chain, clear failure modes;
- boundary control: public data only; no employer claim.

Final interview assets: a 5-minute English walkthrough and a 10-minute Chinese
investment case, with three likely challenge questions.

## 12. Risk boundaries

| Risk | Control |
| --- | --- |
| LLM hallucination | Typed schema, required locator, abstention, human review |
| Future information | UTC availability ledger and 17:00 HKT cutoff |
| Misleading N | Report document and decision counts; no alpha claim |
| Overfitting | Freeze selection and mapping before results |
| Duplicate documents | One publisher-family/event rule and deduplication |
| Copyright | Link to source; commit metadata and short evidence only |
| Employer leakage | Public-source-only test and no internal terms/data |
| Model bias | Human labels, confusion matrices and error taxonomy |
| Backtest mismeasurement | Reuse L1 return/cost/attribution and reconcile identity |
| Engineering drift | One accepted step per day and explicit project log |

## 13. Acceptance criteria

The final project is accepted only if:

1. 10-20 public documents have exact URLs, hashes and availability times.
2. A document can be traced from field label to evidence locator in under
   5 minutes.
3. Extraction results are compared with human labels and include errors and
   abstentions.
4. Monthly aggregation uses only information available before cutoff.
5. Overlay gross exposure is between 3% and 5% at every active decision.
6. Baseline and overlay share dates, costs and market data.
7. Attribution reconciles within the L1 contract tolerance.
8. The report shows speed, consistency and portfolio increment separately.
9. All headline numbers rerun from a documented one-command workflow.
10. Tests and logs expose negative results and unresolved risks.
11. The page contains no chat interface, employer data or direct LLM trade call.
12. The interview training page links to the finished project.

## 14. Workday schedule

| Day | Only accepted step | Estimated hours |
| --- | --- | ---: |
| 1 | Project contracts, source manifest, schemas, label template, logs and tests | 3.0 |
| 2 | Freeze 16 exact public documents and produce metadata/hash/time ledger | 3.0 |
| 3 | HTML/PDF text extraction, text-layer audit, parser tests | 3.0 |
| 4 | Page map, section locator and short evidence excerpt index | 3.0 |
| 5 | Deterministic keyword/section baseline; no LLM | 3.0 |
| 6 | Human labels for first 8 documents and adjudication notes | 3.0 |
| 7 | Extraction evaluation harness and error taxonomy | 3.0 |
| 8 | Optional schema-constrained LLM extractor with cache and abstention | 3.0 |
| 9 | Label/evaluate remaining documents; locked evaluation report | 3.0 |
| 10 | Point-in-time monthly signal aggregation and timing ledger tests | 2.5 |
| 11 | Frozen 3%-5% signal-to-asset mapping and overlay-request generator | 3.0 |
| 12 | L1 adapter: costed baseline versus overlay backtest | 3.0 |
| 13 | Risk, cost and attribution analysis; robustness and failure report | 3.0 |
| 14 | Single-page audited research UI with responsive tests | 3.5 |
| 15 | English/Chinese interview narrative, final audit, training-page link | 2.5 |
| **Total** | **15 working days** | **43 hours** |

The estimate is 38-48 hours depending on source access and annotation time. No
weekend work is scheduled. If a step fails, the next workday repeats only that
step before moving on.

## 15. Final deliverables

- Public-source manifest and versioned availability ledger.
- Text extraction and evidence locator bundle without unauthorised raw
  redistribution.
- Five-field annotations, human baseline and adjudication record.
- Evaluation report with confusion matrices, evidence validity and error
  taxonomy.
- Monthly point-in-time signal table.
- Frozen overlay mapping and monthly overlay requests.
- Costed L1 comparison, risk and attribution report.
- One static audited research page.
- Test suite and one-command reproduction.
- 5-minute English and 10-minute Chinese interview narratives.
- New "Document Signal Lab" entry under the existing training platform's
  "项目实战" menu.

