# Output Selection Causal Analysis

## Hostile Audit Quick View

| Experiment | Family | Contrast | Estimate | 95% CI | Only A | Only B | Both | Neither | McNemar p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| frozen | overall | m2_vs_m0 | -0.145 | [-0.309, +0.036] | 16 | 8 | 27 | 4 | 0.153042 |
| native | overall | m2_vs_m0 | -0.145 | [-0.309, +0.036] | 16 | 8 | 27 | 4 | 0.153042 |
| frozen | selector_divergence | m2_vs_m0 | +0.500 | [+0.143, +0.786] | 1 | 8 | 1 | 4 | 0.045500 |
| native | selector_divergence | m2_vs_m0 | +0.500 | [+0.143, +0.786] | 1 | 8 | 1 | 4 | 0.045500 |
| frozen | diversity_sensitive | m3_vs_m2 | +0.933 | [+0.800, +1.000] | 0 | 14 | 1 | 0 | 0.000512 |
| native | diversity_sensitive | m3_vs_m2 | +0.867 | [+0.667, +1.000] | 0 | 13 | 1 | 1 | 0.000874 |
| frozen | overall | m4_vs_anchor | -0.109 | [-0.273, +0.054] | 13 | 7 | 30 | 5 | 0.263552 |
| native | overall | m4_vs_anchor | -0.127 | [-0.273, +0.036] | 14 | 7 | 29 | 5 | 0.190430 |

## Full Pairwise Contrast Table

