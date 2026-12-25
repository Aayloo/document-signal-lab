# Document Signal Lab project log

One accepted step per working day. Weekend work is not scheduled. Every entry
reports completed work, verification, unresolved risk and the next action.

## Day 1 — 2026-11-27

**Status:** accepted after contract tests.

### 已完成

- Created the standalone `document-signal-lab` project skeleton.
- Registered 16 public-source candidate slots without claiming any document is
  frozen or downloaded.
- Defined the five-field annotation contract, evidence locator, UTC
  availability ledger, human review fields and `direct_trade_instruction =
  false`.
- Defined the monthly signal-table contract and 17:00 HKT point-in-time cutoff.
- Defined a frozen-before-results 3%-5% overlay handoff to the existing L1
  engine, with L1 SAA as the primary comparator and the existing 10 bps cost.
- Added a human-label CSV template for all 16 candidate slots.
- Added contract validation and tests. No LLM extractor or backtest exists.

### 验证结果

- `python -m pytest -q`
- Result: **10 tests passed**.
- Verified: 16 unique candidate slots; public-only and no-employer-data flags;
  five-field schema with mandatory evidence; blank human-label template linked
  to all 16 IDs; monthly-signal schema; 3%-5% overlay bounds; 17:00 HKT
  availability cutoff; L1 project files and `cairn-results-v3` interface;
  direct-trade instruction rejection; absence of Day 1 extractor/backtest
  modules.
- No document was downloaded; no market result was calculated; no model was
  called.

### 未完成风险

- Candidate slots are not yet resolved to exact documents. Direct URLs,
  release times, text-layer availability and hashes remain unknown.
- Two landing pages may change or require a revised public URL.
- A 16-slot set may not survive access and time-verification checks; the final
  usable count must remain between 10 and 20.
- The sparse document count may produce too few non-neutral months for strong
  portfolio inference. This will be reported, not hidden.
- The overlay mapping is intentionally unfrozen and cannot be evaluated yet.

### Day 2 唯一动作

On **2026-11-30**, resolve and freeze the 16 candidate slots into exact public
documents by recording direct URL, release timestamp/timezone, UTC availability,
format, text-layer status, SHA-256 and local-copy status. Do not extract fields,
call an LLM, or start the backtest.

## Day 2 — 2026-11-30

**Status:** accepted after source-integrity tests.

### 已完成

- Replaced the 16 candidate slots with 16 exact official public documents from
  the Federal Reserve, ECB, Bank of Canada and RBA.
- Recorded each direct URL, landing page, publisher, publication date, IANA
  timezone, HTTP status, response type, byte count and SHA-256.
- Used a conservative UTC availability rule: the first local midnight after the
  stated publication date. All entries are marked
  `date_only_conservative`.
- Kept all raw source files under gitignored `data/raw/frozen/2026-11-30/`;
  versioned outputs contain metadata, URLs and hashes only.
- Checked the two PDFs with a PDF parser on sampled pages. Both have a text
  layer; OCR is not required.
- Added a reproducible `scripts/freeze_sources.py` source-freeze pipeline and
  the detailed `reports/day2_source_freeze.md` audit.
- Re-linked the blank human-label template to the frozen document IDs.
- Did not classify any of the five fields, call an LLM or run a backtest.

### 验证结果

- `python scripts/freeze_sources.py`: 16/16 official sources returned HTTP 200.
- Local payloads: 14 HTML and 2 PDF; total 7,046,652 bytes.
- PDF text-layer probe: 2/2 passed; no OCR route is planned for this set.
- Direct URLs and document IDs: 16/16 unique.
- Manifest source-config hash reconciled.
- `python -m pytest -q`: **12 tests passed**.
- Tests reconciled every locally retained source file against its manifest byte
  count and SHA-256; verified the 16 unique URLs and IDs, conservative
  availability timestamps, PDF text-layer route, source-config hash, unchanged
  blank labels and the absence of Day 2 field-extraction/backtest code.

### 未完成风险

- Publication pages expose dates, not uniformly reliable release times. The
  conservative availability rule may delay a signal by up to one calendar day.
- The frozen source set contains 16 documents across 22 months, so many monthly
  signal rows may have insufficient support for an overlay.
- HTML pages can change after retrieval. The SHA-256 identifies the local
  research snapshot, not a permanent publisher guarantee.
- Two long PDF reports may contain many irrelevant sections; Day 3 must preserve
  page/section locators and avoid treating the whole report as one unqualified
  statement.
- Fourth-publisher diversity is limited to four central-bank families. Any later
  source substitution requires a new manifest version.

### Day 3 唯一动作

On **2026-12-01**, extract text from all 16 frozen HTML/PDF snapshots, preserve a
page or section map, and produce a parser-coverage audit. Do not classify the
five signal fields, call an LLM, generate prices or start the backtest.

## Day 3 — 2026-12-01

**Status:** accepted after extraction-manifest and local-artifact tests.

### 已完成

- Added a structure-preserving HTML/PDF extraction layer and a reproducible
  `scripts/extract_text.py` command.
- Extracted all 16 frozen documents without network access.
- Stored HTML section paths and block numbers; stored PDF page numbers and block
  numbers.
- Wrote local text and JSONL block artifacts only under gitignored
  `data/processed/day3/2026-12-01/`.
- Added a committed extraction audit with source/config hashes, text hashes,
  structure counts, locator coverage and quality flags.
- Did not classify any five-field investment signal, call an LLM or start the
  backtest. OCR was not run.

### 验证结果

- Documents processed: **16/16**.
- Structural status: **16 pass, 0 review**.
- Extracted text: **1,112,300 characters**; blocks: **1,922**.
- HTML: **14**, parser `beautifulsoup4-html.parser`; headings: **407**.
- PDF: **2**, parser `pypdf`; text pages: **148/158**.
- Locator coverage: **100%** for every document.
- All text and block artifact hashes reconcile locally.
- The 10 PDF pages without text are cover/divider or image-only pages; both PDFs
  retain at least 93% text-bearing pages and need no document-level OCR fallback.
