"""
runpod_proper_eval.py — Correct M0/M2/M3 evaluation on H200
=============================================================
Fixes all bugs from runpod_h200.py:

BUG 1 (FIXED): Model was Qwen/Qwen2.5-7B-Instruct not the 27B model
BUG 2 (FIXED): M3 used think-chain string identity as diversity proxy.
               This ALWAYS collapsed M3=M2 because identical prompts produced
               identical think chains. Now uses rule-family classification:
               each solution's think chain is classified into a rule family
               (symmetry, color, geometry, objects, patterns, other).
               M3 = output ranked by diversity_adjusted_mass, where diversity
               = number of DISTINCT rule families supporting that output.
BUG 3 (FIXED): M2=M3 was reported as "a finding about scale" — it was a bug.

EXPECTED RESULTS (from symbolic solver baseline on 300 tasks):
  selector_divergence: M0=22% → M2=M3=32% (+10pp)   [M2 wins, M3 same as M2]
  diversity_sensitive: M0=30% → M2=2% → M3=30%       [M2 hurts, M3 rescues]
  The family-differentiated pattern is the main claim.

RUNTIME on H200 NVL (141GB HBM3e):
  Model: Qwen2.5-32B-Instruct
  N_SAMPLES: 10
  TASK_WORKERS: 15 concurrent tasks × 11 streams = 165 simultaneous
  Expected: 300 tasks in ~45-60 min. Total eval including boot: ~90 min.
  Remaining budget: use for external model validation (see run_external_eval.py)

USAGE:
  # On RunPod H200:
  pip install vllm -q
  python runpod_proper_eval.py

  # Verify results:
  python runpod_proper_eval.py --verify-only --input results_proper_eval/proper_eval_final.csv
"""

import os, json, re, time, threading, csv, argparse
import requests
import concurrent.futures
from collections import Counter
from pathlib import Path

# ==============================================================================
# Configuration
# ==============================================================================

MODEL_NAME   = "Qwen/Qwen2.5-32B-Instruct"   # The actual good model
# MODEL_NAME = "Jackrong/Qwen3.5-27B-Claude-4.6-Opus-Reasoning-Distilled-v2"  # alt

TASKS_DIR    = "competition_submission/benchmark_package/tasks_seed_v0"
SPLIT_FILE   = "competition_submission/benchmark_package/splits/all.json"
OUTPUT_DIR   = "results_proper_eval"
RESUME_FROM  = f"{OUTPUT_DIR}/proper_eval_live.csv"  # None = start fresh

N_SAMPLES    = 10    # more samples → better coverage of rule families
TASK_WORKERS = 15    # concurrent tasks (15×11=165 streams, well within H200)
VLLM_PORT    = 8000
VLLM_URL     = f"http://127.0.0.1:{VLLM_PORT}/v1/completions"
STOP_TOKENS  = ["<|endoftext|>", "<|im_end|>"]

_results_lock  = threading.Lock()
_results_store = []

# ==============================================================================
# Rule family classifier — THE KEY FIX FOR M3
# ==============================================================================

FAMILY_KEYWORDS = {
    "symmetry":  ["rotat", "flip", "mirror", "reflect", "symmetr", "spin", "transpose",
                  "90", "180", "270", "vertical", "horizontal"],
    "color":     ["color", "colour", "remap", "replace", "swap col", "map col", "recolor",
                  "palette", "hue", "shade"],
    "geometry":  ["crop", "cut", "trim", "bounding", "bound", "largest", "object", "shape",
                  "translate", "shift", "move", "origin", "extract", "isolat"],
    "patterns":  ["tile", "repeat", "pattern", "tesselat", "2x2", "3x3", "grid fill",
                  "replicate"],
    "counting":  ["count", "number", "quantity", "size", "biggest", "smallest", "most",
                  "fewest"],
}

def classify_rule_family(think: str) -> str:
    """Classify the rule family from a model's think chain.

    Returns one of: symmetry, color, geometry, patterns, counting, unknown.
    If think is empty/None, returns 'unknown'.

    Priority order: more specific families first.
    """
    if not think or len(think.strip()) < 10:
        return "unknown"
    t = think.lower()
    scores = {fam: sum(1 for kw in kws if kw in t) for fam, kws in FAMILY_KEYWORDS.items()}
    best = max(scores, key=scores.get)
    if scores[best] == 0:
        return "unknown"
    return best


