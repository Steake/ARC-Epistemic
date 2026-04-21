import os
import json
import re
import time
import requests
import pandas as pd
import concurrent.futures
from collections import Counter
from huggingface_hub import hf_hub_download

# ==============================================================================
# 🚀 ULTIMATE 703-TASK RUNPOD EVALUATOR (RTX 6000 ADA OPTIMIZED)
# ==============================================================================

# Because you have 48GB of VRAM on the Ada 6000, we don't need dual-instance hacks!
# We tell a single Ollama daemon to hold the model and process up to 8 native 
# concurrent HTTP requests mathematically internally using `OLLAMA_NUM_PARALLEL=8`.

# --- Configuration ---
SYNTHETIC_DIR = "competition_submission/benchmark_package/tasks_seed_v0"
HUMAN_DIR = "Kaggle_Submission_Final/tasks_arc400"
OUTPUT_DIR = "results_ultimate"

MODEL_REPO = "Jackrong/Qwen3.5-9B-Claude-4.6-Opus-Reasoning-Distilled-v2-GGUF"
MODEL_FILE = "Qwen3.5-9B.Q4_K_M.gguf"
N_SAMPLES = 5
STOP_TOKENS = ["<|endoftext|>"]

def extract_tag(content: str, tag: str) -> str:
    pattern = f"<{tag}>(.*?)</{tag}>"
    match = re.search(pattern, content, re.DOTALL | re.IGNORECASE)
    return match.group(1).strip() if match else ""

def normalize_grid(g_str: str) -> str:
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
            "num_ctx": 4096
        }
    }
    # 💥 Only 1 Localhost Port because the Ada 6000 handles internal concurrency
    resp = requests.post("http://127.0.0.1:11434/api/generate", json=req).json()
    return resp["response"]

def load_directory(dataset_dir, source_label):
    rows = []
    if not os.path.exists(dataset_dir):
        print(f"⚠️ Directory {dataset_dir} not found!")
        return pd.DataFrame()
        
    for filename in sorted(os.listdir(dataset_dir)):
        if filename.endswith(".json"):
            with open(os.path.join(dataset_dir, filename)) as f:
                task = json.load(f)
                train_str = ""
                for i, pair in enumerate(task.get("train", [])):
                    train_str += f"Train {i+1} IN:\n{pair['input']}\nOUT:\n{pair['output']}\n\n"
                
                test_input = task["test"][0]["input"]
                
                # Auto-detect Synthetic "golden" format or Human "output" format
                if "golden" in task and "expected_test_outputs" in task["golden"]:
                    expected = task["golden"]["expected_test_outputs"][0]
                elif "output" in task["test"][0]:
                    expected = task["test"][0]["output"]
                else:
                    continue

                base_prompt = f"Solve the ARC abstract grid transformation pattern.\nThink step by step inside <think></think> tags, then provide the final grid inside <grid></grid> tags.\n{train_str}Test IN:\n{test_input}\n\n"
                prompt = f"<|im_start|>user\n{base_prompt}<|im_end|>\n<|im_start|>assistant\n"
                
                family_name = task.get("family", "arc_human")
                rows.append({
                    "task_id": task.get("task_id", filename.replace(".json","")), 
                    "family": family_name, 
                    "source": source_label,
                    "prompt": prompt, 
                    "expected": expected
                })
    return pd.DataFrame(rows)

def boot_inference_engine():
    print(f"🛒 Downloading Model: {MODEL_REPO}...")
    model_path = hf_hub_download(repo_id=MODEL_REPO, filename=MODEL_FILE)

    print("🔥 Booting RTX 6000 Ada Extradimensional Parallel Inference Server...")
    if not os.path.exists("/usr/local/bin/ollama"):
        os.system("curl -fsSL https://ollama.com/install.sh | sh")

    with open("Modelfile", "w") as f:
        f.write(f"FROM {model_path}\n")

    # The magic flag for 48GB VRAM GPUs to process asynchronous REST calls naturally
    os.system("OLLAMA_NUM_PARALLEL=8 ollama serve > /dev/null 2>&1 &")
    time.sleep(5)
    
    os.system("ollama create opus -f Modelfile > /dev/null 2>&1")
    os.system("ollama run opus '' > /dev/null 2>&1")
    print("✅ Model Locked into VRAM.")

