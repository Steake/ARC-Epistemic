#!/usr/bin/env python3
"""Consolidate candidate tasks from search scripts into the benchmark task suite.

Reads each candidate_*.json produced by search_*_candidates.py, deduplicates
against the existing tasks_seed_v0/ directory, copies the task JSON files, and
appends the manifest entries. Prints a summary of family counts before and after.

Usage:
    PYTHONPATH=<repo_root> python3 consolidate_candidates.py [--dry-run]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TASKS_DIR = ROOT / "tasks_seed_v0"
MANIFEST_PATH = ROOT / "family_manifest.seed_v0.json"

CANDIDATE_FILES = [
    (ROOT / "candidate_selector_tasks.json", "selector_divergence"),
    (ROOT / "candidate_control_tasks.json", "control"),
    (ROOT / "candidate_refinement_tasks.json", "refinement_composition"),
    (ROOT / "candidate_diversity_tasks.json", "diversity_sensitive"),
]

FAMILY_MECHANISMS: dict[str, dict[str, str]] = {
    "selector_divergence": {
        "intended_primary_mechanism": "output-class coalition diverges between M0 single-best and M2 output-mass selector on the test input",
        "intended_multiple_hypotheses_expected": "high",
        "intended_multiple_output_classes_expected": "high",
        "intended_selector_disagreement_expected": "yes",
        "intended_small_margin_expected": "yes",
    },
    "control": {
        "intended_primary_mechanism": "single-clear transform with no meaningful selector divergence",
        "intended_multiple_hypotheses_expected": "low",
        "intended_multiple_output_classes_expected": "low",
        "intended_selector_disagreement_expected": "no",
        "intended_small_margin_expected": "no",
    },
    "refinement_composition": {
        "intended_primary_mechanism": "composed transform recovered only via refinement; single-step hypothesis generation underspecifies the rule",
        "intended_multiple_hypotheses_expected": "high",
        "intended_multiple_output_classes_expected": "high",
        "intended_selector_disagreement_expected": "possible",
        "intended_small_margin_expected": "possible",
    },
    "diversity_sensitive": {
        "intended_primary_mechanism": "correct output is selected only when diversity-aware reranking is applied; mass-only selector is misled by a dominant incorrect coalition",
        "intended_multiple_hypotheses_expected": "high",
        "intended_multiple_output_classes_expected": "high",
        "intended_selector_disagreement_expected": "yes_m2_m3",
        "intended_small_margin_expected": "yes",
    },
}


def _task_hash(payload: dict) -> str:
    """Hash train+test grids to detect duplicates regardless of task_id."""
    key = json.dumps(
        {
            "train": payload.get("train", []),
            "test": payload.get("test", []),
        },
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(key.encode()).hexdigest()[:16]


def _existing_task_ids(manifest: dict) -> set[str]:
    return {entry["task_id"] for entry in manifest.get("entries", [])}


def _existing_grid_hashes(tasks_dir: Path) -> set[str]:
    hashes: set[str] = set()
    for path in tasks_dir.glob("*.json"):
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
            hashes.add(_task_hash(payload))
        except Exception:
            pass
    return hashes


def _family_counts(manifest: dict) -> dict[str, int]:
    counts: dict[str, int] = {}
    for entry in manifest.get("entries", []):
        fam = entry.get("family", "unknown")
        counts[fam] = counts.get(fam, 0) + 1
    return counts


def _make_manifest_entry(task_id: str, family: str, latent_family: str, notes: str, tier: int) -> dict:
    meta = FAMILY_MECHANISMS.get(family, FAMILY_MECHANISMS["control"])
    return {
        "task_id": task_id,
        "family": family,
        "tier": tier,
        **meta,
        "notes": notes or f"Search candidate promoted by consolidate_candidates.py; latent_family={latent_family}.",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Consolidate search candidates into the benchmark suite.")
    parser.add_argument("--dry-run", action="store_true", help="Print what would happen without writing files.")
    args = parser.parse_args(argv)
    dry_run = args.dry_run

    if not TASKS_DIR.exists():
        print(f"ERROR: tasks_seed_v0 not found at {TASKS_DIR}", file=sys.stderr)
        return 1
    if not MANIFEST_PATH.exists():
        print(f"ERROR: manifest not found at {MANIFEST_PATH}", file=sys.stderr)
        return 1

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    existing_ids = _existing_task_ids(manifest)
    existing_hashes = _existing_grid_hashes(TASKS_DIR)

    # Pre-load existing tasks on disk into the manifest if not already present
    promoted_from_disk = 0
    for path in TASKS_DIR.glob("*.json"):
        task_id = path.stem
        if task_id not in existing_ids:
            try:
                payload = json.loads(path.read_text(encoding="utf-8"))
                # Guess family from id
                family = "unknown"
                families = [
                    "causal_disentanglement", "hypothesis_revision", "control", 
                    "diversity_sensitive", "refinement_composition", "selector_divergence"
                ]
                for f in families:
                    # Check for full name or search prefix (e.g. search_selector)
                    if f in task_id or (f[:8] in task_id and "search" in task_id):
                        family = f
                        break
                
                tier = len(payload.get("train", []))
                entry = _make_manifest_entry(task_id, family, family, "Existing task from disk", tier)
                manifest["entries"].append(entry)
                existing_ids.add(task_id)
                promoted_from_disk += 1
            except: continue
    
    if promoted_from_disk:
        print(f"Auto-added {promoted_from_disk} existing disk tasks to manifest.\n")

    new_entries: list[dict] = []
    promoted = 0
    skipped_dup_id = 0
    skipped_dup_grid = 0
    missing_files = 0

    for cand_path, family in CANDIDATE_FILES:
        if not cand_path.exists():
            print(f"SKIP (not found): {cand_path.name}")
            continue

        data = json.loads(cand_path.read_text(encoding="utf-8"))
        candidates: list[dict] = data.get("found", [])
        print(f"Processing {cand_path.name}: {len(candidates)} candidates (family={family})")

        for i, record in enumerate(candidates):
            payload = record.get("payload", {})
            if not payload:
                missing_files += 1
                continue

            orig_id = record.get("task_id", f"{family}_search_{i:05d}")
            latent = record.get("latent_family", family)
            notes = payload.get("golden", {}).get("notes", "")

            # Generate a stable task_id from a hash of the grid content
            grid_hash = _task_hash(payload)
            task_id = f"search_{family[:8]}_{grid_hash}"

            if task_id in existing_ids:
                skipped_dup_id += 1
                continue
            if grid_hash in existing_hashes:
                skipped_dup_grid += 1
                continue

            dest = TASKS_DIR / f"{task_id}.json"
            write_payload = dict(payload)
            write_payload["task_id"] = task_id

            if not dry_run:
                dest.write_text(json.dumps(write_payload, indent=2), encoding="utf-8")
            else:
                print(f"  [DRY-RUN] Would write {dest.name}")

            tier = len(payload.get("train", []))
            entry = _make_manifest_entry(task_id, family, latent, notes, tier)
            new_entries.append(entry)
            existing_ids.add(task_id)
            existing_hashes.add(grid_hash)
            promoted += 1

    if new_entries and not dry_run:
        manifest["entries"].extend(new_entries)
        MANIFEST_PATH.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        print(f"\nManifest updated: {len(manifest['entries'])} total entries.")

    print(f"\n=== Consolidation summary ===")
    print(f"  Promoted:          {promoted}")
    print(f"  Skipped (dup id):  {skipped_dup_id}")
    print(f"  Skipped (dup grid):{skipped_dup_grid}")
    print(f"  Missing payload:   {missing_files}")
    print(f"  Dry run:           {dry_run}")

    print("\n=== Updated family/tier distribution ===")
    final_manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8")) if not dry_run else manifest
    
    # Calculate detailed stats
    stats: dict[tuple[str, int], int] = {}
    for entry in final_manifest["entries"]:
        fam = entry.get("family", "unknown")
        tier = entry.get("tier", 3)
        stats[(fam, tier)] = stats.get((fam, tier), 0) + 1
        
    for fam in sorted({k[0] for k in stats.keys()}):
        row = [f"  {fam:25s}"]
        for t in (1, 2, 3):
            row.append(f"T{t}: {stats.get((fam, t), 0):3d}")
        print(" ".join(row))
    
    total = len(final_manifest["entries"])
    print(f"\n  TOTAL TASKS: {total}  (deficit to 1000: {max(0, 1000 - total)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
