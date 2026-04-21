import sys
import json
import random

def generate_task():
    """
    Generates a 'causal_disentanglement' task.
    
    Transformation Rule:
    1. The input grid contains a highly salient 6x6 "Distractor Monolith" composed of random 
       vibrant colors (3-9). Its position and internal composition change randomly 
       and have no correlation with the output.
    2. The input also contains two subtle "Sensor Pixels": one Blue (1) and one Red (2).
    3. The output is a 3x3 grid.
    4. The output pattern is determined solely by the Manhattan Distance (d) between 
       the Blue and Red pixels:
       - If d is EVEN: The output is a 3x3 'hollow square' of color 1.
       - If d is ODD: The output is a 3x3 'filled cross' of color 2.
    """

    def create_grid(size, blue_pos, red_pos, distractor_top_left, distractor_colors):
        grid = [[0 for _ in range(size)] for _ in range(size)]
        
        # Place the salient distractor (6x6)
        tr, tc = distractor_top_left
        for r in range(6):
            for c in range(6):
                grid[tr + r][tc + c] = distractor_colors[r][c]
                
        # Place the subtle causal sensors
        grid[blue_pos[0]][blue_pos[1]] = 1
        grid[red_pos[0]][red_pos[1]] = 2
        return grid

    def get_output(blue_pos, red_pos):
        d = abs(blue_pos[0] - red_pos[0]) + abs(blue_pos[1] - red_pos[1])
        if d % 2 == 0:
            # Hollow Square of Color 1
            return [
                [1, 1, 1],
                [1, 0, 1],
                [1, 1, 1]
            ]
        else:
            # Filled Cross of Color 2
            return [
                [0, 2, 0],
                [2, 2, 2],
                [0, 2, 0]
            ]

    def get_random_positions(size):
        # Ensure sensors are not inside the 6x6 distractor area
        # We'll place sensors in the margins (0-2 or 10-12) and distractor in the middle (3-9)
        # Margin: Rows 0-2, 10-12. Cols 0-12.
        # Or just retry until valid.
        while True:
            b_r, b_c = random.randint(0, size-1), random.randint(0, size-1)
            r_r, r_c = random.randint(0, size-1), random.randint(0, size-1)
            d_r, d_c = random.randint(0, size-6), random.randint(0, size-6)
            
            # Check if sensors are outside distractor
            def is_in_distractor(pos, dr, dc):
                return dr <= pos[0] < dr + 6 and dc <= pos[1] < dc + 6
            
            if b_r == r_r and b_c == r_c: continue
            if is_in_distractor((b_r, b_c), d_r, d_c): continue
            if is_in_distractor((r_r, r_c), d_r, d_c): continue
            
            return (b_r, b_c), (r_r, r_c), (d_r, d_c)

    task_id = "causal_disentanglement_manhattan_parity"
    
    philosophical_motivation = (
        "This task evaluates 'executive inhibition' and 'causal disentanglement'. "
        "In complex environments, the most salient features (large, colorful, central) "
        "are often 'noise' or 'confounds'. An AGI must possess the capacity to "
        "systematically ignore high-variance, high-entropy distractors in favor of "
        "low-variance, subtle causal signals. This mirrors real-world scientific "
        "discovery where signal-to-noise ratios are low, and the 'obvious' visual "
        "features are irrelevant to the underlying physical law."
    )
    
    epistemic_chain_of_custody = (
        "1. Geometric Independence: The distractor (6x6 block) and the causal signals "
        "(pixels 1 and 2) are generated via independent sampling processes. "
        "2. Mutual Information Zeroing: Across the training set, the distractor's "
        "internal pattern and coordinates are randomized, while the output is strictly "
        "mapped to the Manhattan distance parity of the sensors. This ensures that "
        "any model relying on distractor features will have 0% predictive accuracy "
        "on the test set. 3. Invariant Recognition: To solve the task, the agent "
        "MUST identify the only two invariant features (colors 1 and 2) and map "
        "their spatial relationship (parity of distance) to the output topology. "
        "Simple pattern matching on the largest object fails by design."
    )

    train_data = []
    # Force variety in the parities
    parities = [0, 1, 0]
    for i in range(3):
        while True:
            bp, rp, dp = get_random_positions(13)
            dist = abs(bp[0] - rp[0]) + abs(bp[1] - rp[1])
            if dist % 2 == parities[i]:
                break
        
        colors = [[random.randint(3, 9) for _ in range(6)] for _ in range(6)]
        input_grid = create_grid(13, bp, rp, dp, colors)
        output_grid = get_output(bp, rp)
        train_data.append({"input": input_grid, "output": output_grid})

    # Generate Test
    bp, rp, dp = get_random_positions(13)
    colors = [[random.randint(3, 9) for _ in range(6)] for _ in range(6)]
    test_input = create_grid(13, bp, rp, dp, colors)
    test_output = get_output(bp, rp)

    task = {
        "task_id": task_id,
        "skill": "Causal Disentanglement",
        "philosophical_motivation": philosophical_motivation,
        "epistemic_chain_of_custody": epistemic_chain_of_custody,
        "train": train_data,
        "test": [{"input": test_input}],
        "golden": {"expected_test_outputs": [test_output]}
    }
    
    return task

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python script.py <output_file.json>")
        sys.exit(1)
    
    task_json = generate_task()
    with open(sys.argv[1], 'w') as f:
        json.dump(task_json, f, indent=2)