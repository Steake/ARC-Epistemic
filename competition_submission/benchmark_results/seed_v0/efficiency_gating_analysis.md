# Efficiency Gating Analysis

## Compute Deltas

| Experiment | Metric | Mean A | Mean B | Estimate | 95% CI |
| --- | --- | --- | --- | --- | --- |
| frozen | scored_hypotheses | 38.375 | 23.375 | -15.000 | [-21.750, -8.250] |
| frozen | refined_hypotheses | 31.500 | 16.500 | -15.000 | [-21.750, -8.250] |
| frozen | refined_output_classes | 7.500 | 1.625 | -5.875 | [-6.625, -5.125] |
| frozen | runtime_ms | 7.865 | 5.752 | -2.113 | [-3.109, -1.073] |
| native | scored_hypotheses | 38.375 | 23.375 | -15.000 | [-21.750, -8.250] |
| native | refined_hypotheses | 31.500 | 16.500 | -15.000 | [-21.750, -8.250] |
| native | refined_output_classes | 0.000 | 1.625 | +1.625 | [+1.250, +1.875] |
| native | runtime_ms | 9.114 | 7.426 | -1.688 | [-3.119, -0.338] |

## Solve-Rate Paired Audit

| Experiment | Rate A | Rate B | Estimate | 95% CI | Only A | Only B | Both | Neither | McNemar p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| frozen | 0.375 | 0.375 | +0.000 | [+0.000, +0.000] | 0 | 0 | 3 | 5 | — |
| native | 0.375 | 0.375 | +0.000 | [+0.000, +0.000] | 0 | 0 | 3 | 5 | — |
