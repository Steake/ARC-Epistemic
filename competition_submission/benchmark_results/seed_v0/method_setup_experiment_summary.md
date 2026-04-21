# Method Setup Experiment Summary

- Primary dataset: `v2_pilot`
- Selector-divergence quality valid: `False`
- Diversity quality valid: `False`
- Verdict: `methodologically_inconclusive` (methodologically_inconclusive)

| Method | Frozen solve rate | Native solve rate |
| --- | --- | --- |
| M0 | 0.375 | 0.375 |
| M1 | 0.375 | 0.375 |
| M2 | 0.375 | 0.375 |
| M3 | 0.25 | 0.375 |
| M4 | 0.375 | 0.375 |
| R_anchor | 0.375 | 0.375 |

## Hostile Audit Quick View

| Experiment | Contrast | Estimate | 95% CI | Only A | Only B | Both | Neither | McNemar p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| frozen | overall M2-M0 | +0.000 | [+0.000, +0.000] | 0 | 0 | 3 | 5 | — |
| native | overall M2-M0 | +0.000 | [+0.000, +0.000] | 0 | 0 | 3 | 5 | — |
| frozen | selector_divergence M2-M0 | +0.000 | [+0.000, +0.000] | 0 | 0 | 1 | 2 | — |
| native | selector_divergence M2-M0 | +0.000 | [+0.000, +0.000] | 0 | 0 | 1 | 2 | — |
| frozen | diversity_sensitive M3-M2 | +0.000 | [+0.000, +0.000] | 0 | 0 | 0 | 0 | — |
| native | diversity_sensitive M3-M2 | +0.000 | [+0.000, +0.000] | 0 | 0 | 0 | 0 | — |
| frozen | overall M4-R_anchor | +0.000 | [+0.000, +0.000] | 0 | 0 | 3 | 5 | — |
| native | overall M4-R_anchor | +0.000 | [+0.000, +0.000] | 0 | 0 | 3 | 5 | — |

## Key Efficiency Deltas (M4 vs R_anchor)

| Experiment | Metric | Mean A | Mean B | Estimate | 95% CI |
| --- | --- | --- | --- | --- | --- |
| frozen | scored_hypotheses | 38.375 | 23.375 | -15.000 | [-21.750, -8.250] |
| frozen | refined_hypotheses | 31.500 | 16.500 | -15.000 | [-21.750, -8.250] |
| frozen | runtime_ms | 7.865 | 5.752 | -2.113 | [-3.109, -1.073] |
| native | scored_hypotheses | 38.375 | 23.375 | -15.000 | [-21.750, -8.250] |
| native | refined_hypotheses | 31.500 | 16.500 | -15.000 | [-21.750, -8.250] |
| native | runtime_ms | 9.114 | 7.426 | -1.688 | [-3.119, -0.338] |
