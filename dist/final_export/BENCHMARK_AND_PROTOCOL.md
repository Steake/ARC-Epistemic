# Benchmark and Protocol

## Repository state at export time

The source code includes benchmarking and protocol logic, but the repository snapshot used for this export does not include:

- benchmark fixtures
- split files under `data/splits`
- freeze manifests
- final benchmark report outputs

This document therefore distinguishes **implemented protocol** from **available artifacts**.

## Implemented split model

`eval/fixtures.py` expects fixture tasks in a directory of JSON files and split membership files under `data/splits/<split>.json`.

The brief refers to `dev`, `regression`, and `holdout` splits, and the redesign code specifically references `blind_holdout_v5` in its verdict text. The source also organizes holdout tasks by intended mechanism family:

- `selector_divergence`
- `diversity_sensitive`
- `refinement_composition`
- `control`

No actual split files or manifest JSON files were present to audit these cohorts.

## Freeze-manifest protocol implemented in code

The repository includes explicit freeze-manifest support:

1. read a split payload and a task-family manifest
2. hash both payloads canonically with SHA-256
3. record task count, task ids, family counts, and source paths
4. carry the resulting `freeze_manifest_hash` through frozen and native experiments

The intended rule is explicit in the markdown emitted by the code: task authoring and manifest labeling must be frozen before thesis-facing evaluation.

## Frozen versus native experiments

Two experiment modes are implemented.

### Frozen candidate-pool experiment

For each fixture task:

- generate hypotheses once
- score and prune once
- build a broad refined pool once
- evaluate `M0`, `M1`, `M2`, `M3`, `M4`, and `R_anchor` against controlled candidate pools

Purpose: isolate decision logic while reducing confounding from different search trajectories.

### Native experiment

Each method runs through its own full solver path using its own configuration.

Purpose: measure the effect of each method under the search behavior it actually induces.

## Benchmark-quality gates

The redesign code defines mechanism-exercise gates. A benchmark is methodologically valid only if all required gates pass in both frozen and native analyses.

### Selector-divergence thresholds

- multiple hypotheses on at least 10 tasks
- multiple output classes on at least 10 tasks
- small-margin tasks on at least 8 tasks
- `M0` versus `M2` selector disagreement on at least 8 tasks
- `M2` improves correctness over `M0` on at least 6 tasks

### Diversity-sensitive thresholds

- multiple hypotheses on at least 6 tasks
- multiple output classes on at least 6 tasks
- small-margin tasks on at least 5 tasks
- `M2` versus `M3` selector disagreement on at least 5 tasks
- `M3` improves correctness over `M2` on at least 4 tasks

### Refinement-composition thresholds

- multiple hypotheses on at least 6 tasks
- multiple output classes on at least 6 tasks

### Control thresholds

- `M0` versus `M2` selector disagreement must be 0
- `M2` versus `M3` selector disagreement must be 0

### Overall thresholds

- nonzero output entropy on at least 24 tasks
- `M0` versus `M2` selector disagreement on at least 8 tasks
- `M2` versus `M3` selector disagreement on at least 5 tasks
- `M2` improves correctness over `M0` on at least 6 tasks
- `M3` improves correctness over `M2` on at least 4 tasks

## What counts as valid mechanism exercise

Under the implemented protocol, a benchmark validly exercises the intended mechanism only if the selectors actually diverge often enough, contested outputs exist often enough, and those divergences sometimes change correctness in the intended direction. If these conditions do not hold, the code marks the result `methodologically_inconclusive`.

## What is actually available in this export

Only source code and repository metadata are available. No checked-in frozen or native benchmark result artifacts were available to copy into this export.
