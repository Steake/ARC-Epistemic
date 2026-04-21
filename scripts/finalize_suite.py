import json
import os
import sys
from pathlib import Path

# Add root to path for imports
sys.path.append(os.getcwd())
from eval.fixtures import load_fixture_tasks
from eval.epistemic_redesign import task_epistemic_detail_markdown

manifest_path = 'competition_submission/benchmark_package/family_manifest.seed_v0.json'
task_dir = 'competition_submission/benchmark_package/tasks_seed_v0'
report_path = 'competition_submission/benchmark_results/seed_v0/task_epistemic_details.md'

# 1. Sync tasks with manifest
print("Syncing tasks with manifest...")
with open(manifest_path, 'r') as f:
    manifest = json.load(f)

manifest_ids = {e['task_id'] for e in manifest['entries']}
current_files = {f.replace('.json', '') for f in os.listdir(task_dir) if f.endswith('.json')}
orphans = current_files - manifest_ids

for o in orphans:
    p = os.path.join(task_dir, o + '.json')
    os.remove(p)
    print(f"Removed orphan: {o}")

# 2. Generate report
print("Generating final epistemic report...")
tasks = load_fixture_tasks(task_dir)
report = task_epistemic_detail_markdown(tasks)
with open(report_path, 'w') as f:
    f.write(report)

print(f"Final Suite Status:")
print(f"- Manifest Tasks: {len(manifest_ids)}")
print(f"- Directory Tasks: {len(tasks)}")
print(f"- Report Generated: {report_path}")
