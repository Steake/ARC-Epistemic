import json
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "family_manifest.seed_v0.json"
SPLITS_DIR = ROOT / "splits"

random.seed(42)

def main():
    with open(MANIFEST_PATH, "r") as f:
        manifest = json.load(f)
        
    tasks_by_family = {}
    all_tasks = set()
    for entry in manifest["entries"]:
        family = entry["family"]
        task_id = entry["task_id"]
        tasks_by_family.setdefault(family, []).append(task_id)
        all_tasks.add(task_id)
        
    # Create all.json
    all_tasks_list = sorted(list(all_tasks))
    with open(SPLITS_DIR / "all.json", "w") as f:
        json.dump({"split": "all", "task_ids": all_tasks_list}, f, indent=2)

    # Create balanced holdout and dev
    holdout_tasks = []
    dev_tasks = []
    
    for family, task_ids in tasks_by_family.items():
        sorted_ids = sorted(task_ids)
        random.shuffle(sorted_ids)
        holdout_tasks.extend(sorted_ids[:5])
        dev_tasks.extend(sorted_ids[5:])
        
    holdout_tasks.sort()
    dev_tasks.sort()
    
    with open(SPLITS_DIR / "blind_holdout_v6_balanced.json", "w") as f:
        json.dump({"split": "blind_holdout_v6_balanced", "task_ids": holdout_tasks}, f, indent=2)

    with open(SPLITS_DIR / "dev.json", "w") as f:
        json.dump({"split": "dev", "task_ids": dev_tasks}, f, indent=2)

    print(f"Generated splits. All: {len(all_tasks_list)}, Dev: {len(dev_tasks)}, Holdout: {len(holdout_tasks)}")

if __name__ == "__main__":
    main()
