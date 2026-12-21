# Day 14 static research page and visual QA

**Date:** 2026-12-16  
**Page:** `site/legacy-v1.html` (the original `site/index.html` at Day 14)
**Data bundle:** `site/data.js`

## Design direction

The UI/UX search identified Analytics / Data-Dense Dashboard, Editorial Grid and
Line Chart as relevant directions. The page uses a light, editorial analytics
style for a daytime investment presentation. The automatically generated dark
Enterprise Gateway master was overridden because it did not fit this artifact.

Design properties:

- paper/light presentation palette;
- Georgia-style research headings and system sans body;
- monospaced labels and numeric evidence;
- solid-versus-dashed chart lines plus direct labels;
- visible data table fallback;
- no chat, agent branding, decorative dashboard chrome or external libraries.

## Presentation flow

1. Investment conclusion: +0.08 percentage-point CAGR is economically weak.
2. Evidence-to-allocation chain from 16 documents to 9 active overlays.
3. Baseline agreement failure and confidence warning.
4. Interactive month selector for frozen overlay requests.
5. Cumulative NAV chart and cost/turnover result.
6. Attribution contribution comparison.
7. Six explicit limitations/non-claims.
8. Three-minute presentation narrative.

## Browser QA

Chromium rendered and verified:

| Viewport | Width | Overflow | Interactive content | Minimum touch target | Screenshot |
| --- | ---: | --- | --- | ---: | --- |
| Desktop | 1440 | None | Pass | 44px | Non-blank |
| Laptop | 1024 | None | Pass | 44px | Non-blank |
| Tablet | 768 | None | Pass | 44px | Non-blank |
| Mobile large | 390 | None | Pass | 44px | Non-blank |
| Mobile small | 375 | None | Pass | 44px | Non-blank |
| Mobile landscape | 812 × 375 | None | Pass | 44px | Non-blank |

Automated checks also verified:

- zero browser console/page errors;
- one `h1`, nine semantic page sections and valid in-page anchors;
- nine month buttons, 13 table rows, two NAV paths and four attribution rows;
- January overlay interaction updates the detail panel with IEF +2.00%;
- `prefers-reduced-motion` is supported;
- no external script/CDN dependency;
- no emoji used as structural icons;
- visible focus styles, skip link, ARIA labels and table fallback;
- primary, secondary and muted text contrast ratios are above 4.5:1.

Screenshots remain under ignored `tmp/qa/`. The current model cannot directly
review image inputs, so visual quality is supported by DOM/geometry, contrast,
interaction and non-blank screenshot checks rather than a claimed human visual
inspection.

