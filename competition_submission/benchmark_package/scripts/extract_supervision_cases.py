"""
extract_supervision_cases.py — v2: Selector-Training Signal Extraction.

THE PROBLEM WITH v1:
The previous version extracted reasoning chains and trained the model to
imitate coalition logic. This failed because a 27B distilled-from-Opus model
already knows HOW to reason. It cannot learn anything from reasoning chain
imitation over 225 examples.

THE FIX:
Train the model as a SELECTOR, not a reasoner. Given:
  - The ARC task (training examples + test input)
  - The greedy M0 prediction
  - The hypothesis pool with output-level coalition evidence
  - The epistemic signals (margin, entropy, diversity scores)

...the model must predict:
  - DECISION: "STAY" (greedy is correct, trust it) or "SWITCH" (coalition wins)
  - TARGET_OUTPUT: the correct grid (same as M0 if STAY, coalition output if SWITCH)

This is learnable. The model does not know, at inference time, whether its
greedy answer is brittle or confident. Teaching it to read the epistemic
signals (margin, entropy, selector disagreement) and use them to decide
whether to stay or switch is a capability it does not yet have.

TWO CASE TYPES (both required):
  SWITCH cases: M0 wrong, M3 correct → learn to switch to coalition
  STAY cases:   M0 correct, all methods agree → learn to stay with greedy

The ratio should be roughly 60% STAY, 40% SWITCH to prevent the model
from learning to always switch.

Output format (per JSONL line):
{
  "task_id": "...",
  "family": "selector_divergence",
  "case_type": "SWITCH" | "STAY",
  "prompt": "<full ARC task text>",
  "m0_prediction": [[...grid...]],
  "m0_hypothesis": "crop_to_content -> flip_horizontal",
  "coalition_evidence": [
    {
      "output_fingerprint": "...",
      "normalized_mass": 0.62,
      "diversity_score": 0.81,
      "hypothesis_count": 4,
      "hypotheses": ["...", "..."]
    },
    ...
  ],
  "epistemic_signals": {
    "output_entropy": 0.971,
    "output_margin": 0.124,
    "output_uncertainty": 0.38,
    "distinct_output_classes": 3,
    "m0_output_rank": 2,
    "m0_coalition_mass": 0.22
  },
  "decision": "SWITCH",
  "target_output": [[...grid...]],
  "completion": "<formatted training target for SFT>"
}
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

PACKAGE_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_TASKS_DIR = PACKAGE_ROOT / "tasks_seed_v0"
DEFAULT_MANIFEST = PACKAGE_ROOT / "family_manifest.seed_v0.json"
DEFAULT_OUTPUT = PACKAGE_ROOT.parent.parent / "supervision_selector_v2.jsonl"

from arc_epistemic.eval.epistemic_redesign import _frozen_task_method_rows
from arc_epistemic.eval.fixtures import FixtureTask, load_fixture_tasks

SWITCH_FAMILIES = {"diversity_sensitive", "selector_divergence", "hypothesis_revision", "causal_disentanglement"}
STAY_FAMILIES   = {"control"}


# ── Grid helpers ──────────────────────────────────────────────────────────────

def _grid_to_text(grid: list[list[int]]) -> str:
    return "\n".join(" ".join(str(c) for c in row) for row in grid)


def _format_task_prompt(fixture: FixtureTask) -> str:
    task = fixture.task
    lines = [f"Task: {fixture.task_id}", ""]
    lines.append("Training examples:")
    for i, ex in enumerate(task.train):
        lines.append(f"  Example {i + 1}:")
        lines.append("    Input:")
        for l in _grid_to_text(ex.input.to_list()).splitlines():
            lines.append(f"      {l}")
        lines.append("    Output:")
        for l in _grid_to_text(ex.output.to_list()).splitlines():
            lines.append(f"      {l}")
    lines += ["", "Test input:"]
    for l in _grid_to_text(task.test[0].input.to_list()).splitlines():
        lines.append(f"  {l}")
    return "\n".join(lines)


# ── Epistemic signal extraction ────────────────────────────────────────────────

def _m0_rank_in_coalition(m0_fp: str, supports: list[dict]) -> int:
    """Return 1-based rank of M0's output in the coalition, or 0 if absent."""
    for i, s in enumerate(supports):
        if s.get("output_fingerprint") == m0_fp:
            return i + 1
    return 0


