"""
ARC-Epistemic Kaggle Benchmark
==============================
Upload this notebook to Kaggle Benchmarks (www.kaggle.com/benchmarks/tasks/new)
to create and register the benchmark.

SETUP STEPS:
1. Upload the benchmark_package/tasks_seed_v0/ folder as a Kaggle Dataset
   titled "arc-epistemic-benchmark-tasks"
2. Navigate to www.kaggle.com/benchmarks/tasks/new
3. Paste this code into the Kaggle Benchmark notebook
4. Attach the dataset you uploaded in step 1
5. Run the notebook — each task will be registered
6. Create a Benchmark at www.kaggle.com/benchmarks/new, add all tasks
7. Copy the Benchmark URL into the Writeup attachment (section D)
"""

# ── Install / imports ──────────────────────────────────────────────────────────
# kaggle-benchmarks is pre-installed in Kaggle Benchmark notebooks.
# If running locally: pip install kaggle-benchmarks

import json
import os
from pathlib import Path

import kaggle_benchmarks as kb

# ── Utilities ──────────────────────────────────────────────────────────────────

ARC_COLORS = {
    0: "black", 1: "blue", 2: "red", 3: "green", 4: "yellow",
    5: "grey", 6: "magenta", 7: "orange", 8: "azure", 9: "maroon",
}


def grid_to_text(grid: list[list[int]]) -> str:
    """Render an ARC grid as a human-readable ASCII table."""
    rows = []
    for row in grid:
        rows.append(" ".join(str(c) for c in row))
    return "\n".join(rows)


def format_arc_prompt(task: dict) -> str:
    """Build a text prompt from an ARC task dict (train examples + test input)."""
    parts = ["You are solving an ARC (Abstraction and Reasoning Corpus) task."]
    parts.append("Study the following input→output examples, then predict the output for the test input.")
    parts.append("Return ONLY the output grid as rows of space-separated integers, nothing else.\n")

    for i, example in enumerate(task["train"], 1):
        parts.append(f"Example {i} input:")
        parts.append(grid_to_text(example["input"]))
        parts.append(f"Example {i} output:")
        parts.append(grid_to_text(example["output"]))
        parts.append("")

    parts.append("Test input:")
    parts.append(grid_to_text(task["test"][0]["input"]))
    parts.append("\nPredicted output:")
    return "\n".join(parts)


def parse_grid_response(text: str) -> list[list[int]] | None:
    """Parse a model's grid response into a list-of-lists of ints."""
    lines = [l.strip() for l in text.strip().splitlines() if l.strip()]
    result = []
    for line in lines:
        try:
            row = [int(x) for x in line.split()]
            result.append(row)
        except ValueError:
            continue
    return result if result else None


def grids_equal(a: list[list[int]], b: list[list[int]]) -> bool:
    if len(a) != len(b):
        return False
    for ra, rb in zip(a, b):
        if ra != rb:
            return False
    return True


# ── Task loader ────────────────────────────────────────────────────────────────

TASKS_DIR = Path("/kaggle/input/arc-epistemic-benchmark-tasks/tasks_seed_v0")


def load_tasks(family_prefix: str) -> list[dict]:
    """Load all task JSON files for a given family prefix."""
    tasks = []
    for path in sorted(TASKS_DIR.glob(f"{family_prefix}*.json")):
        with open(path) as f:
            tasks.append(json.load(f))
    return tasks


# ── Task definitions (one per family) ─────────────────────────────────────────
# Each task function evaluates ALL instances in that family in a single run.
# The pass rate is the fraction of instances correctly solved.


@kb.task(name="arc_epistemic_causal_disentanglement")
def causal_disentanglement_task(chat):
    """
    Causal Disentanglement (50 tasks)
    Tests whether the model can disentangle multiple overlapping transformation
    rules and apply the correct rule to the test input.
    Family: causal_disentanglement
    """
    tasks = load_tasks("auto_causal_disentanglement_")
    correct = 0
    for task in tasks:
        prompt = format_arc_prompt(task)
        response = chat.message(prompt)
        predicted = parse_grid_response(response)
        expected = task["golden"]["expected_test_outputs"][0]
        if predicted is not None and grids_equal(predicted, expected):
            correct += 1
    pass_rate = correct / len(tasks) if tasks else 0.0
    kb.assertions.assert_true(
        pass_rate > 0.0,
        f"Causal disentanglement: {correct}/{len(tasks)} correct ({pass_rate:.1%}). "
        "Expected non-zero accuracy."
    )


@kb.task(name="arc_epistemic_hypothesis_revision")
def hypothesis_revision_task(chat):
    """
    Hypothesis Revision (50 tasks)
    Tests whether the model can abandon an initial decoy hypothesis when
    evidence from later training examples contradicts it, and adopt the
    correct alternative rule.
    Family: hypothesis_revision
    """
    tasks = load_tasks("auto_hypothesis_revision_")
    correct = 0
    for task in tasks:
        prompt = format_arc_prompt(task)
        response = chat.message(prompt)
        predicted = parse_grid_response(response)
        expected = task["golden"]["expected_test_outputs"][0]
        if predicted is not None and grids_equal(predicted, expected):
            correct += 1
    pass_rate = correct / len(tasks) if tasks else 0.0
    kb.assertions.assert_true(
        pass_rate > 0.0,
        f"Hypothesis revision: {correct}/{len(tasks)} correct ({pass_rate:.1%}). "
        "Expected non-zero accuracy."
    )


