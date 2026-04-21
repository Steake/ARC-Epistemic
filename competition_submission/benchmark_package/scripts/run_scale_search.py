#!/usr/bin/env python3
"""High-performance parallel search runner for ARC-Epistemic v2.

Uses multiprocessing to utilize all available CPU cores for task generation
and solver evaluation. Dramatically speeds up the search for 1000 tasks.

Features:
- Multiprocessing via ProcessPoolExecutor
- Incremental checkpointing (progress survives interrupts)
- Cross-process deduplication
- Automatic family balancing
- Tiered search (Difficulty Stratification: Tier 1, 2, 3)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import sys
import time
from concurrent.futures import ProcessPoolExecutor, wait, FIRST_COMPLETED
from pathlib import Path
from typing import Any

# ---------------------------------------------------------------------------
# Worker Environment Setup
# ---------------------------------------------------------------------------
ROOT_PKG = Path(__file__).resolve().parents[3]
# Ensure absolute path is in sys.path for worker sub-processes
if str(ROOT_PKG) not in sys.path:
    sys.path.insert(0, str(ROOT_PKG))

from arc_epistemic.utils.grid import Grid  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "family_manifest.seed_v0.json"
CANDIDATE_ROOT = ROOT

FAMILY_FILES = {
    "selector_divergence": CANDIDATE_ROOT / "candidate_selector_tasks.json",
    "control": CANDIDATE_ROOT / "candidate_control_tasks.json",
    "refinement_composition": CANDIDATE_ROOT / "candidate_refinement_tasks.json",
    "diversity_sensitive": CANDIDATE_ROOT / "candidate_diversity_tasks.json",
}

# Global dictionary to hold loaded modules in workers
SEARCH_MODULES: dict[str, Any] = {}


def _worker_init():
    """Import search modules once per worker process."""
    import importlib.util

    scripts = {
        "selector_divergence": "search_selector_candidates.py",
        "control": "search_control_candidates.py",
        "refinement_composition": "search_refinement_candidates.py",
        "diversity_sensitive": "search_diversity_candidates.py",
    }
    
    for family, filename in scripts.items():
        path = ROOT / "scripts" / filename
        if not path.exists():
            continue
        # Use a unique name for the module to avoid conflicts
        module_name = f"search_{family}"
        spec = importlib.util.spec_from_file_location(module_name, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        SEARCH_MODULES[family] = mod


def _search_batch(family: str, num_attempts: int, num_train: int, seed: int) -> tuple[list[dict], int]:
    """Execute a batch of search attempts in a worker process."""
    mod = SEARCH_MODULES.get(family)
    if not mod:
        return [], num_attempts
    
    # Set the tier (number of training examples for generators that support it)
    mod.NUM_TRAIN = num_train
    
    # Reseed the module-level RNG for this process
    if hasattr(mod, "RNG"):
        mod.RNG.seed(seed)
    
    # Map family to its generator list
    generators = []
    if family == "selector_divergence":
        generators = [
            mod.generate_crop_coalition, mod.generate_crop_coalition,
            mod.generate_translate_coalition, mod.generate_translate_coalition,
            mod.generate_symmetry_coalition, mod.generate_symmetry_coalition, mod.generate_symmetry_coalition,
            mod.generate_largest_object_coalition,
        ]
    elif family == "control":
        generators = [
            mod.generate_color_candidate, mod.generate_translate_candidate,
            mod.generate_crop_candidate, mod.generate_symmetry_candidate,
            mod.generate_identity_candidate,
        ]
    elif family == "refinement_composition":
        for sym_name, sym_fn in mod.SYMMETRIES:
            generators.append(lambda n=sym_name, f=sym_fn: mod._build_symmetry_crop_candidate(n, f))
            generators.append(lambda n=sym_name, f=sym_fn: mod._build_colormap_symmetry_candidate(n, f))
            generators.append(lambda n=sym_name, f=sym_fn: mod._build_symmetry_translate_candidate(n, f))
    elif family == "diversity_sensitive":
        for sym in ("flip_horizontal", "flip_vertical", "rotate180"):
            generators.append(lambda s=sym: mod._build_crop_candidate(s))
            generators.append(lambda s=sym: mod._build_largest_object_candidate(s))
            generators.append(lambda s=sym: mod._build_translate_candidate(s))

    found_in_batch = []
    import random
    rng = random.Random(seed + 1)
    
    for _ in range(num_attempts):
        gen = rng.choice(generators)
        try:
            candidate = gen()
            if candidate is None:
                continue
            
            task_id = f"worker_{os.getpid()}_{time.time_ns()}"
            record = mod.score_candidate(task_id, candidate)
            
            if mod.good(record):
                found_in_batch.append(record)
        except Exception:
            continue
            
    return found_in_batch, num_attempts


def _task_hash(payload: dict) -> str:
    key = json.dumps(
        {
            "train": payload.get("train", []),
            "test": payload.get("test", []),
        },
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(key.encode()).hexdigest()[:16]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=7)
    parser.add_argument("--batch-size", type=int, default=100)
    args = parser.parse_args()

    # Targets: 225 per searchable family (75 per Tier 1, 2, 3)
    SEARCH_FAMILIES = list(FAMILY_FILES.keys())
    TIERS = [1, 2, 3]
    TARGET_PER_TIER = 75
    
    # Track existing candidates by (family, num_train, grid_hash)
    found_by_family_tier: dict[tuple[str, int], list[dict]] = {}
    existing_hashes: set[str] = set()
    
    # 1. Load promoted tasks
    tasks_dir = ROOT / "tasks_seed_v0"
    if tasks_dir.exists():
        for path in tasks_dir.glob("*.json"):
            try:
                payload = json.loads(path.read_text(encoding="utf-8"))
                existing_hashes.add(_task_hash(payload))
            except: continue

    # 2. Load unpromoted candidates
    for family, file_path in FAMILY_FILES.items():
        if not file_path.exists(): continue
        try:
            data = json.loads(file_path.read_text(encoding="utf-8"))
            for record in data.get("found", []):
                h = _task_hash(record["payload"])
                if h in existing_hashes: continue
                
                n_train = len(record["payload"].get("train", []))
                found_by_family_tier.setdefault((family, n_train), []).append(record)
                existing_hashes.add(h)
        except: continue

    print("=== Current Candidate counts (Tiered) ===")
    for (fam, tier), records in sorted(found_by_family_tier.items()):
        print(f"  {fam:25s} T{tier}: {len(records)}")
    
    def get_deficit_tasks():
        deficits = []
        for fam in SEARCH_FAMILIES:
            for tier in TIERS:
                if len(found_by_family_tier.get((fam, tier), [])) < TARGET_PER_TIER:
                    deficits.append((fam, tier))
        return deficits

    curr_deficits = get_deficit_tasks()
    if not curr_deficits:
        print("\nAll tiers for all searchable families satisfied.")
        return 0

    print(f"\nStarting parallel search with {args.workers} workers.")
    start_run = time.time()
    attempts = 0
    last_checkpoint = time.time()

    with ProcessPoolExecutor(max_workers=args.workers, initializer=_worker_init) as executor:
        # futures maps future to (family, tier)
        futures: dict[Any, tuple[str, int]] = {}
        active_batches = 0

        def dispatch_batch():
            nonlocal active_batches
            deficits = get_deficit_tasks()
            if deficits and active_batches < args.workers * 2:
                fam, tier = random.choice(deficits)
                fut = executor.submit(_search_batch, fam, args.batch_size, tier, random.randint(0, 10**9))
                futures[fut] = (fam, tier)
                active_batches += 1
                return True
            return False

        # Initial fill
        for _ in range(args.workers * 2):
            dispatch_batch()

        while futures:
            done, _ = wait(futures.keys(), return_when=FIRST_COMPLETED)
            
            for d in done:
                fam_batch, tier_batch = futures.pop(d)
                active_batches -= 1
                
                try:
                    new_records, batch_attempts = d.result()
                    attempts += batch_attempts
                    
                    found_new = 0
                    for rec in new_records:
                        h = _task_hash(rec["payload"])
                        if h in existing_hashes: continue
                        
                        n_train = len(rec["payload"].get("train", []))
                        if n_train != tier_batch: continue # Safety check
                        
                        if len(found_by_family_tier.get((fam_batch, n_train), [])) < TARGET_PER_TIER:
                            found_by_family_tier.setdefault((fam_batch, n_train), []).append(rec)
                            existing_hashes.add(h)
                            found_new += 1
                    
                    if found_new:
                        total = sum(len(v) for v in found_by_family_tier.values())
                        print(f"[{time.strftime('%H:%M:%S')}] +{found_new} tasks for {fam_batch} T{tier_batch}. Total: {total}")
                except Exception as e:
                    print(f"Worker error in {fam_batch} T{tier_batch}: {e}")
                
                # Report aggregate progress every ~1000 attempts
                if attempts % 1000 == 0:
                    rate = attempts / (time.time() - start_run)
                    print(f"  ... attempts={attempts} rate={rate:.1f} a/s")

                # Refill pipeline
                dispatch_batch()

            # Periodic checkpoint
            if time.time() - last_checkpoint > 30:
                for fam in SEARCH_FAMILIES:
                    records = []
                    for t in TIERS:
                        records.extend(found_by_family_tier.get((fam, t), []))
                    if records:
                        Path(FAMILY_FILES[fam]).write_text(json.dumps({"found": records}, indent=2), encoding="utf-8")
                last_checkpoint = time.time()

        # Final save
        for fam in SEARCH_FAMILIES:
            records = []
            for t in TIERS:
                records.extend(found_by_family_tier.get((fam, t), []))
            Path(FAMILY_FILES[fam]).write_text(json.dumps({"found": records}, indent=2), encoding="utf-8")

    print(f"\nSearch complete. Total attempts: {attempts}. Total candidates: {sum(len(v) for v in found_by_family_tier.values())}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
