import sys
import json
import random

def generate_task(file_path):
    """
    Generates a task for the 'causal_disentanglement' family.
    
    The rule:
    1. Identify the two pixels of color 1 (blue) in a 10x10 grid.
    2. Determine their relative alignment:
       - Same Row: Output is a 3x3 grid of color 1 (blue).
       - Same Column: Output is a 3x3 grid of color 2 (red).
       - Neither (Diagonal): Output is a 3x3 grid of color 3 (green).
    3. Ignore the 'Distractor': Large, salient rectangles of colors 4-9 that 
       vary randomly in position and color across all examples.
    """

    def create_empty_grid(size_r, size_c):
        return [[0 for _ in range(size_c)] for _ in range(size_r)]

    def add_distractor(grid, forbidden_coords):
        # Add a large, salient rectangle of a color 4-9
        color = random.randint(4, 9)
        w = random.randint(4, 6)
        h = random.randint(4, 6)
        r_start = random.randint(0, 10 - h)
        c_start = random.randint(0, 10 - w)
        
        for r in range(r_start, r_start + h):
            for c in range(c_start, c_start + w):
                if (r, c) not in forbidden_coords:
                    grid[r][c] = color
        return grid

    def get_case(case_type):
        grid = create_empty_grid(10, 10)
        
        # Determine anchor positions based on case
        if case_type == "row":
            r = random.randint(0, 9)
            c1 = random.randint(0, 4)
            c2 = random.randint(5, 9)
            p1, p2 = (r, c1), (r, c2)
            out_color = 1
        elif case_type == "col":
            c = random.randint(0, 9)
            r1 = random.randint(0, 4)
            r2 = random.randint(5, 9)
            p1, p2 = (r1, c), (r2, c)
            out_color = 2
        else: # diagonal
            r1 = random.randint(0, 4)
            c1 = random.randint(0, 4)
            r2 = random.randint(5, 9)
            c2 = random.randint(5, 9)
            p1, p2 = (r1, c1), (r2, c2)
            out_color = 3

        # Place anchors (color 1)
        grid[p1[0]][p1[1]] = 1
        grid[p2[0]][p2[1]] = 1
        
        # Add distractor
        grid = add_distractor(grid, [p1, p2])
        
        output = [[out_color for _ in range(3)] for _ in range(3)]
        return grid, output

    # To ensure variety and strict adherence to the causal logic
    # Train 1: Row alignment
    # Train 2: Col alignment
    # Train 3: Diagonal alignment
    # Test: Row alignment (with different distractors)
    
    tr1_in, tr1_out = get_case("row")
    tr2_in, tr2_out = get_case("col")
    tr3_in, tr3_out = get_case("diag")
    te_in, te_out = get_case("row")

    task = {
        "task_id": "causal_disentanglement_alignment_parity",
        "skill": "Causal Disentanglement",
        "philosophical_motivation": (
            "This task evaluates the capacity for executive inhibition and selective attention. "
            "In high-dimensional reasoning, agents are often confronted with 'perceptual traps'—"
            "features that are visually dominant (large, high-contrast, colorful) but logically "
            "vacuous. To solve this, the agent must treat the salient shapes as background noise "
            "and identify the 'causal' signal: the relative coordinates of subtle, single-pixel "
            "anchors. This mimics real-world causal discovery where the actual mechanism is often "
            "hidden beneath layers of salient environmental distractors."
        ),
        "epistemic_chain_of_custody": (
            "The geometric construction guarantees the necessity of disentanglement through three layers: "
            "1. Information Deprivation: The colors and shapes of the large distractors have zero "
            "mutual information with the output color (as shown by the random shifting of distractor "
            "colors across train/test). 2. Structural Subtlety: The only invariant is the relative "
            "positioning of color-1 pixels, which occupy only 2% of the input grid. 3. Invariant Logic: "
            "The mapping from (Row-Aligned/Col-Aligned/Diagonal) to (Color 1/Color 2/Color 3) is the "
            "only hypothesis that survives all training examples. A solver relying on salient pattern "
            "matching (e.g., 'output the color of the square') will fail immediately."
        ),
        "train": [
            {"input": tr1_in, "output": tr1_out},
            {"input": tr2_in, "output": tr2_out},
            {"input": tr3_in, "output": tr3_out}
        ],
        "test": [
            {"input": te_in}
        ],
        "golden": {
            "expected_test_outputs": [te_out]
        }
    }

    with open(file_path, 'w') as f:
        json.dump(task, f, indent=2)

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python script.py <output_path>")
    else:
        generate_task(sys.argv[1])