#!/usr/bin/env python3
import os
import sys
import glob
import json
import shutil
import subprocess
import time
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
MANIFEST_PATH = BASE_DIR / "family_manifest.seed_v0.json"
TASKS_DIR = BASE_DIR / "tasks_seed_v0"
AUTO_DIR = BASE_DIR / "auto_authored_tasks"

TARGETS = {
    "control": 50,
    "selector_divergence": 50,
    "diversity_sensitive": 50,
    "refinement_composition": 50,
    "hypothesis_revision": 50,
    "causal_disentanglement": 50
}

def load_json(path):
    with open(path, 'r') as f:
        return json.load(f)

def save_json(data, path):
    with open(path, 'w') as f:
        json.dump(data, f, indent=2)

def main():
    if not MANIFEST_PATH.exists():
        print(f"Error: Manifest not found at {MANIFEST_PATH}")
        sys.exit(1)

    manifest = load_json(MANIFEST_PATH)
    
    current_counts = {fam: 0 for fam in TARGETS}
    template_entries = {}
    
    for entry in manifest["entries"]:
        fam = entry.get("family")
        if fam in current_counts:
            current_counts[fam] += 1
        if fam not in template_entries:
            template_entries[fam] = entry

    total_needed = sum(max(0, TARGETS[f] - current_counts[f]) for f in TARGETS)
    if total_needed == 0:
        print("Benchmark is already fully scaled to 200+ tasks!")
        sys.exit(0)
        
    print(f"Goal: Scale to 200 tasks. ({total_needed} missing)")
    print("Connecting to local local LLM to author missing tasks...")

    # Auto-detect the .venv Python or use python3
    venv_python = BASE_DIR.parent.parent / ".venv" / "bin" / "python"
    python_exe = str(venv_python) if venv_python.exists() else "python3"

    for fam, target in TARGETS.items():
        while current_counts[fam] < TARGETS[fam]:
            missing = TARGETS[fam] - current_counts[fam]
            now = datetime.now().strftime("%H:%M:%S")
            print(f"\n[{now}] ====== [ {fam} ] (Need {missing} more tasks) ======")
            
            # Step 1: Call LLM
            print(f"1. Calling LLM Specifier for {fam}...")
            author_script = BASE_DIR / "scripts" / "auto_author.py"
            res = subprocess.run([python_exe, str(author_script), fam])
            
            if res.returncode != 0:
                print("LLM generation failed or returned invalid spec. Retrying...")
                continue
                
            # Find the most recently created JSON in auto_authored_tasks
            json_files = list(AUTO_DIR.glob("*.json"))
            if not json_files:
                print("No JSON was generated. Retrying...")
                continue
            latest_json = max(json_files, key=os.path.getmtime)
            
            # Force the internal JSON 'task_id' to match the generated file stem so validation manifest syncs perfectly.
            try:
                task_data = load_json(latest_json)
                task_data["task_id"] = latest_json.stem
                save_json(task_data, latest_json)
            except Exception as e:
                print(f"Failed to rewrite JSON internal task_id: {e}")
                continue

            # Step 2: Validate the task
            print(f"2. Validating {latest_json.name}...")
            # Set PYTHONPATH to the root directory
            env = os.environ.copy()
            # BASE_DIR is benchmark_package/. parent is competition_submission/. parent.parent is the repo root.
            env["PYTHONPATH"] = str(BASE_DIR.parent.parent)
            
            val_script = BASE_DIR / "scripts" / "validate_seed_benchmark.py"
            val_res = subprocess.run([python_exe, str(val_script), "--task", str(latest_json)], env=env, capture_output=True, text=True)
            
            if val_res.returncode != 0:
                print(f"Validation FAILED for {latest_json.name}:\n{val_res.stderr}")
                print("Discarding task and retrying...")
                latest_json.unlink()
                # Also delete the associated _gen.py file
                gen_file = latest_json.with_name(latest_json.stem + "_gen.py")
                if gen_file.exists(): gen_file.unlink()
                continue
                
            print(f"Validation PASSED!")
            
            # Step 3: Promote to tasks_seed_v0 and Manifest
            print(f"3. Promoting task to official suite...")
            final_path = TASKS_DIR / latest_json.name
            shutil.move(latest_json, final_path)
            
            task_id = latest_json.stem
            new_entry = template_entries[fam].copy()
            new_entry["task_id"] = task_id
            new_entry["notes"] = "Automatically authored via Top-Down LLM Specification Pipeline."
            
            manifest["entries"].append(new_entry)
            save_json(manifest, MANIFEST_PATH)
            
            current_counts[fam] += 1
            total_needed -= 1
            print(f"Success! {fam} progress: {current_counts[fam]}/{TARGETS[fam]}")
            
    print(f"\n✅ Benchmark scaling complete. You now have {len(manifest['entries'])} structurally diverse tasks.")
    print("Next step: Run evaluate_deepseek.py to get the M2/M3 test metrics for KAGGLE_WRITEUP.md!")

if __name__ == "__main__":
    main()
