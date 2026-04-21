#!/usr/bin/env python3
import os
import sys
import uuid
import re
import subprocess
from pathlib import Path

try:
    from openai import OpenAI
except ImportError:
    print("Please install the openai package: pip install openai")
    sys.exit(1)

# Local OpenAI-compatible API protocol
client = OpenAI(
    api_key=os.environ.get("OPENAI_API_KEY", "any-value"),
    base_url="http://localhost:8964/v1"
)

PROMPT_TEMPLATE = """You are an expert benchmark designer for abstract grid reasoning tasks (like ARC).
Your task is to invent a brand new transformation rule that perfectly fits the mechanism family: '{family}'.

## The '{family}' Specification
This family is defined by the following cognitive skill and structural invariant:

- Cognitive Basis: {cognitive_basis}
- AGI Necessity: {agi_necessity}
- Structural Invariant: {structural_invariant}
- Generator Constraints: {generator_constraints}

## Step 1: The Design
Write a human-readable spec explaining your proposed transformation. Explain precisely why the rule mathematically guarantees that it satisfies the Structural Invariant defined above. Explain how the intended outputs resolve the ambiguity or contradiction. Ensure the inputs are small 2D grids of integers (0-9).

## Step 2: Epistemic & Philosophical Grounds
Provide a rigorous "philosophical_motivation" explaining how this task evaluates the specific Cognitive Skill defined above.
Also provide a strict "epistemic_chain_of_custody" detailing exactly how the geometric structure you designed formally guarantees that the solver MUST exercise this skill to solve the task, and how this cannot be bypassed by memorization or narrow pattern-matching.

## Step 3: The Generator Script
Write a Python script that PROGRAMMATICALLY constructs the task data to avoid any LLM spatial hallucinations.
DO NOT IMPORT ANY EXTERNAL MODULES OR HELPER LIBRARIES. YOU MUST ONLY USE THE STANDARD PYTHON LIBRARY. Everything must be self-contained.
The script MUST output a JSON file. Use the filename provided in the command line argument `sys.argv[1]`.
Include exactly 3 training pairs and 1 test pair. Ensure the mathematical structure strictly matches your spec and satisfies the Generator Constraints.
CRITICAL: The JSON output must strictly follow this schema:
```json
{{
  "task_id": "your_unique_id",
  "skill": "{skill_name}",
  "philosophical_motivation": "<your detailed philosophical motivation text>",
  "epistemic_chain_of_custody": "<your rigorous epistemic chain of custody text>",
  "train": [{{"input": [[...]], "output": [[...]]}}],
  "test": [{{"input": [[...]]}}],
  "golden": {{"expected_test_outputs": [[[...]]]}}
}}
```

Output the python code in a block like this:
```python
import sys
import json

def generate(): ...
...
if __name__ == '__main__':
    with open(sys.argv[1], 'w') as f:
        json.dump(task, f)
```
"""

