# v1.1 Day 1 product shell

**Date:** 2026-12-21  
**Milestone:** 1 / 15  
**Default page:** `site/index.html`  
**Historical report:** `site/legacy-v1.html`

## GitHub-first design decision

The mandatory review is recorded in
`reports/v11_day01_github_reference.md`. It inspected MIT, AGPL and
license-unclear finance applications before implementation.

Adopted structural ideas:

- persistent product shell from mature finance applications;
- OpenBB-style workspace/status vocabulary;
- local-first, direct-route product shape;
- visible guardrails and audit context;
- no copied code, brand assets, or screenshots.

## Implemented

- Replaced the default presentation page with an application shell.
- Added seven URL-addressable workspaces.
- Added persistent left navigation with counts and active state.
- Added a right-side context inspector.
- Added desktop, tablet and mobile layouts.
- Added mobile off-canvas navigation with `inert` state, scrim, Escape close and
  route-change close.
- Preserved the v1.0 report as `site/legacy-v1.html`.
- Added honest scaffolds for Days 2–11 rather than fake controls.
- Kept the current frozen negative results visible in Overview and Evidence.
- Used original HTML/CSS/JS and a consistent original outline icon set.

## Verification

- Browser QA: 1440, 1024, 768, 390, 375 and 812×375.
- Seven nav links and seven views.
- Direct `#/documents` deep link passed.
- All seven route transitions passed.
- Mobile menu open, navigate and close passed.
- No overflow or browser errors.
- Minimum touch height: 44px.
- Screenshots were non-blank.

Machine-readable result:
`reports/v11_day01_product_shell_qa.json`.

## Boundary

Days 2–11 features remain explicitly scaffolded. This milestone changes the
product shape and navigation only; it does not invent new research results or
claim that full data tables are complete.

