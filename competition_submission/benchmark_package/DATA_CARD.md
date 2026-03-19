# Data Card

## Dataset name

`arc_epistemic_seed_v0`

## Purpose

This is a seed benchmark release for testing metacognitive behavior in ARC-style abstract grid reasoning.

## Primary faculty target

Metacognition.

## Unit of evaluation

Each task contains exact discrete grid outputs. Correctness is mechanically checkable.

## Current size

- total tasks: 55
- control tasks: 12
- selector-divergence tasks: 14
- diversity-sensitive tasks: 15
- refinement-composition tasks: 14

## Splits

- `dev`
- `regression`
- `blind_holdout_v5_pilot`
- `blind_holdout_v6_balanced`
- `all`

## Labeling discipline

Mechanism-family labels are declared in `family_manifest.seed_v0.json` rather than inferred from solver outcomes.

## Freeze discipline

Freeze artifacts are generated under `freeze/` so that task membership and family labeling can be hashed before result interpretation.

## Known limitations

- the dataset is still small by competition standards even after scaling to 55 tasks
- the strongest holdout is now balanced, but it is still a seed-scale holdout rather than a final competition-scale blind evaluation cohort
- the package is methodologically valid, but final competition packaging and licensing are still incomplete
- the benchmark should still be treated as a strong seed release rather than a final competition benchmark

## Why it is still useful

Despite still being seed-scale, this package now proves that the benchmark is concrete, exact-answer, runnable, audit-friendly, family-balanced at useful scale, and capable of exercising all intended mechanism families in a non-ornamental way across a materially larger authored suite.
