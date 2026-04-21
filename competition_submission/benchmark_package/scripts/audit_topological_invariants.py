#!/usr/bin/env python3
"""Audit script for Topological Invariants in ARC-Epistemic v2.

Verifies that:
1. selector_divergence tasks have 'Structural Aliasing' (multiple valid interpretations).
2. diversity_sensitive tasks have 'Asymmetric Structural Aliasing' (redundant decoy rules).
3. control tasks have 'Zero Aliasing' (unambiguous mapping).
"""
import json
import os
import sys
from pathlib import Path

# Setup PYTHONPATH
ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from arc_epistemic.solver.parser import load_tasks
from arc_epistemic.solver.agents import FULL_COAGENCY_CONFIG, run_coagency_loop

def audit_task(task_path: Path, expected_family: str):
    try:
        task_dict = load_tasks(task_path)
    except Exception as e:
        return {"id": task_path.stem, "status": "error", "reason": f"could not load task: {e}"}
    
    if not task_dict:
        return {"id": task_path.stem, "status": "error", "reason": "empty task dict"}
    
    # load_tasks returns {id: task}
    task = list(task_dict.values())[0]
    # Run a deep search to find ALL valid hypotheses
    result = run_coagency_loop(task, config=FULL_COAGENCY_CONFIG)
    ranked = result.ranked_hypotheses
    
    # Analyze the 'Interpretations' (Topological Invariants)
    unique_outputs = set()
    valid_hypotheses = [h for h in ranked if h.contradiction_count == 0]
    
    for h in valid_hypotheses:
        for t in task.test:
            out = h.transform(t.input)
            if out:
                unique_outputs.add(out.cache_key())

    metrics = {
        "id": task_path.stem,
        "family": expected_family,
        "num_valid_hypotheses": len(valid_hypotheses),
        "num_unique_outputs": len(unique_outputs),
    }

    # Validation Logic based on AUTHORING_METHODOLOGY.md
    if expected_family == "selector_divergence":
        # REQ: Structural Aliasing (Multiple valid interpretations)
        if len(unique_outputs) >= 2:
            metrics["status"] = "PASS"
        else:
            metrics["status"] = "FAIL"
            metrics["reason"] = "No structural aliasing found (single unambiguous output)"
            
    elif expected_family == "diversity_sensitive":
        # REQ: Asymmetric Aliasing (Redundant decoys)
        # We look for many hypotheses pointing to the same WRONG output
        # (This is more complex to audit mechanically, but we can check for >2 hypotheses)
        if len(valid_hypotheses) >= 4 and len(unique_outputs) >= 2:
            metrics["status"] = "PASS"
        else:
            metrics["status"] = "FAIL"
            metrics["reason"] = "Insufficient hypothesis diversity for redundant decoy check"
            
    elif expected_family == "control":
        # REQ: Zero Aliasing (Unambiguous)
        if len(unique_outputs) <= 1:
            metrics["status"] = "PASS"
        else:
            metrics["status"] = "FAIL"
            metrics["reason"] = "Presence of aliasing in control task"
    else:
        metrics["status"] = "SKIPPED"

    return metrics

def main():
    manifest_path = Path("competition_submission/benchmark_package/family_manifest.seed_v0.json")
    if not manifest_path.exists():
        print("Manifest not found.")
        return 1
    
    manifest_data = json.loads(manifest_path.read_text())
    entries = manifest_data.get("entries", [])
    tasks_dir = Path("competition_submission/benchmark_package/tasks_seed_v0")
    
    results = []
    print(f"Auditing {len(entries)} tasks for Topological Invariants...")
    
    # Audit a representative sample or all if fast enough
    for entry in entries:
        task_id = entry["task_id"]
        family = entry["family"]
        task_path = tasks_dir / f"{task_id}.json"
        if not task_path.exists(): 
            print(f"Warning: task file {task_path} not found.")
            continue
        
        res = audit_task(task_path, family)
        results.append(res)
        print(f"[{res['status']}] {task_id:25s} | Family: {family:20s} | Invariant: {res.get('reason', 'OK')}")

    # Summary report
    summary = {
        "total": len(results),
        "pass": len([r for r in results if r["status"] == "PASS"]),
        "fail": len([r for r in results if r["status"] == "FAIL"]),
    }
    Path("REPORTS/TOPOLOGICAL_AUDIT.json").parent.mkdir(exist_ok=True)
    Path("REPORTS/TOPOLOGICAL_AUDIT.json").write_text(json.dumps(results, indent=2))
    
    print("\n=== Audit Summary ===")
    print(f"Total Tasks: {summary['total']}")
    print(f"Pass Rate:   {summary['pass'] / summary['total']:.1%}")
    print(f"Failures:    {summary['fail']}")
    
    if summary["fail"] > 0:
        print("\nReview FAILURES in REPORTS/TOPOLOGICAL_AUDIT.json")

if __name__ == "__main__":
    main()
