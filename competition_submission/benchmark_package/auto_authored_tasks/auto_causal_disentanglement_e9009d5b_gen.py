import sys
import json
import random

def generate_task():
    """
    Generates a task for the 'causal_disentanglement' family.
    Mechanism: 
    - Input contains a 3x3 Target (colors 1, 2), a 1x1 Sentinel (color 3), and a 5x5 Distractor (colors 4, 5, 6).
    - The output is a 3x3 grid derived from the Target.
    - If the Sentinel's row index is EVEN, output = Target.
    - If the Sentinel's row index is ODD, output = Target rotated 90 degrees clockwise.
    - The Distractor is salient (large/multi-colored) but has zero mutual information with the output.
    """

    def rotate_3x3(grid):
        """Rotates a 3x3 list of lists 90 degrees clockwise."""
        new_grid = [[0]*3 for _ in range(3)]
        for r in range(3):
            for c in range(3):
                new_grid[c][2-r] = grid[r][c]
        return new_grid

    def create_asymmetric_3x3():
        """Creates an asymmetric 3x3 shape to ensure rotation is visible."""
        # An 'L' or 'F' like shape
        base = [
            [1, 0, 0],
            [1, 1, 0],
            [2, 0, 0]
        ]
        return base

    def get_random_distractor():
        """Creates a 5x5 high-salience noise block."""
        colors = [4, 5, 6]
        return [[random.choice(colors) for _ in range(5)] for _ in range(5)]

    def generate_example(is_test=False):
        grid_size = 15
        grid = [[0 for _ in range(grid_size)] for _ in range(grid_size)]
        
        # 1. Generate Target (3x3)
        target = create_asymmetric_3x3()
        # Randomly modify colors slightly per example to ensure it's not just template matching
        t_color1 = random.randint(1, 2)
        t_color2 = 3 - t_color1 # if 1 then 2, if 2 then 1
        for r in range(3):
            for c in range(3):
                if target[r][c] == 1: target[r][c] = t_color1
                elif target[r][c] == 2: target[r][c] = t_color2

        # 2. Pick positions (ensuring no overlap)
        # Target pos
        tr, tc = random.randint(0, grid_size-3), random.randint(0, grid_size-3)
        # Distractor pos
        dr, dc = random.randint(0, grid_size-5), random.randint(0, grid_size-5)
        while max(abs(tr-dr), abs(tc-dc)) < 5: # simple overlap check
             dr, dc = random.randint(0, grid_size-5), random.randint(0, grid_size-5)
        # Sentinel pos
        sr, sc = random.randint(0, grid_size-1), random.randint(0, grid_size-1)
        # Ensure sentinel doesn't overlap target or distractor
        while (tr <= sr < tr+3 and tc <= sc < tc+3) or (dr <= sr < dr+5 and dc <= sc < dc+5):
            sr, sc = random.randint(0, grid_size-1), random.randint(0, grid_size-1)

        # 3. Fill Input Grid
        # Place Target
        for r in range(3):
            for c in range(3):
                grid[tr+r][tc+c] = target[r][c]
        # Place Distractor
        distractor = get_random_distractor()
        for r in range(5):
            for c in range(5):
                grid[dr+r][dc+c] = distractor[r][c]
        # Place Sentinel
        grid[sr][sc] = 8 # Maroon/Azure sentinel (using 8 instead of 3 for visibility)

        # 4. Determine Output
        if sr % 2 == 0:
            output = target
        else:
            output = rotate_3x3(target)

        return grid, output

    # Build the task structure
    task_id = "causal_disentanglement_parity_rotation"
    
    philosophical_motivation = (
        "This task evaluates an agent's ability to overcome the 'Saliency Bias'—a common failure mode in both biological "
        "and artificial systems where attention is captured by large, complex, or vibrant stimuli regardless of their "
        "causal relevance. By placing the causal logic (the Sentinel's vertical parity) in a subtle 1x1 pixel and the "
        "ground-truth data (the Target) in a medium-sized block, while filling the grid with a larger, high-entropy "
        "'Mondrian Distractor', we test the agent's capacity for executive inhibition. The agent must functionally "
        "segregate the 'Signal' from the 'Noise' by identifying that only the Target and Sentinel share mutual "
        "information with the output transformation, whereas the Distractor—despite being the most visually dominant "
        "feature—has zero predictive power."
    )

    epistemic_chain_of_custody = (
        "The geometric structure guarantees the necessity of causal disentanglement through three mechanisms: "
        "1. Spatial Independence: The 5x5 Distractor, 3x3 Target, and 1x1 Sentinel are placed in non-overlapping "
        "coordinates. 2. Information Erasure: The Distractor is generated via a random color-sampling process "
        "that is statistically independent of the Target's transformation; hence, P(Output | Target, Sentinel, Distractor) "
        "= P(Output | Target, Sentinel). 3. Subtle Causality: The transformation rule (Identity vs. Rotation) is "
        "toggled by the 'even/odd' property of a single pixel's row index. To solve this, a model cannot rely on "
        "convolutional priors alone, as the most 'meaningful' part of the input is also the smallest. It must explicitly "
        "identify the sentinel as the causal switch and inhibit the features of the distractor."
    )

    train_data = []
    # Ensure we get at least one of each parity in training
    for parity_target in [0, 1, 0]:
        found = False
        while not found:
            inp, out = generate_example()
            # Find sentinel row
            sent_row = -1
            for r in range(len(inp)):
                if 8 in inp[r]:
                    sent_row = r
                    break
            if sent_row % 2 == parity_target:
                train_data.append({"input": inp, "output": out})
                found = True

    # Generate Test
    test_inp, test_out = generate_example(is_test=True)
    
    task = {
        "task_id": task_id,
        "skill": "Causal Disentanglement",
        "philosophical_motivation": philosophical_motivation,
        "epistemic_chain_of_custody": epistemic_chain_of_custody,
        "train": train_data,
        "test": [{"input": test_inp}],
        "golden": {"expected_test_outputs": [test_out]}
    }
    
    return task

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python script.py <output_json_path>")
        sys.exit(1)
        
    task_data = generate_task()
    with open(sys.argv[1], 'w') as f:
        json.dump(task_data, f, indent=2)