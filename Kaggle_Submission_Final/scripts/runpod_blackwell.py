import os
import json
import re
import time
import threading
import requests
import pandas as pd
import concurrent.futures
from collections import Counter
from huggingface_hub import hf_hub_download

# ==============================================================================
# BLACKWELL EDITION: RTX Pro 6000 OPTIMISED (96GB GDDR7)
# ==============================================================================
# Key differences from Ada edition:
#   - TASK parallelism: 4 tasks run simultaneously (not just sample parallelism)
#   - OLLAMA_NUM_PARALLEL=24  (4 tasks x 6 calls each = 24 active slots, 100% GPU)
#   - Thread-safe CSV with a Lock (critical for concurrent task writes)
#   - Optional 32B model swap for higher accuracy at same wall-clock time
# ==============================================================================

# --- Configuration ---
SYNTHETIC_DIR   = "competition_submission/benchmark_package/tasks_seed_v0"
HUMAN_DIR       = "Kaggle_Submission_Final/tasks_arc400"
OUTPUT_DIR      = "results_blackwell"

# 9B model (fastest - enables direct comparison with Ada run data)
MODEL_REPO      = "Jackrong/Qwen3.5-9B-Claude-4.6-Opus-Reasoning-Distilled-v2-GGUF"
MODEL_FILE      = "Qwen3.5-9B.Q4_K_M.gguf"

# 32B model option: ~18GB, comfortably fits in 96GB with room for 8+ KV caches.
# Uncomment both lines and comment 9B lines above to use:
# MODEL_REPO = "bartowski/Qwen2.5-32B-Instruct-GGUF"
# MODEL_FILE = "Qwen2.5-32B-Instruct-Q4_K_M.gguf"

N_SAMPLES       = 5
TASK_WORKERS    = 4   # Concurrent tasks. 4 tasks x 6 calls = 24 active Ollama slots
NUM_PARALLEL    = 24  # Set via OLLAMA_NUM_PARALLEL env var

# Build stop token safely to avoid encoding issues in source file
STOP_TOKENS     = ["<|" + "endoftext|>"]

# --- Resume support ---
# Set to path of a previous run's CSV to skip already-completed tasks.
# Set to None to start fresh.
RESUME_FROM     = "runpod_out.csv"

# Thread-safe state for live CSV backup
_results_lock   = threading.Lock()
_results_store  = []


def extract_tag(content: str, tag: str) -> str:
    pattern = f"<{tag}>(.*?)</{tag}>"
    match = re.search(pattern, content, re.DOTALL | re.IGNORECASE)
    return match.group(1).strip() if match else ""


def normalize_grid(g_str: str) -> str:
    if not g_str:
        return "INVALID"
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
    resp = requests.post("http://127.0.0.1:11434/api/generate", json=req, timeout=120).json()
    return resp["response"]


def load_directory(dataset_dir, source_label):
    rows = []
    if not os.path.exists(dataset_dir):
        print(f"WARNING: Directory {dataset_dir} not found!")
        return pd.DataFrame()

    for filename in sorted(os.listdir(dataset_dir)):
        if not filename.endswith(".json"):
            continue
        with open(os.path.join(dataset_dir, filename)) as f:
            task = json.load(f)

        train_str = ""
        for i, pair in enumerate(task.get("train", [])):
            train_str += f"Train {i+1} IN:\n{pair['input']}\nOUT:\n{pair['output']}\n\n"

        test_input = task["test"][0]["input"]

        if "golden" in task and "expected_test_outputs" in task["golden"]:
            expected = task["golden"]["expected_test_outputs"][0]
        elif "output" in task["test"][0]:
            expected = task["test"][0]["output"]
        else:
            continue

        base_prompt = (
            "Solve the ARC abstract grid transformation pattern.\n"
            "Think step by step inside <think></think> tags, then provide "
            "the final grid inside <grid></grid> tags.\n"
            f"{train_str}Test IN:\n{test_input}\n\n"
        )
        prompt = f"<|im_start|>user\n{base_prompt}<|im_end|>\n<|im_start|>assistant\n"

        rows.append({
            "task_id":  task.get("task_id", filename.replace(".json", "")),
            "family":   task.get("family", "arc_human"),
            "source":   source_label,
            "prompt":   prompt,
            "expected": expected,
        })
    return pd.DataFrame(rows)


