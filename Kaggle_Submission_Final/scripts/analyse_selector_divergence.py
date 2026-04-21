#!/usr/bin/env python3
"""
analyse_selector_divergence.py — Oracle vs model decision analysis (no GPU).

Investigates WHY Model B loses on selector_divergence despite +0.04 overall lift.

Key questions:
  1. What fraction of selector_divergence tasks would BENEFIT from SWITCH?
     (oracle: M3_correct=True, M0_correct=False  → SWITCH is optimal)
  2. What fraction have M0 already correct?
     (oracle: M0_correct=True → STAY is optimal, SWITCH hurts)
  3. What is the epistemic signal distribution for tasks where M3>M0 vs M0>M3?
     (do high-entropy / low-margin tasks actually correlate with M3 being better?)
  4. Per-family oracle SWITCH rate — where is SWITCH actually beneficial?
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, "/workspace")
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from arc_epistemic.eval.epistemic_redesign import _frozen_task_method_rows
from arc_epistemic.eval.fixtures import load_fixture_tasks

TASKS_DIR  = Path("/workspace/competition_submission/benchmark_package/tasks_seed_v0")
MANIFEST   = Path("/workspace/competition_submission/benchmark_package/family_manifest.seed_v0.json")
OUTPUT     = Path("/workspace/results/selector_divergence_analysis.json")

FAMILIES = ["control", "selector_divergence", "diversity_sensitive",
            "hypothesis_revision", "refinement_composition", "causal_disentanglement"]


def main():
    # Load fixtures + family map
    fixtures = load_fixture_tasks(TASKS_DIR)
    manifest = json.loads(MANIFEST.read_text())
    family_map = {e["task_id"]: e["family"] for e in manifest.get("entries", [])}

    print(f"Loaded {len(fixtures)} fixtures\n")

    # Per-family oracle stats
    stats: dict[str, dict] = defaultdict(lambda: {
        "n": 0,
        "m0_correct": 0,        # M0 right (STAY is optimal)
        "m3_correct": 0,        # M3 right
        "both_correct": 0,      # Both right (SWITCH wastes nothing but gains nothing)
        "neither_correct": 0,   # Both wrong (SWITCH can't help)
        "switch_beneficial": 0, # M3 right, M0 wrong  → SWITCH should be called
        "stay_beneficial": 0,   # M0 right, M3 wrong  → STAY should be called
        # Epistemic signal accumulators for where SWITCH IS beneficial
        "switch_ben_entropy": [],
        "switch_ben_margin": [],
        # Epistemic signal accumulators for where STAY IS better
        "stay_better_entropy": [],
        "stay_better_margin":  [],
    })

    errors = 0
    for i, fixture in enumerate(fixtures):
        family = family_map.get(fixture.task_id, "unknown")
        try:
            rows = _frozen_task_method_rows(fixture)
            m0_ok = bool(rows["M0"].get("correct", False))
            m3_ok = bool(rows["M3"].get("correct", False))

            st = stats[family]
            st["n"] += 1
            if m0_ok: st["m0_correct"] += 1
            if m3_ok: st["m3_correct"] += 1
            if m0_ok and m3_ok:  st["both_correct"]    += 1
            if not m0_ok and not m3_ok: st["neither_correct"] += 1

            # Oracle decision
            entropy = rows["M3"].get("output_entropy",  0.0)
            margin  = rows["M3"].get("output_margin",   0.0)

            if m3_ok and not m0_ok:
                st["switch_beneficial"] += 1
                st["switch_ben_entropy"].append(entropy)
                st["switch_ben_margin"].append(margin)
            elif m0_ok and not m3_ok:
                st["stay_beneficial"] += 1
                st["stay_better_entropy"].append(entropy)
                st["stay_better_margin"].append(margin)

        except Exception as exc:
            print(f"  ERROR {fixture.task_id}: {exc}", file=sys.stderr)
            errors += 1

        if (i + 1) % 100 == 0:
            print(f"  Processed {i+1}/{len(fixtures)}", flush=True)

    # Summarise
    report = {}
    print("\n" + "=" * 72)
    print(f"{'Family':<30} {'n':>5} {'M3>M0':>8} {'M0>M3':>8} {'OracleSwitch%':>14} {'M3acc':>7} {'M0acc':>7}")
    print("-" * 72)
    for family in FAMILIES:
        st = stats[family]
        n  = st["n"]
        if n == 0:
            continue
        sw_ben = st["switch_beneficial"]
        sta_ben = st["stay_beneficial"]
        oracle_switch_pct = 100 * sw_ben / n
        m3_acc = 100 * st["m3_correct"] / n
        m0_acc = 100 * st["m0_correct"] / n

        # Signal stats for SWITCH-beneficial tasks
        def avg(lst): return round(sum(lst)/len(lst), 4) if lst else 0.0
        sw_ent_avg = avg(st["switch_ben_entropy"])
        sw_mar_avg = avg(st["switch_ben_margin"])
        sta_ent_avg = avg(st["stay_better_entropy"])
        sta_mar_avg = avg(st["stay_better_margin"])

        print(f"{family:<30} {n:>5} {sw_ben:>8} {sta_ben:>8} {oracle_switch_pct:>13.1f}% {m3_acc:>6.1f}% {m0_acc:>6.1f}%")

        report[family] = {
            "n": n,
            "m0_correct": st["m0_correct"],
            "m3_correct": st["m3_correct"],
            "both_correct": st["both_correct"],
            "neither_correct": st["neither_correct"],
            "switch_beneficial": sw_ben,
            "stay_beneficial": sta_ben,
            "oracle_switch_pct": round(oracle_switch_pct, 2),
            "m3_acc": round(m3_acc, 2),
            "m0_acc": round(m0_acc, 2),
            "switch_ben_signals": {
                "avg_entropy": sw_ent_avg,
                "avg_margin": sw_mar_avg,
            },
            "stay_better_signals": {
                "avg_entropy": sta_ent_avg,
                "avg_margin": sta_mar_avg,
            },
        }

    print("=" * 72)
    print(f"\nTotal errors: {errors}")

    # selector_divergence deep dive
    sd = report.get("selector_divergence", {})
    if sd:
        n = sd["n"]
        print(f"\n--- selector_divergence deep dive ---")
        print(f"  n                 = {n}")
        print(f"  M0 accuracy       = {sd['m0_acc']:.1f}%   (STAY gives this)")
        print(f"  M3 accuracy       = {sd['m3_acc']:.1f}%   (always-SWITCH gives this)")
        print(f"  Both correct      = {sd['both_correct']}   ({100*sd['both_correct']/n:.1f}%)")
        print(f"  Neither correct   = {sd['neither_correct']}   ({100*sd['neither_correct']/n:.1f}%)")
        print(f"  SWITCH beneficial = {sd['switch_beneficial']}   ({sd['oracle_switch_pct']:.1f}%)  ← oracle SWITCH rate")
        print(f"  STAY  beneficial  = {sd['stay_beneficial']}   ({100*sd['stay_beneficial']/n:.1f}%)  ← oracle STAY rate")
        print(f"\n  Signal averages when SWITCH is correct:")
        print(f"    entropy = {sd['switch_ben_signals']['avg_entropy']:.4f}")
        print(f"    margin  = {sd['switch_ben_signals']['avg_margin']:.4f}")
        print(f"\n  Signal averages when STAY is correct:")
        print(f"    entropy = {sd['stay_better_signals']['avg_entropy']:.4f}")
        print(f"    margin  = {sd['stay_better_signals']['avg_margin']:.4f}")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(report, indent=2))
    print(f"\nSaved to {OUTPUT}")


if __name__ == "__main__":
    main()
