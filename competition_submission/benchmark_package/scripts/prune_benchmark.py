#!/usr/bin/env python3
"""Prune the benchmark suite to exactly 1000 tasks with tiered distribution.

Standard distribution for 1000 tasks:
- selector_divergence: 225 (75x T1, 75x T2, 75x T3)
- control: 225 (75x T1, 75x T2, 75x T3)
- refinement_composition: 225 (75x T1, 75x T2, 75x T3)
- diversity_sensitive: 225 (75x T1, 75x T2, 75x T3)
- causal_disentanglement: 50 (T3)
- hypothesis_revision: 50 (T3)
TOTAL: 1000 tasks.
"""
import json
import os
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TASKS_DIR = ROOT / "tasks_seed_v0"
MANIFEST_PATH = ROOT / "family_manifest.seed_v0.json"

TARGET_DIST = {
    "selector_divergence": {1: 75, 2: 75, 3: 75},
    "control": {1: 75, 2: 75, 3: 75},
    "refinement_composition": {1: 75, 2: 75, 3: 75},
    "diversity_sensitive": {1: 75, 2: 75, 3: 75},
    "causal_disentanglement": {1: 0, 2: 0, 3: 50},
    "hypothesis_revision": {1: 0, 2: 0, 3: 50},
}

def main():
    if not MANIFEST_PATH.exists():
        print("Manifest logic error.")
        return 1

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    entries = manifest["entries"]
    
    # 1. Group by (family, tier)
    groups = {}
    for e in entries:
        fam = e["family"]
        tier = e.get("tier", 3)
        groups.setdefault((fam, tier), []).append(e)

    # 2. Select survivors
    survivors = []
    rng = random.Random(42) # Deterministic pruning
    
    for (fam, tier), target in [( (f, t), c ) for f, ds in TARGET_DIST.items() for t, c in ds.items()]:
        pool = groups.get((fam, tier), [])
        if len(pool) < target:
            print(f"WARNING: Under-filled group ({fam}, T{tier}): {len(pool)}/{target}")
            survivors.extend(pool)
        else:
            # Sort by ID for deterministic shuffle
            pool.sort(key=lambda x: x["task_id"])
            selected = rng.sample(pool, target)
            survivors.extend(selected)

    # 3. Finalize
    survivor_ids = {e["task_id"] for e in survivors}
    print(f"Pruned {len(entries)} down to {len(survivors)} survivor tasks.")

    # 4. Cleanup FS
    all_files = list(TASKS_DIR.glob("*.json"))
    deleted = 0
    for p in all_files:
        tid = p.stem
        if tid not in survivor_ids:
            p.unlink()
            deleted += 1
    
    print(f"Deleted {deleted} redundant JSON files.")

    # 5. Update Manifest
    manifest["entries"] = survivors
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Updated manifest: {MANIFEST_PATH.name}")

    # Distribution Report
    print("\n=== Final Distribution ===")
    counts = {}
    for e in survivors:
        f = e["family"]
        t = e.get("tier", 3)
        counts[(f, t)] = counts.get((f, t), 0) + 1
    
    for f in sorted(TARGET_DIST.keys()):
        row = [f"  {f:25s}"]
        for t in (1, 2, 3):
            row.append(f"T{t}: {counts.get((f, t), 0):3d}")
        print(" ".join(row))

    return 0

if __name__ == "__main__":
    main()