FAMILY_SPECS = {
    "diversity_sensitive": {
        "skill": "Redundancy Detection",
        "cognitive_basis": "Metacognitive monitoring; echo chamber detection; 'wisdom of crowds' only when independence holds.",
        "agi_necessity": "A general system must detect when a hypothesis cluster is an echo chamber of structurally trivial variants, and weight structural diversity over raw mass.",
        "structural_invariant": "Asymmetric structural aliasing: one wrong output is reachable via multiple procedurally distinct but structurally redundant rules. The correct output requires a highly constrained, non-redundant structural manipulation (e.g. geometric intersection).",
        "generator_constraints": "Must generate training examples where the trivial redundant rules fail or produce the same output as the correct rule, but a test example where the trivial rules produce an incorrect output while the constraints uniquely identify the correct output."
    },
    "selector_divergence": {
        "skill": "Uncertainty Quantification",
        "cognitive_basis": "Bayesian epistemics; confidence calibration.",
        "agi_necessity": "A system must represent multiple plausible interpretations before committing to one instead of overfitting to the MAP estimate.",
        "structural_invariant": "Structural aliasing: inputs are consistent with multiple geometrically distinct rules (e.g. rotation vs reflection) that produce divergent test outputs. No single rule is uniquely determined by the training examples.",
        "generator_constraints": "Must establish multiple valid geometric interpretations in the training set that lead to different possible valid outputs for the test input."
    },
    "refinement_composition": {
        "skill": "Compositional Generalisation",
        "cognitive_basis": "Compositionality as the hallmark of productive cognition; fluid intelligence.",
        "agi_necessity": "Must combine known primitive operations into novel sequences never demonstrated during training.",
        "structural_invariant": "Transformation requires nested or sequential topological operations where intermediate states are not observable in the training examples.",
        "generator_constraints": "Must chain at least two distinct geometric primitives (e.g. crop then recolor) where the exact combination is novel."
    },
    "control": {
        "skill": "Baseline Calibration",
        "cognitive_basis": "Calibration anchor; the null hypothesis.",
        "agi_necessity": "Verifies that metacognitive machinery causes no harm when it is unnecessary.",
        "structural_invariant": "Exactly one unambiguous mapping from input to output objects/colors. Zero structural aliasing.",
        "generator_constraints": "The transformation rule must be extremely simple and unambiguously deducible from even a single training pair."
    },
    "hypothesis_revision": {
        "skill": "Hypothesis Revision Under Contradiction",
        "cognitive_basis": "Metacognitive monitoring; Popperian falsificationism; cognitive flexibility.",
        "agi_necessity": "A general system must detect when its current model is contradicted by new evidence and revise the model rather than catastrophically adhering to the initial hypothesis.",
        "structural_invariant": "Training examples 1 and 2 are consistent with a greedy, structurally simple 'decoy rule' D. Example 3 is inconsistent with D but consistent with a deeper 'true rule' T. Both D and T are consistent with examples 1-2. Test case produces divergent outputs under D and T.",
        "generator_constraints": "Must explicitly construct Decoy D and True Rule T. Must verify D is consistent with trains 1-2, D fails on train 3, T works on all trains, and D != T on test."
    },
    "causal_disentanglement": {
        "skill": "Causal Disentanglement",
        "cognitive_basis": "Causal reasoning; selective attention and executive inhibition; figure/ground segregation.",
        "agi_necessity": "A general system must perform causal reasoning to identify which input features are causally responsible for the output and inhibit attention to salient-but-irrelevant distractors.",
        "structural_invariant": "Grid contains 'distractor structures' that vary across training examples, are perceptually salient (large/colourful), and have zero mutual information with the output. Causal features are structurally subtle.",
        "generator_constraints": "Must construct distractors independently of the causal mechanism. Generating multiple instances with different distractor placements must maintain output identity."
    }
}

def extract_python_code(text):
    pattern = r"```python(.*?)```"
    match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
    if match: return match.group(1).strip()
    return None

def main():
    family = sys.argv[1] if len(sys.argv) > 1 else "diversity_sensitive"
    if family not in FAMILY_SPECS:
        print(f"Unknown family {family}. Choose from: {list(FAMILY_SPECS.keys())}")
        sys.exit(1)

    print(f"Requesting DeepSeek to author a '{family}' task (streaming)...")
    
    spec = FAMILY_SPECS[family]
    prompt = PROMPT_TEMPLATE.format(
        family=family,
        skill_name=spec["skill"],
        cognitive_basis=spec["cognitive_basis"],
        agi_necessity=spec["agi_necessity"],
        structural_invariant=spec["structural_invariant"],
        generator_constraints=spec["generator_constraints"]
    )
    
    response = client.chat.completions.create(
        model="1",
        messages=[{"role": "user", "content": prompt}],
        stream=True,
        timeout=600
    )
    
    content = ""
    for chunk in response:
        delta = chunk.choices[0].delta.content
        if delta is not None:
            print(delta, end="", flush=True)
            content += delta
            
    print("\n\n[LLM Stream Complete]")
    print("Received generation from DeepSeek.")
    
    code = extract_python_code(content)
    if not code:
        print("Failed to extract Python code from response.")
        print(content)
        sys.exit(1)
        
    out_dir = Path(os.path.dirname(__file__)) / ".." / "auto_authored_tasks"
    out_dir.mkdir(exist_ok=True)
    
    task_id = f"auto_{family}_{uuid.uuid4().hex[:8]}"
    script_path = out_dir / f"{task_id}_gen.py"
    json_path = out_dir / f"{task_id}.json"
    
    with open(script_path, "w") as f:
        f.write(code)
        
    print(f"Wrote generator to {script_path}. Running it...")
    
    try:
        subprocess.run([sys.executable, str(script_path), str(json_path)], check=True)
        print(f"SUCCESS: Generated exactly-structured JSON task at {json_path}")
        print(f"You may now run `python scripts/validate_seed_benchmark.py` against this file to complete the quality gate.")
    except Exception as e:
        print(f"Error running the generated script: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