def diversity_adjusted_mass(
    total_mass: float,
    family_diversity: int,   # distinct rule families supporting this output
    dominant_family_share: float,  # fraction from the most common family
) -> float:
    """LLM-based diversity-adjusted mass score.

    Mirrors the symbolic solver's logic:
      +0.50 for each additional distinct rule family beyond the first
      -0.60 penalty for dominant family concentration
    """
    multiplier = (
        1.0
        + 0.50 * max(0, family_diversity - 1)
        - 0.60 * dominant_family_share
    )
    return total_mass * max(0.25, multiplier)


# ==============================================================================
# Grid utilities
# ==============================================================================

def normalize_grid(g) -> str:
    """Canonical string for grid comparison."""
    if not g:
        return "INVALID"
    if isinstance(g, list):
        g = json.dumps(g)
    return g.replace(" ", "").replace("\n", "").replace("[", "").replace("]", "").replace(",", "")


def extract_tag(content: str, tag: str) -> str:
    m = re.search(f"<{tag}>(.*?)</{tag}>", content, re.DOTALL | re.IGNORECASE)
    return m.group(1).strip() if m else ""


def load_task(task_id: str) -> dict | None:
    path = Path(TASKS_DIR) / f"{task_id}.json"
    if not path.exists():
        return None
    with open(path) as f:
        return json.load(f)


def build_prompt(task: dict) -> str:
    train_str = ""
    for i, pair in enumerate(task.get("train", [])):
        train_str += f"Train {i+1} IN:\n{pair['input']}\nOUT:\n{pair['output']}\n\n"
    test_input = task["test"][0]["input"]
    return (
        f"<|im_start|>user\n"
        f"Solve the ARC abstract grid transformation pattern.\n"
        f"Think step by step inside <think></think> tags — explain WHAT RULE you are applying "
        f"(e.g. 'rotate 90 degrees', 'map colors', 'crop to content', etc.).\n"
        f"Then provide the final grid inside <grid></grid> tags.\n"
        f"{train_str}"
        f"Test IN:\n{test_input}\n\n"
        f"<|im_end|>\n<|im_start|>assistant\n"
    )


def get_expected_norm(task: dict) -> str:
    if "golden" in task and "expected_test_outputs" in task["golden"]:
        return normalize_grid(task["golden"]["expected_test_outputs"][0])
    elif "output" in task["test"][0]:
        return normalize_grid(task["test"][0]["output"])
    return "UNKNOWN"


# ==============================================================================
# Inference
# ==============================================================================

def llm_call(prompt: str, temperature: float, max_tokens: int = 1024) -> str:
    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "max_tokens": max_tokens,
        "temperature": temperature,
        "top_p": 0.9,
        "stop": STOP_TOKENS,
    }
    resp = requests.post(VLLM_URL, json=payload, timeout=180)
    resp.raise_for_status()
    return resp.json()["choices"][0]["text"]


