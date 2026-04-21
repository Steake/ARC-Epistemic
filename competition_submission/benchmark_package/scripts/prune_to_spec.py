import json
import os
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]
TASKS_DIR = ROOT / "tasks_seed_v0"
MANIFEST_PATH = ROOT / "family_manifest.seed_v0.json"

TIERS = [1, 2, 3]
SEARCH_FAMILIES = ["control", "diversity_sensitive", "refinement_composition", "selector_divergence"]
FIXED_FAMILIES = ["causal_disentanglement", "hypothesis_revision"]

TARGET_PER_TIER = 75
TARGET_FIXED = 50

def main():
    if not MANIFEST_PATH.exists():
        print("Manifest not found.")
        return 1
    
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    entries = manifest.get("entries", [])
    
    # Group by (family, tier)
    groups = defaultdict(list)
    for entry in entries:
        groups[(entry["family"], entry.get("tier", 3))].append(entry)
    
    final_entries = []
    
    # 1. Process Fixed Families
    for fam in FIXED_FAMILIES:
        # These are all T3 by convention in their scripts
        group = groups[(fam, 3)]
        final_entries.extend(group[:TARGET_FIXED])
        print(f"Fixed family {fam}: kept {len(group[:TARGET_FIXED])}/{len(group)}")
        
    # 2. Process Searchable Families
    for fam in SEARCH_FAMILIES:
        for t in TIERS:
            group = groups[(fam, t)]
            final_entries.extend(group[:TARGET_PER_TIER])
            print(f"Search family {fam} T{t}: kept {len(group[:TARGET_PER_TIER])}/{len(group)}")
            
    # 3. Save new Manifest
    new_manifest = {
        "metadata": {
            "version": "v2.0.0-final",
            "total_tasks": len(final_entries),
            "description": "Final ARC-Epistemic v2 Seed Dataset (1000 tasks). Pruned to spec."
        },
        "entries": final_entries
    }
    MANIFEST_PATH.write_text(json.dumps(new_manifest, indent=2), encoding="utf-8")
    
    # 4. Sync Directory (Delete unlisted files)
    all_final_ids = {e["task_id"] for e in final_entries}
    total_deleted = 0
    for path in TASKS_DIR.glob("*.json"):
        if path.stem not in all_final_ids:
            path.unlink()
            total_deleted += 1
            
    print(f"\nPruning complete.")
    print(f"Final Manifest entries: {len(final_entries)}")
    print(f"Deleted from disk: {total_deleted} tasks")
    print(f"Remaining on disk: {len(list(TASKS_DIR.glob('*.json')))}")
    
    return 0

if __name__ == "__main__":
    main()