- `python -m pytest -q`: **19 tests passed**.
- Tests verified source/config provenance, all 1,922 local block records,
  artifact hashes, unique locators, PDF page accounting, no OCR, and the absence
  of field-classification, LLM and backtest modules.

### 未完成风险

- HTML heading quality varies by publisher; section paths help evidence review
  but are not yet manually validated.
- PDF extraction preserves pages but not semantic heading hierarchy.
- Some chart/source notes are repeated. A duplicate ratio is measured rather
  than silently deleting potentially relevant content.
- Structural extraction success does not prove future field-classification
  accuracy. Labels still require human review and evaluation.
- Large ECB reviews contribute many blocks; later excerpt selection must remain
  narrow and source-grounded.

### Day 4 唯一动作

On **2026-12-02**, build a concise candidate-evidence excerpt catalog from the
extracted blocks, using short quotations and valid section/page locators. Do not
classify the five signal fields, call an LLM, generate prices or start the
backtest.

## Day 4 — 2026-12-02

**Status:** accepted after evidence-catalog, provenance and exact-offset tests.

### 已完成

- Added a deterministic keyword and sentence-window selector for short evidence.
- Built `data_sources/evidence_catalog.json` with 77 unique, unlabelled excerpts
  from all 16 documents.
- Preserved exact source URL, publication/availability time, block ID, locator,
  section/page and character offsets for every excerpt.
- Added excerpt hashes and crossed-document duplicate-quote exclusion.
- Added the evidence-catalog schema and tests.
- Did not assign any five-field label value, call an LLM, generate market data
  or start the backtest.

### 验证结果

- Documents with candidate evidence: **16/16**.
- Excerpts: **77**; all exact quotes unique.
- Maximum quote length: **359 characters**.
- All five topic groups have candidates; `risk_appetite` is sparse at **7**.
- All local quote offsets match the extracted source blocks exactly.
- `python -m pytest -q`: **26 tests passed**.
- Tests validated the catalog schema, unique IDs/quotes/locators, quote hashes,
  source/extraction/config provenance, all five candidate-topic groups and exact
  substring offsets against the local block extracts.

### 未完成风险

- Keyword hits are retrieval signals, not validated labels.
- `risk_appetite` has much thinner evidence than the other four fields; any later
  mapping must preserve an abstention path.
- One Federal Reserve statement has only two unique candidates after boilerplate
  deduplication.
- Sentence-window selection may omit necessary context from a full section.
- Human annotation remains required before accuracy or model comparison.

### Day 5 唯一动作

On **2026-12-03**, implement a deterministic rule-table baseline that maps the
candidate excerpts to the five controlled field labels with evidence pointers and
explicit `unclear`/`not_mentioned` abstention. Do not call an LLM, generate
prices or start the backtest.

## Day 5 — 2026-12-03

**Status:** accepted after deterministic-baseline and provenance tests.

### 已完成

- Added a frozen rule table for all five controlled fields.
- Produced 80 document-field baseline records across 16 documents.
- Attached controlled labels or explicit `unclear`/`not_mentioned` abstention,
  confidence, rule IDs, scores and one or two candidate-evidence pointers.
- Marked every record `baseline_only_unreviewed`; no human ground truth is
  claimed.
- Removed ambiguous generic `recession` and `tightening` rules after evidence
  review, before any human label or market-result evaluation.
- Did not call an LLM, generate prices or start the backtest.

### 验证结果

- Records: **80**; unique document-field pairs: **80**.
- Non-abstained labels: **11**.
- `unclear`: **55**; `not_mentioned`: **14**.
- Confidence: **23 medium, 57 low, 0 high**.
- Evidence links point to **61 unique candidate excerpts**.
- Rule, catalog and document-field evidence checks pass.
- `python -m pytest -q`: **33 tests passed**.
- Tests validated schema, allowed field-specific labels, deterministic
  reproducibility, evidence-to-catalog reconciliation and preserved abstention
  counts.

### 未完成风险

- This is a rule baseline, not human annotation or extraction accuracy.
- Only 11/80 records receive a non-abstained label; downstream monthly signals
  will be sparse.
- `risk_appetite` receives no directional baseline label from the current
  excerpts and must remain `unclear`/`not_mentioned`.
- Candidate evidence can represent market commentary rather than the
  publisher's own policy intention.
- Human annotation and adjudication are required before any evaluation claim.

### Day 6 唯一动作

On **2026-12-04**, manually annotate the first eight frozen documents across the
five controlled fields, recording exact evidence locators, confidence and
adjudication notes without looking at portfolio returns. Do not call an LLM,
generate prices or start the backtest.

## Day 6 — 2026-12-04

**Status:** accepted after annotation-schema and evidence-locator tests.

### 已完成

- Reviewed the first eight frozen documents and recorded 40 document-field
  annotations.
- Attached controlled labels, confidence, rationale and exact source evidence to
  every field.
- Added batch-level provenance linking the decisions to the source, extraction,
  evidence and deterministic-baseline artifacts.
- Preserved an explicit review caveat: this is an **agent-assisted source
  review** with baseline visibility, not independent human gold.
- Did not call an LLM, generate prices or start the backtest.

### 验证结果

- Documents: **8**; document-field records: **40**.
- Evidence-backed records: **40**.
- Confidence: **11 high, 19 medium, 10 low**.
- Explicit abstention: **15**.
- Every non-absence quote matches the cited local text block exactly.
- Every absence record has a full-document screening locator.
- `python -m pytest -q`: **39 tests passed**.
- Tests validated both batch and per-document schemas, review-provenance
  caveats, source/config hashes, document scope, five-field coverage and exact
  evidence quotations against local text blocks.

### 未完成风险

- This batch is not independent human annotation because the baseline was
  visible before review.
- All eight `risk_appetite` records are `not_mentioned`; the source set does not
  state portfolio risk preferences.
- The first eight documents are concentrated in the Federal Reserve and ECB.
- Provisional labels can be compared with the baseline, but agreement must not
  be presented as human accuracy.