def _m0_coalition_mass(m0_fp: str, supports: list[dict]) -> float:
    for s in supports:
        if s.get("output_fingerprint") == m0_fp:
            return round(s.get("normalized_mass", 0.0), 6)
    return 0.0


def _coalition_evidence(rows: dict[str, Any]) -> list[dict[str, Any]]:
    anchor = rows.get("R_anchor", rows.get("M3", {}))
    return [
        {
            "output_fingerprint": s.get("output_fingerprint", ""),
            "normalized_mass": round(s.get("normalized_mass", 0.0), 6),
            "diversity_score": round(s.get("diversity_score", 0.0), 6),
            "hypothesis_count": s.get("hypothesis_count", 0),
            "hypotheses": s.get("hypotheses", [])[:4],  # cap to keep JSONL readable
        }
        for s in anchor.get("output_supports", [])
    ]

# ── Completion formatter ──────────────────────────────────────────────────────

def _format_switch_completion(rows: dict[str, Any], fixture: FixtureTask) -> str:
    """
    The SFT completion for a SWITCH case.
    Format: chain-of-thought decision + SWITCH token + target output grid.
    """
    m0  = rows["M0"]
    m3  = rows["M3"]
    anchor = rows.get("R_anchor", m3)
    supports = anchor.get("output_supports", [])
    m0_fp = m0.get("selected_output_fingerprint", "")
    m3_fp = m3.get("selected_output_fingerprint", "")

    margin   = round(m3.get("output_margin", 0.0), 4)
    entropy  = round(m3.get("output_entropy", 0.0), 4)
    m0_rank  = _m0_rank_in_coalition(m0_fp, supports)
    m0_mass  = _m0_coalition_mass(m0_fp, supports)

    winning = next((s for s in supports if s.get("output_fingerprint") == m3_fp), supports[0] if supports else {})
    win_mass = round(winning.get("normalized_mass", 0.0), 4)
    win_div  = round(winning.get("diversity_score", 0.0), 4)
    win_n    = winning.get("hypothesis_count", 0)

    target_grid = fixture.expected_outputs[0].to_list()

    lines = [
        "### Epistemic decision",
        f"Output margin: {margin:.4f} (low — decision is contested)",
        f"Output entropy: {entropy:.4f} (high — multiple viable outputs)",
        f"My greedy answer ranks #{m0_rank} in the coalition with mass={m0_mass:.4f}.",
        f"The coalition's top output has mass={win_mass:.4f}, diversity={win_div:.4f}, supported by {win_n} hypotheses.",
        "The coalition evidence is substantially stronger than my greedy selection.",
        "Decision: SWITCH",
        "",
        "### Target output",
        _grid_to_text(target_grid),
    ]
    return "\n".join(lines)


def _format_stay_completion(rows: dict[str, Any], fixture: FixtureTask) -> str:
    """
    The SFT completion for a STAY case.
    Format: brief confirmation that greedy is dominant + STAY token + target output.
    """
    m0 = rows["M0"]
    m3 = rows["M3"]
    supports = m3.get("output_supports", [])
    m0_fp = m0.get("selected_output_fingerprint", "")
    margin  = round(m3.get("output_margin", 0.0), 4)
    m0_mass = _m0_coalition_mass(m0_fp, supports)
    m0_rank = _m0_rank_in_coalition(m0_fp, supports)

    target_grid = fixture.expected_outputs[0].to_list()

    lines = [
        "### Epistemic decision",
        f"Output margin: {margin:.4f} (high — decision is clear)",
        f"My greedy answer ranks #{m0_rank} in the coalition with mass={m0_mass:.4f}.",
        "The coalition evidence aligns with my greedy selection.",
        "Decision: STAY",
        "",
        "### Target output",
        _grid_to_text(target_grid),
    ]
    return "\n".join(lines)