def boot_inference_engine():
    print(f"Downloading Model: {MODEL_REPO}...")
    model_path = hf_hub_download(repo_id=MODEL_REPO, filename=MODEL_FILE)

    print("Booting Blackwell Inference Engine...")
    if not os.path.exists("/usr/local/bin/ollama"):
        os.system("curl -fsSL https://ollama.com/install.sh | sh")

    with open("Modelfile", "w") as f:
        f.write(f"FROM {model_path}\n")

    # NUM_PARALLEL=24: supports 4 tasks x 6 concurrent calls each
    os.system(f"OLLAMA_NUM_PARALLEL={NUM_PARALLEL} ollama serve > /dev/null 2>&1 &")
    time.sleep(6)

    os.system("ollama create opus -f Modelfile > /dev/null 2>&1")
    os.system("ollama run opus '' > /dev/null 2>&1")
    print("Model locked into VRAM.")


def _save_live_csv():
    """Thread-safe incremental CSV save. Call while holding _results_lock."""
    pd.DataFrame(_results_store).to_csv(
        os.path.join(OUTPUT_DIR, "blackwell_live.csv"), index=False
    )


def evaluate_task(task_tuple):
    """
    Evaluates a single task. Designed to be called concurrently from a
    ThreadPoolExecutor — all state is local except the thread-safe CSV append.
    """
    i, total, row = task_tuple
    task_id = row["task_id"]
    source  = row["source"]
    expected_normalized = compute_ground_truth(row["expected"])

    print(f"\n[{i+1}/{total}] {source}: {task_id} ({row['family'][:20]})", flush=True)

    # --- M0: Greedy Baseline ---
    try:
        m0_out = llm_api(row["prompt"], max_tokens=1024, temperature=0.0, stop=STOP_TOKENS)
        m0_grid = extract_tag(m0_out, "grid")
        correct_m0 = normalize_grid(m0_grid) == expected_normalized
        print(f"  M0: {'PASS' if correct_m0 else 'FAIL'}", flush=True)
    except Exception as e:
        correct_m0 = False
        print(f"  M0: ERROR ({e})", flush=True)

    # --- M2/M3: Stochastic Sampling (parallel within this task) ---
    candidates = []

    def execute_sample(s_idx):
        try:
            out      = llm_api(row["prompt"], 1024, 0.7, top_p=0.9, stop=STOP_TOKENS)
            grid_str = extract_tag(out, "grid")
            think    = extract_tag(out, "think")
            return (s_idx + 1, grid_str, think)
        except Exception:
            return (s_idx + 1, None, None)

    with concurrent.futures.ThreadPoolExecutor(max_workers=N_SAMPLES) as exe:
        futures = [exe.submit(execute_sample, s) for s in range(N_SAMPLES)]
        for fut in concurrent.futures.as_completed(futures):
            sidx, grid_str, rule_str = fut.result()
            status = "OK" if grid_str else "NO_GRID"
            print(f"  Sample {sidx}/{N_SAMPLES}: {status}", flush=True)
            if grid_str:
                candidates.append((normalize_grid(grid_str), rule_str))

    # --- Score M2 (majority vote) ---
    grid_counts = Counter(g for g, _ in candidates)
    if grid_counts:
        top_grid = grid_counts.most_common(1)[0][0]
        correct_m2 = (top_grid == expected_normalized)
    else:
        correct_m2 = False

    # --- Score M3 (diversity-weighted consensus) ---
    grid_rules = {}
    for g, r in candidates:
        grid_rules.setdefault(g, set()).add(r)

    if grid_rules:
        m3_pred = sorted(
            grid_rules.items(),
            key=lambda x: (len(x[1]), grid_counts[x[0]]),
            reverse=True
        )[0][0]
        correct_m3 = (m3_pred == expected_normalized)
    else:
        correct_m3 = False

    verdict = f"M0:{'V' if correct_m0 else 'X'} M2:{'V' if correct_m2 else 'X'} M3:{'V' if correct_m3 else 'X'}"
    print(f"  RESULT [{verdict}]", flush=True)

    result = {
        "task_id":    task_id,
        "family":     row["family"],
        "source":     source,
        "correct_m0": correct_m0,
        "correct_m2": correct_m2,
        "correct_m3": correct_m3,
    }

    # Thread-safe append and save
    with _results_lock:
        _results_store.append(result)
        _save_live_csv()

    return result


