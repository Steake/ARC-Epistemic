# Kaggle Benchmark Sandbox Implementation
# Copy-paste this into a Kaggle Notebook, with the 303 JSON files uploaded as a Kaggle Dataset.

import json
import os
import pandas as pd
import kaggle_benchmarks as kbench

DATASET_DIR = "/kaggle/input/arc-epistemic/tasks_seed_v0"  # Update this to match your Kaggle Dataset path

def load_tasks():
    rows = []
    if not os.path.exists(DATASET_DIR):
        print(f"Dataset path {DATASET_DIR} not found. Returning mock dataframe for testing.")
        return pd.DataFrame([{"task_id": "test", "prompt": "1+1=?", "expected": "2", "philosophical_motivation": "mock", "epistemic_chain_of_custody": "mock"}])
        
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
                
                prompt = (
                    "Solve the ARC abstract grid transformation pattern.\n"
                    f"{train_str}Test IN:\n{test_input}\n\n"
                    "Compute the exact Test OUT grid and output it as a 2D integer array."
                )
                
                rows.append({
                    "task_id": task.get("task_id", filename),
                    "prompt": prompt, 
                    "expected": str(expected),
                    "philosophical_motivation": phil_mot,
                    "epistemic_chain_of_custody": epist_chain
                })
    return pd.DataFrame(rows)

df = load_tasks()

@kbench.task(name="arc_epistemic_eval")
def evaluate_arc(llm, task_id: str, prompt: str, expected: str, philosophical_motivation: str, epistemic_chain_of_custody: str) -> bool:
    """Evaluate if the LLM correctly generates the target grid while tracking epistemic chain of custody."""
    print(f"\n--- Evaluating Task: {task_id} ---")
    print(f"Philosophical Motivation: {philosophical_motivation}")
    print(f"Epistemic Chain of Custody: {epistemic_chain_of_custody}")
    print("---------------------------------")
    
    # Query the Kaggle-hosted LLM (M0 baseline equivalent)
    response = llm.prompt(prompt)
    
    # Strip spaces for robust grid comparison
    clean_expected = expected.replace(" ", "")
    clean_response = response.replace(" ", "")
    
    return kbench.assertions.assert_contains(
        clean_expected, clean_response, expectation="LLM must emit the exact 2D output array."
    )

# When you run this notebook interactively, this line evaluates the dataset.
# evaluate_arc.evaluate(llm=[kbench.llm], evaluation_data=df)

# Designate main Kaggle task output
# %choose evaluate_arc