# ── Case builders ─────────────────────────────────────────────────────────────

def _load_family_map(manifest_path: Path) -> dict[str, str]:
    if not manifest_path.exists():
        return {}
    return {e["task_id"]: e["family"]
            for e in json.loads(manifest_path.read_text(encoding="utf-8")).get("entries", [])}


def _m0_grid(rows: dict[str, Any], fixture: FixtureTask) -> list[list[int]] | None:
    fp = rows["M0"].get("selected_output_fingerprint", "")
    if not fp:
        return None
    supports = rows.get("R_anchor", rows.get("M3", {})).get("output_supports", [])
    for s in supports:
        if s.get("output_fingerprint") == fp and s.get("output_grid"):
            return s["output_grid"]
    return None


def build_switch_case(fixture: FixtureTask, family: str, rows: dict[str, Any]) -> dict[str, Any]:
    m0, m3 = rows["M0"], rows["M3"]
    anchor = rows.get("R_anchor", m3)
    m0_fp = m0.get("selected_output_fingerprint", "")
    supports = anchor.get("output_supports", [])
    return {
        "task_id": fixture.task_id,
        "family": family,
        "case_type": "SWITCH",
        "prompt": _format_task_prompt(fixture),
        "m0_hypothesis": m0.get("selected_hypothesis", ""),
        "m0_prediction_fingerprint": m0_fp,
        "coalition_evidence": _coalition_evidence(rows),
        "epistemic_signals": {
            "output_entropy": round(m3.get("output_entropy", 0.0), 6),
            "output_margin": round(m3.get("output_margin", 0.0), 6),
            "output_uncertainty": round(m3.get("output_uncertainty", 0.0), 6),
            "distinct_output_classes": m3.get("distinct_output_class_count", 0),
            "m0_output_rank": _m0_rank_in_coalition(m0_fp, supports),
            "m0_coalition_mass": _m0_coalition_mass(m0_fp, supports),
        },
        "decision": "SWITCH",
        "target_output": fixture.expected_outputs[0].to_list(),
        "completion": _format_switch_completion(rows, fixture),
        "extracted_at_utc": datetime.now(timezone.utc).isoformat(),
    }


def build_stay_case(fixture: FixtureTask, family: str, rows: dict[str, Any]) -> dict[str, Any]:
    m0, m3 = rows["M0"], rows["M3"]
    anchor = rows.get("R_anchor", m3)
    m0_fp = m0.get("selected_output_fingerprint", "")
    supports = anchor.get("output_supports", [])
    return {
        "task_id": fixture.task_id,
        "family": family,
        "case_type": "STAY",
        "prompt": _format_task_prompt(fixture),
        "m0_hypothesis": m0.get("selected_hypothesis", ""),
        "m0_prediction_fingerprint": m0_fp,
        "coalition_evidence": _coalition_evidence(rows),
        "epistemic_signals": {
            "output_entropy": round(m3.get("output_entropy", 0.0), 6),
            "output_margin": round(m3.get("output_margin", 0.0), 6),
            "output_uncertainty": round(m3.get("output_uncertainty", 0.0), 6),
            "distinct_output_classes": m3.get("distinct_output_class_count", 0),
            "m0_output_rank": _m0_rank_in_coalition(m0_fp, supports),
            "m0_coalition_mass": _m0_coalition_mass(m0_fp, supports),
        },
        "decision": "STAY",
        "target_output": fixture.expected_outputs[0].to_list(),
        "completion": _format_stay_completion(rows, fixture),
        "extracted_at_utc": datetime.now(timezone.utc).isoformat(),
    }

# ── Main extraction loop ───────────────────────────────────────────────────────