### Day 7 唯一动作

On **2026-12-07**, build the baseline-versus-provisional-review evaluation
harness with per-field agreement, confusion matrices, confidence strata and an
error taxonomy. Do not call an LLM, generate prices or start the backtest.

## Day 7 — 2026-12-07

**Status:** accepted after evaluation-schema, confusion-matrix and reproducibility
tests.

### 已完成

- Added a baseline-versus-provisional-review evaluation harness.
- Generated per-field exact agreement, confusion matrices, Cohen's kappa,
  confidence strata and an error taxonomy.
- Preserved the non-human reference status in every artifact.
- Kept the frozen baseline unchanged after observing the low result.
- Did not call an LLM, generate prices or start the backtest.

### 验证结果

- Comparisons: **40**.
- Exact agreements: **12 / 40 (30.0%)**.
- Provisional-reference high confidence: **11**, with **0** exact agreements.
- Error categories: **21** missed reference labels, **6** abstention-state
  mismatches, **1** conflicting specific labels.
- All confusion matrices reconcile to eight comparisons per field.
- `python -m pytest -q`: **47 tests passed**.
- Tests validated evaluation schema, metric caveat, comparison counts,
  confusion-matrix identities, confidence-stratum totals, error taxonomy,
  provenance hashes and deterministic reproduction.

### 未完成风险

- The provisional reference is not independent human gold; agreement is not
  accuracy.
- The baseline is too conservative relative to the provisional document-level
  review, especially where the source clearly states inflation, hold/easing or
  mixed market conditions.
- Exact agreement penalizes `unclear` versus `not_mentioned`, although both are
  abstentions.
- The sample is only eight documents and is concentrated in two publishers.
- Improving the baseline after seeing this result would contaminate the held-out
  comparison; the rule table remains frozen.

### Day 8 唯一动作

On **2026-12-08**, implement an optional schema-constrained LLM extractor with a
persistent cache, fixed evidence pointers and explicit abstention. Keep it
disabled by default and test it with mocked model outputs before any real model
call. Do not generate prices or start the backtest.

## Day 8 — 2026-12-08

**Status:** accepted after mock-only contract and cache tests.

### 已完成

- Added a disabled-by-default, injected-client extraction interface.
- Added strict output schema, controlled field vocabularies and explicit
  `unclear`/`not_mentioned` support.
- Restricted the model to fixed short excerpts and allowed only supplied
  evidence IDs.
- Added deterministic evidence hydration so the model cannot invent or alter
  quotes, URLs, locators or availability times.
- Added an append-only JSONL cache keyed by prompt, model and bundle hashes.
- Added malformed-output rejection for unknown evidence, wrong labels, missing
  evidence on specific labels and direct trade instructions.
- Did not call a real model, generate prices or start the backtest.

### 验证结果

- Extractor default: **disabled**.
- Real model calls: **0**.
- Provider: **injected client only**.
- Mock tests cover success, cache reuse, unknown evidence, controlled labels,
  missing evidence and prohibited trade instructions.
- `python -m pytest -q`: **56 tests passed**.
- Tests verified default-off behavior, strict schema, controlled labels,
  evidence-ID boundaries, exact quote hydration, cache reuse, malformed-output
  rejection and zero direct trade instructions.

### 未完成风险

- Mock outputs validate the contract, not model quality.
- No real-model extraction accuracy or error rate exists.
- The local file cache does not coordinate concurrent writers.
- The model still depends on short candidate excerpts, so broader context may
  remain missing.
- Any real run must use public sources only and be explicitly enabled.

### Day 9 唯一动作

On **2026-12-09**, create the second provisional source-review batch for the
remaining eight documents, with exact evidence locators and the same
non-independent review caveat. Do not call a real model, generate prices or
start the backtest.

## Day 9 — 2026-12-09

**Status:** accepted after batch-02 schema and evidence-locator tests.

### 已完成

- Reviewed the remaining eight frozen documents: four Bank of Canada reports and
  four RBA policy decisions.
- Recorded 40 additional document-field annotations with labels, confidence,
  rationale and exact evidence.
- Preserved the same provisional agent-assisted review provenance and non-human
  review caveat as Batch 01.
- Covered all five controlled fields; `risk_appetite` remains `not_mentioned`
  for every source in this batch.
- Did not call a real model, generate prices or start the backtest.

### 验证结果

- Documents: **8**; document-field records: **40**.
- Confidence: **14 high, 23 medium, 3 low**.
- Explicit abstention: **9**.
- All non-absence evidence matches the cited local text block exactly.
- All absence records carry a full-document screening locator.
- `python -m pytest -q`: **62 tests passed**.
- Tests validated Batch 02 scope, review provenance, source/config hashes,
  exact evidence quotations and the absence of any direct trade instruction.

### 未完成风险

- This batch is not independent human gold because the baseline was visible
  during review.
- The two batches have not yet been combined into one reference artifact.
- Document-level horizon labels require judgment where a report contains
  near-term and longer-horizon statements.
- `risk_appetite` remains absent across all 16 provisional reviews.
- The overall reference remains pilot-sized and cannot support broad accuracy
  claims.

### Day 10 唯一动作

On **2026-12-10**, combine Batch 01 and Batch 02 into one 16-document provisional
reference artifact and rerun the baseline evaluation. Preserve non-human
provenance and keep the baseline unchanged. Do not call a real model, generate
prices or start the backtest.

## Day 10 — 2026-12-10

**Status:** accepted after combined-reference and full-evaluation tests.

### 已完成

- Combined Batch 01 and Batch 02 into one ordered 16-document provisional
  reference artifact.
- Preserved source-batch hashes, source manifest, evidence catalog and frozen
  baseline provenance.
- Reran the evaluation across all 80 document-field comparisons.
- Kept the baseline unchanged after observing the result.
- Did not call a real model, generate prices or start the backtest.

### 验证结果

