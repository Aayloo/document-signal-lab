# Research page override

This file overrides the generated Master for `site/index.html`.

## Verified directions

The UI/UX search returned:

- **Analytics Dashboard** and **Data-Dense Dashboard** for the product pattern;
- **Editorial Grid / Magazine** as a light-capable style for a long-form
  research artifact;
- **Line Chart** for two time series, with solid/dashed lines, direct labels and
  a visible table fallback.

The automatically generated Dark Mode / Enterprise Gateway master is not a fit
for a daytime investment-office presentation. This page uses a light editorial
analytics direction.

## Page direction

- Audience: investment committee and interview panel.
- Intent: explain one evidence-to-allocation decision, not sell a platform.
- Tone: candid, audit-oriented, legible under projection.
- Default mode: light only.
- Density: standard-to-dense, with generous section spacing.
- Motion: a short entrance transition only; no hidden-by-default scroll content.
- No chat box, AI-agent branding, map, carousel or decorative dashboard chrome.

## Visual tokens

- Paper: `#F5F1E8`
- Surface: `#FFFCF5`
- Ink: `#17251F`
- Secondary copy: `#53645D`
- Cobalt: `#245D78`
- Evidence green: `#1F735C`
- Attention amber: `#9B5B19`
- Warning red: `#A13D38`
- Rule: `#CDD8D1`
- Heading serif: Georgia / Times-style local serif
- Body: Aptos / Segoe UI / system sans
- Data: Cascadia Mono / Consolas

## Section order

1. Decision answer and five headline metrics.
2. Evidence-to-portfolio chain.
3. Baseline agreement and confidence caveat.
4. Frozen overlay requests with month selector.
5. Costed paper result and cumulative NAV chart.
6. Attribution, turnover and cost.
7. Limitations and explicit non-claims.
8. Short presentation narrative.

## Accessibility

- One `h1`; semantic section headings and anchor navigation.
- 44px minimum control targets.
- Visible focus rings.
- Text labels carry every value; color is supplementary.
- SVG chart has a visible data-table fallback.
- `prefers-reduced-motion` removes all non-essential transitions.
- Desktop, tablet and mobile layouts must have no horizontal overflow.

