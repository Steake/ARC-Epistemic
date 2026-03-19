# Benchmark Spec

## Core question

Does output-level metacognitive selection improve decision quality on contested ARC-style reasoning tasks compared with single-best latent-rule ranking?

## Mechanisms represented

- `control`
- `selector_divergence`
- `diversity_sensitive`
- `refinement_composition`

## Required benchmark properties

This release is authored to preserve these properties:

- exact-answer tasks
- predeclared mechanism-family labels
- specification-first authoring rather than solver-reversed task definition
- frozen manifests prior to final evaluation
- both frozen and native evaluation modes
- explicit rejection of under-exercised claims through quality gates

See [AUTHORING_METHODOLOGY.md](AUTHORING_METHODOLOGY.md) for the task-authoring and anti-reverse-fit protocol.

## Anti-goal

This benchmark is not trying to measure generic ARC skill alone. It is trying to measure whether uncertainty-sensitive output selection changes decisions in the intended kinds of cases.

## Current release level

`seed_v0` is now a methodologically valid fifty-five-task seed benchmark with balanced family coverage at or above the twelve-task level.

Current family counts:

- `control`: 12
- `selector_divergence`: 14
- `diversity_sensitive`: 15
- `refinement_composition`: 14

## Current split design

The package now includes five declared splits:

- `all`
- `dev`
- `regression`
- `blind_holdout_v5_pilot`
- `blind_holdout_v6_balanced`

`blind_holdout_v6_balanced` is the stronger holdout split. It is family-balanced and intended to be the default thesis-facing holdout for the current seed release.
