#!/usr/bin/env python3
"""
02_generate_72b_signals.py
==========================
Generates the ARC epistemic signals natively using Qwen/Qwen2.5-72B-Instruct.
This implementation physically avoids sequential latency natively by executing
`num_return_sequences=10` natively, dropping the 40-hour generator 
sequence constraint down to roughly ~4 hours natively on PyTorch 2.8.0 
by consuming the massive unused VRAM arrays.
"""
import os
import json
import re
import math
from pathlib import Path
from collections import Counter
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL_ID = "Qwen/Qwen2.5-72B-Instruct"
TASKS_DIR = Path("competition_submission/benchmark_package/tasks_seed_v0")
OUTPUT_FILE = "supervision_72B.jsonl"
STOP_TOKEN = "<|im_end|>" # Correct for Qwen2.5-Instruct

MAX_SEQ_LENGTH = 4096 # Maximum input context
MAX_NEW_TOKENS = 1200 # For step-by-step thinking + grid output

def normalize_grid(g_str: str) -> str:
    if not g_str: return "INVALID"
    return g_str.replace(" ", "").replace("\n", "").replace("[", "").replace("]", "").replace(",", "")

def extract_tag(content: str, tag: str) -> str:
    match = re.search(f"<{tag}>(.*?)</{tag}>", content, re.DOTALL | re.IGNORECASE)
    return match.group(1).strip() if match else ""

def calculate_entropy(probabilities):
    return -sum(p * math.log2(p) for p in probabilities if p > 0)

def compute_signals(m0_grid, samples):
    grid_counts = Counter(normalize_grid(g) for g in samples if g)
    total_valid = sum(grid_counts.values())
    if total_valid == 0:
        return {"output_entropy": 0, "output_margin": 0, "distinct_output_classes": 0, "m0_coalition_mass": 0, "m0_output_rank": 99}, []
    
    dist = {g: count/total_valid for g, count in grid_counts.items()}
    sorted_classes = sorted(dist.items(), key=lambda x: x[1], reverse=True)
    probs = [t[1] for t in sorted_classes]
    
    entropy = calculate_entropy(probs)
    margin = probs[0] - probs[1] if len(probs) > 1 else probs[0]
    
    norm_m0 = normalize_grid(m0_grid)
    m0_mass = dist.get(norm_m0, 0.0)
    m0_rank = next((i + 1 for i, (g, _) in enumerate(sorted_classes) if g == norm_m0), len(sorted_classes) + 1)
    
    signals = {
        "output_entropy": round(entropy, 4),
        "output_margin": round(margin, 4),
        "distinct_output_classes": len(probs),
        "m0_coalition_mass": round(m0_mass, 4),
        "m0_output_rank": m0_rank
    }
    
    evidence = [{"output_fingerprint": g[:30], "normalized_mass": round(m, 4), "hypothesis_count": grid_counts[g]} for g, m in sorted_classes]
    return signals, evidence

