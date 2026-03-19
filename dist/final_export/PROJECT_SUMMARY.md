# Project Summary

## Problem statement

This repository implements a deterministic ARC solver that searches over a bounded library of primitive and composed transforms, scores candidate hypotheses against training pairs, and emits up to two test-time outputs. The project is not a general ARC program synthesizer. It is a bounded hypothesis search and selection system.

## Solver architecture

The implemented stack is:

1. parse ARC-style tasks into `Task`, `Example`, and `TestCase` objects
2. generate primitive hypotheses from symmetry, geometry, object, color, and tiling families
3. score hypotheses on training pairs
4. prune contradiction-dominated candidates
5. optionally refine survivors by bounded composition
6. rerank surviving hypotheses
7. select outputs either by single-best hypothesis or by output-level aggregation
8. emit two attempts per test case

## Progression of decision logic

The codebase makes a clear progression from latent-hypothesis ranking to output-level epistemic process:

- `M0`: point-estimate ranking without epistemic scoring
- `M1`: local per-hypothesis epistemic scoring, still selecting a single best hypothesis
- `M2`: output-level mass aggregation over hypotheses that produce the same output
- `M3`: diversity-aware output aggregation that rewards coalitions supported by multiple root families
- `M4`: `M3` plus margin-gated refinement, refining only contested output classes
- `R_anchor`: a broad-refinement anchor used as the compute-and-accuracy comparison point for `M4`

## Final selector stack in the code

The implemented final selector stack is not a single monolith. It is a comparison family:

- latent-rule single-best selectors: `M0`, `M1`, `R_anchor`
- output-level selectors: `M2`, `M3`
- output-level selector plus contested-output refinement gating: `M4`

The code treats `M4` as the most selective package and `R_anchor` as the broad-refinement reference.

## Benchmark evolution represented in source

The source includes infrastructure for:

- fixture-based evaluation
- split loading from `data/splits`
- frozen versus native experiments
- freeze manifests with hash locking
- mechanism-family labels: `selector_divergence`, `diversity_sensitive`, `refinement_composition`, `control`
- benchmark quality gates
- verdict synthesis for `blind_holdout_v5`

However, the corresponding benchmark inputs and checked-in report artifacts are absent from the repository snapshot used for this export.

## Final supported claims

The strongest defensible claims from the checked-in state are implementation claims:

1. the repository implements both local epistemic scoring and output-level evidential aggregation
2. the repository explicitly distinguishes single-best latent-rule selection from output-level decision objects
3. the repository implements diversity-aware coalition support and contested-output refinement gating
4. the repository contains explicit machinery for frozen/native benchmarking, quality gates, causal contrasts, efficiency contrasts, and verdict generation

## Final unsupported or falsified claims in this export

This export does **not** support any numerical thesis claim about solve-rate lift, causal isolation, benchmark validity, or final competition readiness on a named holdout benchmark, because the required benchmark artifacts are not present.

The export also cannot certify that the requested final report set once existed and was merely omitted; it can only state that those files were not present in the repository at export time.
