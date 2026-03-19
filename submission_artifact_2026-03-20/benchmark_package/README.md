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
- selector_divergence: 10
- diversity_sensitive: 15
- refinement_composition: 14

## What this solves

This package directly addresses the complaint that the repository looked more like a solver than a benchmark. It now contains a concrete pilot benchmark artifact, not just a method description.

## What this does not solve yet

This is still a **seed-scale** benchmark, not the final competition benchmark. The current release is now methodologically valid across all declared families, but it still needs more total tasks, a larger blind holdout, and stronger competition-grade packaging. Its role is to make the benchmark concrete, runnable, auditable, and extensible.
