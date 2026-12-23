# Document Signal Lab v1.1 productization plan

**Status:** approved 2026-12-21; Day 3 complete
**Progress:** 3 / 15
**Starting point:** completed v1.0 research prototype  
**Constraint:** every implementation day begins with a GitHub reference review
before touching product UI code.

## Product goal

Turn the current long-scroll report into a focused investment-research product
for one job:

> Find a source, inspect its evidence, review the field, understand the monthly
> signal, inspect the bounded overlay and verify the portfolio result without
> leaving one auditable workspace.

This remains a local/public-data research prototype. It is not a multi-tenant
SaaS, live trading product or financial advice.

## Day-zero gate

The 2026-12-18 audit found that v1.0 is a presentation page rather than an
operational product. The plan was approved on 2026-12-21. Before work, it had
required:

1. this plan is approved;
2. the product shell below is accepted;
3. daily work continues only inside the approved 15-day scope.

## Mandatory GitHub check at the start of every workday

Each run must leave a short reference note containing:

- 1–2 search queries;
- 2–5 repositories or live demos inspected;
- stars/update/license snapshot;
- one visual or interaction pattern adopted;
- one pattern rejected;
- confirmation that no incompatible code or assets are copied;
- estimated cost, normally zero.

Implementation begins only after this review is recorded.

## Product information architecture

Top-level workspaces:

1. **Overview** — current decision, health, key metrics and unresolved risks.
2. **Documents** — 16-source library, filters and source inspector.
3. **Evidence & Review** — 77 excerpts, 80 field comparisons and adjudication.
4. **Signals** — 23-month point-in-time table and evidence windows.
5. **Overlay** — nine active requests, zero-sum deltas and hard constraints.
6. **Backtest & Attribution** — costed performance, monthly detail and bridges.
7. **Audit / Research Log** — lineage, hashes, assumptions and v1.0 failure log.

Common shell:

- global search across documents, tickers, labels and artifact IDs;
- snapshot date and `provisional, non-human` status in the header;
- left workspace navigation;
- URL-addressable workspace, filter and selected object;
- right inspector for evidence and provenance;
- compact keyboard/focus behavior;
- loading, empty and validation-error states.

## Fifteen working-day sequence

### Day 1 — Product shell and route contract

**GitHub reference focus:** OpenBB workspace navigation and governance surfaces.  
**Build:** original application shell with seven workspace routes, current
snapshot/status header, left navigation, responsive bottom tab behavior and
placeholder views.  
**Acceptance:** direct URLs work; keyboard navigation and active state work;
desktop and 375px layouts pass; no research content is removed.

### Day 2 — Document library

**Reference focus:** OpenBB/Fincept data tables and filters.  
**Build:** searchable, sortable document library showing publisher, date,
availability, format, text route, block count and status; row selection opens a
source inspector.  
**Acceptance:** all 16 documents visible; filters and URL state work; source
metadata matches manifest; empty state works.

### Day 3 — Evidence explorer

**Reference focus:** Dagster document-intelligence audit dashboard; FinRAG is
used as an anti-reference.  
**Build:** searchable 77-excerpt browser with document, field, date, confidence
and locator details; quote and source inspector; no chat.  
**Acceptance:** every excerpt traces to its block and document; filters combine;
keyboard selection and copy-link work.

### Day 4 — Signal quality matrix

**Reference focus:** Quant Lab domain tabs and comparison panels.  
**Build:** 16×5 matrix comparing deterministic baseline and provisional review;
text plus icon state, agreement filters, confidence and error categories.  
**Acceptance:** 24 exact agreements reconcile; non-human reference warning is
persistent; clicking a cell opens both evidence sets.

### Day 5 — Manual review workspace

**Reference focus:** Dagster two-track validation and review artifacts.  
**Build:** draft annotation editor with reviewer identity, controlled labels,
evidence selection, abstention, validation and JSON export; never marks a
provisional record as human gold automatically.  
**Acceptance:** edits persist locally, export validates, and an explicit
independent-review flag is required before labeling a record human reviewed.

### Day 6 — Point-in-time signal timeline

