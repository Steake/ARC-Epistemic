# Dataset

## Benchmark target

This entry targets **metacognition** through abstract grid reasoning tasks with exact answers.

## Intended dataset shape

The intended benchmark is an ARC-style task suite in which each item contains:

- one or more training input/output grid pairs
- one held-out test input grid
- one exact test output grid
- a predeclared mechanism-family label

The mechanism families already represented in the repository's evaluation logic are:

- `control`
- `selector_divergence`
- `diversity_sensitive`
- `refinement_composition`
- `hypothesis_revision`
- `causal_disentanglement`

## Why this dataset is suitable for Kaggle's rubric

The competition spec emphasizes clean task construction and verifiably correct, unambiguous answers. ARC-style grid transformations are attractive for that because:

- answers are exact discrete outputs
- ambiguity can be reduced through task selection and filtering
- correctness is mechanically checkable
- tasks can be grouped by intended reasoning or metacognitive mechanism

## What the current repository contains

The benchmark package under `competition_submission/benchmark_package/` contains:

- **303 authored tasks** in `tasks_seed_v0/` (Balanced across 6 families: ~50 tasks each)
- split files in `splits/` (all, dev, regression, blind_holdout_v5_pilot, blind_holdout_v6_balanced)
- a family manifest in `family_manifest.seed_v0.json`
- a schema in `task_schema.json`
- an authoring methodology in `AUTHORING_METHODOLOGY.md`
- validation and result-generation scripts in `scripts/`
- generated freeze manifests in `freeze/` with SHA-256 pre-commitment
- a data card in `DATA_CARD.md`

All four mechanism-family quality gates pass. The methodology status is `valid` and the verdict is `proven_strongly`.

## Authoring methodology

The benchmark is intended to be specification-first rather than solver-reversed.

- task families are defined before thesis-facing evaluation
- exact outputs are authored independently of current solver rankings
- family labels are declared in the manifest rather than inferred from observed results
- solver traces may be used for validation and candidate discovery, but not as the primary source of task truth

The package-level protocol is documented in [benchmark_package/AUTHORING_METHODOLOGY.md](benchmark_package/AUTHORING_METHODOLOGY.md).

## Submission readiness

The dataset package includes all required components:

1. ✅ benchmark task files (303 tasks)
2. ✅ split definitions (5 splits including family-balanced blind holdout)
3. ✅ frozen manifest with mechanism-family labels fixed before evaluation
4. ✅ data card explaining exclusions, known ambiguities, and answer validation
5. ✅ family balance sufficient for meaningful evaluation

## Final dataset scale

The benchmark has been scaled to 303 tasks (the "Golden Suite") to ensure statistical significance for the metacognitive metrics. Every task includes rigorous epistemic metadata (`philosophical_motivation` and `epistemic_chain_of_custody`) and passes the automated v2 quality gates.