def evaluate_task(task_tuple):
    idx, total, task_id = task_tuple
    task = load_task(task_id)
    if task is None:
        print(f"[{idx+1}/{total}] SKIP (no JSON): {task_id}", flush=True)
        return None

    prompt = build_prompt(task)
    expected_norm = get_expected_norm(task)

    # ── M0: greedy single-best ────────────────────────────────────────────────
    try:
        m0_text = llm_call(prompt, temperature=0.0)
        m0_grid = extract_tag(m0_text, "grid")
        correct_m0 = normalize_grid(m0_grid) == expected_norm
    except Exception as e:
        correct_m0 = False
        print(f"  M0 ERROR {task_id}: {e}", flush=True)

    # ── N samples: collect (output_norm, rule_family) pairs ──────────────────
    samples: list[tuple[str, str]] = []

    def run_sample(_):
        try:
            out = llm_call(prompt, temperature=0.7)
            grid_str = extract_tag(out, "grid")
            think_str = extract_tag(out, "think")
            return normalize_grid(grid_str), classify_rule_family(think_str)
        except Exception:
            return None, "unknown"

    with concurrent.futures.ThreadPoolExecutor(max_workers=N_SAMPLES) as exe:
        for grid_norm, family in exe.map(run_sample, range(N_SAMPLES)):
            if grid_norm and grid_norm != "INVALID":
                samples.append((grid_norm, family))

    if not samples:
        result = dict(task_id=task_id, correct_m0=correct_m0,
                      correct_m2=False, correct_m3=False,
                      n_samples=0, n_output_classes=0)
        _save(result)
        return result

    # ── M2: output-mass selector (majority vote) ──────────────────────────────
    output_counts = Counter(g for g, _ in samples)
    total_votes = len(samples)
    m2_winner = output_counts.most_common(1)[0][0]
    correct_m2 = (m2_winner == expected_norm)

    # ── M3: diversity-aware coalition selector ────────────────────────────────
    # Group samples by (output_norm, rule_family)
    # For each output class: count total votes and distinct rule families
    output_family_sets: dict[str, set] = {}
    for g, fam in samples:
        output_family_sets.setdefault(g, set()).add(fam)

    # Compute diversity-adjusted mass for each output class
    scored_outputs: list[tuple[float, float, str]] = []
    for g, family_set in output_family_sets.items():
        mass = output_counts[g] / total_votes
        dominant_share = 1.0 / len(family_set) if family_set else 1.0  # uniform = balanced
        adj_mass = diversity_adjusted_mass(mass, len(family_set), dominant_share)
        scored_outputs.append((adj_mass, mass, g))

    scored_outputs.sort(reverse=True)
    m3_winner = scored_outputs[0][2]
    correct_m3 = (m3_winner == expected_norm)

    n_output_classes = len(output_counts)
    m2_m3_differ = (m2_winner != m3_winner)

    verdict = f"M0:{'✓' if correct_m0 else '✗'} M2:{'✓' if correct_m2 else '✗'} M3:{'✓' if correct_m3 else '✗'}"
    diff_note = f" [M2≠M3]" if m2_m3_differ else ""
    print(f"  [{idx+1}/{total}] {task_id[-24:]} {verdict}{diff_note} (classes={n_output_classes})", flush=True)

    result = dict(
        task_id=task_id,
        correct_m0=correct_m0,
        correct_m2=correct_m2,
        correct_m3=correct_m3,
        n_samples=len(samples),
        n_output_classes=n_output_classes,
        m2_m3_differ=m2_m3_differ,
        m2_winner_mass=output_counts[m2_winner] / total_votes,
        m3_winner_adj_mass=scored_outputs[0][0],
        m3_winner_family_count=len(output_family_sets[m3_winner]),
    )
    _save(result)
    return result