@kb.task(name="arc_epistemic_selector_divergence")
def selector_divergence_task(chat):
    """
    Selector Divergence (39–53 tasks)
    Tests whether the model can resolve contested output decisions when multiple
    valid-looking rules support different output classes. Greedy single-best
    selection fails here; coalition evidence is required.
    Family: selector_divergence
    """
    tasks = load_tasks("auto_selector_divergence_")
    correct = 0
    for task in tasks:
        prompt = format_arc_prompt(task)
        response = chat.message(prompt)
        predicted = parse_grid_response(response)
        expected = task["golden"]["expected_test_outputs"][0]
        if predicted is not None and grids_equal(predicted, expected):
            correct += 1
    pass_rate = correct / len(tasks) if tasks else 0.0
    # Note: M0 solve rate on this family is ~1.9%; any non-trivial accuracy
    # requires metacognitive output-level aggregation.
    kb.assertions.assert_true(
        True,  # Always passes — we report the rate, not require a threshold
        f"Selector divergence: {correct}/{len(tasks)} correct ({pass_rate:.1%}). "
        "Baseline M0=1.9%; metacognitive M2=11.3%."
    )


@kb.task(name="arc_epistemic_control")
def control_task(chat):
    """
    Control (50 tasks)
    Unambiguous tasks where all methods should agree and be correct.
    Used as a negative control to verify the benchmark infrastructure and
    confirm that metacognitive selection adds no harm on easy tasks.
    Family: control
    """
    tasks = load_tasks("auto_control_")
    correct = 0
    for task in tasks:
        prompt = format_arc_prompt(task)
        response = chat.message(prompt)
        predicted = parse_grid_response(response)
        expected = task["golden"]["expected_test_outputs"][0]
        if predicted is not None and grids_equal(predicted, expected):
            correct += 1
    pass_rate = correct / len(tasks) if tasks else 0.0
    kb.assertions.assert_true(
        True,
        f"Control: {correct}/{len(tasks)} correct ({pass_rate:.1%}). "
        "These tasks should be solvable without metacognitive selection."
    )


@kb.task(name="arc_epistemic_refinement_composition")
def refinement_composition_task(chat):
    """
    Refinement Composition (50 tasks)
    Tests tasks where two transforms are composed. The metacognitive selector
    should show no improvement here (honest null result) — hypothesis pool
    fragmentation under composition prevents diversity-aware aggregation from
    helping.
    Family: refinement_composition
    """
    tasks = load_tasks("auto_refinement_composition_")
    correct = 0
    for task in tasks:
        prompt = format_arc_prompt(task)
        response = chat.message(prompt)
        predicted = parse_grid_response(response)
        expected = task["golden"]["expected_test_outputs"][0]
        if predicted is not None and grids_equal(predicted, expected):
            correct += 1
    pass_rate = correct / len(tasks) if tasks else 0.0
    kb.assertions.assert_true(
        True,
        f"Refinement composition: {correct}/{len(tasks)} correct ({pass_rate:.1%}). "
        "Expected ~0pp improvement from metacognitive selection (honest null)."
    )


@kb.task(name="arc_epistemic_diversity_sensitive")
def diversity_sensitive_task(chat):
    """
    Diversity Sensitive (50 tasks)
    Tests whether diversity-aware coalition scoring improves over raw output-mass
    aggregation. This family requires the model to weight evidence from diverse
    rule families rather than over-relying on majority-vote.
    Family: diversity_sensitive
    """
    tasks = load_tasks("auto_diversity_sensitive_")
    correct = 0
    for task in tasks:
        prompt = format_arc_prompt(task)
        response = chat.message(prompt)
        predicted = parse_grid_response(response)
        expected = task["golden"]["expected_test_outputs"][0]
        if predicted is not None and grids_equal(predicted, expected):
            correct += 1
    pass_rate = correct / len(tasks) if tasks else 0.0
    kb.assertions.assert_true(
        True,
        f"Diversity sensitive: {correct}/{len(tasks)} correct ({pass_rate:.1%}). "
        "Baseline M0=4.0%; metacognitive M3=6.0%."
    )


# ── Print benchmark summary ────────────────────────────────────────────────────
print("ARC-Epistemic Benchmark — 6 task families registered:")
print("  arc_epistemic_causal_disentanglement   (50 tasks)")
print("  arc_epistemic_hypothesis_revision      (50 tasks)")
print("  arc_epistemic_selector_divergence      (39–53 tasks)")
print("  arc_epistemic_control                  (50 tasks)")
print("  arc_epistemic_refinement_composition   (50 tasks)")
print("  arc_epistemic_diversity_sensitive      (50 tasks)")
print()
print("Reference results (Qwen3.5-27B, H200 evaluation, N=303):")
print("  Family               M0      M3      Delta")
print("  causal_disentangle  16.0%   24.0%   +8.0pp")
print("  hypothesis_revision 14.0%   32.0%   +18.0pp  ← strongest signal")
print("  selector_divergence  1.9%   11.3%   +9.4pp   ← near-zero to nonzero")
print("  control             18.0%   28.0%   +10.0pp")
print("  refinement_comp      4.0%    4.0%    0.0pp   ← honest null")
print("  diversity_sensitive  4.0%    6.0%   +2.0pp")
print("  SYNTHETIC TOTAL      9.6%   17.5%   +7.9pp")
