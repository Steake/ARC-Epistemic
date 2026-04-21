import os
import json
import re
import time
import threading
import requests
import pandas as pd
import concurrent.futures
from collections import Counter

# ==============================================================================
# H200 NVL EDITION — vLLM Continuous Batching Engine
# ==============================================================================
# H200 NVL: 141GB HBM3e, 4.8 TB/s memory bandwidth
#
# Why vLLM instead of Ollama:
#   Ollama processes requests one-at-a-time internally (serial token generation).
#   vLLM uses "continuous batching" — all concurrent HTTP requests are merged
#   into a single GPU forward pass. On an H200, this means 20 tasks × 6 calls
#   = 120 simultaneous generation streams in ONE batched kernel.
#   Result: ~20-30x throughput vs Ada+Ollama.
#
# Expected performance: 484 tasks in ~20-25 minutes. Full 703 in ~35 minutes.
# ==============================================================================

# --- Model Configuration ---
# Option A: 7B — same architecture class as the Ada run (fastest, for comparison)
MODEL_NAME = "Qwen/Qwen2.5-7B-Instruct"

# Option B: 32B — dramatically better reasoning, still fits with headroom (comment A, uncomment B)
# MODEL_NAME = "Qwen/Qwen2.5-32B-Instruct"

# Option C: 72B in FP8 — frontier open weights, ~72GB, leaves 70GB for KV cache
# MODEL_NAME = "Qwen/Qwen2.5-72B-Instruct"
# VLLM_DTYPE = "fp8"  # add --dtype fp8 to boot command below

# --- Paths ---
SYNTHETIC_DIR   = "competition_submission/benchmark_package/tasks_seed_v0"
HUMAN_DIR       = "Kaggle_Submission_Final/tasks_arc400"
OUTPUT_DIR      = "results_h200"
RESUME_FROM     = "results_h200/h200_live.csv"   # Set to None to start fresh

# --- Concurrency ---
# vLLM batches ALL concurrent requests in a single kernel pass.
# 20 tasks x 6 calls = 120 simultaneous streams — well within H200 capacity.
TASK_WORKERS    = 20
N_SAMPLES       = 5
VLLM_PORT       = 8000
VLLM_URL        = f"http://127.0.0.1:{VLLM_PORT}/v1/completions"

STOP_TOKENS     = ["<|" + "endoftext|>", "<|im_end|>"]

# Thread-safe state
_results_lock   = threading.Lock()
_results_store  = []


# ==============================================================================
# Inference
# ==============================================================================

def llm_api(prompt, max_tokens, temperature, top_p=1.0, stop=None):
    """OpenAI-compatible completions endpoint served by vLLM."""
    payload = {
        "model":        MODEL_NAME,
        "prompt":       prompt,
        "max_tokens":   max_tokens,
        "temperature":  temperature,
        "top_p":        top_p,
        "stop":         stop or [],
    }
    resp = requests.post(VLLM_URL, json=payload, timeout=180)
    resp.raise_for_status()
    return resp.json()["choices"][0]["text"]


def extract_tag(content: str, tag: str) -> str:
    pattern = f"<{tag}>(.*?)</{tag}>"
    m = re.search(pattern, content, re.DOTALL | re.IGNORECASE)
    return m.group(1).strip() if m else ""


def normalize_grid(g_str: str) -> str:
    if not g_str:
        return "INVALID"
    return g_str.replace(" ", "").replace("\n", "").replace("[", "").replace("]", "").replace(",", "")


def compute_ground_truth(expected_obj) -> str:
    return normalize_grid(json.dumps(expected_obj))


# ==============================================================================
# Data Loading
# ==============================================================================

def load_directory(dataset_dir, source_label):
    rows = []
    if not os.path.exists(dataset_dir):
        print(f"WARNING: {dataset_dir} not found!")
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


def load_resume_state(resume_path):
    """Seed _results_store with previously completed rows; return their task_ids."""
    if not resume_path or not os.path.exists(resume_path):
        return set()
    df_done = pd.read_csv(resume_path)
    for _, row in df_done.iterrows():
        _results_store.append(row.to_dict())
    done_ids = set(df_done["task_id"].tolist())
    print(f"RESUME: loaded {len(done_ids)} completed tasks from {resume_path}")
    return done_ids


# ==============================================================================
# Inference Engine Boot
# ==============================================================================

def boot_vllm():
    """Install vLLM and launch the OpenAI-compatible server."""
    print("Installing vLLM...")
    os.system("pip install vllm -q")

    dtype_flag = "--dtype bfloat16"
    # For 72B FP8: dtype_flag = "--dtype fp8"

    cmd = (
        f"python -m vllm.entrypoints.openai.api_server "
        f"  --model {MODEL_NAME} "
        f"  {dtype_flag} "
        f"  --max-model-len 16384 "
        f"  --max-num-seqs 256 "      # vLLM continuous batching depth
        f"  --gpu-memory-utilization 0.92 "
        f"  --port {VLLM_PORT} "
        f"  > /tmp/vllm.log 2>&1 &"
    )
    print(f"Launching vLLM server: {MODEL_NAME}")
    os.system(cmd)

    # Wait for server to be ready
    print("Waiting for vLLM server to be ready...", end="", flush=True)
    for _ in range(120):
        try:
            r = requests.get(f"http://127.0.0.1:{VLLM_PORT}/health", timeout=2)
            if r.status_code == 200:
                print(" Ready!")
                return
        except Exception:
            pass
        print(".", end="", flush=True)
        time.sleep(5)
    raise RuntimeError("vLLM server failed to start within 10 minutes. Check /tmp/vllm.log")


