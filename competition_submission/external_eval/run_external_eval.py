"""
External Model Evaluation — ARC-Epistemic v2
============================================
Runs the benchmark on an external LLM (OpenAI or Anthropic API) using M0-style
greedy single-best evaluation on the 303 synthetic benchmark tasks.

Usage:
    pip install openai anthropic
    export OPENAI_API_KEY=sk-...
    python run_external_eval.py --model gpt-4o --n-tasks 100 --family all
    python run_external_eval.py --model claude-3-5-sonnet-20241022 --n-tasks 50 --family hypothesis_revision

Output:
    external_eval_results_{model}_{timestamp}.csv
    external_eval_summary_{model}_{timestamp}.txt

Cost estimate:
    gpt-4o, 50 tasks/family (300 tasks total): ~$8-15
    claude-3-5-sonnet, 50 tasks/family: ~$5-10
    claude-3-haiku, 50 tasks/family: ~$0.50-1.00
"""

import argparse
import json
import os
import csv
import time
from pathlib import Path
from datetime import datetime

# ── Config ──────────────────────────────────────────────────────────────────

TASKS_DIR = Path("../benchmark_package/tasks_seed_v0")
H200_CSV = Path("../../h200_final.csv")
FAMILIES = [
    "causal_disentanglement",
    "control",
    "diversity_sensitive",
    "hypothesis_revision",
    "refinement_composition",
    "selector_divergence",
]
MAX_TOKENS = 512
TEMPERATURE = 0  # M0 = greedy (temp=0)

SYSTEM_PROMPT = """You are solving abstract reasoning puzzles. Each puzzle shows examples
of an input→output transformation. Your task is to apply the same transformation to the
test input and output ONLY the result grid.

Output format: rows of numbers separated by spaces, one row per line.
Example output:
0 1 2
3 4 5
6 7 8

Output ONLY the grid. No explanation, no markdown, no extra text."""

# ── Grid utilities ───────────────────────────────────────────────────────────

def grid_to_text(grid):
    return "\n".join(" ".join(str(c) for c in row) for row in grid)

def text_to_grid(text):
    """Parse model output back to list-of-lists. Returns None on failure."""
    lines = [l.strip() for l in text.strip().split("\n") if l.strip()]
    try:
        grid = []
        for line in lines:
            row = [int(x) for x in line.split()]
            if not row:
                continue
            grid.append(row)
        if not grid:
            return None
        # Validate rectangular
        width = len(grid[0])
        if any(len(r) != width for r in grid):
            return None
        return grid
    except (ValueError, IndexError):
        return None

def grids_equal(a, b):
    if a is None or b is None:
        return False
    if len(a) != len(b):
        return False
    return all(len(a[i]) == len(b[i]) and all(a[i][j] == b[i][j] for j in range(len(a[i]))) for i in range(len(a)))

def format_prompt(task):
    parts = ["Here are the training examples:\n"]
    for i, ex in enumerate(task["train"]):
        parts.append(f"Example {i+1} INPUT:\n{grid_to_text(ex['input'])}\n")
        parts.append(f"Example {i+1} OUTPUT:\n{grid_to_text(ex['output'])}\n")
    parts.append(f"\nTest INPUT:\n{grid_to_text(task['test'][0]['input'])}\n")
    parts.append("\nYour OUTPUT:")
    return "\n".join(parts)

# ── Model clients ─────────────────────────────────────────────────────────────

def call_openai(client, model, prompt):
    resp = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        max_tokens=MAX_TOKENS,
        temperature=TEMPERATURE,
    )
    return resp.choices[0].message.content

def call_anthropic(client, model, prompt):
    resp = client.messages.create(
        model=model,
        max_tokens=MAX_TOKENS,
        temperature=TEMPERATURE,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}],
    )
    return resp.content[0].text

# ── Main evaluation loop ──────────────────────────────────────────────────────

def load_tasks(family_prefix, n_tasks=None):
    """Load task JSON files for a given family prefix."""
    pattern = f"auto_{family_prefix}_*.json"
    files = sorted(TASKS_DIR.glob(pattern))
    if not files:
        # Also try manual seed tasks
        pattern = f"{family_prefix}_*.json"
        files = sorted(TASKS_DIR.glob(pattern))
    if n_tasks:
        files = files[:n_tasks]
    tasks = []
    for f in files:
        with open(f) as fp:
            tasks.append((f.stem, json.load(fp)))
    return tasks

