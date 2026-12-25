# Document Signal Lab

**Public documents -> auditable signals -> a small multi-asset TAA overlay**

Document Signal Lab is a narrow, reproducible research demo for testing whether
public policy and macro documents can improve one specific allocation decision:
whether a **3%-5% tactical overlay** should move toward or away from risk at a
monthly decision point.

The project is not a RAG product, a chat interface, or a claim that language
models can produce trading calls. A document can only produce a categorical
view with a source locator, an availability timestamp, and a human review state.
Portfolio weights are computed later by deterministic code.

## Current status

- **v1.0:** complete — 15 / 15 accepted milestones
- **v1.1 productization:** approved; **5 / 15** complete

Document Signal Lab is a public-data paper-research product prototype. It is not
a production trading system:

- a frozen set of 16 public documents from four official publishers;
- URLs, byte counts, SHA-256 values and local-only retention rules;
- conservative UTC availability timestamps for every document;
- a five-field document annotation schema;
- an evidence and availability-time ledger contract;
- a monthly signal-table contract;
- a human-label template;
- the interface to the existing `l1-multi-asset-shadow` engine;
- structure-preserving HTML/PDF extraction with section or page locators;
- a parser-coverage audit for all 16 documents;
- 77 short candidate-evidence excerpts with exact locators and hashes;
- 80 document-field baseline records with explicit abstention;
- two provisional 8-document, 40-field source-review batches;
- a combined 16-document, 80-field provisional reference;
- a pilot agreement/error evaluation with explicit non-human reference status;
- a full 80-comparison agreement/error evaluation;
- a 23-row availability-aware monthly signal table;
- a frozen signal-to-asset map and 13 eligible-month overlay requests;
- an L1-integrated 13-month, costed paper comparison;
- a presentation-ready, responsive static research page with automated browser
  QA;
- a disabled-by-default, schema-constrained LLM extractor contract with cache;
- contract tests, a project log and final release QA.

The two PDFs expose a text layer in the Day 2 probe, so they will use a PDF
parser rather than OCR. The five-field records include a deterministic machine
baseline and a provisional agent-assisted review, not independent human ground
truth. The full baseline/reference agreement is 24/80 and must not be called
accuracy. The overlay produced a negligible 0.08 percentage-point CAGR
difference over 13 months and seven active decisions while increasing volatility
and turnover. The public page makes those failures and limits visible. No
external model has been called. The comparison is simulated paper research, not
extraction-accuracy, live PnL or real-money evidence.

## Presentation assets

- [Research workspace](site/index.html)
- [v1.0 presentation report](site/legacy-v1.html)
- [3-minute Chinese narrative](docs/PRESENTATION_3_MIN_ZH.md)
- [10-minute Chinese narrative](docs/PRESENTATION_10_MIN_ZH.md)
- [5-minute English narrative](docs/PRESENTATION_5_MIN_EN.md)
- [Presentation Q&A](docs/PRESENTATION_QA.md)
- [Final release audit](reports/day15_final_release_audit.md)
- [v1.1 Day 1 product shell](reports/v11_day01_product_shell.md)
- [v1.1 Day 2 document library](reports/v11_day02_document_library.md)
- [v1.1 Day 3 evidence browser](reports/v11_day03_evidence_browser.md)
- [v1.1 Day 4 signal quality matrix](reports/v11_day04_signal_quality_matrix.md)
- [v1.1 Day 5 manual review workspace](reports/v11_day05_manual_review.md)

## Decision question

> Compared with the existing monthly SAA/TAA workflow, does a document-derived
> signal make one allocation decision **earlier** or **more consistent with the
> evidence**, after source latency, errors, costs, and implementation limits are
> counted?

The project reports speed and decision quality separately from return. A
positive backtest difference is not enough to claim a useful signal.

## Truth boundary

- Public documents and public market data only.
- No employer data, internal systems, internal field names, live positions, or
  employer PnL.
- Paper research only; not investment advice and not evidence of live trading.
- Raw third-party documents and prices are not redistributed by default.
- Sparse documents cannot support a statistically strong alpha claim.
- A negative or economically small result will remain visible.

## Evidence chain

