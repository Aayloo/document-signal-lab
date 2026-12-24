# v1.1 Day 4 GitHub reference review

**Date:** 2026-12-24  
**Scope:** 16×5 signal-quality comparison matrix only

## Search performed before implementation

GitHub public repository searches:

1. `quant research model comparison dashboard stars:>500`
2. `data validation report comparison matrix stars:>500`
3. `model evaluation comparison dashboard stars:>500`
4. `confusion matrix interactive dashboard stars:>100`

The four star-filtered searches returned no result, so the relevant active
projects were checked directly through GitHub repository metadata and READMEs.

## Repository snapshots

| Repository | Stars | Last update snapshot | License | Observation |
| --- | ---: | --- | --- | --- |
| [microsoft/qlib](https://github.com/microsoft/qlib) | 51,379 | 2026-12-24 | MIT | Quant research platform with Point-in-Time data and graphical analysis reports; README documents signal/model analysis views |
| [QuantConnect/Lean](https://github.com/QuantConnect/Lean) | 23,151 | 2026-12-24 | Apache-2.0 | Mature algorithmic-trading engine and research/backtest ecosystem; used only to reject engine scope creep |
| [evidentlyai/evidently](https://github.com/evidentlyai/evidently) | 8,173 | 2026-12-23 | Apache-2.0 | Interactive evaluation Reports, Test Suites with pass/fail conditions, comparison and monitoring views |
| [fivetran/great_expectations](https://github.com/fivetran/great_expectations) | 12,008 | 2026-12-23 | Apache-2.0 | Validation results documentation that turns expectations and discrepancies into shareable review artifacts |

## Adopted patterns

- **Qlib analysis views:** organize evaluation around explicit research domains
  rather than one mixed report. The matrix uses documents as rows and the five
  controlled signal fields as columns so reconciliation can be checked in one
  bounded surface.
- **Evidently comparison and test-suite language:** show side-by-side baseline
  and provisional-reference values, make pass/agree versus differ explicit in
  text, and keep confidence/error categories visible. Color is supplementary,
  never the only state signal.
- **Evidently report-to-detail flow:** summary counts lead into inspectable
  result cells. A selected cell opens both sides' labels, confidence,
  rationales and evidence while leaving the matrix in place.
- **Great Expectations validation documentation:** preserve exact observed
  values and discrepancies for review rather than collapsing them into a score.
  The matrix reconciles 80 cells and links each differing cell to evidence.
- **Existing product direction:** retain the light institutional workbench,
  dense labelled controls, URL/deep-link state, responsive layout, keyboard
  selection and 44px targets from Days 1–3.

## Rejected patterns

- Qlib model training, online serving, factor mining, return forecasting and
  production workflows: Day 4 compares frozen extraction records; it does not
  run another model or change the research pipeline.
- Evidently Cloud monitoring, alerting, user management, LLM judges and a
  sprawling chart dashboard: no paid service, account, alerting or unrelated
  evaluation surface is needed.
- Great Expectations DSL/editor and pipeline integration: the 80 comparison
  artifacts already exist; Day 4 is read-only inspection.
- Lean engine, broker connectivity, production execution or strategy authoring:
  outside the approved product boundary.
- A heatmap whose red/green color is the only indicator. Every cell carries an
  agreement icon, text state and confidence summary; narrow screens use
  labelled cards/stacked blocks instead of a page-width matrix.
- Copying third-party code, icons, assets, branding or screenshots.

## Cost and license gate

- Paid services/APIs used: **none**.
- Paid market data used: **none**.
- Third-party code/assets copied: **none**.
- Inspected licenses are MIT or Apache-2.0; all remain concept references only.
- Implementation uses the existing MIT project's original HTML/CSS/JavaScript.
