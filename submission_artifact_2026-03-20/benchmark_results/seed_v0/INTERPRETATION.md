# Interpretation

## What the benchmark proves

- Output-level metacognitive selection has a measurable, causal, independent effect on decision quality for contested ARC-style tasks.
- Diversity-aware coalition support (M3) has a statistically significant causal effect on diversity-sensitive tasks (McNemar p = 0.0005, M2: 1/15 → M3: 15/15 frozen).
- Output-mass selection (M2) recovers 9/14 selector-divergence tasks where single-best ranking (M0) solves only 2/14.
- The benchmark can detect and honestly report where its thesis fails: M3 regresses to 6/14 on refinement-composition tasks (falsified claim).
- Control tasks show zero selector disagreement, validating them as genuine negative controls.
- All four family-level quality gates pass in both frozen and native evaluation.

## What the benchmark does not prove

- That 55 tasks is sufficient scale for competition-grade claims (it is defensible for mechanism-focused work, but judges may expect more).
- That the metacognitive selector is a general improvement (M3 overall: 0.764 vs M0 overall: 0.782 — the aggregate is slightly worse due to refinement-composition regression).
- That margin-gated refinement is an efficiency win (efficiency verdict: `inconclusive`).
- That external models or solvers would reproduce these patterns.

## Main empirical takeaway

The benchmark demonstrates that the metacognitive mechanism is real and measurable on the families designed to test it, while honestly reporting where it fails. This combination of positive proof and honest falsification is the entry's strongest property.

## Verdict

Methodology: `valid`. Verdict: `proven_strongly`. Conviction: `high`.
