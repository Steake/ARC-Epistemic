# ==============================================================================
# ARC Epistemic v2: Metacognitive Task Wrapper (Kaggle Benchmark Submission)
# ==============================================================================
# This notebook registers the Epistemic ARC Benchmark for Kaggle's evaluation
# backend using the required `kaggle_benchmarks` library.
#
# It implements the M2 (Coalition Mass) and M3 (Diversity-Aware) Epistemic
# Sampling algorithm by instructing the Kaggle-injected LLM to generate 
# multiple distinct hypotheses with structural reasoning blocks.
# ==============================================================================

import json
import os
import re
import pandas as pd
from collections import Counter
import kaggle_benchmarks as kbench

DATASET_DIR = "/kaggle/input/arc-epistemic/tasks_seed_v0"  # Update this to match your Kaggle Dataset name

def load_tasks():
    rows = []
    if not os.path.exists(DATASET_DIR):
        print(f"Dataset path {DATASET_DIR} not found. Returning a mock row for interactive testing.")
        prompt = (
            "Solve the ARC abstract grid transformation pattern.\n"
            "Generate 3 distinct hypotheses for the test output. For each hypothesis, "
            "provide your step-by-step reasoning inside <think></think> tags and the final grid inside <grid></grid> tags.\n"
            "Test IN:\n[[1, 1], [1, 1]]\n\n"
        )
        return pd.DataFrame([{"task_id": "mock_task", "family": "mock", "prompt": prompt, "expected": "[[0, 0], [0, 0]]", "phil_mot": "mock", "epist_chain": "mock"}])
        
    for filename in sorted(os.listdir(DATASET_DIR)):
        if filename.endswith(".json"):
            with open(os.path.join(DATASET_DIR, filename)) as f:
                task = json.load(f)
                
                phil_mot = task.get("philosophical_motivation", "N/A")
                epist_chain = task.get("epistemic_chain_of_custody", "N/A")
                
                train_str = ""
                for i, pair in enumerate(task.get("train", [])):
                    train_str += f"Train {i+1} IN:\n{pair['input']}\nOUT:\n{pair['output']}\n\n"
                
                test_input = task["test"][0]["input"]
                expected = task["golden"]["expected_test_outputs"][0]
                
                # We prompt the LLM to generate 5 samples in one go, simulating Epistemic Sampling
                # without requiring access to the LLM's temperature parameter.
                prompt = (
                    "Solve the ARC abstract grid transformation pattern.\n"
                    "Generate exactly 5 distinct plausible hypotheses for the test output. "
                    "For each hypothesis, carefully provide your step-by-step reasoning inside <think></think> tags, "
                    "followed immediately by the final 2D integer array grid inside <grid></grid> tags.\n"
                    f"{train_str}Test IN:\n{test_input}\n\n"
                    "Remember: Output 5 <think> paired with 5 <grid> tags."
                )
                
                rows.append({
                    "task_id": task.get("task_id", filename),
                    "family": task.get("family", "unknown"),
                    "prompt": prompt, 
                    "expected": str(expected),
                    "phil_mot": phil_mot,
                    "epist_chain": epist_chain
                })
    return pd.DataFrame(rows)

df = load_tasks()

def extract_all_tags(content: str, tag: str):
    """Extracts all instances of a tag from the LLM output."""
    pattern = f"<{tag}>(.*?)</{tag}>"
    return [match.group(1).strip() for match in re.finditer(pattern, content, re.DOTALL | re.IGNORECASE)]

def normalize_grid(g_str: str) -> str:
    if not g_str: return "INVALID"
    return g_str.replace(" ", "").replace("\n", "").replace("[", "").replace("]", "").replace(",", "")

@kbench.task(name="arc_epistemic_eval")
def evaluate_arc(llm, task_id: str, family: str, prompt: str, expected: str, phil_mot: str, epist_chain: str) -> bool:
    """
    Evaluates the injected Kaggle LLM on the Epistemic ARC Benchmark using 
    M3 (Diversity-Aware) output grouping.
    """
    print(f"\n--- Evaluating Task: {task_id} [{family}] ---")
    print(f"Motivation: {phil_mot[:100]}...")
    
    # Query the Kaggle-hosted LLM wrapper
    response = llm.prompt(prompt).text if hasattr(llm.prompt(prompt), 'text') else str(llm.prompt(prompt))
    
    # 1. Epistemic Parsing
    grids = extract_all_tags(response, "grid")
    thinks = extract_all_tags(response, "think")
    
    expected_normalized = normalize_grid(expected)
    
    # Fallback to standard check if the model failed to follow the 5-hypothesis format
    if not grids:
        print("Model failed to output <grid> tags. Falling back to simple string matching.")
        clean_response = response.replace(" ", "").replace("\n", "").replace("[", "").replace("]", "").replace(",", "")
        return kbench.assertions.assert_contains(
            expected_normalized, clean_response, expectation="LLM must emit the exact 2D output array."
        )

    # 2. Match <think> blocks to <grid> outputs for the M3 analysis
    candidates = []
    for i, g in enumerate(grids):
        rule = thinks[i] if i < len(thinks) else f"Missing Rule {i}"
        candidates.append((normalize_grid(g), rule))
        
    # 3. M2: Coalition Structural Mass
    grid_counts = Counter([cand[0] for cand in candidates])
    
    # 4. M3: Diversity-Aware Output Grouping
    grid_rules = {}
    for g, r in candidates:
        grid_rules.setdefault(g, set()).add(r)
        
    m3_prediction = None
    if grid_rules:
        # Sort explicitly by Diversity (rule count) -> then Mass (raw grid count)
        sorted_by_diversity = sorted(
            grid_rules.items(), 
            key=lambda item: (len(item[1]), grid_counts[item[0]]), 
            reverse=True
        )
        m3_prediction = sorted_by_diversity[0][0]
        
    print(f"Total hypotheses generated: {len(candidates)}")
    print(f"Unique structural rules found for top prediction: {len(grid_rules.get(m3_prediction, set()))}")
    
    # Check if the M3 selected prediction matches the expected output
    is_correct = (m3_prediction == expected_normalized)
    
    # Kbench assertions to inform Kaggle's backend evaluator
    if is_correct:
         return kbench.assertions.assertTrue(True, expectation="M3 epistemic sampling successfully recovered the target grid.")
    else:
         # Failing assertion strings output cleanly for analytics
         return kbench.assertions.assert_contains(
            expected_normalized, m3_prediction, expectation="M3 epistemic sampling failed to recover the target grid."
         )

# When you run this notebook interactively, this evaluates the dataset.
# evaluate_arc.evaluate(llm=[kbench.llm], evaluation_data=df)

# Designate main Kaggle task output
# %choose evaluate_arc
