# Benchmark Authoring Methodology

## Purpose

This document defines how `arc_epistemic_seed_v0` is authored, expanded, validated, and frozen.

For a reusable per-task checklist, see [TASK_AUTHORING_TEMPLATE.md](TASK_AUTHORING_TEMPLATE.md).

Its main purpose is to keep the benchmark from degenerating into a solver-shaped artifact. The benchmark may be **studied** with the repository's solver, but it must not be **defined** by reverse-engineering the solver's current quirks.

## Core rule

Task generation is specification-first, not solver-first.

That means:

- task families are defined in advance
- family labels are declared in the manifest before thesis-facing evaluation
- exact outputs are authored independently of solver rankings
- solver behavior is used for validation and audit, not for the primary definition of the task

## What is allowed

The solver may be used to:

- check whether an authored task actually exercises the intended mechanism
- test whether controls remain clean
- identify candidate failure modes worth studying further
- measure whether frozen and native effects agree
- reject tasks that are too weak, ambiguous, or contaminated

## What is not allowed

The benchmark should not be expanded by doing any of the following:

- creating tasks directly from solver internals or hard-coded ranking behavior
- assigning family labels only because the current solver happened to disagree on a task
- keeping tasks whose only value is that they make one method look good
- tuning examples after repeated measurement until a preferred contrast appears, without documenting the edit rationale
- using hidden solver state as the ground truth for the task definition

## Authoring pipeline

Each new task should pass through this sequence.

### 1. Define the mechanism family

Before authoring examples, define:

- the intended family: `control`, `selector_divergence`, `diversity_sensitive`, or `refinement_composition`
- the transformation rule class
- the intended source of contestation, if any
- the reason the family belongs to metacognition rather than generic puzzle solving alone

### 2. Write a human-readable task spec

For each task, write down in plain language:

- the input-output rule
- what evidence is meant to support the correct output
- what alternative rule or output class is expected to remain plausible
- why the task is exact-answer and mechanically checkable

This spec should exist conceptually before checking solver outcomes.

### 3. Author train/test pairs

Create train examples and a test input such that:

- the intended transformation is learnable from the train pairs
- the test output is exact and unambiguous
- train examples are not trivial duplicates
- accidental cues are minimized

### 4. Declare the family in the manifest

The task's intended family belongs in `family_manifest.seed_v0.json` as an authored label, not as an inferred post hoc label.

### 5. Run structural validation

Use the package validation workflow to confirm that:

- the JSON shape is valid
- expected outputs are present
- split membership is consistent
- manifest references are complete

### 6. Run mechanism validation

Only after the task is authored should the solver be used to ask:

- does the expected disagreement actually appear
- does the task strengthen the intended family rather than contaminate another one
- does the task behave consistently in frozen and native modes
- does it preserve control purity when it is a control item

### 7. Accept, revise, or reject

Tasks are kept only if they strengthen the family without breaking benchmark validity.

Tasks should be revised or removed when they:

- introduce disagreement into `control`
- fail to exercise the intended family reliably
- collapse into all-method agreement when the family is supposed to be contested
- depend on brittle artifacts that do not generalize across frozen and native runs

### 8. Freeze before thesis-facing evaluation

After tasks and labels are settled for a release:

- generate split-level freeze manifests
- avoid editing task content or family labels without re-freezing
- treat post-freeze edits as a new benchmark revision, not as an invisible patch

## How solver-discovered candidates should be handled

Solver traces can be useful for discovery, but discovery is not the same as benchmark authoring.

If a search script finds an interesting candidate:

1. treat it as a clue about a possible family instance
2. restate the task as an independent transformation spec
3. check that the intended output is defensible without appealing to solver state
4. author or re-author the benchmark task in benchmark format
5. then validate it with the solver like any other task

This keeps the benchmark from becoming a disguised regression suite for one implementation.

## Family-specific authoring guidance

### `control`

Controls should be simple, exact, and selector-stable.

Desired properties:

- low ambiguity
- no intended `M0→M2` disagreement
- no intended `M2→M3` disagreement
- easy human verification of the rule

### `selector_divergence`

These tasks should create cases where output-level coalition support matters.

Desired properties:

- multiple plausible latent hypotheses
- at least two plausible output classes
- a realistic path for `M0` and `M2` to disagree
- correctness gain attributable to output-level selection rather than arbitrary noise

### `diversity_sensitive`

These tasks should create cases where output-mass alone is brittle and diversity-aware selection improves the decision.

Desired properties:

- several hypotheses supporting a wrong but redundant output cluster
- a correct output supported by more diverse evidence
- reproducible `M2→M3` disagreement

### `refinement_composition`

These tasks should require additional composition pressure without being mere search explosions.

Desired properties:

- clear compositional structure
- credible contestation before refinement
- refinement pressure that is targeted rather than unlimited

## Audit rules for future expansions

When adding new families or scaling existing ones:

- preserve family balance where possible
- validate the whole benchmark, not just the new tasks
- prefer replacing contaminated tasks over defending them rhetorically
- document why a task was added, revised, or removed
- update freeze manifests and benchmark-facing docs after a stable rerun

## Standard for claims

The benchmark is allowed to claim only what the authored family design and post-freeze results jointly support.

If a family fails its gate, the correct response is to mark the result inconclusive or revise the benchmark, not to broaden the interpretation.
