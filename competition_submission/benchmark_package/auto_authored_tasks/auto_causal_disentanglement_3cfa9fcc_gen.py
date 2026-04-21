import sys
import json
import random

def generate_task(task_id):
    """
    Generates a task for the 'causal_disentanglement' mechanism.
    
    Rule:
    1. Locate the single pixel of color 1 (Red). Let its row index be R.
    2. Locate the single pixel of color 2 (Green). Let its column index be C.
    3. The output is a 10x10 grid of color 0 (Black), with a single pixel of color 4 (Yellow) at (R, C).
    4. Input contains 'distractor' structures: Large, randomly placed and colored rectangles (colors 3, 5, 6, 7).
       These distractors vary in every instance and have no correlation with the output.
    """
    
    def create_grid(size=10):
        return [[0 for _ in range(size)] for _ in range(size)]

    def add_rectangle(grid, color, max_size=4):
        h, w = len(grid), len(grid[0])
        rect_h = random.randint(2, max_size)
        rect_w = random.randint(2, max_size)
        top = random.randint(0, h - rect_h)
        left = random.randint(0, w - rect_w)
        for r in range(top, top + rect_h):
            for c in range(left, left + rect_w):
                grid[r][c] = color
        return grid

    def get_example():
        grid_size = 10
        input_grid = create_grid(grid_size)
        
        # 1. Generate Causal Anchors (Row from Color 1, Col from Color 2)
        r_anchor = random.randint(0, grid_size - 1)
        c_anchor = random.randint(0, grid_size - 1)
        
        # We need distinct positions for the markers
        pos1 = (random.randint(0, grid_size - 1), random.randint(0, grid_size - 1))
        pos2 = (random.randint(0, grid_size - 1), random.randint(0, grid_size - 1))
        while pos1 == pos2:
            pos2 = (random.randint(0, grid_size - 1), random.randint(0, grid_size - 1))
        
        # The row of pos1 is the causal R, the col of pos2 is the causal C
        causal_r = pos1[0]
        causal_c = pos2[1]

        # 2. Add Distractors (Salient but irrelevant)
        # We use colors 3, 5, 6, 7 for distractors
        distractor_colors = [3, 5, 6, 7]
        random.shuffle(distractor_colors)
        for i in range(random.randint(2, 3)):
            input_grid = add_rectangle(input_grid, distractor_colors[i])

        # 3. Place Causal Anchors (Overwriting distractors to ensure they are visible)
        input_grid[pos1[0]][pos1[1]] = 1
        input_grid[pos2[0]][pos2[1]] = 2

        # 4. Generate Output
        output_grid = create_grid(grid_size)
        output_grid[causal_r][causal_c] = 4
        
        return input_grid, output_grid

    # Generate 3 train and 1 test
    train_pairs = []
    for _ in range(3):
        inp, out = get_example()
        train_pairs.append({"input": inp, "output": out})
        
    test_inp, test_out = get_example()
    
    task = {
        "task_id": task_id,
        "skill": "Causal Disentanglement",
        "philosophical_motivation": (
            "This task evaluates the ability of an agent to distinguish between 'causal' features and 'salient' features. "
            "In natural intelligence, executive inhibition allows an organism to ignore high-magnitude stimuli (like large, "
            "colorful blocks) in favor of subtle, predictive cues (single-pixel anchors). This mirrors the scientific "
            "process of disentangling correlation from causation where prominent variables may be merely noise."
        ),
        "epistemic_chain_of_custody": (
            "The geometric construction enforces a strict causal bottleneck. The output pixel (4) position is a function "
            "ONLY of the row-index of color 1 and the column-index of color 2. The 'distractor' rectangles are generated "
            "using an independent random process for their dimensions, color, and location. Thus, the mutual information "
            "between the distractors and the output is zero. A solver cannot use the distractor's center of mass, color, "
            "or boundary to predict the output; it MUST identify the invariant relationship between the two sparse colors."
        ),
        "train": train_pairs,
        "test": [{"input": test_inp}],
        "golden": {"expected_test_outputs": [test_out]}
    }
    return task

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python script.py <output_file>")
        sys.exit(1)
    
    # Use a fixed seed for reproducibility of this specific instance
    random.seed(42)
    task_data = generate_task("causal_disentanglement_anchor_intersection")
    
    with open(sys.argv[1], 'w') as f:
        json.dump(task_data, f, indent=2)