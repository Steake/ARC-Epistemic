# Results and Verdicts

## Audit status

The requested final result artifacts are not present in the repository snapshot used for this export. That means this export cannot honestly report audited solve-rate numbers, family-specific counts, causal contrasts, or compute deltas for the named benchmark.

## Method table

| Method | Label in code | Role | Audited result available in repo? |
| --- | --- | --- | --- |
| M0 | `single_best_point_estimate` | baseline single-best latent-hypothesis selector | no |
| M1 | `local_epistemic_single_best` | local epistemic scoring without output aggregation | no |
| M2 | `output_mass_selector` | output-level mass aggregation | no |
| M3 | `output_mass_diversity_selector` | diversity-aware output coalition selector | no |
| M4 | `output_mass_diversity_margin_gated` | diversity-aware selector with contested-output refinement gating | no |
| R_anchor | `broad_refinement_anchor` | broad-refinement comparison anchor | no |

## Family-specific results

The source code expects family-specific summaries for:

- `selector_divergence`
- `diversity_sensitive`
- `refinement_composition`
- `control`

No checked-in family result tables were present. Therefore no family-specific numerical claims are made here.

## Causal contrasts and compute deltas

The code implements paired contrasts such as:

- `m2_vs_m0`
- `m2_vs_m1`
- `m3_vs_m2`
- `m4_vs_m3`
- `m4_vs_anchor`

It also implements compute contrasts for scored hypotheses, refined hypotheses, refined output classes, and runtime. None of the corresponding checked-in result payloads were present.

## Final verdict categories implemented by the code

The verdict synthesizer can emit:

- `proven_strongly`
- `supported_but_not_isolated`
- `falsified_on_this_benchmark`
- `methodologically_inconclusive`

Conviction levels encoded by the source include:

- `high`
- `moderate`
- `low`
- `absent`
- `methodologically_inconclusive`

## Export-level verdict

Given the repository contents actually available, the strongest honest export-level verdict is:

- **status**: `methodologically_inconclusive`
- **conviction**: `methodologically_inconclusive`

Reason: the code for benchmarking and verdict generation is present, but the benchmark data, freeze manifests, and thesis-facing report outputs needed to substantiate a final claim are absent.

## Strongest defensible claims

1. the repository implements an output-level epistemic selection method rather than only a single-best latent-rule ranker
2. the repository implements a diversity-aware coalition variant and a contested-output refinement gate
3. the repository encodes a methodology for frozen/native comparison, causal contrasts, efficiency contrasts, and benchmark quality gating
4. this repository snapshot alone does not prove that those mechanisms improved final holdout performance on a sealed benchmark

## Unsupported claims in this export

The following claims are not made because they are not auditable from the checked-in state:

- exact solve-rate lift for any method pair
- final verdict for `blind_holdout_v5`
- family-specific causal gains
- compute savings achieved on the frozen or native benchmark runs
- competition-ready benchmark certification
