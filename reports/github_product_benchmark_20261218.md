# GitHub product benchmark and current-UI audit

**Review date:** 2026-12-18  
**Purpose:** decide how to turn Document Signal Lab from a report page into a
usable investment-research product before implementing UI changes.

## Scope and method

This is a pre-implementation review. No product UI was changed, no paid service
or API was used, and no code was copied from a reference repository.

GitHub public API searches covered:

1. investment research platform dashboard;
2. portfolio analytics dashboard finance;
3. financial document intelligence reports;
4. macroeconomic research dashboard finance.

The shortlist was then checked through repository metadata, README structure,
license and linked public demo pages. Stars and dates are a snapshot at review
time.

## Benchmark set

| Repository | Snapshot | License | Product role | Useful UI/product pattern |
| --- | --- | --- | --- | --- |
| [openbq-org/OpenBB](https://github.com/openbq-org/OpenBB) | 76,430 stars; active 2026-12-18 | GitHub reports NOASSERTION | Open data and workspace platform | Product/solution navigation, role-based dashboards, governance, entitlement and audit trail as first-class capabilities |
| [Fincept-Corporation/FinceptTerminal](https://github.com/Fincept-Corporation/FinceptTerminal) | 34,840 stars; active 2026-12-18 | AGPL-3.0 | Dense finance terminal | Task-led modules such as read filings, research, backtest, risk and final report; sources named in output |
| [husainm97/quant-lab-alpha](https://github.com/husainm97/quant-lab-alpha) | 42 stars; updated 2026-12-06 | MIT | Portfolio analytics desktop suite | Separate tools for factor regressions, optimiser, risk report, correlation and simulations; assumptions/limitations shown alongside results |
| [Jebel-Quant/jquantstats](https://github.com/Jebel-Quant/jquantstats) | 50 stars; updated 2026-11-10 | MIT | Quantitative portfolio analytics/reporting | Modular chart gallery with lead/lag, execution delay, cost impact, rolling Sharpe, heatmap, correlation and drawdown periods |
| [HarryDulaney/pfolie](https://github.com/HarryDulaney/pfolie) | 20 stars; marked low-bandwidth by maintainer | GitHub reports NOASSERTION | Investment/crypto portfolio dashboard | Visual analytics and asset tracking; current maintenance is a warning against depending on it |
| [danielpodrazka/dagster-document-intelligence](https://github.com/danielpodrazka/dagster-document-intelligence) | 3 stars; updated 2026-07-01 | MIT | Document intelligence with an audit dashboard | Two-track deterministic/AI validation, structured fields, PII policy, storage artifacts and visible audit workflow |
| [aatmaj28/FinRAG](https://github.com/aatmaj28/FinRAG) | 5 stars; updated 2026-10-26 | No license in API | Financial-report Q&A | Shows the common chat-first/RAG pattern; useful mainly as a boundary to avoid for this project |
| [sinhaarya04/PersonalTerminal](https://github.com/sinhaarya04/PersonalTerminal) | 2 stars; updated 2026-11-02 | No license file; README badge claims AGPL-3.0 | React market-terminal clone | Terminal module density, but public demo is a sign-in gate and licensing is inconsistent; use only as a layout anti/possibility reference |

The 42-star `quant-lab-alpha` result and 1-star live site linked from
`torenCodes/invest-lab` show that low-star projects can still contain useful
interaction ideas, but they are not sufficient evidence of product maturity.

## Live-page observations

The linked public pages were loaded at a 1440px desktop viewport:

- OpenBB: product page with workspaces for research and analysis, portfolio
  analytics, risk monitoring and client reporting; emphasis on lineage,
  entitlement and audit trail.
- Fincept Terminal: workflow language moves from first look to report, but the
  public page puts pricing and promotion early and much of the full application
  is paid.
- jQuantStats: a real chart gallery with reusable analytics modules and
  reproducible report examples.
- PersonalTerminal: public URL presents a sign-in form rather than the product.
- The Invest Lab: freshness timestamps, categorized screens, scores and a
  methodology/track-record section make the state of each result immediately
  legible.

The GitHub metadata indicates OpenBB and Fincept have much stronger adoption and
maintenance than the small long-tail tools. Their visual language is valuable;
their code must not be copied without checking incompatible licenses.

## Patterns to adopt

### 1. Product shell before narrative

Adopt the OpenBB/Fincept workspace model:

- fixed application header;
- explicit workspace navigation;
- data snapshot and status visible at all times;
- a compact main work area and a contextual right inspector;
- URL-addressable views and filter state.

The current single-page narrative should become one Overview view, not the
entire product.

### 2. Operational evidence browsing

Adopt the document-intelligence and jQuantStats pattern:

- browse documents, excerpts, fields and signals as first-class objects;
- search/filter/sort with visible result counts;
- select a row and inspect its quote, locator, hash, availability and usage;
- preserve an explicit empty/error/loading state;
- show validation and provenance alongside each result.

### 3. Task-oriented investment modules

Adopt the Quant Lab and Fincept idea of separate, named tasks:

- Documents;
- Evidence & Review;
- Signals;
- Overlay;
- Backtest & Attribution;
- Audit / Research Log.

Each module should answer one job, not mix marketing copy with the workflow.

### 4. Decision-state legibility

Adopt The Invest Lab's freshness/status discipline without copying its stock
screening claims:

- show last-updated time;
- mark provisional/non-human evidence;
- show when a field is abstained;
- show when a mapping is no-overlay;
- keep limitations visible inside the workspace.

## Patterns to reject

- FinRAG-style chat as the primary interface.
- Copying AGPL code from Fincept or the licensing-unclear PersonalTerminal.
- Copying OpenBB branding, screenshots, assets or implementation.
- Marketing-first SaaS pages as a substitute for a working product.
- Large decorative narrative sections that hide evidence tables and controls.
- Personalized trading conclusions or recommendation language.

## Audit of the current Document Signal Lab page

### Strengths

- clear evidence-chain story;
- honest and prominent negative result;
- responsive layout and no horizontal overflow;
- accessible labels, focus states, reduced motion and table fallback;
- data generated from versioned artifacts;
- fast and offline-capable because it has no external dependencies.

### Material gaps

1. **It is a report, not a workspace.** One long scroll has no persistent
   application structure or independent task views.
2. **Evidence is summarized, not inspectable.** Users cannot search the 16
   documents, 77 excerpts or 80 field labels directly in the main page.
3. **Too little interaction.** The only significant interaction is choosing an
   overlay month.
4. **No task completion.** There is no annotation/adjudication workflow,
   comparison filter, saved view or export.
5. **Weak product information density.** Oversized hero typography, large gaps
   and repeated equal cards make it feel like a campaign page or student report.
6. **No URL/state model.** Users cannot return to a table/filter/detail state.
7. **No command/search affordance.** Finding a field or source requires manual
   scrolling.
8. **Presentation and operating modes are mixed.** It tries to be a story,
   chart report and audit tool in one, and does none of the latter two as a
   product.

## Redesign target

Use an original, light-first institutional workbench:

```text
Global header: product | global search | snapshot date | evidence status
Left rail: Overview / Documents / Evidence+Review / Signals / Overlay /
            Backtest+Attribution / Audit
Main: focused table, matrix, chart or decision canvas
Right inspector: selected object, evidence, provenance, controls
```

This is a product shell inspired by observed patterns, not a visual clone.

## Licensing and cost gate

- No paid API, data feed or SaaS dependency is needed for the redesign.
- No code will be copied from AGPL or unclear-license references.
- MIT/Apache dependencies may be used only if they materially improve the
  product; original CSS/components are preferred.
- Every workday must record its GitHub search and adopt/reject decision before
  implementation.

## Review decision

The current v1 page should remain the historical presentation reference. v1.1
will replace its top-level shape with a product workspace, not add more
decoration.

