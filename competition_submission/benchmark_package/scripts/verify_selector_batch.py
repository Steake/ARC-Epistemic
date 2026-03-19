"""Verify the specification-first selector_divergence batch designs."""
from arc_epistemic.primitives.symmetry import (
    flip_horizontal, flip_vertical, rotate90, rotate180, rotate270, identity,
)

TRANSFORMS = [
    ("identity", identity),
    ("flip_h", flip_horizontal),
    ("flip_v", flip_vertical),
    ("rotate90", rotate90),
    ("rotate180", rotate180),
    ("rotate270", rotate270),
]


def check_task(name, trains, test_in, test_expected):
    print(f"\n=== {name} ===")
    survivors = []
    for tname, fn in TRANSFORMS:
        try:
            all_match = all(fn(t["input"]) == t["output"] for t in trains)
        except Exception:
            all_match = False
        if all_match:
            survivors.append(tname)
            try:
                result = fn(test_in)
                correct = result == test_expected
                print(f"  SURVIVES {tname}: test_correct={correct}  test_out={result}")
            except Exception as e:
                print(f"  SURVIVES {tname}: test_error={e}")
        else:
            print(f"  eliminated {tname}")

    print(f"  Survivors: {survivors}")
    if len(survivors) >= 2:
        print(f"  ✓ Multiple hypotheses survive training → selector divergence possible")
    else:
        print(f"  ✗ Only {len(survivors)} survivor(s) → no divergence")


# Task A: flip_horizontal
check_task(
    "selector_divergence_flip_h_coalition_a",
    [
        {"input": [[1, 2, 1], [3, 0, 3]], "output": [[1, 2, 1], [3, 0, 3]]},
        {"input": [[4, 0, 4], [0, 5, 0], [4, 0, 4]], "output": [[4, 0, 4], [0, 5, 0], [4, 0, 4]]},
    ],
    [[1, 0, 2], [3, 4, 0]],
    [[2, 0, 1], [0, 4, 3]],
)

# Task B: flip_vertical
check_task(
    "selector_divergence_flip_v_coalition_a",
    [
        {"input": [[1, 2], [3, 4], [3, 4], [1, 2]], "output": [[1, 2], [3, 4], [3, 4], [1, 2]]},
        {"input": [[5, 6], [0, 0], [0, 0], [5, 6]], "output": [[5, 6], [0, 0], [0, 0], [5, 6]]},
    ],
    [[7, 0], [8, 9], [0, 1]],
    [[0, 1], [8, 9], [7, 0]],
)

# Task C: rotate90
check_task(
    "selector_divergence_rotate90_coalition_a",
    [
        {"input": [[1, 2], [2, 1]], "output": [[2, 1], [1, 2]]},
        {"input": [[3, 4], [4, 3]], "output": [[4, 3], [3, 4]]},
    ],
    [[5, 6], [7, 8]],
    [[7, 5], [8, 6]],
)

# Task D: rotate180 variant (single-row training)
check_task(
    "selector_divergence_rotate180_coalition_b",
    [
        {"input": [[1, 2, 3]], "output": [[3, 2, 1]]},
        {"input": [[4, 5, 6]], "output": [[6, 5, 4]]},
    ],
    [[7, 0, 0], [8, 9, 0]],
    [[0, 9, 8], [0, 0, 7]],
)
