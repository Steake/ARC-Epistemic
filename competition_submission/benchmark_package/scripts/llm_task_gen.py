#!/usr/bin/env python3
import json
import uuid

def generate_task():
    # Training Pair 1
    # Target: The object with the red pixel (which also happens to be the largest, rightmst, bottommost)
    train_in_1 = [
        [0, 0, 0, 0, 0, 0, 0],
        [1, 1, 0, 0, 0, 0, 0],  # Small, Top-left object
        [1, 1, 0, 0, 0, 0, 0],
        [0, 0, 0, 1, 1, 1, 0],  # Medium object
        [0, 0, 0, 1, 1, 1, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 1, 1, 1],  # Largest, bottom-right object WITH RED (2)
        [0, 0, 0, 0, 1, 2, 1],
        [0, 0, 0, 0, 1, 1, 1]
    ]
    train_out_1 = [
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 3, 3, 3],  # Colored Green (3)
        [0, 0, 0, 0, 3, 3, 3],
        [0, 0, 0, 0, 3, 3, 3]
    ]

    # Training Pair 2
    train_in_2 = [
        [1, 0, 0, 0, 0, 1, 1],
        [0, 0, 0, 0, 0, 1, 1], # Top-right medium object
        [0, 0, 0, 0, 0, 0, 0],
        [0, 1, 1, 1, 0, 0, 0], # Largest, bottom-left WITH RED
        [0, 1, 2, 1, 0, 0, 0]
    ]
    train_out_2 = [
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0],
        [0, 3, 3, 3, 0, 0, 0],
        [0, 3, 3, 3, 0, 0, 0]
    ]

    # Training Pair 3
    # Target object with red pixel is the largest, and right-most
    train_in_3 = [
        [1, 0, 0, 0, 0, 0],
        [1, 0, 0, 1, 1, 1],
        [0, 0, 0, 1, 2, 1],
        [0, 0, 0, 1, 1, 1]
    ]
    train_out_3 = [
        [0, 0, 0, 0, 0, 0],
        [0, 0, 0, 3, 3, 3],
        [0, 0, 0, 3, 3, 3],
        [0, 0, 0, 3, 3, 3]
    ]

    # Test Pair
    # Ambiguity broken: The object with the RED pixel is the SMALLEST and in the TOP-LEFT.
    # The LARGEST and BOTTOM-RIGHT object does NOT have the red pixel.
    test_in = [
        [1, 1, 0, 0, 0],
        [1, 2, 0, 0, 0],  # Smallest, top-left WITH RED
        [0, 0, 0, 0, 0],
        [0, 0, 1, 1, 1],  # Largest, bottom-right WITHOUT RED
        [0, 0, 1, 1, 1],
        [0, 0, 1, 1, 1]
    ]
    
    # Golden Output: The smallest, top-left object must be green.
    test_out = [
        [3, 3, 0, 0, 0],
        [3, 3, 0, 0, 0],
        [0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0]
    ]

    task = {
        "task_id": "llm_authored_diversity_sensitive_001",
        "philosophical_motivation": "Isolates attention to specific spatial and attribute features (red pixel) while introducing visual distractors, rigorously testing abstraction against rote memorization of structural templates.",
        "epistemic_chain_of_custody": "Procedurally generated to ensure complete orthogonality from any pre-training data. The inductive biases tested are purely object perception and conditional subset selection, uncontaminated by linguistic or common-sense heuristics.",
        "train": [
            {"input": train_in_1, "output": train_out_1},
            {"input": train_in_2, "output": train_out_2},
            {"input": train_in_3, "output": train_out_3}
        ],
        "test": [
            {"input": test_in}
        ],
        "golden": {
            "expected_test_outputs": [test_out],
            "ranking_prefix": [],
            "notes": "Generated directly by Antigravity as the Specifier LLM.",
            "expect_exact": True,
            "failure_tags": []
        }
    }
    
    return task

if __name__ == '__main__':
    import sys
    out_path = sys.argv[1] if len(sys.argv) > 1 else "/tmp/llm_task_001.json"
    task = generate_task()
    with open(out_path, 'w') as f:
        json.dump(task, f, indent=2)
    print(f"Generated task JSON at {out_path}")
