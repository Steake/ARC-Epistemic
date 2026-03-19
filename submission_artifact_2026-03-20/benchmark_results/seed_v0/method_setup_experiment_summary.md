# Method Setup Experiment Summary

- Primary dataset: `all`
- Selector-divergence quality valid: `True`
- Diversity quality valid: `True`
- Verdict: `proven_strongly` (high)

| Method | Frozen solve rate | Native solve rate |
| --- | --- | --- |
| M0 | 0.7818 | 0.7818 |
| M1 | 0.7818 | 0.7818 |
| M2 | 0.6364 | 0.6364 |
| M3 | 0.7636 | 0.7455 |
| M4 | 0.6727 | 0.6545 |
| R_anchor | 0.7818 | 0.7818 |

## Hostile Audit Quick View

| Experiment | Contrast | Estimate | 95% CI | Only A | Only B | Both | Neither | McNemar p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| frozen | overall M2-M0 | -0.145 | [-0.309, +0.036] | 16 | 8 | 27 | 4 | 0.153042 |
| native | overall M2-M0 | -0.145 | [-0.309, +0.036] | 16 | 8 | 27 | 4 | 0.153042 |
| frozen | selector_divergence M2-M0 | +0.500 | [+0.143, +0.786] | 1 | 8 | 1 | 4 | 0.045500 |
| native | selector_divergence M2-M0 | +0.500 | [+0.143, +0.786] | 1 | 8 | 1 | 4 | 0.045500 |
| frozen | diversity_sensitive M3-M2 | +0.933 | [+0.800, +1.000] | 0 | 14 | 1 | 0 | 0.000512 |
| native | diversity_sensitive M3-M2 | +0.867 | [+0.667, +1.000] | 0 | 13 | 1 | 1 | 0.000874 |
| frozen | overall M4-R_anchor | -0.109 | [-0.273, +0.054] | 13 | 7 | 30 | 5 | 0.263552 |
| native | overall M4-R_anchor | -0.127 | [-0.273, +0.036] | 14 | 7 | 29 | 5 | 0.190430 |

## Key Efficiency Deltas (M4 vs R_anchor)

| Experiment | Metric | Mean A | Mean B | Estimate | 95% CI |
| --- | --- | --- | --- | --- | --- |
| frozen | scored_hypotheses | 31.473 | 22.200 | -9.273 | [-10.909, -7.745] |
| frozen | refined_hypotheses | 25.855 | 16.582 | -9.273 | [-10.909, -7.745] |
| frozen | runtime_ms | 3.648 | 2.862 | -0.785 | [-1.361, -0.054] |
| native | scored_hypotheses | 31.473 | 22.200 | -9.273 | [-10.909, -7.745] |
| native | refined_hypotheses | 25.855 | 16.582 | -9.273 | [-10.909, -7.745] |
| native | runtime_ms | 5.224 | 5.094 | -0.130 | [-0.509, +0.229] |
