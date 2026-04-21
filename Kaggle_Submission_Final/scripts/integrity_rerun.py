"""
Integrity Re-run: evaluate the 10 tasks that got 400 errors due to oversized prompts.
Fixes by truncating the prompt to fit within max_model_len - max_new_tokens.
Merges corrected results back into h200_final.csv.
"""
import os, json, re, requests, pandas as pd, concurrent.futures
from collections import Counter

HUMAN_DIR   = "Kaggle_Submission_Final/tasks_arc400"
FINAL_CSV   = "results_h200/h200_final.csv"
VLLM_URL    = "http://127.0.0.1:8000/v1/completions"
MODEL_NAME  = "Qwen/Qwen2.5-7B-Instruct"
N_SAMPLES   = 5
MAX_CHARS   = 48000   # ~12000 tokens — safe under 16384 with headroom for output
STOP_TOKENS = ["<|" + "endoftext|>", "<|im_end|>"]

ERRORED_TASKS = [
    "arc_agi_929ab4e9", "arc_agi_981571dc", "arc_agi_ac0c5833",
    "arc_agi_af22c60d", "arc_agi_b9630600", "arc_agi_c663677b",
    "arc_agi_cad67732", "arc_agi_e619ca6e", "arc_agi_f3b10344",
    "arc_agi_f9d67f8b",
]


def extract_tag(content, tag):
    m = re.search(f"<{tag}>(.*?)</{tag}>", content, re.DOTALL | re.IGNORECASE)
    return m.group(1).strip() if m else ""


def normalize_grid(g):
    if not g:
        return "INVALID"
    return g.replace(" ", "").replace("\n", "").replace("[", "").replace("]", "").replace(",", "")


def compute_gt(expected_obj):
    return normalize_grid(json.dumps(expected_obj))


def llm_api(prompt, max_tokens, temperature, top_p=1.0):
    payload = {
        "model":       MODEL_NAME,
        "prompt":      prompt,
        "max_tokens":  max_tokens,
        "temperature": temperature,
        "top_p":       top_p,
        "stop":        STOP_TOKENS,
    }
    resp = requests.post(VLLM_URL, json=payload, timeout=180)
    resp.raise_for_status()
    return resp.json()["choices"][0]["text"]


def build_prompt(task, max_chars=MAX_CHARS):
    """Build prompt, truncating oldest training examples if needed to fit."""
    train_pairs = task.get("train", [])
    test_input  = task["test"][0]["input"]

    # Try with all train pairs, then drop from the end (least informative) until it fits
    for keep in range(len(train_pairs), 0, -1):
        train_str = ""
        for i, pair in enumerate(train_pairs[:keep]):
            train_str += f"Train {i+1} IN:\n{pair['input']}\nOUT:\n{pair['output']}\n\n"
        base = (
            "Solve the ARC abstract grid transformation pattern.\n"
            "Think step by step inside <think></think> tags, then provide "
            "the final grid inside <grid></grid> tags.\n"
            f"{train_str}Test IN:\n{test_input}\n\n"
        )
        if len(base) <= max_chars:
            return f"<|im_start|>user\n{base}<|im_end|>\n<|im_start|>assistant\n"

    # Absolute fallback: just test input, no training
    base = (
        "Solve the ARC abstract grid transformation pattern.\n"
        "Think step by step inside <think></think> tags, then provide "
        "the final grid inside <grid></grid> tags.\n"
        f"Test IN:\n{test_input}\n\n"
    )
    return f"<|im_start|>user\n{base}<|im_end|>\n<|im_start|>assistant\n"


def evaluate_task(task_id, prompt, expected_norm):
    print(f"\n  Evaluating {task_id}")

    try:
        m0_text = llm_api(prompt, 1024, 0.0)
        correct_m0 = normalize_grid(extract_tag(m0_text, "grid")) == expected_norm
    except Exception as e:
        correct_m0 = False
        print(f"  M0 ERROR: {e}")

    candidates = []
    def run_sample(s):
        try:
            out = llm_api(prompt, 1024, 0.7, top_p=0.9)
            return normalize_grid(extract_tag(out, "grid")), extract_tag(out, "think")
        except Exception:
            return None, None

    with concurrent.futures.ThreadPoolExecutor(max_workers=N_SAMPLES) as exe:
        for g, t in exe.map(run_sample, range(N_SAMPLES)):
            if g:
                candidates.append((g, t))

    grid_counts = Counter(g for g, _ in candidates)
    correct_m2 = (grid_counts.most_common(1)[0][0] == expected_norm) if grid_counts else False

    grid_rules = {}
    for g, r in candidates:
        grid_rules.setdefault(g, set()).add(r)

    if grid_rules:
        m3_pred = sorted(grid_rules.items(), key=lambda x: (len(x[1]), grid_counts[x[0]]), reverse=True)[0][0]
        correct_m3 = (m3_pred == expected_norm)
    else:
        correct_m3 = False

    print(f"  [M0:{'V' if correct_m0 else 'X'} M2:{'V' if correct_m2 else 'X'} M3:{'V' if correct_m3 else 'X'}]")
    return correct_m0, correct_m2, correct_m3


if __name__ == "__main__":
    print(f"=== INTEGRITY RE-RUN: {len(ERRORED_TASKS)} tasks ===\n")

    df = pd.read_csv(FINAL_CSV)

    for task_id in ERRORED_TASKS:
        json_path = os.path.join(HUMAN_DIR, f"{task_id}.json")
        if not os.path.exists(json_path):
            print(f"  SKIP {task_id}: JSON not found")
            continue

        with open(json_path) as f:
            task = json.load(f)

        # Mirror load_directory's golden/output fallback
        if "golden" in task and "expected_test_outputs" in task["golden"]:
            expected_obj = task["golden"]["expected_test_outputs"][0]
        elif "output" in task["test"][0]:
            expected_obj = task["test"][0]["output"]
        else:
            print(f"  SKIP {task_id}: no ground truth available")
            continue
        expected_norm = compute_gt(expected_obj)
        prompt        = build_prompt(task)
        print(f"  Prompt chars: {len(prompt):,} (~{len(prompt)//4:,} tokens)")

        m0, m2, m3 = evaluate_task(task_id, prompt, expected_norm)

        # Update the row in the dataframe
        mask = df["task_id"] == task_id
        if mask.any():
            df.loc[mask, "correct_m0"] = m0
            df.loc[mask, "correct_m2"] = m2
            df.loc[mask, "correct_m3"] = m3
        else:
            print(f"  WARNING: {task_id} not found in CSV - appending")
            df = pd.concat([df, pd.DataFrame([{
                "task_id": task_id, "family": "human_authored",
                "source": "Human-Kaggle", "correct_m0": m0, "correct_m2": m2, "correct_m3": m3
            }])], ignore_index=True)

    df.to_csv(FINAL_CSV, index=False)
    print(f"\nIntegrity re-run complete. {FINAL_CSV} updated.")

    # Print corrected summary
    m0_pct = df.correct_m0.mean() * 100
    m3_pct = df.correct_m3.mean() * 100
    rec  = ((~df.correct_m0) & df.correct_m3).sum()
    fals = (df.correct_m0 & ~df.correct_m3).sum()
    print(f"Final: M0={m0_pct:.1f}%  M3={m3_pct:.1f}%  Recoveries={rec}  Falsifications={fals}")