- Reference: **16 documents, 80 field records**.
- Comparisons: **80**.
- Exact agreements: **24 / 80 (30.0%)**.
- Cohen's kappa: **0.2131**.
- Provisional-reference high confidence: **25**, with **2** exact agreements.
- Error categories: **45** missed reference labels, **6** abstention-state
  mismatches, **5** conflicting specific labels.
- `python -m pytest -q`: **68 tests passed**.
- Tests validated the merged reference order and provenance, all 80
  comparisons, confusion/field totals, error counts, deterministic reproduction
  and the non-human reference caveat.

### 未完成风险

- The combined reference is still agent-assisted and non-independent.
- The frozen baseline is highly under-covered relative to the reference.
- `risk_appetite` matches are driven by mutual abstention, not directional skill.
- Horizon and multi-effect inflation judgments remain ambiguous at document
  level.
- Monthly signal aggregation has not started.

### Day 11 唯一动作

On **2026-12-11**, build the availability-aware monthly signal table from the
combined provisional reference, applying the 17:00 HKT cutoff and conservative
document availability times. Do not call a real model, generate prices or start
the backtest.

## Day 11 — 2026-12-11

**Status:** accepted after point-in-time, schema and deterministic-aggregation
tests.

### 已完成

- Built a 23-row monthly signal table from January 2025 through November 2026.
- Applied the 17:00 HKT month-end cutoff and a 120-day maximum document age.
- Used only documents available before each decision cutoff.
- Added controlled aggregation, support, coverage, dispersion, raw label counts
  and explicit abstention.
- Marked 13 months eligible for the later overlay stage under a minimum
  two-document directional-support rule.
- Did not call a real model, generate prices or start the backtest.

### 验证结果

- Rows: **23**; rows with documents: **23**; zero-document rows: **0**.
- Overlay-eligible months: **13**.
- Maximum documents in a rolling window: **4**.
- Risk-appetite directional rows: **0**.
- Every row uses the 09:00 UTC equivalent of 17:00 HKT.
- `python -m pytest -q`: **74 tests passed**.
- Tests validated monthly schema, source availability, 120-day staleness,
  cutoff timing, aggregation counts, eligibility logic and deterministic
  reproduction.

### 未完成风险

- Carry-forward coverage does not mean a new document is published each month.
- `risk_appetite` is unavailable for overlay mapping.
- Mixed labels remain frequent when different central banks and regions are in
  the same rolling window.
- Eligibility only confirms evidence support; it does not imply expected return
  or portfolio improvement.
- The reference remains non-human and non-independent.

### Day 12 唯一动作

On **2026-12-14**, freeze the signal-to-asset mapping and generate 3%-5% monthly
overlay requests from eligible signal rows. Do not call a real model, generate
prices or start the backtest.

## Day 12 — 2026-12-14

**Status:** accepted after frozen-mapping and overlay-bound tests.

### 已完成

- Froze the signal-to-asset vector table before any market-result work.
- Generated requests for all 13 evidence-eligible months.
- Produced nine active and four `no_change` requests.
- Enforced long-only implementation, zero net delta and a 2% per-asset cap.
- Enforced 3%-5% gross exposure for all active requests.
- Recorded that January 2026 was reduced from a scheduled 5% to a feasible 4%
  because the single strongly positive asset reached its 2% cap.
- Did not call a real model, generate prices or start the backtest.

### 验证结果

- Eligible months: **13**; active: **9**; no-change: **4**.
- Active gross overlay range: **3%-4%**.
- Every active delta sums to zero.
- No short position or per-asset cap breach.
- Mapping status: `frozen_before_market_results`.
- `python -m pytest -q`: **81 tests passed**.
- Tests validated mapping provenance, eligible-month alignment, 3%-5% gross
  bounds, zero-sum deltas, long-only weights, the per-asset cap, cap-driven
  January reduction and deterministic request generation.

### 未完成风险

- The mapping is a research assumption, not learned or validated.
- Inflation hedging uses gold and commodities as proxies rather than direct
  inflation-linked bonds.
- The provisional reference is non-human and non-independent.
- Overlay eligibility and feasible weights do not imply expected return.
- No market return, transaction cost or attribution result exists yet.

### Day 13 唯一动作

On **2026-12-15**, integrate the frozen requests with the L1 SAA simulation using
matching dates, next-period execution timing and the existing transaction-cost
model. Do not call a real model and do not change the mapping.

## Day 13 — 2026-12-15

**Status:** accepted after L1-reproduction, timing, cost and attribution tests.

### 已完成

- Reused the current L1 data, simulation, cost, performance and attribution
  functions through an adapter.
- Updated the integration contract to the current `cairn-results-v4` and
  reproduced full-sample L1 SAA metrics with zero differences.
- Applied seven active overlay requests to the following monthly returns.
- Ran baseline and overlay over the same 13 monthly returns in HKD.
- Charged both strategies 10 bps per unit of one-way turnover.
- Reconciled both strategies to compounded return attribution.
- Did not call a real model or change the frozen mapping.

### 验证结果

- Evaluation: **2025-10-31 to 2026-10-31**, 13 months.
- Active requests applied: **7**; no-change eligible months: **4**.
- Two later active requests were outside available market data.
- CAGR: **10.40% SAA vs 10.48% overlay (+0.08 pp)**.
- Volatility: **7.93% vs 7.97% (+0.04 pp)**.
- Sharpe: **1.2928 vs 1.2947 (+0.0019)**.
- Maximum drawdown: identical at **−3.71%**.
- Average turnover: **1.15% vs 1.45%**.
- Both attribution identities reconcile exactly.
- `python -m pytest -q`: **87 tests passed**.
- Tests verified L1 engine reproduction, exact date alignment, next-month
  execution, monthly return/cost reconciliation, attribution identities,
  provenance hashes and the paper-only boundary.

### 未完成风险

- The result covers only 13 months and seven active overlay decisions.
- The incremental return is economically negligible and not statistically
  tested.
- Overlay volatility, turnover and cost are higher.
- The document reference is provisional and non-human.
- The mapping is judgment-based and not learned.
- No visual presentation, final narrative or training-platform entry exists.

### Day 14 唯一动作