def run_evaluation(df):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    total = len(df)
    print(f"\nSTARTING BLACKWELL BENCHMARK: {total} tasks, {TASK_WORKERS} concurrent")
    print(f"GPU slots utilisation: {TASK_WORKERS} tasks x {N_SAMPLES+1} calls = {TASK_WORKERS*(N_SAMPLES+1)} / {NUM_PARALLEL} parallel slots\n")

    task_tuples = [(i, total, row) for i, (_, row) in enumerate(df.iterrows())]

    # Outer parallelism: TASK_WORKERS tasks run simultaneously
    # Each task internally parallelises its N_SAMPLES samples
    with concurrent.futures.ThreadPoolExecutor(max_workers=TASK_WORKERS) as executor:
        results = list(executor.map(evaluate_task, task_tuples))

    # Merge new results with any resumed results into one unified dataframe
    with _results_lock:
        all_results_df = pd.DataFrame(_results_store)

    all_results_df.to_csv(os.path.join(OUTPUT_DIR, "blackwell_final.csv"), index=False)

    # --- Summary (covers ALL tasks: resumed + newly computed) ---
    df_s = all_results_df
    m0_acc = df_s.correct_m0.mean() * 100
    m3_acc = df_s.correct_m3.mean() * 100
    recoveries     = ((~df_s.correct_m0) & df_s.correct_m3).sum()
    falsifications = (df_s.correct_m0 & ~df_s.correct_m3).sum()
    print(f"\n{'='*50}")
    print(f"BENCHMARK COMPLETE: {len(df_s)} total tasks ({total} new + {len(df_s)-total} resumed)")
    print(f"M0 (Greedy):    {m0_acc:.1f}%")
    print(f"M3 (Epistemic): {m3_acc:.1f}%  (+{m3_acc-m0_acc:.1f}pp)")
    print(f"Epistemic Recoveries:  {recoveries}")
    print(f"Honest Falsifications: {falsifications}")
    print(f"{'='*50}")

    return all_results_df


def load_resume_state(resume_path):
    """Load completed results from a previous run and return the set of done task_ids."""
    if not resume_path or not os.path.exists(resume_path):
        return set()
    df_done = pd.read_csv(resume_path)
    # Seed the results store with already-completed rows
    for _, row in df_done.iterrows():
        _results_store.append(row.to_dict())
    done_ids = set(df_done["task_id"].tolist())
    print(f"RESUME: loaded {len(done_ids)} completed tasks from {resume_path}")
    return done_ids


if __name__ == "__main__":
    df_synthetic = load_directory(SYNTHETIC_DIR, "Synthetic")
    df_human     = load_directory(HUMAN_DIR, "Human-Kaggle")

    ultimate_df = pd.concat([df_synthetic, df_human], ignore_index=True)

    if not ultimate_df.empty:
        # --- Resume: skip already-completed tasks ---
        done_ids = load_resume_state(RESUME_FROM)
        if done_ids:
            before = len(ultimate_df)
            ultimate_df = ultimate_df[~ultimate_df["task_id"].isin(done_ids)].reset_index(drop=True)
            print(f"RESUME: skipping {before - len(ultimate_df)} done tasks, {len(ultimate_df)} remaining")

        boot_inference_engine()
        run_evaluation(ultimate_df)
