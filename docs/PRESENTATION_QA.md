# Presentation Q&A

## 1. Why only 16 documents?

The goal is a verifiable chain, not corpus scale. Sixteen documents are enough to
test source freezing, locator quality, time logic and a bounded overlay. The
small sample is explicitly a limitation.

## 2. Why call the reference "provisional"?

It was produced with agent assistance and baseline visibility. Treating it as
human gold would inflate claims. It is useful for exposing failure modes, not
for reporting accuracy.

## 3. Why is your baseline so poor?

It deliberately uses a small frozen phrase table and short excerpts. The result
shows that simple keyword mapping over sparse excerpts misses document context.
Changing the rule table after seeing the reference would contaminate the
comparison.

## 4. Why use gold and commodities for inflation?

They are liquid public proxies in the existing L1 universe. They are not a claim
of perfect inflation hedging. The better instrument would be inflation-linked
bonds in a future version.

## 5. Why does the overlay change IEF by 2% in January 2026?

The raw mapping plus risk-off/easing vectors leaves duration as the only
strongly positive asset. Hitting the 2% cap makes a 5% gross overlay infeasible,
so the system reduces gross exposure to 4% rather than violate the cap.

## 6. Is an 0.08 percentage-point return difference meaningful?

No. It is economically weak, comes from seven active decisions and is not
statistically tested. The correct conclusion is research observation, not
deployment.

## 7. Did the LLM improve anything?

There are zero real model calls. The code only establishes a disabled,
schema-constrained interface and mock tests. No LLM-quality claim is allowed.

## 8. What would falsify the project?

Independent human labels would fail to improve extraction agreement; longer
rolling samples would fail to reproduce a meaningful portfolio increment; or
the overlay would remain inferior after realistic costs and constraints.