On **2026-12-16**, build one responsive, presentation-ready static research page
showing the evidence chain, weak baseline agreement, overlay constraints,
13-month costed result, attribution and limitations. Verify desktop and mobile
layouts. Do not change the frozen results or call a real model.

## Day 14 — 2026-12-16

**Status:** accepted after static-content, data-consistency and browser QA.

### 已完成

- Used `ui-ux-pro-max` searches to select Analytics Dashboard, Editorial Grid
  and a two-series Line Chart direction.
- Persisted a page override that replaces the unfitting dark Enterprise Gateway
  recommendation with a light editorial presentation style.
- Built a self-contained static page showing the evidence chain, weak field
  agreement, interactive overlay requests, costed portfolio result, attribution
  and explicit limits.
- Generated `site/data.js` directly from versioned artifacts.
- Added monthly selection interactions, a cumulative NAV SVG, a visible data
  table fallback and a three-minute presentation narrative.
- Did not modify frozen results or call a real model.

### 验证结果

- Chromium QA passed at **1440, 1024, 768, 390, 375 and 812×375**.
- No horizontal overflow, broken anchors, page errors or browser console errors.
- One `h1`, nine semantic sections, nine month buttons, 13 table rows, two chart
  paths and four attribution rows rendered.
- Minimum interactive height was 44px at every viewport.
- Screenshots were non-blank and matched requested viewport dimensions.
- Reduced-motion emulation, focus styling, contrast-token checks and offline
  asset checks passed.
- The current model cannot directly inspect image inputs; no human visual
  inspection is claimed.
- `python -m pytest -q`: test result recorded after the final Day 14 run.

### 未完成风险

- The visual QA is automated DOM/geometry/contrast/screenshot validation rather
  than a claimed expert screenshot review.
- The page is not yet linked from the interview training platform.
- Final 3-minute, 10-minute and English presentation narratives are not yet
  frozen.
- Final repository hygiene and public-release audit remain.

### Day 15 唯一动作

On **2026-12-17**, run final release QA, add Document Signal Lab to the existing
interview training platform's “项目实战” menu, and produce the final 3-minute,
10-minute Chinese and English presentation narratives. Do not change frozen
results or call a real model.

## Day 15 — 2026-12-17

**Status:** released as a **15 / 15 accepted milestones** public-data
paper-research prototype.

### 已完成

- Added Document Signal Lab to the existing interview training platform's
  “项目实战” menu as item 03.
- Added 3-minute Chinese, 10-minute Chinese and five-minute English presentation
  narratives plus interview Q&A.
- Added MIT LICENSE and final release audit documentation.
- Ran final public-release test, browser, secret-scan, private-identifier,
  artifact and training-link checks.
- Did not change frozen research results, call a real model or claim live PnL.

### 验证结果

- Automated tests: **100 passed** after final release tests were added.
- Browser QA: **six viewports passed**.
- Output/console errors: **0**; horizontal overflow: **0**.
- Secret scan: **0 hits**.
- Private employer identifiers outside intentional test denylist: **0 hits**.
- Missing required artifacts: **0**.
- Training-platform link resolved to the presentation page.
- Training-platform “项目实战” menu opened and the new item was visible in
  desktop and mobile browser checks.
- Presentation lengths: 1,082 Chinese characters, 3,012 Chinese characters and
  819 English words.
- Final machine-readable QA: `reports/day15_release_qa.json`.

### 未完成风险

- The reference is still provisional and not independent human gold.
- Real-model extraction quality is untested; real model calls remain **0**.
- Portfolio evidence remains 13 months and seven active overlay decisions.
- The project does not establish Alpha, statistical significance, live PnL or
  employer investment experience.
- GitHub Pages was not enabled; the training-platform entry uses the local
  presentation page.

### 下一工作日唯一动作

No v1.0 build step remains scheduled. Any v1.1 needs a new scope, beginning with
independent human annotation and a longer rolling sample; do not add LLM or UI
scope before that evidence exists.

## v1.1 post-release product review — 2026-12-18

**Status:** pre-implementation review complete; no product UI change started.

### 已完成

- Searched GitHub public repositories across four product-intelligence queries.
- Inspected README structure, screenshots/demo links, metadata, licenses and
  linked live sites for the shortlist.
- Audited the current Document Signal Lab page as a report rather than a
  product workspace.
- Proposed an original product information architecture and a 15-working-day
  redesign plan.

### 审查结论

- Current page is a readable research narrative, but not usable as a daily
  research product.
- Main gaps: no persistent workspace routes, no inspectable document/evidence
  tables, minimal interaction, no review workflow, no saved state or command
  search, and campaign-style visual density.
- Product direction should adopt observed workspace/governance, audit,
  analytics-module and freshness patterns without copying code or branding.
- No paid service is needed for the proposed v1.1.

### 当前边界

- No UI file was changed.
- No daily automation was re-created.
- The approved v1.0 results remain frozen.
- Implementation requires approval of `docs/PRODUCT_V2_15D_PLAN.md`.

## v1.1 Day 1 — 2026-12-21

**Status:** accepted. v1.1 progress: **1 / 15**.

### GitHub-first review

- Searched GitHub for finance app navigation and workspace patterns.
- Inspected Actual Budget (MIT/active), Ghostfolio (AGPL/active), Maybe
  (AGPL/unmaintained) and OpenBB (license unclear in API).
- Adopted product-shell, workspace navigation, persistent context and
  guardrail patterns only.
- No third-party code or assets were copied; paid APIs used: **0**.

### 已完成

- Replaced the default presentation page with a seven-workspace product shell.
- Added Overview, Documents, Evidence & Review, Signals, Overlay,
  Backtest & Attribution and Audit / Research Log routes.
- Added active route state, direct hash deep links, mobile off-canvas navigation
  with Escape/route close, status guardrails and a contextual inspector.
- Preserved the v1.0 report at `site/legacy-v1.html`.
- Kept unfinished workspaces explicitly labeled as future build days.

### 验证结果

- Desktop/laptop/tablet/mobile-large/mobile-small/mobile-landscape browser QA
  passed.