def run_eval(model_name, n_tasks_per_family, families, use_anthropic=False):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_csv = Path(f"external_eval_results_{model_name.replace('/', '_')}_{timestamp}.csv")
    out_txt = Path(f"external_eval_summary_{model_name.replace('/', '_')}_{timestamp}.txt")

    # Init client
    if use_anthropic:
        import anthropic
        client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
        call_fn = lambda prompt: call_anthropic(client, model_name, prompt)
    else:
        import openai
        client = openai.OpenAI(api_key=os.environ["OPENAI_API_KEY"])
        call_fn = lambda prompt: call_openai(client, model_name, prompt)

    results = []
    family_stats = {}

    for family in families:
        print(f"\n=== {family} ===")
        tasks = load_tasks(family, n_tasks_per_family)
        correct = 0
        total = 0

        for task_id, task in tasks:
            prompt = format_prompt(task)
            try:
                response = call_fn(prompt)
                predicted = text_to_grid(response)
                expected = task["golden"]["expected_test_outputs"][0]
                is_correct = grids_equal(predicted, expected)
                correct += int(is_correct)
                total += 1
                status = "✓" if is_correct else "✗"
                print(f"  {status} {task_id}")
                results.append({
                    "task_id": task_id,
                    "family": family,
                    "model": model_name,
                    "correct_m0_external": is_correct,
                    "predicted": str(predicted),
                    "expected": str(expected),
                })
            except Exception as e:
                print(f"  ERROR {task_id}: {e}")
                results.append({
                    "task_id": task_id,
                    "family": family,
                    "model": model_name,
                    "correct_m0_external": None,
                    "predicted": None,
                    "expected": None,
                    "error": str(e),
                })
                total += 1
            time.sleep(0.3)  # rate limit courtesy

        accuracy = correct / total if total > 0 else 0
        family_stats[family] = {"n": total, "correct": correct, "accuracy": accuracy}
        print(f"  → {family}: {correct}/{total} = {accuracy:.1%}")

    # Write CSV
    with open(out_csv, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["task_id", "family", "model", "correct_m0_external", "predicted", "expected"])
        writer.writeheader()
        writer.writerows(results)

    # Write summary
    with open(out_txt, "w") as f:
        f.write(f"External Evaluation — {model_name}\n")
        f.write(f"Run: {timestamp}\n\n")
        f.write(f"{'Family':<35} {'N':>5} {'Correct':>8} {'Accuracy':>10}\n")
        f.write("-" * 62 + "\n")
        total_n, total_c = 0, 0
        for fam, stats in family_stats.items():
            f.write(f"{fam:<35} {stats['n']:>5} {stats['correct']:>8} {stats['accuracy']:>9.1%}\n")
            total_n += stats["n"]
            total_c += stats["correct"]
        f.write("-" * 62 + "\n")
        f.write(f"{'TOTAL':<35} {total_n:>5} {total_c:>8} {total_c/total_n:>9.1%}\n")

    print(f"\nResults saved to {out_csv} and {out_txt}")
    return family_stats

# ── CLI ───────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run external model eval on ARC-Epistemic v2")
    parser.add_argument("--model", default="gpt-4o",
                        help="Model name: gpt-4o, gpt-4o-mini, claude-3-5-sonnet-20241022, claude-3-haiku-20240307, etc.")
    parser.add_argument("--n-tasks", type=int, default=50,
                        help="Number of tasks per family (default 50 = full benchmark per family)")
    parser.add_argument("--family", default="all",
                        help="Family to evaluate, or 'all' (default)")
    parser.add_argument("--anthropic", action="store_true",
                        help="Use Anthropic API instead of OpenAI")
    args = parser.parse_args()

    families = FAMILIES if args.family == "all" else [args.family]

    print(f"Model: {args.model}")
    print(f"Tasks per family: {args.n_tasks}")
    print(f"Families: {families}")
    print(f"API: {'Anthropic' if args.anthropic else 'OpenAI'}")
    print()

    stats = run_eval(args.model, args.n_tasks, families, use_anthropic=args.anthropic)

    print("\n=== SUMMARY ===")
    for fam, s in stats.items():
        print(f"  {fam:<35} {s['accuracy']:.1%}")
