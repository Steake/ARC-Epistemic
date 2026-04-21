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

## Family-specific authoring guidance: Skill-Grounded Definitions

To ensure the benchmark measures AGI-necessitated metacognitive skills rather than reverse-engineered solver heuristics, family labels are assigned based on a formal chain of custody: a specific **Cognitive Skill** is necessitated by a strict, observable **Topological Invariant** of the grid transformations. A task's family is a property of the cognitive work structurally required to solve it, not of any solver's intermediate hypothesis state.

### `control` (Skill: Baseline Calibration)

**Topological Invariant**: The transformation involves exactly one unambiguous mapping from input to output objects, colors, or spatial relations. The topological structure contains no aliasing (e.g., rigid translation without occlusion, strict 1:1 color mapping).
**Purpose**: To verify that the baseline selection mechanism is stable when structural ambiguity is zero. Evaluates that adding metacognitive machinery causes no harm to basic competence.

### `selector_divergence` (Skill: Uncertainty Quantification)

**Topological Invariant**: The grid transformation contains *structural aliasing*. The input grids lack sufficient constraints to uniquely define a single valid output geometry. For example, a shape could be logically interpreted as either rotating 90 degrees or reflecting across an axis, both satisfying the training examples, but resulting in divergent test outputs.
**Purpose**: To create a task where raw latent-rule ranking (M0) is fragile because multiple structurally valid interpretations exist. Requires output-level coalition voting (M2) to quantify uncertainty and aggregate evidence across aliased rules before committing to a singular interpretation.

### `diversity_sensitive` (Skill: Redundancy Detection)

**Topological Invariant**: The grid transformation contains *asymmetric structural aliasing*. One wrong test output can be reached via multiple procedurally distinct but structurally redundant rules. The correct test output requires a highly constrained, non-redundant structural manipulation (e.g., ray-casting or geometric intersection).
**Purpose**: To defeat pure output-mass voting (M2), which becomes trapped in the redundant "wrong" echo chamber. Requires diversity-aware selection (M3) to detect that the dominant hypothesis cluster is structurally trivial, and weight structural independence over raw mass.

### `refinement_composition` (Skill: Compositional Generalisation)

**Topological Invariant**: The transformation requires *nested or sequential topological operations* (e.g., extract enclosed shapes, *then* tile them). The intermediate manifold state is not provided in the training examples.
**Purpose**: Requires combining known primitive operations into novel sequences never demonstrated. Serves as an adversarial stress-test where early output-level selection (M3) often fragments, demonstrating the limits of epistemic selection when structural search depth exceeds a single composition layer. 

### `hypothesis_revision` (Skill: Hypothesis Revision Under Contradiction)

**Topological Invariant**: Training examples 1 and 2 are consistent with a greedy, structurally simple 'decoy rule' D. Training example 3 is *inconsistent* with D but consistent with a deeper, less obvious 'true rule' T. Both D and T are consistent with 1 and 2. The test case produces divergent outputs under D and T.
**Purpose**: A narrow system will commit to D early and fail. A general system must actively monitor its confidence, detect when its current model is falsified by example 3, discard D, and discover T. Measures cognitive flexibility and the ability to escape a garden path.

### `causal_disentanglement` (Skill: Causal Disentanglement)

**Topological Invariant**: The grid contains salient "distractor structures" (large, colourful) that vary across training examples but have zero mutual information with the output. The actual causal features driving the transformation are structurally subtle (small, low-contrast, position-dependent).
**Purpose**: Measures the ability to inhibit attention to perceptually dominating but causally irrelevant structures. Requires the solver to separate causal features from co-occurring noise in a domain without pre-trained semantic priors.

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
