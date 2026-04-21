from __future__ import annotations

import argparse
import json
from pathlib import Path

from arc_epistemic.eval.fixtures import load_fixture_tasks, load_fixture_task
from arc_epistemic.eval.epistemic_redesign import load_manifest


ROOT = Path(__file__).resolve().parents[1]
TASK_DIR = ROOT / "tasks_seed_v0"
SPLIT_DIR = ROOT / "splits"
MANIFEST_PATH = ROOT / "family_manifest.seed_v0.json"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--task", type=str, help="Validate a single task file")
    args = parser.parse_args()

    if args.task:
        task_path = Path(args.task)
        try:
            fixture = load_fixture_task(task_path)
            if not fixture.expected_outputs:
                print(f"Error: {task_path.name} is missing expected outputs")
                return 1
            # Check for epistemic fields
            with open(task_path, 'r') as f:
                data = json.load(f)
                missing = [field for field in ["philosophical_motivation", "epistemic_chain_of_custody", "skill"] if field not in data]
                if missing:
                    print(f"Error: {task_path.name} is missing epistemic metadata: {missing}")
                    return 1
            print(f"Task {task_path.name} is valid.")
            return 0
        except Exception as e:
            print(f"Error validating {task_path.name}: {e}")
            return 1

    fixtures = load_fixture_tasks(TASK_DIR)
    task_ids = {fixture.task_id for fixture in fixtures}
    if len(task_ids) != len(fixtures):
        raise SystemExit("duplicate task ids detected")

    entries = load_manifest(MANIFEST_PATH)
    manifest_ids = {entry.task_id for entry in entries}
    if task_ids != manifest_ids:
        missing_in_manifest = sorted(task_ids - manifest_ids)
        missing_in_tasks = sorted(manifest_ids - task_ids)
        raise SystemExit(
            "manifest mismatch: "
            f"missing_in_manifest={missing_in_manifest} missing_in_tasks={missing_in_tasks}"
        )

    for split_path in sorted(SPLIT_DIR.glob("*.json")):
        payload = json.loads(split_path.read_text(encoding="utf-8"))
        split_ids = payload.get("task_ids", [])
        unknown = sorted(set(split_ids) - task_ids)
        if unknown:
            raise SystemExit(f"split {split_path.name} references unknown tasks: {unknown}")

    expected_outputs_missing = [fixture.task_id for fixture in fixtures if not fixture.expected_outputs]
    if expected_outputs_missing:
        raise SystemExit(f"fixtures missing expected outputs: {expected_outputs_missing}")

    print(f"validated_seed_benchmark tasks={len(fixtures)} splits={len(list(SPLIT_DIR.glob('*.json')))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