```text
candidate source
    -> frozen document + SHA-256
    -> text layer / HTML / last-resort OCR
    -> five categorical fields + evidence locator
    -> human baseline + verification
    -> availability-aware monthly signal table
    -> deterministic 3%-5% TAA tilt
    -> L1 backtest, cost and attribution adapter
    -> decision-speed and decision-quality report
    -> one-page, auditable browser view
```

## Reused projects

| Existing project | Reused capability |
| --- | --- |
| `l1-multi-asset-shadow` / Cairn | Monthly return simulation, transaction costs, risk contributions, attribution reconciliation, artifact hashing, result contract |
| `insurance_multiasset_decision` | SAA/TAA, rebalance-band, IC-memo and policy-versus-current presentation |
| `manager_research_workbench` | Source audit, evidence-before-recommendation workflow, scorecards and due-diligence surfacing |
| `Quant_JD_金控与量化技术栈与项目映射_20261127.md` | Position fit: allocation process and investment communication precede AI-tool display |

See [PROJECT_PLAN.md](docs/PROJECT_PLAN.md) and
[INTEGRATION.md](docs/INTEGRATION.md).

## Repository map

```text
annotations/                 Provisional review batches and combined reference
configs/                     Project and L1 integration contracts
data_sources/                Frozen-source, extraction and evidence contracts
docs/                        Plan, integration design and source policy
logs/                        One accepted workday per log entry
schemas/                     Annotation and monthly-signal JSON Schemas
src/document_signal_lab/     Contracts, extraction, signals, overlay and L1 adapter
site/                        Product shell plus preserved v1.0 report
tests/                       Contracts, evidence, backtest, UI and release tests
```

## Reproduce the source freeze

```bash
python scripts/freeze_sources.py
python scripts/extract_text.py
python scripts/build_evidence_catalog.py
python scripts/build_rule_baseline.py
python scripts/finalize_annotation_batch.py
python scripts/combine_annotation_batches.py
python scripts/evaluate_baseline.py
python scripts/build_monthly_signals.py
python scripts/build_overlay_requests.py
python scripts/run_l1_overlay_backtest.py
python scripts/build_research_page_data.py
python scripts/qa_research_page.py
python scripts/qa_product_shell.py
python scripts/final_release_qa.py
python -m pytest -q
```

Raw downloaded documents stay under the gitignored `data/raw/` directory.
Extracted text and block-level locators stay under gitignored `data/processed/`.
The committed manifest contains metadata, hashes and a conservative availability
ledger, subject to each publisher's terms.

## Entry point

The existing interview training platform now includes:

```text
项目实战 → 03 · Document Signal Lab
```

The menu opens this project's local research workspace.

## v1.1 productization

The approved 15-working-day plan is active. Day 1 replaced the default
presentation page with a seven-workspace product shell. Day 2 made the
Documents workspace operational over all 16 frozen sources: search, combinable
filters, sortable columns, responsive cards, URL state, empty-state recovery
and a manifest-backed Source Inspector. Day 3 made the Evidence workspace a
read-only 77-excerpt browser with quote/locator search, combinable filters,
keyboard selection, URL deep links, copy-link and a document → excerpt → block
inspector. Day 4 added the 16×5 baseline/reference quality matrix with 24/80
exact-agreement reconciliation, state/error/confidence filters, text-plus-icon
states and a read-only inspector showing both evidence sets. The original v1.0
report remains available as `site/legacy-v1.html`. Day 5 added a local draft
manual-review form with reviewer identity, controlled labels, evidence
selection, abstention, validation, explicit human-review gate, local
persistence and schema-validated JSON export.

- [GitHub product benchmark and current-UI audit](reports/github_product_benchmark_20261218.md)
- [v1.1 15-working-day productization plan](docs/PRODUCT_V2_15D_PLAN.md)
- [Day 1 GitHub reference review](reports/v11_day01_github_reference.md)
- [Day 2 GitHub reference review](reports/v11_day02_github_reference.md)
- [Day 3 GitHub reference review](reports/v11_day03_github_reference.md)
- [Day 4 GitHub reference review](reports/v11_day04_github_reference.md)
- [Day 5 GitHub reference review](reports/v11_day05_github_reference.md)

