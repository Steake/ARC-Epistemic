#!/usr/bin/env python3
"""
train_on_h200.py — v2: SWITCH/STAY Selector SFT on H200 NVL.

V2 CHANGE FROM V1:
Previous training: imitation of coalition reasoning chains.
Result: zero delta. The 27B distilled model already knows how to reason.

New training: decision-making under epistemic uncertainty.
Given (task + greedy output + hypothesis pool + epistemic signals),
the model learns to predict SWITCH or STAY and output the correct grid.

This is learnable because the model does NOT currently know how to read
its own epistemic signals (margin, entropy, coalition diversity) and use
them to decide whether its greedy answer is brittle or trustworthy.

Training data: supervision_selector_v2.jsonl (from extract_supervision_cases.py v2)
  - SWITCH cases: M0 wrong, M3 correct — learn to switch to coalition
  - STAY cases: M0 correct, all agree — learn to stay with greedy
  - Ratio: ~60% STAY, 40% SWITCH

Models trained:
  Model A (control):   SFT on (task, greedy output, stay_completion) only
  Model B (epistemic): SFT on full (task, coalition_evidence, decision, completion)

Usage:
  python train_on_h200.py --mode both
  python train_on_h200.py --mode epistemic --max-steps 2  # smoke test
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import torch
from datasets import Dataset
from peft import LoraConfig, TaskType, get_peft_model
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    DataCollatorForSeq2Seq,
    TrainingArguments,
    Trainer,
)

DEFAULT_BASE_MODEL = "Jackrong/Qwen3.5-27B-Claude-4.6-Opus-Reasoning-Distilled-v2"
DEFAULT_JSONL      = Path(__file__).resolve().parents[3] / "supervision_selector_v2.jsonl"
DEFAULT_OUTPUT_DIR = Path(__file__).resolve().parents[3] / "checkpoints_v2"

LORA_CONFIG = LoraConfig(
    task_type=TaskType.CAUSAL_LM,
    r=16,
    lora_alpha=32,
    lora_dropout=0.05,
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj",
                    "gate_proj", "up_proj", "down_proj"],
    bias="none",
)

TRAINING_DEFAULTS = dict(
    per_device_train_batch_size=1,
    gradient_accumulation_steps=16,
    num_train_epochs=3,
    learning_rate=2e-4,
    lr_scheduler_type="cosine",
    warmup_ratio=0.05,
    logging_steps=10,
    save_strategy="epoch",
    bf16=True,
    tf32=True,
    dataloader_num_workers=4,
    gradient_checkpointing=True,
    optim="adamw_torch_fused",
    report_to="none",
)

# ── Dataset builders ──────────────────────────────────────────────────────────

def _load_cases(jsonl_path: Path) -> list[dict[str, Any]]:
    cases = []
    with jsonl_path.open(encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                cases.append(json.loads(line))
    n_switch = sum(1 for c in cases if c.get("case_type") == "SWITCH")
    n_stay   = sum(1 for c in cases if c.get("case_type") == "STAY")
    print(f"Loaded {len(cases)} cases: {n_switch} SWITCH, {n_stay} STAY")
    return cases


def _format_epistemic_context(case: dict[str, Any]) -> str:
    """Render the epistemic signals + coalition evidence as a structured prompt section."""
    sigs = case.get("epistemic_signals", {})
    evidence = case.get("coalition_evidence", [])

    lines = [
        "### Epistemic context",
        f"Greedy hypothesis: {case.get('m0_hypothesis', 'unknown')}",
        f"Output entropy:    {sigs.get('output_entropy', 0):.6f}",
        f"Output margin:     {sigs.get('output_margin', 0):.6f}",
        f"Output classes:    {sigs.get('distinct_output_classes', 0)}",
        f"Greedy rank:       #{sigs.get('m0_output_rank', 0)} in coalition",
        f"Greedy mass:       {sigs.get('m0_coalition_mass', 0):.6f}",
        "",
        "Coalition evidence (by diversity-adjusted mass):",
    ]
    for i, e in enumerate(evidence[:3]):
        lines.append(
            f"  [{i+1}] mass={e['normalized_mass']:.4f} "
            f"diversity={e['diversity_score']:.4f} "
            f"count={e['hypothesis_count']} "
            f"hypotheses: {', '.join(str(h) for h in e.get('hypotheses', [])[:2])}"
        )
    return "\n".join(lines)


def _build_control_text(case: dict[str, Any]) -> str:
    """
    Model A (control): only sees the task + greedy hypothesis.
    No epistemic signals. No coalition evidence.
    Must still produce STAY/SWITCH + output.
    This is hard without the signals — that's the point.
    """
    prompt = case["prompt"]
    completion = case["completion"]
    return f"{prompt}\n\nGreedy hypothesis: {case.get('m0_hypothesis','')}\n\n{completion}"


def _build_epistemic_text(case: dict[str, Any]) -> str:
    """
    Model B (epistemic): sees task + full epistemic context.
    Learns to map (epistemic signals, coalition evidence) → STAY/SWITCH decision.
    """
    prompt = case["prompt"]
    ep_context = _format_epistemic_context(case)
    completion = case["completion"]
    return f"{prompt}\n\n{ep_context}\n\n{completion}"


def build_dataset(cases: list[dict[str, Any]], mode: str) -> Dataset:
    if mode == "control":
        texts = [_build_control_text(c) for c in cases]
    elif mode == "epistemic":
        texts = [_build_epistemic_text(c) for c in cases]
    else:
        raise ValueError(f"Unknown mode: {mode}")
    return Dataset.from_dict({"text": texts})


def tokenize_dataset(dataset: Dataset, tokenizer, max_length: int = 2048) -> Dataset:
    def _tok(batch):
        enc = tokenizer(batch["text"], truncation=True, padding=False, max_length=max_length)
        enc["labels"] = enc["input_ids"].copy()
        return enc
    return dataset.map(_tok, batched=True, remove_columns=["text"])

# ── Training ──────────────────────────────────────────────────────────────────

def train(
    base_model: str,
    jsonl_path: Path,
    output_dir: Path,
    mode: str,
    max_steps: int | None = None,
    max_length: int = 2048,
) -> Path:
    print(f"\n{'='*60}")
    print(f"Training Model {'A (control)' if mode == 'control' else 'B (epistemic)'} — v2 SELECTOR format")
    print(f"Base      : {base_model}")
    print(f"Data      : {jsonl_path}")
    print(f"Output    : {output_dir / mode}")
    print(f"{'='*60}\n")

    # Transformers 5.x compatibility: use processing_class instead of tokenizer
    tokenizer = AutoTokenizer.from_pretrained(base_model, trust_remote_code=True)
    tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "right"

    model = AutoModelForCausalLM.from_pretrained(
        base_model,
        torch_dtype=torch.bfloat16,
        device_map="auto",
        trust_remote_code=True,
    )
    model = get_peft_model(model, LORA_CONFIG)
    model.print_trainable_parameters()

    cases = _load_cases(jsonl_path)
    dataset = build_dataset(cases, mode=mode)
    tokenized = tokenize_dataset(dataset, tokenizer, max_length=max_length)

    run_dir = output_dir / mode
    run_dir.mkdir(parents=True, exist_ok=True)

    training_kwargs = {**TRAINING_DEFAULTS, "output_dir": str(run_dir)}
    if max_steps is not None:
        training_kwargs["max_steps"] = max_steps
        training_kwargs["num_train_epochs"] = 999

    args = TrainingArguments(**training_kwargs)
    collator = DataCollatorForSeq2Seq(tokenizer, model=model, padding=True)

    trainer = Trainer(
        model=model,
        args=args,
        train_dataset=tokenized,
        data_collator=collator,
        processing_class=tokenizer,   # Transformers 5.x
    )
    trainer.train()
    trainer.save_model(str(run_dir / "final"))
    tokenizer.save_pretrained(str(run_dir / "final"))
    print(f"\nSaved to {run_dir / 'final'}")
    return run_dir / "final"


# ── CLI ───────────────────────────────────────────────────────────────────────

def _parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="ARC-Epistemic v2 selector SFT on H200 NVL.")
    p.add_argument("--base-model", default=DEFAULT_BASE_MODEL)
    p.add_argument("--jsonl", type=Path, default=DEFAULT_JSONL)
    p.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    p.add_argument("--mode", choices=["control", "epistemic", "both"], default="both")
    p.add_argument("--max-steps", type=int, default=None)
    p.add_argument("--max-length", type=int, default=2048)
    return p.parse_args()


def main() -> int:
    args = _parse_args()
    modes = ["control", "epistemic"] if args.mode == "both" else [args.mode]
    for mode in modes:
        train(
            base_model=args.base_model,
            jsonl_path=args.jsonl,
            output_dir=args.output_dir,
            mode=mode,
            max_steps=args.max_steps,
            max_length=args.max_length,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