# ==============================================================================
# Task Evaluation
# ==============================================================================

def evaluate_task(task_tuple):
    i, total, row = task_tuple
    task_id = row["task_id"]
    source  = row["source"]
    expected_norm = compute_ground_truth(row["expected"])

    print(f"[{i+1}/{total}] {source}: {task_id}", flush=True)

    # M0: Greedy Baseline
    try:
        m0_text = llm_api(row["prompt"], max_tokens=1024, temperature=0.0, stop=STOP_TOKENS)
        m0_grid = extract_tag(m0_text, "grid")
        correct_m0 = normalize_grid(m0_grid) == expected_norm
    except Exception as e:
        correct_m0 = False
        print(f"  M0 ERROR: {e}", flush=True)

    # M2/M3: Stochastic Sampling (parallel within this task)
    candidates = []

    def run_sample(s_idx):
        try:
            out      = llm_api(row["prompt"], 1024, 0.7, top_p=0.9, stop=STOP_TOKENS)
            grid_str = extract_tag(out, "grid")
            think    = extract_tag(out, "think")
            return grid_str, think
        except Exception:
            return None, None

    with concurrent.futures.ThreadPoolExecutor(max_workers=N_SAMPLES) as exe:
        for grid_str, think in exe.map(run_sample, range(N_SAMPLES)):
            if grid_str:
                candidates.append((normalize_grid(grid_str), think))

    # M2: majority vote
    grid_counts = Counter(g for g, _ in candidates)
    correct_m2 = (grid_counts.most_common(1)[0][0] == expected_norm) if grid_counts else False

    # M3: diversity-weighted consensus
    grid_rules = {}
    for g, r in candidates:
        grid_rules.setdefault(g, set()).add(r)

    if grid_rules:
        m3_pred = sorted(
            grid_rules.items(),
            key=lambda x: (len(x[1]), grid_counts[x[0]]),
            reverse=True
        )[0][0]
        correct_m3 = (m3_pred == expected_norm)
    else:
        correct_m3 = False

    verdict = f"M0:{'V' if correct_m0 else 'X'} M2:{'V' if correct_m2 else 'X'} M3:{'V' if correct_m3 else 'X'}"
    print(f"  [{verdict}]", flush=True)

    result = {
        "task_id":    task_id,
        "family":     row["family"],
        "source":     source,
        "correct_m0": correct_m0,
        "correct_m2": correct_m2,
        "correct_m3": correct_m3,
    }

    with _results_lock:
        _results_store.append(result)
        pd.DataFrame(_results_store).to_csv(
            os.path.join(OUTPUT_DIR, "h200_live.csv"), index=False
        )

    return result


# ==============================================================================
# Main
# ==============================================================================

def run_evaluation(df):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    total = len(df)
    print(f"\nH200 NVL BENCHMARK: {total} tasks | {TASK_WORKERS} concurrent tasks | vLLM continuous batching")
    print(f"Peak parallel streams: {TASK_WORKERS} x {N_SAMPLES + 1} = {TASK_WORKERS * (N_SAMPLES + 1)} simultaneous\n")

    task_tuples = [(i, total, row) for i, (_, row) in enumerate(df.iterrows())]

    start = time.time()
    with concurrent.futures.ThreadPoolExecutor(max_workers=TASK_WORKERS) as executor:
        list(executor.map(evaluate_task, task_tuples))
    elapsed = time.time() - start

    with _results_lock:
        all_df = pd.DataFrame(_results_store)

    all_df.to_csv(os.path.join(OUTPUT_DIR, "h200_final.csv"), index=False)

    m0_pct = all_df.correct_m0.mean() * 100
    m3_pct = all_df.correct_m3.mean() * 100
    rec  = ((~all_df.correct_m0) & all_df.correct_m3).sum()
    fals = (all_df.correct_m0 & ~all_df.correct_m3).sum()

    print(f"\n{'='*55}")
    print(f"COMPLETE: {len(all_df)} total tasks in {elapsed/60:.1f} min")
    print(f"  M0 (Greedy):    {m0_pct:.1f}%")
    print(f"  M3 (Epistemic): {m3_pct:.1f}%  (+{m3_pct - m0_pct:.1f}pp)")
    print(f"  Epistemic Recoveries:  {rec}")
    print(f"  Honest Falsifications: {fals}")
    print(f"  Throughput: {len(all_df) / (elapsed / 60):.1f} tasks/min")
    print(f"{'='*55}")

    return all_df


if __name__ == "__main__":
    df_synthetic = load_directory(SYNTHETIC_DIR, "Synthetic")
    df_human     = load_directory(HUMAN_DIR, "Human-Kaggle")
    ultimate_df  = pd.concat([df_synthetic, df_human], ignore_index=True)

    if not ultimate_df.empty:
        done_ids = load_resume_state(RESUME_FROM)
        if done_ids:
            before = len(ultimate_df)
            ultimate_df = ultimate_df[~ultimate_df["task_id"].isin(done_ids)].reset_index(drop=True)
            print(f"RESUME: skipping {before - len(ultimate_df)} done, {len(ultimate_df)} remaining\n")

        boot_vllm()
        run_evaluation(ultimate_df)
