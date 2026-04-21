#!/usr/bin/env python3
"""
retrain_signals_only.py — Targeted fine-tune from existing epistemic checkpoint.

Key insight from oracle analysis:
  - Training used full task grids in prompt
  - Inference used signals-only prompt
  - Distribution shift caused 20.5% miss rate on SWITCH-optimal tasks

Fix:
  1. Convert existing supervision JSONL to signals-only format (matching inference)
  2. Oversample selector_divergence SWITCH cases with boundary signals
  3. Fine-tune FROM existing epistemic checkpoint (fast — 200-tok prompts)
  4. Validate

Expected training time: ~15-30 minutes (vs 105 min for original with full grids)
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import torch
from peft import get_peft_model, LoraConfig, TaskType, PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer
from torch.utils.data import Dataset, DataLoader
from torch.optim import AdamW
from transformers import get_linear_schedule_with_warmup

# ── Config ──────────────────────────────────────────────────────────────────

BASE_MODEL      = "Jackrong/Qwen3.5-27B-Claude-4.6-Opus-Reasoning-Distilled-v2"
# Note: We are STARTING FRESH for v8 to clear any v6 categorical branding/biases
# FROM_CHECKPOINT = "/workspace/checkpoints_v2/epistemic/final" 
DATA_PATH       = "/workspace/supervision_selector_v2.jsonl"
OUTPUT_DIR      = "/workspace/checkpoints_v2/epistemic_v8"
LOG_PATH        = "/workspace/results/retrain_v8.log"
TARGET_FAMILY   = None  # All families for signal-pure cross-training
EPOCHS          = 3
BATCH_SIZE      = 4
GRAD_ACCUM      = 4     # Effective batch 16
LR              = 5e-5
OVERSAMPLE_HARD = 10
MAX_SEQ_LEN     = 512   
PAD_TOKEN_ID    = 248044

LORA_R       = 64
LORA_ALPHA   = 128
LORA_DROPOUT = 0.1


# ── Signals-only prompt builder ──────────────────────────────────────────────

def make_signals_only_prompt(ex: dict, scrub_id: str = None) -> str:
    """Convert a full-grid training example to signals-only format
    matching the inference _epistemic_prompt() function exactly."""
    signals = ex.get("epistemic_signals", {})
    coalition = ex.get("coalition_evidence", [])
    
    # SCRUBBING: Use task_0001 style IDs to prevent cheating via family names
    task_id = scrub_id or "task_0000"
    m0_hypothesis = ex.get("m0_hypothesis", "unknown")

    entropy   = signals.get("output_entropy",          0.0)
    margin    = signals.get("output_margin",           0.0)
    n_classes = signals.get("distinct_output_classes",   0)
    m0_rank   = signals.get("m0_output_rank",            0)
    m0_mass   = signals.get("m0_coalition_mass",         0.0)

    lines = [
        f"Task: {task_id}",
        "",
        "### Epistemic context",
        f"Greedy hypothesis: {m0_hypothesis}",
        f"Output entropy:    {entropy:.6f}",
        f"Output margin:     {margin:.6f}",
        f"Output classes:    {n_classes}",
        f"Greedy rank:       #{m0_rank} in coalition",
        f"Greedy mass:       {m0_mass:.6f}",
        "",
        "Coalition evidence (by diversity-adjusted mass):",
    ]

    for i, s in enumerate(coalition[:3]):
        lines.append(
            f"  [{i+1}] mass={s.get('normalized_mass', 0):.4f} "
            f"diversity={s.get('diversity_score', 0):.4f} "
            f"count={s.get('hypothesis_count', 0)}"
        )

    lines.append("")
    lines.append("### Epistemic decision")
    lines.append("Decision: ")  # Model outputs SWITCH or STAY next
    return "\n".join(lines)


def make_completion(ex: dict) -> str:
    """The completion is just the decision token."""
    return ex.get("decision", "STAY")


# ── Dataset ──────────────────────────────────────────────────────────────────

class SelectorDataset(Dataset):
    def __init__(self, data: list[dict], tokenizer, max_len: int):
        self.examples = []
        for i, ex in enumerate(data):
            # scrub_id matches common ARC-style generic pointers
            scrub_id = f"task_{i:04d}" 
            prompt     = make_signals_only_prompt(ex, scrub_id=scrub_id)
            completion = make_completion(ex)
            full_text  = prompt + completion
            enc = tokenizer(
                full_text,
                max_length=max_len,
                truncation=True,
                return_tensors="pt",
            )
            input_ids = enc["input_ids"][0]
            # Mask prompt tokens — only train on completion
            prompt_enc = tokenizer(
                prompt,
                max_length=max_len,
                truncation=True,
                return_tensors="pt",
            )
            prompt_len = prompt_enc["input_ids"].shape[1]
            labels = input_ids.clone()
            
            # Use precise token counts for decision as learned from server check:
            # SWITCH: 1 token from end ('ĠSWITCH')
            # STAY:   2 tokens from end ('ĠST', 'AY')
            if completion == "SWITCH":
                labels[:-1] = -100
            else:
                labels[:-2] = -100
                
            self.examples.append({"input_ids": input_ids, "labels": labels})

    def __len__(self):  return len(self.examples)
    def __getitem__(self, i): return self.examples[i]


def collate_fn(batch):
    max_len = max(b["input_ids"].shape[0] for b in batch)
    input_ids = torch.full((len(batch), max_len), PAD_TOKEN_ID, dtype=torch.long)
    labels    = torch.full((len(batch), max_len), -100, dtype=torch.long)
    for i, b in enumerate(batch):
        n = b["input_ids"].shape[0]
        input_ids[i, :n] = b["input_ids"]
        labels[i, :n]    = b["labels"]
    
    # Critical: Ensure at least one label is active per batch element
    # if (labels != -100).sum() == 0:
    #    raise ValueError("All labels are masked - dataset broken")
    
    attn = (input_ids != PAD_TOKEN_ID).long()
    return {"input_ids": input_ids, "attention_mask": attn, "labels": labels}


# ── Main ─────────────────────────────────────────────────────────────────────

def main():
    log = open(LOG_PATH, "w", buffering=1)

    def p(msg):
        print(msg, flush=True)
        print(msg, file=log, flush=True)

    p(f"Loading base model: {BASE_MODEL}")
    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    p(f"Loading base model in Bfloat16: {BASE_MODEL}")
    model = AutoModelForCausalLM.from_pretrained(
        BASE_MODEL,
        torch_dtype=torch.bfloat16,
        device_map="auto",
        trust_remote_code=True,
    )
    
    # Add NEW LoRA adapter for v8
    lora_config = LoraConfig(
        r=LORA_R,
        lora_alpha=LORA_ALPHA,
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
        lora_dropout=LORA_DROPOUT,
        bias="none",
        task_type=TaskType.CAUSAL_LM,
    )
    model = get_peft_model(model, lora_config)
    model.print_trainable_parameters()
    model.train()

    p(f"Model loaded. Loading training data from {DATA_PATH}")
    raw = [json.loads(l) for l in open(DATA_PATH)]

    # Filter to target family
    if TARGET_FAMILY:
        filtered = [e for e in raw if e.get("family") == TARGET_FAMILY]
        p(f"Filtered to {TARGET_FAMILY}: {len(filtered)} / {len(raw)} examples")
    else:
        filtered = raw
        p(f"Using all families: {len(filtered)} examples")

    # Separate by decision
    switch_cases = [e for e in filtered if e.get("decision") == "SWITCH"]
    stay_cases   = [e for e in filtered if e.get("decision") == "STAY"]
    p(f"SWITCH: {len(switch_cases)}, STAY: {len(stay_cases)}")

    # Oversample SWITCH boundary cases (entropy 0.65-0.90 → the hard zone)
    def is_boundary(ex):
        sig = ex.get("epistemic_signals", {})
        ent = sig.get("output_entropy", 0)
        mar = sig.get("output_margin", 1)
        # Targeted oversampling of cases where M0 is 'shaky'
        return (ent > 0.60 and mar < 0.25)

    boundary_switch = [e for e in switch_cases if is_boundary(e)]
    p(f"Boundary SWITCH cases (hard zone): {len(boundary_switch)}")

    # v8 Strategy: Heavy weighting of Switch examples to break the prior
    train_data = filtered + boundary_switch * OVERSAMPLE_HARD
    import random; random.shuffle(train_data)
    p(f"Final training set: {len(train_data)} examples (after oversampling)")

    p("Building dataset...")
    dataset = SelectorDataset(train_data, tokenizer, MAX_SEQ_LEN)
    p(f"Dataset built: {len(dataset)} tokenized examples")

    loader = DataLoader(dataset, batch_size=BATCH_SIZE, shuffle=True, collate_fn=collate_fn)

    optimizer = AdamW(model.parameters(), lr=LR)
    total_steps = len(loader) * EPOCHS
    scheduler = get_linear_schedule_with_warmup(optimizer, num_warmup_steps=10, num_training_steps=total_steps)

    p(f"\nTraining: {EPOCHS} epochs, {len(loader)} batches/epoch, {total_steps} total steps")
    p(f"Output: {OUTPUT_DIR}\n")

    global_step = 0
    effective_step = 0
    for epoch in range(EPOCHS):
        epoch_loss = 0.0
        optimizer.zero_grad()
        for batch_idx, batch in enumerate(loader):
            batch = {k: v.to(model.device) for k, v in batch.items()}
            out = model(**batch)
            loss = out.loss / GRAD_ACCUM
            loss.backward()
            
            if (batch_idx + 1) % GRAD_ACCUM == 0 or (batch_idx + 1) == len(loader):
                torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                optimizer.step()
                scheduler.step()
                optimizer.zero_grad()
                effective_step += 1
                
                if effective_step % 5 == 0:
                    p(f"  Step {effective_step}/{total_steps//GRAD_ACCUM} | loss={loss.item()*GRAD_ACCUM:.4f} | epoch={epoch+1}")
            
            epoch_loss += loss.item() * GRAD_ACCUM
            global_step += 1

        avg_loss = epoch_loss / len(loader)
        p(f"Epoch {epoch+1}/{EPOCHS} done — avg_loss={avg_loss:.4f}")

    p(f"\nSaving to {OUTPUT_DIR}")
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    model.save_pretrained(f"{OUTPUT_DIR}/final")
    tokenizer.save_pretrained(f"{OUTPUT_DIR}/final")
    p("RETRAIN_DONE")
    log.close()


if __name__ == "__main__":
    main()
