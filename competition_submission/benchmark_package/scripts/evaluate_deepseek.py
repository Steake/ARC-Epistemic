#!/usr/bin/env python3
import json
import os
import sys
import glob
from collections import Counter
import re

try:
    from openai import OpenAI
    import time
except ImportError:
    print("Please install the openai package: pip install openai")
    sys.exit(1)

# Local OpenAI-compatible endpoint
# Usage: python3 evaluate_deepseek.py
client = OpenAI(
    api_key=os.environ.get("OPENAI_API_KEY", "any-value"),
    base_url="http://localhost:8964/v1"
)

PROMPT_TEMPLATE = """You are an expert abstract grid reasoning solver. 
You will be provided with a few training input/output grid pairs, where the numbers 0-9 represent colors.
Find the underlying transformation rule and apply it to the final TEST INPUT grid.

Return your thoughts inside a <rule>...</rule> block. Describe the transformation rule precisely.
Then, return the TEST OUTPUT grid as a JSON 2D list of integers inside a <grid>...</grid> block.
Example:
<rule>
The rule translates the blue pixel to the origin.
</rule>
<grid>
[[1, 0], [0, 0]]
</grid>

TASK DATA:
{task_json}
"""

def extract_content(text, tag):
    pattern = f"<{tag}>(.*?)</{tag}>"
    match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
    return match.group(1).strip() if match else None

def evaluate_task(task_path, num_samples=10):
    with open(task_path, 'r') as f:
        task_data = json.load(f)

    # Simplified representation for the prompt
    clean_task = {
        "train": task_data.get("train", []),
        "test_input": task_data.get("test", [{}])[0].get("input", [])
    }
    
    prompt = PROMPT_TEMPLATE.format(task_json=json.dumps(clean_task, indent=2))
    
    # 1. M0 baseline: single-best greedy prediction (temperature = 0)
    print(f"--- Evaluating {task_data['task_id']} ---")
    grid_m0 = None
    for retry in range(3):
        try:
            response_m0 = client.chat.completions.create(
                model="1",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.0,
                timeout=600.0,
                stream=True
            )
            content_m0 = ""
            for chunk in response_m0:
                delta = chunk.choices[0].delta.content
                if delta: content_m0 += delta
            grid_m0 = extract_content(content_m0, "grid")
            break
        except Exception as e:
            print(f"API Error on M0 (retry {retry}): {e}")
            time.sleep(5)

    # 2. Epistemic sampling for M2/M3 (temperature = 0.7 for diversity)
    candidates = []
    for i in range(num_samples):
        for retry in range(3):
            try:
                response = client.chat.completions.create(
                    model="1",
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.7,
                    timeout=600.0,
                    stream=True
                )
                content = ""
                for chunk in response:
                    delta = chunk.choices[0].delta.content
                    if delta: content += delta
                grid_str = extract_content(content, "grid")
                rule_str = extract_content(content, "rule")
                if grid_str:
                    candidates.append((grid_str, rule_str))
                time.sleep(1) # Rate limit pacing
                break
            except Exception as e:
                print(f"API Error on sampling {i} (retry {retry}): {e}")
                time.sleep(5)

    # Analyze Coalition (M2) and Diversity (M3)
    # M2 computes raw mass (count of identical grids)
    grid_counts = Counter([cand[0] for cand in candidates])
    m2_prediction = grid_counts.most_common(1)[0][0] if grid_counts else None

    # M3 computes diversity (number of *distinct rules* supporting each grid)
    # We proxy structural diversity by the number of unique reasoning blocks
    grid_rules = {}
    for grid_str, rule_str in candidates:
        if grid_str not in grid_rules:
            grid_rules[grid_str] = set()
        grid_rules[grid_str].add(rule_str)
    
    # Sort groups by diversity (number of unique rules), then by raw mass
    m3_prediction = None
    if grid_rules:
        sorted_by_diversity = sorted(
            grid_rules.items(), 
            key=lambda item: (len(item[1]), grid_counts[item[0]]), 
            reverse=True
        )
        m3_prediction = sorted_by_diversity[0][0]

    # Ground truth
    golden_grid = json.dumps(task_data.get("golden", {}).get("expected_test_outputs", [[[]]])[0])
    
    def normalize(g):
        if not g: return "INVALID"
        # strip whitespace for exact match comparison
        return g.replace(" ", "").replace("\n", "")
    
    correct_m0 = normalize(grid_m0) == normalize(golden_grid)
    correct_m2 = normalize(m2_prediction) == normalize(golden_grid)
    correct_m3 = normalize(m3_prediction) == normalize(golden_grid)

    print(f"M0 (Single-best) Correct: {correct_m0}")
    print(f"M2 (Coalition Mass) Correct: {correct_m2}")
    print(f"M3 (Diversity-aware) Correct: {correct_m3}")
    
    return {
        "task_id": task_data["task_id"],
        "correct_m0": correct_m0,
        "correct_m2": correct_m2,
        "correct_m3": correct_m3
    }

import concurrent.futures

def main():
    tasks_dir = os.path.join(os.path.dirname(__file__), "..", "tasks_seed_v0")
    manifest_path = os.path.join(os.path.dirname(__file__), "..", "family_manifest.seed_v0.json")
    
    with open(manifest_path, 'r') as f:
        manifest = json.load(f)
        
    families = ["control", "selector_divergence", "diversity_sensitive", "refinement_composition", "hypothesis_revision", "causal_disentanglement"]
    tasks_per_family = 5
    
    selected_tasks = []
    for fam in families:
        fam_tasks = [e["task_id"] for e in manifest["entries"] if e["family"] == fam]
        # Prioritize v2 tasks (those starting with 'auto_')
        v2_tasks = [tid for tid in fam_tasks if tid.startswith("auto_")]
        legacy_tasks = [tid for tid in fam_tasks if not tid.startswith("auto_")]
        
        pool = v2_tasks + legacy_tasks
        selected_tasks.extend(pool[:tasks_per_family])
        
    print(f"Selected {len(selected_tasks)} tasks for the Golden 10% Protocol.")
    
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
        future_to_task = {
            executor.submit(evaluate_task, os.path.join(tasks_dir, f"{tid}.json"), num_samples=10): tid 
            for tid in selected_tasks
        }
        for future in concurrent.futures.as_completed(future_to_task):
            task_id = future_to_task[future]
            try:
                res = future.result()
                results.append(res)
            except Exception as e:
                print(f"Task {task_id} generated an exception: {e}")
        
    print("\n--- Golden 10% Summary ---")
    total = len(results)
    if total == 0:
        print("No tasks were successfully evaluated.")
        return
        
    m0_acc = sum(1 for r in results if r['correct_m0']) / total
    m2_acc = sum(1 for r in results if r['correct_m2']) / total
    m3_acc = sum(1 for r in results if r['correct_m3']) / total
    print(f"Total Tasks: {total}")
    print(f"M0 Accuracy: {m0_acc:.2f}")
    print(f"M2 Accuracy: {m2_acc:.2f}")
    print(f"M3 Accuracy: {m3_acc:.2f}")

if __name__ == "__main__":
    main()