def run_extraction(
    tasks_dir: Path,
    manifest_path: Path,
    output_path: Path,
    *,
    stay_ratio: float = 0.6,
    limit: int | None = None,
    verbose: bool = True,
) -> dict[str, int]:
    """
    Extract SWITCH + STAY cases across all families.

    stay_ratio: fraction of output that should be STAY cases.
    All SWITCH cases are extracted first (they are the signal).
    STAY cases are sampled from control + families where M0 = M3 = correct.
    """
    fixtures = load_fixture_tasks(tasks_dir)
    family_map = _load_family_map(manifest_path)
    rng = random.Random(42)

    if verbose:
        print(f"Loaded {len(fixtures)} fixtures.")
        print(f"Target stay ratio: {stay_ratio:.0%}")
        print()

    stats = {"total": 0, "switch": 0, "stay": 0, "error": 0}
    switch_cases: list[dict[str, Any]] = []
    stay_candidates: list[tuple[FixtureTask, str, dict[str, Any]]] = []

    for i, fixture in enumerate(fixtures):
        if limit and stats["total"] >= limit:
            break
        stats["total"] += 1
        family = family_map.get(fixture.task_id, "unknown")

        try:
            rows = _frozen_task_method_rows(fixture)
        except Exception as exc:
            stats["error"] += 1
            if verbose:
                print(f"  ERROR {fixture.task_id}: {exc}", file=sys.stderr)
            continue

        m0_correct = rows["M0"]["correct"]
        m3_correct = rows["M3"]["correct"]

        # SWITCH: M0 wrong, M3 correct, in a family designed to exercise the mechanism
        if not m0_correct and m3_correct and family in SWITCH_FAMILIES:
            switch_cases.append(build_switch_case(fixture, family, rows))
            stats["switch"] += 1
            if verbose:
                print(f"  SWITCH [{stats['switch']:03d}] {fixture.task_id} family={family}")

        # STAY candidate: M0 correct, M3 correct, all methods agree
        elif m0_correct and m3_correct:
            m0_fp = rows["M0"].get("selected_output_fingerprint", "")
            m3_fp = rows["M3"].get("selected_output_fingerprint", "")
            if m0_fp == m3_fp:  # genuine agreement — no selector confusion
                stay_candidates.append((fixture, family, rows))

        if verbose and stats["total"] % 50 == 0:
            print(f"  ... {stats['total']} processed: {stats['switch']} SWITCH, {len(stay_candidates)} STAY candidates")

    # Sample STAY cases to hit target ratio
    n_switch = len(switch_cases)
    n_stay_target = int(n_switch * stay_ratio / (1 - stay_ratio)) if stay_ratio < 1.0 else len(stay_candidates)
    n_stay_target = min(n_stay_target, len(stay_candidates))
    rng.shuffle(stay_candidates)
    stay_cases = [
        build_stay_case(f, fam, rows)
        for f, fam, rows in stay_candidates[:n_stay_target]
    ]
    stats["stay"] = len(stay_cases)

    # Merge and shuffle
    all_cases = switch_cases + stay_cases
    rng.shuffle(all_cases)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as fh:
        for case in all_cases:
            fh.write(json.dumps(case, ensure_ascii=False) + "\n")

    if verbose:
        print()
        print("=" * 60)
        print(f"Total tasks evaluated  : {stats['total']}")
        print(f"SWITCH cases           : {stats['switch']}")
        print(f"STAY cases             : {stats['stay']}")
        print(f"Total supervision cases: {len(all_cases)}")
        print(f"Errors                 : {stats['error']}")
        print(f"Output                 : {output_path}")
    return stats


def _parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Extract SWITCH/STAY selector supervision cases for ARC-Epistemic SFT v2."
    )
    p.add_argument("--tasks-dir", type=Path, default=DEFAULT_TASKS_DIR)
    p.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    p.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    p.add_argument("--stay-ratio", type=float, default=0.6,
                   help="Target fraction of STAY cases in output (default 0.6)")
    p.add_argument("--limit", type=int, default=None)
    p.add_argument("--quiet", action="store_true")
    return p.parse_args()


def main() -> int:
    args = _parse_args()
    stats = run_extraction(
        tasks_dir=args.tasks_dir,
        manifest_path=args.manifest,
        output_path=args.output,
        stay_ratio=args.stay_ratio,
        limit=args.limit,
        verbose=not args.quiet,
    )
    return 0 if stats["error"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