def run_evaluation(df):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    results = []
    print(f"\n🚀 STARTING THE ULTIMATE BENCHMARK EVAl: {len(df)} TOTAL TASKS ...")

    for i, (idx, row) in enumerate(df.iterrows()):
        task_id = row['task_id']
        source = row['source']
        expected_normalized = compute_ground_truth(row['expected'])

        print(f"\n🧠 [{i+1}/{len(df)}] Evaluating {source} Task: {task_id} ({row['family'][:15]})", flush=True)
        print("   ├─ Running M0 (Greedy Baseline)... ", end="", flush=True)

        try:
            m0_output = llm_api(row['prompt'], max_tokens=1024, temperature=0.0, stop=STOP_TOKENS)
            m0_grid = extract_tag(m0_output, "grid")
            correct_m0 = normalize_grid(m0_grid) == expected_normalized
            print("✅ Done." if correct_m0 else "❌ Failed.", flush=True)
        except Exception:
            correct_m0 = False
            print("❌ Inference Error", flush=True)

        candidates = []
        def execute_sample(i):
            try:
                sample_out = llm_api(row['prompt'], 1024, 0.7, top_p=0.9, stop=STOP_TOKENS)
                grid_str = extract_tag(sample_out, "grid")
                return (i+1, grid_str, extract_tag(sample_out, "think"))
            except Exception:
                return (i+1, None, None)

        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(execute_sample, i) for i in range(N_SAMPLES)]
            for future in concurrent.futures.as_completed(futures):
                idx, grid_str, rule_str = future.result()
                if grid_str:
                    candidates.append((normalize_grid(grid_str), rule_str))
                print(f"   ├─ Sample {idx}/5 (Temp 0.7)... {'✅ Finished.' if grid_str else '⚠️ No grid found.'}", flush=True)

        grid_counts = Counter([cand[0] for cand in candidates])
        correct_m2 = (grid_counts.most_common(1)[0][0] == expected_normalized) if grid_counts else False

        grid_rules = {}
        for g, r in candidates: grid_rules.setdefault(g, set()).add(r)
        
        m3_prediction = sorted(grid_rules.items(), key=lambda x: (len(x[1]), grid_counts[x[0]]), reverse=True)[0][0] if grid_rules else None
        correct_m3 = (m3_prediction == expected_normalized)

        print(f"   └──➡️ RESULT [M0: {'✅' if correct_m0 else '❌'} | M2: {'✅' if correct_m2 else '❌'} | M3: {'✅' if correct_m3 else '❌'}]", flush=True)

        results.append({
            "task_id": task_id,
            "family": row['family'],
            "source": source,
            "correct_m0": correct_m0,
            "correct_m2": correct_m2,
            "correct_m3": correct_m3,
        })
        
        pd.DataFrame(results).to_csv(os.path.join(OUTPUT_DIR, "runpod_ultimate_live.csv"), index=False)

    return pd.DataFrame(results)

if __name__ == "__main__":
    df_synthetic = load_directory(SYNTHETIC_DIR, "Synthetic")
    df_human = load_directory(HUMAN_DIR, "Human-Kaggle")
    
    ultimate_df = pd.concat([df_synthetic, df_human], ignore_index=True)
    
    if not ultimate_df.empty:
        boot_inference_engine()
        eval_results_df = run_evaluation(ultimate_df)
        print("\n\U0001f3c6 BENCHMARK 703-TASK EXECUTION COMPLETE \U0001f3c6")