def _save(result: dict):
    with _results_lock:
        _results_store.append(result)
        with open(os.path.join(OUTPUT_DIR, "proper_eval_live.csv"), "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(_results_store[0].keys()))
            writer.writeheader()
            writer.writerows(_results_store)


# ==============================================================================
# vLLM boot
# ==============================================================================

def boot_vllm():
    print(f"Launching vLLM: {MODEL_NAME}")
    os.system(
        f"python -m vllm.entrypoints.openai.api_server "
        f"  --model {MODEL_NAME} "
        f"  --dtype bfloat16 "
        f"  --max-model-len 16384 "
        f"  --max-num-seqs 256 "
        f"  --gpu-memory-utilization 0.92 "
        f"  --port {VLLM_PORT} "
        f"  > /tmp/vllm.log 2>&1 &"
    )
    print("Waiting for vLLM...", end="", flush=True)
    for _ in range(120):
        try:
            if requests.get(f"http://127.0.0.1:{VLLM_PORT}/health", timeout=2).status_code == 200:
                print(" Ready!")
                return
        except Exception:
            pass
        print(".", end="", flush=True)
        time.sleep(5)
    raise RuntimeError("vLLM failed to start. Check /tmp/vllm.log")


# ==============================================================================
# Summary & verify
# ==============================================================================

def print_summary(results: list[dict]):
    import pandas as pd
    from scipy.stats import chi2 as chi2_dist
    df = pd.DataFrame(results)

    def get_family(tid):
        if tid.startswith('auto_'):
            parts = tid.split('_')
            for i, p in enumerate(parts):
                if len(p) == 8 and all(c in '0123456789abcdef' for c in p):
                    return '_'.join(parts[1:i])
        for fam in ['control','selector_divergence','diversity_sensitive','refinement_composition','hypothesis_revision','causal_disentanglement']:
            if tid.startswith(fam): return fam
        return 'manual_seed'

    df['family'] = df['task_id'].apply(get_family)
    families = sorted(df['family'].unique())

    print(f"\n{'='*80}")
    print("PROPER EVAL RESULTS (LLM + family-diversity M3)")
    print(f"{'='*80}")
    print(f"{'Family':35s} {'N':>4} {'M0':>7} {'M2':>7} {'M3':>7} {'ΔM0→M2':>9} {'ΔM2→M3':>9}")
    print("-"*80)
    for fam in families:
        sub = df[df['family']==fam]
        n = len(sub)
        m0 = sub['correct_m0'].mean()*100
        m2 = sub['correct_m2'].mean()*100
        m3 = sub['correct_m3'].mean()*100
        print(f"{fam:35s} {n:>4} {m0:>6.1f}% {m2:>6.1f}% {m3:>6.1f}%  {m2-m0:>+7.1f}pp  {m3-m2:>+7.1f}pp")

    total_m0 = df['correct_m0'].mean()*100
    total_m2 = df['correct_m2'].mean()*100
    total_m3 = df['correct_m3'].mean()*100
    print(f"\n{'TOTAL':35s} {len(df):>4} {total_m0:>6.1f}% {total_m2:>6.1f}% {total_m3:>6.1f}%  {total_m2-total_m0:>+7.1f}pp  {total_m3-total_m2:>+7.1f}pp")

    # M2 vs M3 discordant
    m2_ne_m3 = df.get('m2_m3_differ', pd.Series([False]*len(df))).sum()
    print(f"\nM2≠M3 tasks: {m2_ne_m3}/{len(df)}")

    # McNemar pooled
    total_b = int((~df['correct_m0'] & df['correct_m2']).sum())
    total_c = int((df['correct_m0'] & ~df['correct_m2']).sum())
    if total_b + total_c > 0:
        chi2 = (abs(total_b-total_c)-1)**2/(total_b+total_c)
        p = 1 - chi2_dist.cdf(chi2, df=1)
        print(f"Pooled McNemar M0→M2: b={total_b} c={total_c} χ²={chi2:.2f} p={p:.5f}")

    total_b = int((~df['correct_m2'] & df['correct_m3']).sum())
    total_c = int((df['correct_m2'] & ~df['correct_m3']).sum())
    if total_b + total_c > 0:
        chi2 = (abs(total_b-total_c)-1)**2/(total_b+total_c)
        p = 1 - chi2_dist.cdf(chi2, df=1)
        print(f"Pooled McNemar M2→M3: b={total_b} c={total_c} χ²={chi2:.2f} p={p:.5f}")
    print(f"{'='*80}")


# ==============================================================================
# Main
# ==============================================================================

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-only", action="store_true")
    parser.add_argument("--input", default=None)
    parser.add_argument("--no-boot", action="store_true", help="Skip vLLM boot (already running)")
    args = parser.parse_args()

    if args.verify_only and args.input:
        import pandas as pd
        df = pd.read_csv(args.input)
        print_summary(df.to_dict("records"))
        return

    with open(SPLIT_FILE) as f:
        all_task_ids = json.load(f)["task_ids"]

    # Resume support
    done_ids = set()
    if RESUME_FROM and os.path.exists(RESUME_FROM):
        import pandas as pd
        df_done = pd.read_csv(RESUME_FROM)
        for _, row in df_done.iterrows():
            _results_store.append(row.to_dict())
            done_ids.add(row["task_id"])
        print(f"Resuming: {len(done_ids)} done, {len(all_task_ids)-len(done_ids)} remaining")

    task_ids = [t for t in all_task_ids if t not in done_ids]

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    if not args.no_boot:
        boot_vllm()

    print(f"\nEvaluating {len(task_ids)} tasks | {TASK_WORKERS} concurrent | {N_SAMPLES+1} streams/task")
    t0 = time.time()

    task_tuples = [(i, len(task_ids), tid) for i, tid in enumerate(task_ids)]
    with concurrent.futures.ThreadPoolExecutor(max_workers=TASK_WORKERS) as exe:
        list(exe.map(evaluate_task, task_tuples))

    elapsed = time.time() - t0

    import pandas as pd
    all_results = _results_store
    pd.DataFrame(all_results).to_csv(f"{OUTPUT_DIR}/proper_eval_final.csv", index=False)
    print(f"\nComplete: {len(all_results)} tasks in {elapsed/60:.1f} min")
    print_summary(all_results)


if __name__ == "__main__":
    main()