- All seven routes and direct `#/documents` deep link passed.
- Mobile menu open/navigate/close passed.
- No overflow, browser errors or blank screenshots.
- Minimum touch height: **44px**.
- `python -m pytest -q`: **106 tests passed**.

### 风险与边界

- Only the shell and Overview/read-only previews are complete.
- Documents/Evidence/Signals/Overlay/Backtest/Audit full tables remain Days
  2–11 work.
- Existing v1.0 research results were not changed.

### 下一工作日唯一动作

On the next approved working day, execute v1.1 Day 2: build the searchable,
sortable and filterable 16-document library with a source inspector, after
recording the required GitHub reference review.

## v1.1 Day 2 — 2026-12-22

**Status:** accepted. v1.1 progress: **2 / 15**.

### GitHub-first review

- Inspected GitHub snapshots for `sadmann7/tablecn`,
  `openstatusHQ/data-table-filters`, `apache/superset`,
  `actualbudget/actual` and `openbq-org/OpenBB`.
- Recorded stars, update dates, licenses, adopted patterns and rejected
  patterns in `reports/v11_day02_github_reference.md` before UI edits.
- Adopted URL-backed table state, visible sorting, atomic result counts,
  responsive cards, row-detail inspection and actionable empty states.
- Rejected spreadsheet editing, collaboration, natural-language/MCP filtering,
  pagination and unused BI builder surfaces.
- Third-party code/assets copied: **none**. Paid APIs/services/data: **0**.

### 已完成

- Generated all 16 manifest documents into `site/data.js`, joined to parser,
  block-count, coverage and text-character metadata from the extraction
  manifest.
- Replaced the Documents placeholder with a working library:
  - search plus publisher, format, text-route, year and status filters;
  - sortable desktop columns and card-layout sort controls below 1180px;
  - result count with atomic live status and clear-filter actions;
  - shareable URL state for filters, sort, direction and selected document;
  - pointer and keyboard row selection with focus preservation;
  - empty state that restores all 16 rows.
- Added a Source Inspector showing full manifest metadata, UTC availability,
  text route, parser, block count, SHA-256, direct source URL, publisher landing
  page, availability basis and distribution boundary.
- Added Day 2 contract/browser tests and a separate Day 2 QA artifact without
  changing frozen v1.0 research outputs, annotation data, signals, overlays or
  backtest results.
- Did not add an LLM call, chat interface or Day 3 evidence browser.

### 验证结果

- `python scripts/build_research_page_data.py`: passed.
- `python -m pytest -q`: **108 tests passed**.
- `python scripts/qa_product_shell.py`: passed.
- Browser checks cover **1440, 1024, 768, 390, 375 and 812×375**.
- All 16 rows reconcile with manifest/extraction metadata.
- Search `fomc` returns 2; combined Fed + PDF + text-layer + 2026 returns 1.
- Filter/sort/selection survive reload; a shared deep link restores its state.
- Block-count sort works descending and ascending with `aria-sort`; narrow
  screens use the visible sort field/direction control and verify row order.
- Empty-state reset restores 16 rows.
- Page horizontal overflow: **0**; browser/console errors: **0**.
- Minimum document and source-inspector touch height: **44px** at every
  viewport.
- Screenshots are non-blank and match all six viewport sizes.

### 未完成风险

- Automated QA verifies DOM, state, geometry, accessibility attributes and
  screenshot non-blankness; it is not a claimed human visual-design review.
- The site is a static prototype; `site/data.js` must be rebuilt whenever the
  source or extraction manifest changes.
- Evidence browser/review, signal matrix, timeline, overlay studio, interactive
  backtest, lineage, command search and presentation mode remain Days 3–14.

### 下一工作日唯一动作

On the next approved working day, execute v1.1 Day 3 only: after recording a
new GitHub-first reference review, build the searchable 77-excerpt evidence
browser with document, field, date, confidence and locator filters plus a
quote/source inspector. Do not add chat or move into Day 4/5.

## v1.1 Day 3 — 2026-12-23

**Status:** accepted. v1.1 progress: **3 / 15**.

### GitHub-first review

- Inspected GitHub snapshots for `dagster-io/dagster` (Apache-2.0),
  `HumanSignal/label-studio` (Apache-2.0),
  `docling-project/docling` (MIT) and
  `AI4Finance-Foundation/FinRAG` (Apache-2.0) from the `FinRAG` search.
- Recorded queries, stars/update dates/licenses, adopted and rejected patterns
  in `reports/v11_day03_github_reference.md` before UI edits.
- Adopted asset/lineage separation, task-plus-detail focus and strict locator
  discipline.
- Rejected FinRAG-style chat/Q&A and answer-first citations, Day 5 editing,
  Dagster pipeline operations and new OCR/VLM extraction.
- Third-party code/assets copied: **none**. Paid APIs/services/data: **0**.

### 已完成

- Generated all 77 excerpt records into `site/data.js`, joined to document,
  manifest and extraction metadata.
- Replaced the Evidence placeholder with a working read-only browser:
  - quote/ID/document/block/locator search;
  - combinable document, candidate-field, exact publication-date and linked
    confidence filters;
  - newest, oldest, excerpt-ID and linked-confidence sorting;
  - atomic result count, selected-row state and empty-state reset;
  - URL state for filters, sort and selected excerpt;
  - pointer selection plus Enter and ArrowUp/ArrowDown keyboard navigation.
- Added an Evidence Inspector showing the complete quote, document → excerpt →
  block → locator → availability trace, block offsets, validation state,
  hashes, public source link, internal document link and copy-current-link
  action with live feedback.
- Derived `Linked confidence` deterministically from the highest provisional
  field confidence among candidate topics. The UI persistently states that it
  is non-human, not an excerpt accuracy score and not independent human gold;
  no confidence was invented.
- Added Day 3 contract/browser tests and a separate QA artifact without
  modifying frozen v1.0 excerpts, annotations, signals, overlays or backtests.