**Reference focus:** The Invest Lab freshness/status patterns.  
**Build:** 23-month timeline with document count, max age, cutoff, candidate
documents, five aggregated fields and support/disagreement details.  
**Acceptance:** cutoff and 120-day rules re-derive every row; stale and
low-support months are visibly distinct.

### Day 7 — Overlay studio

**Reference focus:** OpenBB portfolio analytics and Quant Lab assumption panels.  
**Build:** month selector for nine active and four no-change requests, baseline
and resulting weights, zero-sum deltas, gross overlay and per-asset cap checks.  
**Acceptance:** every active request remains 3%–5%; invalid states are visible;
users can inspect field-to-asset contributions without editing frozen results.

### Day 8 — Backtest lab

**Reference focus:** jQuantStats chart gallery and Quant Lab risk report.  
**Build:** interactive cumulative NAV chart with series toggles, hover/focus
values, monthly return table, metric comparison and explicit 13-month/7-active
sample warning.  
**Acceptance:** values match `backtest_integration_v1.json`; chart is usable by
keyboard and has table fallback; desktop and mobile layouts pass.

### Day 9 — Cost, turnover and attribution

**Reference focus:** jQuantStats turnover/cost/tilt attribution modules.  
**Build:** cost and turnover bridge, annual and monthly views, contribution-group
comparison and attribution identity status.  
**Acceptance:** both strategies reconcile exactly; costs and contributions
reconcile; no visual suggests significant alpha.

### Day 10 — End-to-end evidence lineage

**Reference focus:** OpenBB data lineage and Dagster artifact flow.  
**Build:** selectable lineage from source -> excerpt -> field -> monthly signal
-> overlay request -> backtest contribution, with hashes and availability.  
**Acceptance:** a user can traverse one complete active decision and one
no-change decision; every node opens its inspector.

### Day 11 — Research decision log

**GitHub reference required:** search open-source decision logs/research
workbenches before implementation.  
**Build:** structured hypothesis, mapping version, failure cases, invalidation
conditions and change history; no free-form chat.  
**Acceptance:** v1.0 negative findings and v1.1 assumptions are immutable and
visible; status is unambiguous.

### Day 12 — Workflow usability

**Reference focus:** search financial-terminal command palette, saved filters,
keyboard navigation and state restoration.  
**Build:** global search, command palette, saved filters, URL restoration,
empty/error/loading states and recent views.  
**Acceptance:** user can move from dashboard to a cited excerpt and back without
losing workspace state; keyboard and pointer paths both work.

### Day 13 — Visual product polish

**Reference focus:** refresh GitHub screenshots for professional financial
workbench patterns; use only original assets/code.  
**Build:** compact typography, consistent Lucide-style SVG icon usage, status
tokens, table density, inspector spacing, motion and responsive refinement.  
**Acceptance:** screenshot review at 1440, 1024, 768, 390 and 375; no
horizontal overflow; contrast, focus and reduced motion pass.

### Day 14 — Presentation and export mode

**Reference focus:** jQuantStats hosted report pattern and terminal research
brief/report workflows.  
**Build:** `Work` and `Present` modes, guided three-minute path, printable
decision brief, JSON/Markdown export and stable share links.  
**Acceptance:** present mode tells the same evidence story without mixing in
editing controls; export includes source hashes and limitations.

### Day 15 — Final product QA and release

**GitHub reference focus:** accessibility, browser E2E and performance practices
from active finance dashboards.  
**Build:** final E2E, accessibility, performance, license/provenance and
secret/private-data audit; update training-platform entry and README.  
**Acceptance:** tests pass, all viewports pass, no paid dependency is required,
no AGPL/unclear-license code is copied, and the final public artifact is
explicitly labeled a research prototype.

## Estimated effort

- 15 workdays;
- 2.5–3.5 hours per day;
- approximately 45 total hours;
- no paid API, market-data subscription or design tool required.

## Stop rules

- Stop if a day's GitHub review finds no supported interaction that fits the
  product job.
- Stop before copying any code/assets from AGPL or unclear-license repositories.
- Do not add a general chatbot, recommendation engine or live trading actions.
- Do not change frozen research results to improve the interface story.
- Do not reactivate the workday automation until this plan is approved.

