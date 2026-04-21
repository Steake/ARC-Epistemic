# Benchmark Package

This directory turns the competition entry from a pure solver narrative into a concrete benchmark package with authored tasks, split files, manifests, and runnable scripts.

## What is here now

- `tasks_seed_v0/` — fifty-five authored ARC-style benchmark fixtures with exact answers
- `splits/` — concrete split files for `dev`, `regression`, `all`, `blind_holdout_v5_pilot`, and `blind_holdout_v6_balanced`
- `family_manifest.seed_v0.json` — intended mechanism labels and benchmark notes
- `task_schema.json` — schema for the fixture task format
- `DATA_CARD.md` — dataset scope, split, and limitation summary
- `BENCHMARK_SPEC.md` — compact statement of what the benchmark is trying to measure
- `AUTHORING_METHODOLOGY.md` — authoring protocol, anti-reverse-fit rules, and freeze discipline
- `TASK_AUTHORING_TEMPLATE.md` — reusable checklist and skeleton for adding new tasks consistently
- `scripts/` — benchmark validation and result-generation scripts
- `freeze/` — split-level frozen manifest artifacts generated from the benchmark package

Current family counts in `seed_v0`:

- control: 12
- selector_divergence: 14
- diversity_sensitive: 15
- refinement_composition: 14

## What this solves

This package provides the concrete benchmark artifact for the submission: authored tasks, declared mechanism families, frozen manifests, and runnable validation/evaluation scripts.

## What this does not solve yet

This is a **mechanism-focused, seed-scale** benchmark release. It is methodologically valid across all declared families and is fully runnable and auditable as packaged here. A larger task pool and deeper holdout would strengthen the entry further, but the benchmark itself is already concrete, testable, and reviewable.