- Did not add chat, answer generation, vector search, LLM calls or Day 4/5
  comparison/editing surfaces.

### 验证结果

- `python scripts/build_research_page_data.py`: passed.
- `python -m pytest -q`: **114 tests passed**.
- `python scripts/qa_product_shell.py`: passed.
- Browser checks cover **1440, 1024, 768, 390, 375 and 812×375**.
- All 77 rendered quotes reconcile with the evidence catalog; each row resolves
  to its document, block and locator.
- Combined Fed + `rate_direction` + 2025-01-29 + high linked confidence returns
  exactly `FED_FOMC_20250129_E04`.
- Low-confidence filter returns **3** rows; `risk_appetite` returns **7**;
  oldest and confidence sorting pass.
- Reload and shared deep links restore filters, selected excerpt and inspector.
- Keyboard Enter and ArrowDown selection pass with focus preservation.
- Clipboard write/read confirms Copy Link equals the live filtered deep link.
- Impossible search shows `0 of 77 excerpts`; empty-state reset restores 77.
- Page horizontal overflow: **0**; browser/console errors: **0**.
- Minimum browser/inspector touch height: **44px** at every viewport.
- Documents and Evidence screenshots are non-blank and match all six viewports.

### 未完成风险

- Linked confidence is a derived join to the provisional field reference, not
  excerpt-label confidence; the reference remains agent-assisted, non-human
  and `independent_of_baseline: false`.
- The 77 excerpts are deterministic keyword windows, not validated model
  output. No accuracy, live PnL or Alpha claim is made.
- QA is automated DOM/interaction/geometry/clipboard/screenshot verification,
  not a claimed human visual-design review.
- Field comparison matrix, manual review, timeline, overlay studio, interactive
  backtest, lineage, command search and presentation mode remain Days 4–14.

### 下一工作日唯一动作

On the next approved working day, execute v1.1 Day 4 only: after recording a
new GitHub-first reference review, build the 16×5 signal-quality matrix
comparing deterministic baseline and provisional reference, reconcile the 24
exact agreements, keep the non-human warning persistent and allow a cell to
open both evidence sets. Do not add manual editing or Day 5 features.

## v1.1 Day 4 — 2026-12-24

**Status:** accepted. v1.1 progress: **4 / 15**.

### GitHub-first review

- Inspected GitHub snapshots for `microsoft/qlib` (MIT),
  `QuantConnect/Lean` (Apache-2.0), `evidentlyai/evidently` (Apache-2.0) and
  `fivetran/great_expectations` (Apache-2.0).
- Recorded queries, stars/update dates/licenses, adopted and rejected patterns
  in `reports/v11_day04_github_reference.md` before UI edits.
- Adopted research-domain organization, explicit side-by-side comparison,
  pass/fail text plus icon states and discrepancy inspection.
- Rejected model training/serving, monitoring/Cloud/alerting, data-quality
  editors, trading-engine scope and color-only heatmaps.
- Third-party code/assets copied: **none**. Paid APIs/services/data: **0**.

### 已完成

- Generated all 80 baseline/reference comparisons into `site/data.js` and
  reconciled 16 documents × 5 fields × 80 cells.
- Added a second URL-addressable mode in the existing Evidence & Review
  workspace:
  - `#/evidence` remains the 77-excerpt browser;
  - `#/evidence?mode=matrix` opens the Day 4 quality matrix.
- Built the 16×5 matrix with:
  - 24 Agreement, 5 Conflict, 45 Baseline abstained and 6 Abstention mismatch
    cells;
  - explicit state text, original SVG icon and aria-label in every cell;
  - labels and confidence for both baseline and provisional reference;
  - combinable agreement, error-category and reference-confidence filters;
  - atomic result count, per-column counts, row summaries, clear action and
    zero-result state;
  - URL state for mode, filters and selected cell;
  - Enter/Space and arrow-key cell navigation.
- Added a read-only Quality Comparison inspector showing:
  - both labels, confidence levels, rationales and comparison state;
  - the baseline evidence set with excerpt IDs, rule scores, quotes, locators
    and links back to the Evidence browser;
  - the reference evidence set with quotes/locators, linking to an excerpt only
    on exact catalog matches and never inventing an excerpt ID for other
    citations;
  - persistent non-human, non-accuracy and non-Alpha boundaries.
- Added Day 4 contract/browser tests and a separate QA artifact without
  modifying frozen v1.0 baseline, reference, excerpt, signal, overlay or
  backtest artifacts.
- Did not add manual editing, LLM calls, chat, accuracy claims or Day 5 scope.

### 验证结果

- `python scripts/build_research_page_data.py`: passed.
- `python -m pytest -q`: **120 tests passed**.
- `python scripts/qa_product_shell.py`: passed.
- Browser checks cover **1440, 1024, 768, 390, 375 and 812×375**.
- Initial matrix renders 16 rows, 80 cells and state counts 24/5/45/6.
- Agreement, error-category and reference-confidence filters reconcile to the
  expected counts, including their combined subsets.
- Selecting `BOC_MPR_20250129 · horizon` opens both evidence sets: baseline
  `0–3 months` and reference `Over 12 months`, with both quotes, locators and
  rationales visible.
- Reload and shared matrix deep links restore filters, selected cell and
  inspector.
- Enter, ArrowRight and ArrowDown update selection, URL and focus.
- An impossible filter combination shows `0 of 80 comparisons`; reset restores
  80 cells.
- Page horizontal overflow: **0**; browser/console errors: **0**.
- Minimum matrix, browser and inspector control height: **44px** at every
  viewport.
- Documents, Evidence and Matrix screenshots are non-blank and match all six
  viewport sizes.

### 未完成风险

- 24/80 is agreement between the deterministic baseline and provisional
  reference, not accuracy or independent human gold. The reference remains
  agent-assisted, non-human and marked `independent_of_baseline: false`.
- Reference evidence outside the 77-excerpt catalog has a quote/locator but no
  fabricated excerpt link.
- QA is automated DOM/data/interaction/geometry/screenshot verification, not a
  claimed human visual-design review.
