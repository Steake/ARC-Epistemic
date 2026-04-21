#!/usr/bin/env python3
"""
Convert the original ARC-AGI evaluation set (400 tasks) into the
Epistemic ARC v2 task schema so they can be evaluated by the same
kaggle_public_demo.py pipeline.

Usage:
    python convert_arc400.py /path/to/ARC-AGI/data/evaluation /path/to/output_dir
"""
import json, os, sys, hashlib

def convert_task(filepath: str) -> dict:
    """Wrap a raw ARC task in the Epistemic schema."""
    basename = os.path.splitext(os.path.basename(filepath))[0]
    with open(filepath) as f:
        raw = json.load(f)

    # ARC-AGI evaluation tasks have train pairs and test pairs
    # Each test pair has an "input" and an "output"
    test_pair = raw["test"][0]

    return {
        "task_id": f"arc_agi_{basename}",
        "skill": "Human-Authored Spatial Reasoning",
        "family": "human_authored",
        "philosophical_motivation": (
            "Original ARC-AGI evaluation task authored by François Chollet. "
            "Tests core spatial cognition including object recognition, symmetry, "
            "rotation, counting, and pattern completion that requires genuine "
            "visual grounding rather than token-level pattern matching."
        ),
        "epistemic_chain_of_custody": (
            "Human-authored task from the canonical ARC-AGI evaluation set. "
            "Included as a cross-domain control group to measure whether "
            "epistemic degradation patterns observed on synthetic tasks "
            "transfer to human-designed spatial reasoning challenges."
        ),
        "train": raw["train"],
        "test": [{"input": test_pair["input"]}],
        "golden": {
            "expected_test_outputs": [test_pair["output"]]
        }
    }


def main():
    if len(sys.argv) < 3:
        print("Usage: python convert_arc400.py <input_dir> <output_dir>")
        sys.exit(1)

    input_dir = sys.argv[1]
    output_dir = sys.argv[2]
    os.makedirs(output_dir, exist_ok=True)

    count = 0
    for filename in sorted(os.listdir(input_dir)):
        if not filename.endswith(".json"):
            continue
        try:
            task = convert_task(os.path.join(input_dir, filename))
            out_path = os.path.join(output_dir, f"{task['task_id']}.json")
            with open(out_path, "w") as f:
                json.dump(task, f, indent=2)
            count += 1
        except Exception as e:
            print(f"⚠️ Skipping {filename}: {e}")

    print(f"✅ Converted {count} ARC-AGI tasks to Epistemic schema in {output_dir}")


if __name__ == "__main__":
    main()