def main():
    print(f"Loading {MODEL_ID} natively in PyTorch utilizing 192GB Dimensional Binding...")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_ID,
        torch_dtype=torch.bfloat16,
        device_map="auto",
        attn_implementation="sdpa" # Use Native PyTorch SDPA for Blackwell sm_100 stability
    )
    model.eval()

    # --- ADD PADDING FOR BATCHING ---
    tokenizer.padding_side = "left"
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    BATCH_SIZE = 8
    all_files = sorted([f for f in os.listdir(TASKS_DIR) if f.endswith(".json")])
    existing_tasks = set()
    if os.path.exists(OUTPUT_FILE):
        with open(OUTPUT_FILE) as f:
            for line in f:
                try: existing_tasks.add(json.loads(line)["task_id"])
                except: pass
                
    pending_files = [f for f in all_files if f.replace(".json", "") not in existing_tasks]
    print(f"Resuming {len(pending_files)} tasks in batches of {BATCH_SIZE}...")

    for i in range(0, len(pending_files), BATCH_SIZE):
        batch_files = pending_files[i:i+BATCH_SIZE]
        tasks_data = []
        prompts = []
        
        for filename in batch_files:
            with open(TASKS_DIR / filename) as f:
                task = json.load(f)
            tasks_data.append(task)
            
            test_input = task["test"][0]["input"]
            train_str = "".join([f"Train IN:\n{pair['input']}\nOUT:\n{pair['output']}\n\n" for pair in task.get("train", [])])
            base_prompt = f"Solve the ARC puzzle. Think inside <think></think> tags, then present the grid inside <grid></grid> tags.\n{train_str}Test IN:\n{test_input}\n\n"
            prompt = f"<|im_start|>user\n{base_prompt}<|im_end|>\n<|im_start|>assistant\n"
            prompts.append(prompt)
            
        inputs = tokenizer(prompts, return_tensors="pt", padding=True, truncation=True, max_length=MAX_SEQ_LENGTH).to(model.device)
        print(f"Processing Batch {i//BATCH_SIZE + 1} ({len(batch_files)} tasks) natively on Batched Transformers...")
        
        try:
            # --- M0 (Greedy Matrix Pass) ---
            with torch.no_grad():
                m0_ids = model.generate(**inputs, max_new_tokens=MAX_NEW_TOKENS, do_sample=False, use_cache=True)
            
            m0_grids = []
            m0_thinks = []
            for j in range(len(batch_files)):
                m0_text = tokenizer.decode(m0_ids[j][inputs.input_ids.shape[1]:], skip_special_tokens=True)
                m0_grids.append(extract_tag(m0_text, "grid"))
                m0_thinks.append(extract_tag(m0_text, "think"))
            
            # --- M3 (Consensus 5 Samples) NATIVE BATCHED ACCELERATION ---
            samples_per_task = [[] for _ in range(len(batch_files))]
            NUM_SEQ = 5
            
            with torch.no_grad():
                samp_ids = model.generate(**inputs, max_new_tokens=MAX_NEW_TOKENS, do_sample=True, temperature=0.7, top_p=0.9, num_return_sequences=NUM_SEQ, use_cache=True)
            
            for j in range(len(batch_files)):
                for k in range(NUM_SEQ):
                    idx = j * NUM_SEQ + k
                    samp_text = tokenizer.decode(samp_ids[idx][inputs.input_ids.shape[1]:], skip_special_tokens=True)
                    samples_per_task[j].append(extract_tag(samp_text, "grid"))
            
            # Process results for batch
            for j, filename in enumerate(batch_files):
                task = tasks_data[j]
                m0_grid = m0_grids[j]
                m0_think = m0_thinks[j]
                samples = samples_per_task[j]
                
                signals, evidence = compute_signals(m0_grid, samples)
                
                if "golden" in task and "expected_test_outputs" in task["golden"]:
                    expected = task["golden"]["expected_test_outputs"][0]
                elif "output" in task["test"][0]:
                    expected = task["test"][0]["output"]
                else: continue
                
                m0_correct = normalize_grid(m0_grid) == normalize_grid(str(expected))
                m3_grid = evidence[0]["output_fingerprint"] if evidence else ""
                m3_correct = m3_grid == normalize_grid(str(expected))[:30]

                if m0_correct:
                    case_type = "STAY"
                    target_grid = m0_grid
                elif m3_correct:
                    case_type = "SWITCH"
                    target_grid = m3_grid
                else:
                    continue

                record = {
                    "task_id": filename.replace(".json", ""),
                    "family": task.get("family", "unknown"),
                    "tier": task.get("tier", 3),
                    "case_type": case_type,
                    "prompt": prompts[j],
                    "m0_prediction": m0_grid,
                    "m0_hypothesis": m0_think,
                    "coalition_evidence": evidence,
                    "epistemic_signals": signals,
                    "decision": case_type,
                    "target_output": target_grid,
                }
                
                with open(OUTPUT_FILE, "a") as f:
                    f.write(json.dumps(record) + "\n")
                    
        except RuntimeError as e:
            if "out of memory" in str(e).lower():
                print(f"OOM dynamically hit on Batch {i//BATCH_SIZE + 1}! Falling back to sequential execution...")
                torch.cuda.empty_cache()
                
                for j, filename in enumerate(batch_files):
                    print(f"  -> Sequoia Fallback for {filename}")
                    single_inputs = tokenizer(prompts[j], return_tensors="pt", truncation=True, max_length=MAX_SEQ_LENGTH).to(model.device)
                    try:
                        with torch.no_grad():
                            m0_sing = model.generate(**single_inputs, max_new_tokens=MAX_NEW_TOKENS, do_sample=False)
                            seq_m3 = model.generate(**single_inputs, max_new_tokens=MAX_NEW_TOKENS, do_sample=True, temperature=0.7, top_p=0.9, num_return_sequences=5)
                        
                        m0_t = tokenizer.decode(m0_sing[0][single_inputs.input_ids.shape[1]:], skip_special_tokens=True)
                        smpl_g = [extract_tag(tokenizer.decode(seq_m3[k][single_inputs.input_ids.shape[1]:], skip_special_tokens=True), "grid") for k in range(5)]
                        
                        mg = extract_tag(m0_t, "grid")
                        sig, evi = compute_signals(mg, smpl_g)
                        
                        task = tasks_data[j]
                        expected = task["golden"]["expected_test_outputs"][0] if "golden" in task else task["test"][0]["output"]
                        m0_c = normalize_grid(mg) == normalize_grid(str(expected))
                        m3_g = evi[0]["output_fingerprint"] if evi else ""
                        m3_c = m3_g == normalize_grid(str(expected))[:30]
                        ctype = "STAY" if m0_c else ("SWITCH" if m3_c else "STAY")
                        tgrid = mg if m0_c else (m3_g if m3_c else mg)
                        
                        record = {
                            "task_id": filename.replace(".json", ""), "family": task.get("family", "unknown"),
                            "tier": task.get("tier", 3), "case_type": ctype, "prompt": prompts[j], "m0_prediction": mg,
                            "m0_hypothesis": extract_tag(m0_t, "think"), "coalition_evidence": evi,
                            "epistemic_signals": sig, "decision": ctype, "target_output": tgrid
                        }
                        if m0_c or m3_c:
                            with open(OUTPUT_FILE, "a") as f: f.write(json.dumps(record) + "\n")
                    except Exception as seq_e:
                        print(f"    Failed sequential recovery: {seq_e}")
            else:
                raise e

if __name__ == "__main__":
    main()
