#!/usr/bin/env python3
"""
03_train_72b_selector.py
========================
Trains the Epistemic Selector (Model B) natively on Qwen/Qwen2.5-72B-Instruct.
Resolves all 192GB VRAM headroom constraints utilizing aggressive gradient 
checkpointing and gradient accumulation.
"""
import torch
import json
from pathlib import Path
from datasets import Dataset
from transformers import AutoModelForCausalLM, AutoTokenizer, TrainingArguments
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from trl import SFTTrainer

MODEL_ID = "Qwen/Qwen2.5-72B-Instruct"
DATA_PATH = Path("supervision_72B.jsonl")
OUTPUT_DIR = Path("epistemic_72B_adapter")

# --- GOTCHA 1: Maximum Sequence constraints to avoid KV Cache OOM during backprop
MAX_SEQ_LENGTH = 2048

def format_prompt(case: dict) -> str:
    """Format the JSONL case into a conversational completion target for Qwen-72B."""
    prompt = case.get("prompt", "")
    
    sigs = case.get("epistemic_signals", {})
    evidence = case.get("coalition_evidence", [])
    m0_think = case.get("m0_hypothesis", "")
    decision = case.get("decision", "STAY")
    target_grid = case.get("target_output", "")
    
    context = (
        f"### Epistemic context\n"
        f"Greedy hypothesis: {m0_think}\n"
        f"Output entropy: {sigs.get('output_entropy', 0)}\n"
        f"Output margin: {sigs.get('output_margin', 0)}\n"
        f"Output classes: {sigs.get('distinct_output_classes', 0)}\n"
        f"Greedy rank: #{sigs.get('m0_output_rank', 0)} in coalition\n"
        f"Greedy mass: {sigs.get('m0_coalition_mass', 0)}\n\n"
    )
    context += "Coalition evidence:\n"
    for e in evidence[:3]:
        context += f"  [{e.get('hypothesis_count', 0)}] mass={e.get('normalized_mass', 0)} fingerprint={e.get('output_fingerprint', '')}\n"
        
    system = "You are an Epistemic Routing Agent evaluating a greedy reasoning attempt against alternative coalition pathways. Analyze the Epistemic signals and specify DECISION: STAY or DECISION: SWITCH, followed by the chosen grid."
    target = f"<|im_start|>assistant\n{context}\nDECISION: {decision}\n<grid>\n{target_grid}\n</grid><|im_end|>\n"
    
    # Strip the dangling assistant start tag from the generator's saved prompt format to prevent duplication
    clean_prompt = prompt[:-len("<|im_start|>assistant\n")] if prompt.endswith("<|im_start|>assistant\n") else prompt
    
    return f"<|im_start|>system\n{system}<|im_end|>\n{clean_prompt}{target}"

def load_dataset():
    texts = []
    with open(DATA_PATH, "r") as f:
        for line in f:
            if not line.strip(): continue
            case = json.loads(line)
            texts.append({"text": format_prompt(case)})
    return Dataset.from_list(texts)

def main():
    print("Loading Dataset...")
    dataset = load_dataset()
    print(f"Loaded {len(dataset)} routing scenarios.")
    
    print("Loading 72B Base Model correctly configured for 192GB VRAM constraints...")
    # GOTCHA 2: use_cache MUST be False when gradient checkpointing is True
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    tokenizer.pad_token = tokenizer.eos_token
    
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_ID,
        device_map="auto",
        torch_dtype=torch.bfloat16,
        attn_implementation="sdpa" # Native SDPA for Blackwell sm_100 stability
    )
    model.config.use_cache = False
    
    # GOTCHA 3: Prevent optimiser from tracking 72B base params (144GB -> 576GB crash)
    model.requires_grad_(False)
    
    peft_config = LoraConfig(
        r=16,
        lora_alpha=32,
        target_modules=["q_proj", "v_proj", "k_proj", "o_proj"],
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM",
    )
    
    model = get_peft_model(model, peft_config)
    model.print_trainable_parameters()
    
    # GOTCHA 4: Aggressive Batch constraint math (Batch 1 * 32 accum = 32 effective batch size)
    training_args = TrainingArguments(
        output_dir=str(OUTPUT_DIR),
        per_device_train_batch_size=1,            # 1 to minimize instantaneous VRAM peak
        gradient_accumulation_steps=32,           # 32 simulated batch size
        num_train_epochs=3,
        learning_rate=2e-4,
        warmup_ratio=0.05,
        optim="adamw_torch_fused",
        logging_steps=1,
        save_strategy="epoch",
        bf16=True,                                # 72B natively trained in bf16
        gradient_checkpointing=True,              # Traded compute for massive memory save
        report_to="none"
    )
    
    trainer = SFTTrainer(
        model=model,
        args=training_args,
        train_dataset=dataset,
        dataset_text_field="text",
        max_seq_length=MAX_SEQ_LENGTH,
        tokenizer=tokenizer,
    )
    
    print("Initiating gradient descent...")
    trainer.train()
    
    print(f"Training Complete. Saving final adapter to {OUTPUT_DIR}/final")
    trainer.save_model(str(OUTPUT_DIR / "final"))

if __name__ == "__main__":
    main()
