# ==============================================================================
# ARC Epistemic v2: Public Demonstration Notebook (Metacognitive Inference)
# ==============================================================================
# This notebook is designed to be shared publicly on Kaggle. It demonstrates
# the core evaluation methodology of the Epistemic ARC v2 Benchmark directly
# on Kaggle's free GPUs (e.g., Dual T4).
#
# It uses the official pre-compiled native `llama-server` CUDA binary to load
# the Opus-Distilled GGUF model and performs explicit M0 (Greedy) and M2/M3
# (Coalition Diversity) Epistemic sampling.
# ==============================================================================

# # --- Cell 1: Install Dependencies (run this cell first, then restart kernel) ---
# Kaggle Py3.12 completely breaks the C++ CUDA compiler chain for llama-cpp-python.
# We bypass the entirety of pip by directly downloading the official native C++ server!
# !pip install huggingface-hub pandas tqdm requests

import os
import json
import re
import time
import subprocess
import requests
import pandas as pd
from collections import Counter
from huggingface_hub import hf_hub_download

# --- Kaggle Dual-T4 Deadlock Fix ---
# Kaggle's Dual T4 instances lack NVLink and block PCIe Peer-to-Peer memory transfers.
# When llama.cpp tries to split this 9B model across both GPUs, it instantly deadlocks.
# To safely use BOTH GPUs concurrently, we spawn two completely isolated Ollama HTTP servers
# binding to explicitly different ports (11434 and 11435), completely avoiding P2P crashes.
# os.environ["CUDA_VISIBLE_DEVICES"] = "0" # Handled natively in server boot loop below

# --- 1. Kaggle Environment Setup ---
DATASET_DIR = "/kaggle/input/datasets/steake/arc-epistemic-benchmark-package/benchmark_package/tasks_seed_v0"
OUTPUT_DIR = "/kaggle/working"

MODEL_REPO = "Jackrong/Qwen3.5-9B-Claude-4.6-Opus-Reasoning-Distilled-v2-GGUF"
MODEL_FILE = "Qwen3.5-9B.Q4_K_M.gguf"

N_SAMPLES = 5
STOP_TOKENS = ["<|endoftext|>"]

# --- 2. Load the 303-Task Golden Suite ---
def load_tasks():
    rows = []
    if not os.path.exists(DATASET_DIR):
        print(f"\u26a0\ufe0f  Dataset path {DATASET_DIR} not found. Returning a mock row.")
        test_prompt = "Solve the ARC abstract grid transformation pattern.\nThink step by step inside <think></think> tags, then provide the final grid inside <grid></grid> tags.\nTest IN:\n[[1, 1], [1, 1]]\n\n"
        return pd.DataFrame([{"task_id": "test", "family": "mock", "prompt": test_prompt, "expected": "[[0, 0], [0, 0]]"}])

    for filename in sorted(os.listdir(DATASET_DIR)):
        if filename.endswith(".json"):
            with open(os.path.join(DATASET_DIR, filename)) as f:
                task = json.load(f)

                train_str = ""
                for i, pair in enumerate(task.get("train", [])):
                    train_str += f"Train {i+1} IN:\n{pair['input']}\nOUT:\n{pair['output']}\n\n"

                test_input = task["test"][0]["input"]
                expected = task["golden"]["expected_test_outputs"][0]

                base_prompt = f"Solve the ARC abstract grid transformation pattern.\nThink step by step inside <think></think> tags, then provide the final grid inside <grid></grid> tags.\n{train_str}Test IN:\n{test_input}\n\n"
                
                # Qwen3.5 requires ChatML format to activate its instruction-following weights
                prompt = f"<|im_start|>user\n{base_prompt}<|im_end|>\n<|im_start|>assistant\n"

                rows.append({"task_id": task.get("task_id", filename), "family": task.get("family", "unknown"), "prompt": prompt, "expected": expected})
    return pd.DataFrame(rows)

# --- 3. Model Inference Engine ---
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
    """Normalizes the golden JSON array into a clean string for comparison."""
    return normalize_grid(json.dumps(expected_obj))

def llm_api(prompt, max_tokens, temperature, top_p=1.0, stop=None, port=11434):
    """Sends inference calls natively to the Ollama backend."""
    req = {
        "model": "opus",
        "prompt": prompt, 
        "stream": False,
        "options": {
            "num_predict": max_tokens, 
            "temperature": temperature, 
            "top_p": top_p, 
            "stop": stop or [],
            "num_ctx": 4096
        }
    }
    resp = requests.post(f"http://127.0.0.1:{port}/api/generate", json=req).json()
    return resp["response"]

