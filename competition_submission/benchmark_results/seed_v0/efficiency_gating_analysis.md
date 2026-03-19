# Efficiency Gating Analysis

## Compute Deltas

| Experiment | Metric | Mean A | Mean B | Estimate | 95% CI |
| --- | --- | --- | --- | --- | --- |
| frozen | scored_hypotheses | 31.473 | 22.200 | -9.273 | [-10.909, -7.745] |
| frozen | refined_hypotheses | 25.855 | 16.582 | -9.273 | [-10.909, -7.745] |
| frozen | refined_output_classes | 7.654 | 1.655 | -6.000 | [-6.346, -5.636] |
| frozen | runtime_ms | 3.648 | 2.862 | -0.785 | [-1.361, -0.054] |
| native | scored_hypotheses | 31.473 | 22.200 | -9.273 | [-10.909, -7.745] |
| native | refined_hypotheses | 25.855 | 16.582 | -9.273 | [-10.909, -7.745] |
| native | refined_output_classes | 0.000 | 1.655 | +1.655 | [+1.527, +1.782] |
| native | runtime_ms | 5.224 | 5.094 | -0.130 | [-0.509, +0.229] |

## Solve-Rate Paired Audit

| Experiment | Rate A | Rate B | Estimate | 95% CI | Only A | Only B | Both | Neither | McNemar p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| frozen | 0.782 | 0.673 | -0.109 | [-0.273, +0.054] | 13 | 7 | 30 | 5 | 0.263552 |
| native | 0.782 | 0.654 | -0.127 | [-0.273, +0.036] | 14 | 7 | 29 | 5 | 0.190430 |