- Manual review/editor, timeline, overlay studio, interactive backtest,
  attribution, lineage, command search and presentation mode remain Days 5–14.

### 下一工作日唯一动作

On the next approved working day, execute v1.1 Day 5 only: after recording a
new GitHub-first reference review, build the draft manual-review workspace with
reviewer identity, controlled labels, evidence selection, abstention,
validation and JSON export. Never mark a provisional record as human gold
automatically; require an explicit independent-review flag. Do not add LLM
calls or move into Day 6.

## v1.1 Day 5 — 2026-12-25

**Status:** accepted. v1.1 progress: **5 / 15**.

### GitHub-first review

- Inspected GitHub snapshots for `dagster-io/dagster` (Apache-2.0),
  `HumanSignal/label-studio` (Apache-2.0), `doccano/doccano` (MIT) and
  `argilla-io/argilla` (Apache-2.0).
- Recorded queries, stars/update dates/licenses, adopted and rejected patterns
  in `reports/v11_day05_github_reference.md` before UI edits.
- Adopted validation artifacts separate from frozen sources, task-focused
  review, controlled labels, explicit human response versus suggestions, local
  persistence and standardized JSON export.
- Rejected accounts, Cloud/Starter services, collaboration, ML backends,
  online learning, AI feedback/semantic search, automatic provisional-label
  prefill and automatic human-gold promotion.
- Third-party code/assets copied: **none**. Paid APIs/services/data: **0**.
- No LLM call, annotation model, external storage or background job was added.

### 已完成

- Added the third URL-addressable Evidence mode:
  - `#/evidence` remains the excerpt browser;
  - `#/evidence?mode=matrix` remains the quality matrix;
  - `#/evidence?mode=review&task=DOCUMENT%7CFIELD` opens the manual draft.
- Built the blank-start manual-review form with:
  - explicit reviewer identity;
  - document/field task selection across all 80 tasks;
  - schema-controlled per-field label enums;
  - reviewer confidence, rationale and optional notes;
  - explicit abstention mode restricted to `unclear`/`not_mentioned` plus a
    required reason;
  - document-scoped evidence selection from the frozen 77-excerpt catalog,
    requiring 1–3 excerpts for a specific label and allowing 0–3 for
    abstention;
  - a 3-excerpt selector cap with immediate feedback.
- Added auto-save to the namespaced browser-local storage key
  `documentSignalLab.manualReview.v1` with reload restoration and a warning
  fallback when storage is unavailable.
- Added `schemas/manual_review_export.schema.json` (`manual-review-export-v1`)
  enforcing controlled labels, field-specific values, evidence requirements,
  abstention requirements, reviewer identity, provenance hashes, no direct
  trade instruction and human-review consistency.
- Added validation and truthful JSON export:
  - incomplete exports are blocked with an itemized error summary;
  - valid draft exports contain `review_status=draft`,
    `human_reviewed=false` and null review timestamp;
  - valid human-reviewed exports require the explicit independent-review flag
    and contain a review timestamp;
  - abstention exports preserve the reason and empty evidence set.
- Added a separate `Mark human reviewed` action. Without the explicit
  independent-review confirmation it is blocked, validation alone leaves the
  draft unmarked, and any later edit resets human-reviewed status/timestamp.
- Added a Review Context inspector showing source provenance, draft state,
  reviewer identity, selected evidence, review rules and boundaries. Frozen
  baseline/provisional labels are not prefilled into the form.
- Added Day 5 contract/browser tests without modifying frozen v1.0 sources,
  baseline/reference, signals, overlay or backtest artifacts.

### 验证结果

- `python scripts/build_research_page_data.py`: passed.
- `python -m pytest -q`: **127 tests passed**.
- `python scripts/qa_product_shell.py`: passed.
- Browser checks cover **1440, 1024, 768, 390, 375 and 812×375**.
- Controlled market-stance and inflation-focus label option sets switch
  correctly by field; abstention exposes only `unclear`/`not_mentioned`.
- Evidence selection permits 3 excerpts and rejects a 4th; deleting two leaves
  1 selected excerpt.
- Invalid export is blocked with reviewer/label/rationale/evidence errors.
- Reviewer, label, confidence, rationale, evidence and declaration survive a
  full page reload from localStorage.
- Marking without independent confirmation is blocked; validation alone leaves
  human count at **0**; the explicit Mark action changes it to **1**.
- Playwright downloads three JSON artifacts:
  - human-reviewed export;
  - post-edit draft export after human status reset;
  - zero-evidence abstention draft export.
- All three downloads pass Draft 2020-12 JSON Schema validation; the edited
  human-reviewed draft exports as `draft` with `reviewed_at_utc=null`.
- Page horizontal overflow: **0**; browser/console errors: **0**.
- Minimum review control/evidence label height: **44px** at every viewport.
- Documents, Evidence, Matrix and Review screenshots are non-blank and match
  all six viewport sizes.
- Existing Day 1–4 routes, Day 2 document library, Day 3 evidence browser,
  Day 4 quality matrix, clipboard and reduced-motion checks still pass.

### 未完成风险

- Local drafts are not global human gold, not multi-user review evidence and
  not an audited independent annotation study. Reviewer identity is
  self-declared.
- No authentication, approval role, backend, collaboration, merge, conflict
  resolution or central audit-log service is present.
- The independent-review flag is an attestation, not proof of independence.
- JSON Schema validates structure and controlled values, not rationale quality.
- QA is automated DOM/data/interaction/geometry/schema/screenshot verification,
  not a claimed human visual-design review or real analyst annotation study.
- Timeline, overlay studio, interactive backtest, attribution, lineage, command
  search and presentation mode remain Days 6–14.

### 下一工作日唯一动作

On the next approved working day, execute v1.1 Day 6 only: after recording a
new GitHub-first reference review, build the 23-month point-in-time signal
timeline with cutoff, 120-day staleness, candidate documents, five aggregated
fields, support and disagreement details. Re-derive every row and visibly
distinguish stale and low-support months. Do not add overlay editing or Day 7
features.