def run_evaluation(df):
    print(f"\U0001f4e5 Downloading Model: {MODEL_REPO}...")
    model_path = hf_hub_download(repo_id=MODEL_REPO, filename=MODEL_FILE)

    print("\U0001f525 Preparing Dual NATIVE GPU Inference Servers (Ollama)...")
    if not os.path.exists("/usr/local/bin/ollama"):
        print("\u2692\ufe0f Installing Kaggle hardware detection tools...")
        os.system("apt-get update -y > /dev/null 2>&1 && apt-get install -y pciutils lshw > /dev/null 2>&1")
        os.system("curl -fsSL https://ollama.com/install.sh | sh")
        
        with open("/kaggle/working/Modelfile", "w") as f:
            f.write(f"FROM {model_path}\n")
            
    os.system("mkdir -p /kaggle/working/ollama_0 /kaggle/working/ollama_1")
    # Server A on GPU 0
    os.system("CUDA_VISIBLE_DEVICES=0 OLLAMA_MODELS=/kaggle/working/ollama_0 OLLAMA_HOST=127.0.0.1:11434 ollama serve > /dev/null 2>&1 &")
    # Server B on GPU 1
    os.system("CUDA_VISIBLE_DEVICES=1 OLLAMA_MODELS=/kaggle/working/ollama_1 OLLAMA_HOST=127.0.0.1:11435 ollama serve > /dev/null 2>&1 &")
    time.sleep(5)
    
    print("\u2699\ufe0f Importing GGUF to local Ollama CUDA backends...")
    os.system("OLLAMA_MODELS=/kaggle/working/ollama_0 OLLAMA_HOST=127.0.0.1:11434 ollama create opus -f /kaggle/working/Modelfile > /dev/null 2>&1")
    os.system("OLLAMA_MODELS=/kaggle/working/ollama_1 OLLAMA_HOST=127.0.0.1:11435 ollama create opus -f /kaggle/working/Modelfile > /dev/null 2>&1")
    # Pre-load into GPU VRAM
    os.system("OLLAMA_MODELS=/kaggle/working/ollama_0 OLLAMA_HOST=127.0.0.1:11434 ollama run opus '' > /dev/null 2>&1")
    os.system("OLLAMA_MODELS=/kaggle/working/ollama_1 OLLAMA_HOST=127.0.0.1:11435 ollama run opus '' > /dev/null 2>&1")

    results = []
    print(f"\n\U0001f680 Starting Evaluation on {len(df)} tasks (N_SAMPLES={N_SAMPLES})...")

    # Kaggle cell-output fix: bypass buggy tqdm widgets which redirect to the hidden console
    for i, (idx, row) in enumerate(df.iterrows()):
        task_id = row['task_id']
        family = row['family']
        prompt = row['prompt']
        expected_normalized = compute_ground_truth(row['expected'])

        print(f"\n\U0001f9e0 [{i+1}/{len(df)}] Evaluating Task: {task_id} ({row['family'][:15]})", flush=True)
        print("   \u251c\u2500 Running M0 (Greedy) [GPU 0]... ", end="", flush=True)

        # 1. M0: Single-best greedy baseline
        try:
            m0_output = llm_api(prompt, 1024, 0.0, stop=STOP_TOKENS)
            m0_grid = extract_tag(m0_output, "grid")
            correct_m0 = normalize_grid(m0_grid) == expected_normalized
            print("\u2705 Done." if correct_m0 else "\u274c Failed.", flush=True)
        except Exception as e:
            correct_m0 = False
            print(f"\u274c Server Error", flush=True)


        # 2. Epistemic Sampling (Temp = 0.7) for M2/M3
        candidates = []
        
        def execute_sample(i):
            port = 11434 if i % 2 == 0 else 11435
            try:
                sample_out = llm_api(prompt, 1024, 0.7, top_p=0.9, stop=STOP_TOKENS, port=port)
                grid_str = extract_tag(sample_out, "grid")
                rule_str = extract_tag(sample_out, "think")
                return (i+1, port, grid_str, rule_str)
            except Exception:
                return (i+1, port, None, None)

        import concurrent.futures
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
            futures = [executor.submit(execute_sample, i) for i in range(N_SAMPLES)]
            for future in concurrent.futures.as_completed(futures):
                idx, port, grid_str, rule_str = future.result()
                gpu_id = 0 if port == 11434 else 1
                if grid_str:
                    candidates.append((normalize_grid(grid_str), rule_str))
                print(f"   \u251c\u2500 Sample {idx}/{N_SAMPLES} [GPU {gpu_id}]... {'\u2705 Finished.' if grid_str else '\u26a0\ufe0f No grid found.'}", flush=True)

        # --- M2: Coalition Structural Mass
        grid_counts = Counter([cand[0] for cand in candidates])
        m2_prediction = grid_counts.most_common(1)[0][0] if grid_counts else None
        correct_m2 = (m2_prediction == expected_normalized)

        # --- M3: Diversity-Aware Output Grouping
        grid_rules = {}
        for g, r in candidates:
            grid_rules.setdefault(g, set()).add(r)

        m3_prediction = None
        if grid_rules:
            sorted_by_diversity = sorted(
                grid_rules.items(),
                key=lambda item: (len(item[1]), grid_counts[item[0]]),
                reverse=True
            )
            m3_prediction = sorted_by_diversity[0][0]
        correct_m3 = (m3_prediction == expected_normalized)

        # --- \U0001f48e Beautiful Emoji Logging ---
        m0_icon = "\u2705" if correct_m0 else "\u274c"
        m2_icon = "\u2705" if correct_m2 else "\u274c"
        m3_icon = "\u2705" if correct_m3 else "\u274c"
        log_line = f"   \u2514\u2500\u27a1\ufe0f RESULT [M0: {m0_icon} | M2: {m2_icon} | M3: {m3_icon}]"
        print(log_line, flush=True)

        results.append({
            "task_id": task_id,
            "family": row['family'],
            "correct_m0": correct_m0,
            "correct_m2": correct_m2,
            "correct_m3": correct_m3,
        })
        
        # Incremental Live Save to protect against Kaggle timeouts
        pd.DataFrame(results).to_csv(os.path.join(OUTPUT_DIR, "live_backup_results.csv"), index=False)

    return pd.DataFrame(results)

