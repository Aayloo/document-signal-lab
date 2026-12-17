# Five-minute English presentation

**Target duration:** 4:50–5:15  
**Audience:** multi-asset investment or Quantamental interview panel

## Opening

Document Signal Lab is a public-data paper research prototype. It asks one
deliberately narrow question: can public policy and macro documents help a
monthly multi-asset decision make a small TAA overlay better evidenced, faster,
or more consistent?

My conclusion is simple. The evidence process is auditable, but the portfolio
increment is very weak. This is not an alpha claim, not a live strategy, and
not a production RAG system.

## Why this version

I ignored employer data, paid reports, real positions and real PnL completely.
The project uses only 16 public documents from four official publishers: the
Federal Reserve, the ECB, the Bank of Canada and the Reserve Bank of Australia.

I also avoided building a chat interface. The scope is a short chain: freeze a
source, extract text with a locator, produce five controlled fields, aggregate
them at a point in time, create a bounded overlay, and pass it through a
deterministic backtest and attribution workflow.

## Evidence layer

Every source has a URL, publication date, timezone, conservative UTC availability
time, byte count and SHA-256. Fourteen sources are HTML and two are PDF. The PDFs
have text layers, so I used a parser and did not run OCR.

The text layer produced 1,922 blocks. HTML blocks keep a section path; PDF blocks
keep a page number. I selected 77 short candidate quotations, and every one can
be traced back to its exact source position.

The five fields are market stance, inflation focus, rate direction, risk
appetite and horizon. Each field has controlled labels and an explicit
abstention path.

## Point-in-time logic

The time ledger is intentionally conservative. If the publisher gives only a
date, I do not assume an unverified intraday release time. Availability is
recorded as the next local midnight, converted to UTC.

The monthly signal table applies a 17:00 Hong Kong cutoff and a 120-day maximum
document age. From January 2025 through November 2026, the table has 23 monthly
rows. Thirteen months meet the minimum evidence rule for an overlay.

## The honest failure

The deterministic phrase baseline was compared with a provisional agent-assisted
review of all 16 documents. Exact agreement was only 24 out of 80, or 30%.
Cohen's kappa was 0.21.

This must not be called human accuracy. The reference was not human gold and
was reviewed with visibility of the baseline. It is a diagnostic.

The most important diagnostic is uncomfortable: among the 25 high-confidence
reference judgments, only two agreed exactly with the baseline. The baseline was
too conservative. It abstained where the document language was clear.

Risk appetite looked like the strongest field at ten agreements out of sixteen,
but that message is misleading. Both sides mostly abstained. It does not show
directional skill.

## From signal to a bounded overlay

The signal-to-asset mapping was frozen before any market-result calculation.
Gross overlay is restricted to 3% to 5%. Each asset can change by at most 2%.
Deltas sum to zero. The portfolio remains long-only and unlevered.

Thirteen eligible months generated requests. Nine were active and four were
no-change. In one case, the scheduled gross overlay was reduced from 5% to 4%
because respecting the per-asset cap was more important than forcing the larger
overlay.

## Portfolio result

I did not copy the L1 backtest. I called the current L1 simulation, cost and
attribution functions. First I reproduced the full-sample L1 SAA metrics from
the existing `cairn-results-v4` artifact with zero differences.

The comparison window then contains 13 monthly returns, from October 2025 to
October 2026. Seven active overlay requests apply to the following month.
Both strategies use the same HKD market data and 10 basis points per unit of
one-way turnover.

Annualized return was 10.40% for static SAA and 10.48% for the overlay. That is
only plus 0.08 percentage points. Volatility rose from 7.93% to 7.97%. Sharpe
rose only from 1.2928 to 1.2947. Maximum drawdown was unchanged at minus 3.71%.
Average turnover rose from 1.15% to 1.45%, and cost increased.

Both return-attribution bridges reconcile exactly to compounded return. The
main interpretation is not a positive return difference. It is that the overlay
added complexity and cost for an economically negligible result.

## What this proves

It makes one decision more auditable. Anyone can trace a weight change back to a
source, a text locator, a release time, a field label, a frozen mapping and a
costed return.

It does not prove extraction accuracy, a better tactical model, statistical
significance, live PnL or good performance. The sample is short, the reference
is provisional and the mapping is judgment-based. The LLM interface is disabled
by default and no real model call was made.

## Closing decision

My recommendation is to keep the project as a public research prototype and
maintain it under research review. The next step is independent human
annotation, then a longer rolling sample. If the increment remains weak after
that, I would accept the negative result rather than tune the mapping until it
looks good.

The value of this project is the discipline around the conclusion: evidence,
time, failure, constraints, costs and attribution remain visible together.

