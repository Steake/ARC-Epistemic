from __future__ import annotations

import json
from pathlib import Path

from arc_epistemic.eval.fixtures import load_fixture_tasks
from arc_epistemic.eval.epistemic_redesign import load_manifest


ROOT = Path(__file__).resolve().parents[1]
TASK_DIR = ROOT / "tasks_seed_v0"
SPLIT_DIR = ROOT / "splits"
MANIFEST_PATH = ROOT / "family_manifest.seed_v0.json"


def main() -> int:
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