# --- 4. Main Execution Block ---
if __name__ == "__main__":
    tasks_df = load_tasks()
    if not tasks_df.empty:
        print(f"Successfully loaded {len(tasks_df)} Epistemic ARC tasks.")

        eval_results_df = run_evaluation(tasks_df)

        print("\n==================================================")
        print("\U0001f3c6 EPISTEMIC ARC v2: FINAL EVALUATION REPORT \U0001f3c6")
        print("==================================================")

        print("\n\U0001f4ca Mechanism Family Breakdown:")
        summary = eval_results_df.groupby('family')[['correct_m0', 'correct_m2', 'correct_m3']].mean().round(3)
        print(summary)

        m0_total = eval_results_df['correct_m0'].mean() * 100
        m2_total = eval_results_df['correct_m2'].mean() * 100
        m3_total = eval_results_df['correct_m3'].mean() * 100

        print("\n\U0001f30d Global Accuracy Totals:")
        print(f"M0 (Greedy Baseline):   {m0_total:.1f}%")
        print(f"M2 (Coalition Mass):    {m2_total:.1f}%")
        print(f"M3 (Diversity-Aware):   {m3_total:.1f}%")
        print(f"-> M3 vs M0 Gain:       +{m3_total - m0_total:.1f}% absolute improvement")

        # --- Markdown Report Export ---
        md_content = f"""# Epistemic ARC v2 - Kaggle Inference Report
**Model:** `{MODEL_REPO}`
**Sample Size:** N={N_SAMPLES}

## Global Accuracy
* **M0 Baseline:** {m0_total:.1f}%
* **M2 Coalition:** {m2_total:.1f}%
* **M3 Epistemic:** {m3_total:.1f}%
* **Net Improvement (M3-M0):** +{m3_total - m0_total:.1f}%

## Mechanism Family Breakdown
```text
{summary.to_string()}
```
"""
        report_path = os.path.join(OUTPUT_DIR, "epistemic_kaggle_report.md")
        with open(report_path, "w") as f:
            f.write(md_content)

        csv_path = os.path.join(OUTPUT_DIR, "public_demo_epistemic_results.csv")
        eval_results_df.to_csv(csv_path, index=False)
        print(f"\n\U0001f4be Artifacts Saved to {OUTPUT_DIR}:")
        print(f"- {report_path}")
        print(f"- {csv_path}")