| Experiment | Family | Contrast | Estimate | 95% CI | Only A | Only B | Both | Neither | McNemar p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| frozen | overall | m2_vs_m0 | -0.145 | [-0.309, +0.036] | 16 | 8 | 27 | 4 | 0.153042 |
| frozen | overall | m2_vs_m1 | -0.145 | [-0.309, +0.036] | 16 | 8 | 27 | 4 | 0.153042 |
| frozen | overall | m3_vs_m2 | +0.127 | [-0.036, +0.291] | 7 | 14 | 28 | 6 | 0.190430 |
| frozen | overall | m4_vs_m3 | -0.091 | [-0.236, +0.073] | 13 | 8 | 29 | 5 | 0.382733 |
| frozen | overall | m4_vs_anchor | -0.109 | [-0.273, +0.054] | 13 | 7 | 30 | 5 | 0.263552 |
| frozen | selector_divergence | m2_vs_m0 | +0.500 | [+0.143, +0.786] | 1 | 8 | 1 | 4 | 0.045500 |
| frozen | selector_divergence | m2_vs_m1 | +0.500 | [+0.143, +0.786] | 1 | 8 | 1 | 4 | 0.045500 |
| frozen | selector_divergence | m3_vs_m2 | +0.000 | [+0.000, +0.000] | 0 | 0 | 9 | 5 | — |
| frozen | selector_divergence | m4_vs_m3 | +0.000 | [-0.286, +0.286] | 2 | 2 | 7 | 3 | 0.617075 |
| frozen | selector_divergence | m4_vs_anchor | +0.500 | [+0.214, +0.714] | 0 | 7 | 2 | 5 | 0.023342 |
| frozen | diversity_sensitive | m2_vs_m0 | -0.933 | [-1.000, -0.800] | 14 | 0 | 1 | 0 | 0.000512 |
| frozen | diversity_sensitive | m2_vs_m1 | -0.933 | [-1.000, -0.800] | 14 | 0 | 1 | 0 | 0.000512 |
| frozen | diversity_sensitive | m3_vs_m2 | +0.933 | [+0.800, +1.000] | 0 | 14 | 1 | 0 | 0.000512 |
| frozen | diversity_sensitive | m4_vs_m3 | -0.733 | [-0.933, -0.533] | 11 | 0 | 4 | 0 | 0.002569 |
| frozen | diversity_sensitive | m4_vs_anchor | -0.733 | [-0.933, -0.533] | 11 | 0 | 4 | 0 | 0.002569 |
| frozen | refinement_composition | m2_vs_m0 | -0.071 | [-0.214, +0.000] | 1 | 0 | 13 | 0 | 1.000000 |
| frozen | refinement_composition | m2_vs_m1 | -0.071 | [-0.214, +0.000] | 1 | 0 | 13 | 0 | 1.000000 |
| frozen | refinement_composition | m3_vs_m2 | -0.500 | [-0.786, -0.214] | 7 | 0 | 6 | 1 | 0.023342 |
| frozen | refinement_composition | m4_vs_m3 | +0.429 | [+0.214, +0.643] | 0 | 6 | 6 | 2 | 0.041227 |
| frozen | refinement_composition | m4_vs_anchor | -0.143 | [-0.357, +0.000] | 2 | 0 | 12 | 0 | 0.479500 |
| frozen | control | m2_vs_m0 | +0.000 | [+0.000, +0.000] | 0 | 0 | 12 | 0 | — |
| frozen | control | m2_vs_m1 | +0.000 | [+0.000, +0.000] | 0 | 0 | 12 | 0 | — |
| frozen | control | m3_vs_m2 | +0.000 | [+0.000, +0.000] | 0 | 0 | 12 | 0 | — |
| frozen | control | m4_vs_m3 | +0.000 | [+0.000, +0.000] | 0 | 0 | 12 | 0 | — |
| frozen | control | m4_vs_anchor | +0.000 | [+0.000, +0.000] | 0 | 0 | 12 | 0 | — |
| native | overall | m2_vs_m0 | -0.145 | [-0.309, +0.036] | 16 | 8 | 27 | 4 | 0.153042 |
| native | overall | m2_vs_m1 | -0.145 | [-0.309, +0.036] | 16 | 8 | 27 | 4 | 0.153042 |
| native | overall | m3_vs_m2 | +0.109 | [-0.054, +0.273] | 7 | 13 | 28 | 7 | 0.263552 |
| native | overall | m4_vs_m3 | -0.091 | [-0.236, +0.073] | 13 | 8 | 28 | 6 | 0.382733 |
| native | overall | m4_vs_anchor | -0.127 | [-0.273, +0.036] | 14 | 7 | 29 | 5 | 0.190430 |
| native | selector_divergence | m2_vs_m0 | +0.500 | [+0.143, +0.786] | 1 | 8 | 1 | 4 | 0.045500 |
| native | selector_divergence | m2_vs_m1 | +0.500 | [+0.143, +0.786] | 1 | 8 | 1 | 4 | 0.045500 |
| native | selector_divergence | m3_vs_m2 | +0.000 | [+0.000, +0.000] | 0 | 0 | 9 | 5 | — |
| native | selector_divergence | m4_vs_m3 | +0.000 | [-0.286, +0.286] | 2 | 2 | 7 | 3 | 0.617075 |
| native | selector_divergence | m4_vs_anchor | +0.500 | [+0.214, +0.714] | 0 | 7 | 2 | 5 | 0.023342 |
| native | diversity_sensitive | m2_vs_m0 | -0.933 | [-1.000, -0.800] | 14 | 0 | 1 | 0 | 0.000512 |
| native | diversity_sensitive | m2_vs_m1 | -0.933 | [-1.000, -0.800] | 14 | 0 | 1 | 0 | 0.000512 |
| native | diversity_sensitive | m3_vs_m2 | +0.867 | [+0.667, +1.000] | 0 | 13 | 1 | 1 | 0.000874 |
| native | diversity_sensitive | m4_vs_m3 | -0.733 | [-0.933, -0.533] | 11 | 0 | 3 | 1 | 0.002569 |
| native | diversity_sensitive | m4_vs_anchor | -0.800 | [-1.000, -0.600] | 12 | 0 | 3 | 0 | 0.001496 |
| native | refinement_composition | m2_vs_m0 | -0.071 | [-0.214, +0.000] | 1 | 0 | 13 | 0 | 1.000000 |
| native | refinement_composition | m2_vs_m1 | -0.071 | [-0.214, +0.000] | 1 | 0 | 13 | 0 | 1.000000 |
| native | refinement_composition | m3_vs_m2 | -0.500 | [-0.786, -0.214] | 7 | 0 | 6 | 1 | 0.023342 |
| native | refinement_composition | m4_vs_m3 | +0.429 | [+0.214, +0.643] | 0 | 6 | 6 | 2 | 0.041227 |
| native | refinement_composition | m4_vs_anchor | -0.143 | [-0.357, +0.000] | 2 | 0 | 12 | 0 | 0.479500 |
| native | control | m2_vs_m0 | +0.000 | [+0.000, +0.000] | 0 | 0 | 12 | 0 | — |
| native | control | m2_vs_m1 | +0.000 | [+0.000, +0.000] | 0 | 0 | 12 | 0 | — |
| native | control | m3_vs_m2 | +0.000 | [+0.000, +0.000] | 0 | 0 | 12 | 0 | — |
| native | control | m4_vs_m3 | +0.000 | [+0.000, +0.000] | 0 | 0 | 12 | 0 | — |
| native | control | m4_vs_anchor | +0.000 | [+0.000, +0.000] | 0 | 0 | 12 | 0 | — |
