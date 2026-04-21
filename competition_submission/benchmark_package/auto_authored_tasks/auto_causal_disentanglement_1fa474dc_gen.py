import sys
import json
import random

def generate_task(file_path):
    """
    Generates a task for the 'causal_disentanglement' mechanism family.
    Rule:
    1. Identify two unique single-pixel 'anchors': one of color 8 (azure) and one of color 9 (maroon).
    2. Ignore all other structures. Large, salient rectangles of colors 1, 2, and 3 are distractors.
    3. Calculate the Manhattan distance D between the anchor of color 8 and the anchor of color 9.
    4. If D is even, the output is a 2x2 grid of color 8.
    5. If D is odd, the output is a 2x2 grid of color 9.
    """

    def create_grid(rows, cols, fill=0):
        return [[fill for _ in range(cols)] for _ in range(rows)]

    def add_rect(grid, color):
        rows = len(grid)
        cols = len(grid[0])
        w = random.randint(2, 4)
        h = random.randint(2, 4)
        r = random.randint(0, rows - h)
        c = random.randint(0, cols - w)
        for i in range(r, r + h):
            for j in range(c, c + w):
                grid[i][j] = color

    def place_anchors(grid, desired_parity):
        rows = len(grid)
        cols = len(grid[0])
        # Find all empty spots
        empty = [(r, c) for r in range(rows) for c in range(cols) if grid[r][c] == 0]
        random.shuffle(empty)
        
        p8 = empty.pop()
        for i in range(len(empty)):
            p9 = empty[i]
            dist = abs(p8[0] - p9[0]) + abs(p8[1] - p9[1])
            if dist % 2 == desired_parity:
                grid[p8[0]][p8[1]] = 8
                grid[p9[0]][p9[1]] = 9
                return dist
        # Fallback: try again if parity can't be met (rare)
        return None

    def get_example(parity):
        grid = create_grid(10, 10)
        # Add salient distractors
        for _ in range(3):
            add_rect(grid, random.choice([1, 2, 3]))
        
        # Ensure anchors are placed
        d = None
        while d is None:
            # Re-gen background if necessary to fit parity
            grid_copy = [row[:] for row in grid]
            d = place_anchors(grid_copy, parity)
        
        output_color = 8 if parity == 0 else 9
        output_grid = [[output_color, output_color], [output_color, output_color]]
        return grid_copy, output_grid

    # Parity: 0 = even, 1 = odd
    # Train 0: Even (Color 8)
    # Train 1: Odd (Color 9)
    # Train 2: Even (Color 8)
    # Test: Odd (Color 9)
    
    train_data = []
    p_sequence = [0, 1, 0]
    for p in p_sequence:
        inp, out = get_example(p)
        train_data.append({"input": inp, "output": out})
    
    test_inp, test_out = get_example(1)
    
    task = {
        "task_id": "causal_disentanglement_parity_anchors",
        "skill": "Causal Disentanglement",
        "philosophical_motivation": (
            "This task evaluates the ability of an agent to distinguish between 'causal' and 'incidental' features "
            "in a visual environment. In biological intelligence, selective attention allows organisms to focus on "
            "sparse, critical signals (the anchors) while inhibiting responses to high-saliency but low-relevance "
            "stimuli (the large rectangles). A general agent must recognize that the massive geometric structures "
            "possess zero mutual information with the target transformation, shifting its causal model from "
            "surface-level pattern matching to structural logic based on hidden variables (the parity of distance)."
        ),
        "epistemic_chain_of_custody": (
            "The geometric structure is designed so that the salient features (colors 1-3, large area) change "
            "stochastically across all examples, while the output is strictly determined by the relationship "
            "between two single-pixel anchors (colors 8 and 9). The solver cannot rely on convolutional-style "
            "feature detection of large shapes because those shapes are distractors. The solver MUST identify "
            "the unique pixels 8 and 9, compute their relative distance, and apply a parity rule. Any bypass via "
            "memorization is impossible due to the infinite variety of possible distractor configurations and "
            "anchor coordinates that satisfy a single parity bit."
        ),
        "train": train_data,
        "test": [{"input": test_inp}],
        "golden": {"expected_test_outputs": [test_out]}
    }
    
    with open(file_path, 'w') as f:
        json.dump(task, f)

if __name__ == '__main__':
    if len(sys.argv) > 1:
        generate_task(sys.argv[1])