import os
import json
import re
import time
import argparse
import requests
import pandas as pd
from collections import Counter

# ==============================================================================
# UNIFIED RUNPOD EVALUATOR (No Kaggle Limits, Unified Directory Parsing)
# ==============================================================================

def extract_tag(content: str, tag: str) -> str:
    """Extracts raw string content from arbitrary XML-style tags."""
    pattern = f"<{tag}>(.*?)</{tag}>"
    match = re.search(pattern, content, re.DOTALL | re.IGNORECASE)
    return match.group(1).strip() if match else ""

def normalize_grid(g_str: str) -> str:
    """Strips whitespace for robust exact-match string comparison."""
    if not g_str: return "INVALID"
    return g_str.replace(" ", "").replace("\n", "").replace("[", "").replace("]", "").replace(",", "")

def compute_ground_truth(expected_obj) -> str:
    return normalize_grid(json.dumps(expected_obj))

def llm_api(prompt, max_tokens, temperature, top_p=1.0, stop=None):
    req = {
        "model": "opus",
        "prompt": prompt, 
        "stream": False,
        "options": {
            "num_predict": max_tokens, 
            "temperature": temperature, 
            "top_p": top_p, 
            "stop": stop or [],
            "num_ctx": 8192
        }
    }
    resp = requests.post("http://127.0.0.1:11434/api/generate", json=req).json()
    return resp["response"]

def load_tasks(dataset_dir):
    rows = []
    print(f"Loading tasks from {dataset_dir}...")
    for filename in sorted(os.listdir(dataset_dir)):
        if filename.endswith(".json"):
            with open(os.path.join(dataset_dir, filename)) as f:
                task = json.load(f)
                train_str = ""
                for i, pair in enumerate(task.get("train", [])):
                    train_str += f"Train {i+1} IN:\n{pair['input']}\nOUT:\n{pair['output']}\n\n"
                test_input = task["test"][0]["input"]
                
                # Check for either 'golden' (synthetic) or 'test'][0]['output'] (chollet human)
                if "golden" in task and "expected_test_outputs" in task["golden"]:
                    expected = task["golden"]["expected_test_outputs"][0]
                elif "output" in task["test"][0]:
                    expected = task["test"][0]["output"]
                else:
                    print(f"Skipping {filename} - No ground truth output found.")
                    continue

                base_prompt = f"Solve the ARC abstract grid transformation pattern.\nThink step by step inside <think></think> tags, then provide the final grid inside <grid></grid> tags.\n{train_str}Test IN:\n{test_input}\n\n"
                prompt = f"<|im_start|>user\n{base_prompt}<|im_end|>\n<|im_start|>assistant\n"
                rows.append({"task_id": task.get("task_id", filename.replace(".json","")), "family": task.get("family", "arc_human"), "prompt": prompt, "expected": expected})
    return pd.DataFrame(rows)

def run_evaluation(df, output_dir, n_samples):
    results = []
    print(f"\n\U0001f680 Starting Unified Evaluation on {len(df)} tasks (N_SAMPLES={n_samples})...")
    stop_tokens = ["<|endoftext|>"]

    for i, (idx, row) in enumerate(df.iterrows()):
        task_id = row['task_id']
        family = row['family']
        prompt = row['prompt']
        expected_normalized = compute_ground_truth(row['expected'])

        print(f"\n\U0001f9e0 [{i+1}/{len(df)}] Evaluating Task: {task_id} ({family[:15]})", flush=True)
        print("   \u251c\u2500 Running M0 (Greedy)... ", end="", flush=True)

        try:
            m0_output = llm_api(prompt, 1024, 0.0, stop=stop_tokens)
            m0_grid = extract_tag(m0_output, "grid")
            correct_m0 = normalize_grid(m0_grid) == expected_normalized
            print("\u2705 Done." if correct_m0 else "\u274c Failed.", flush=True)
        except Exception as e:
            correct_m0 = False
            print(f"\u274c Server Error", flush=True)

        candidates = []
        for s in range(n_samples):
            print(f"   \u251c\u2500 Sample {s+1}/{n_samples}... ", end="", flush=True)
            try:
                sample_out = llm_api(prompt, 1024, 0.7, top_p=0.9, stop=stop_tokens)
                grid_str = extract_tag(sample_out, "grid")
                rule_str = extract_tag(sample_out, "think")
                if grid_str:
                    candidates.append((normalize_grid(grid_str), rule_str))
                print("\u2705 Finished." if grid_str else "\u26a0\ufe0f No grid found.", flush=True)
            except Exception:
                print("\u274c Error", flush=True)

        grid_counts = Counter([cand[0] for cand in candidates])
        m2_prediction = grid_counts.most_common(1)[0][0] if grid_counts else None
        correct_m2 = (m2_prediction == expected_normalized)

        grid_rules = {}
        for g, r in candidates:
            grid_rules.setdefault(g, set()).add(r)

        m3_prediction = None
        if grid_rules:
            sorted_by_diversity = sorted(grid_rules.items(), key=lambda item: (len(item[1]), grid_counts[item[0]]), reverse=True)
            m3_prediction = sorted_by_diversity[0][0]
        correct_m3 = (m3_prediction == expected_normalized)

        m0_icon = "\u2705" if correct_m0 else "\u274c"
        m2_icon = "\u2705" if correct_m2 else "\u274c"
        m3_icon = "\u2705" if correct_m3 else "\u274c"
        print(f"   \u2514\u2500\u27a1\ufe0f RESULT [M0: {m0_icon} | M2: {m2_icon} | M3: {m3_icon}]", flush=True)

        results.append({
            "task_id": task_id,
            "family": family,
            "correct_m0": correct_m0,
            "correct_m2": correct_m2,
            "correct_m3": correct_m3,
        })
        
        pd.DataFrame(results).to_csv(os.path.join(output_dir, "runpod_live_backup.csv"), index=False)

    return pd.DataFrame(results)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input_dir", required=True, help="Directory containing JSON tasks")
    parser.add_argument("--output_dir", required=True, help="Directory to save CSV")
    parser.add_argument("--n_samples", type=int, default=5, help="Number of M2/M3 epistemic samples")
    args = parser.parse_args()

    os.makedirs(args.output_dir, exist_ok=True)
    
    tasks_df = load_tasks(args.input_dir)
    if not tasks_df.empty:
        df = run_evaluation(tasks_df, args.output_dir, args.n_samples)
        
        m0_pct = df['correct_m0'].mean() * 100
        m2_pct = df['correct_m2'].mean() * 100
        m3_pct = df['correct_m3'].mean() * 100
        
        print("\n\U0001f3c6 RUNPOD EVALUATION COMPLETE \U0001f3c6")
        print(f"M0: {m0_pct:.1f}% | M2: {m2_pct:.1f}% | M3: {m3_pct:.1f}%")
        final_csv = os.path.join(args.output_dir, "final_runpod_results.csv")
        df.to_csv(final_csv, index=False)
        print(f"Results saved perfectly to {final_csv}")
