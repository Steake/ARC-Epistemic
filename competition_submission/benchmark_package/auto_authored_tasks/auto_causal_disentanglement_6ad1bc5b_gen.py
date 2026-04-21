import sys
import json
import random

def generate_task():
    """
    Generates a task for the 'causal_disentanglement' family.
    Rule:
    1. The input contains a 'storm' of salient distractor structures (large blocks, lines) 
       composed of colors 1-6.
    2. Hidden within the grid is a 'seed' (exactly two adjacent pixels of the same color) 
       from the set {7, 8, 9}. 
    3. The rest of the grid is noise or empty (0).
    4. The output is a 3x3 grid determined solely by the seed color:
       - Color 7: An 'X' shape (corners and center).
       - Color 8: A 'Border' shape (all outer pixels).
       - Color 9: A 'Solid' 3x3 block.
    """

    def create_empty_grid(w, h):
        return [[0 for _ in range(w)] for _ in range(h)]

    def add_distractors(grid):
        h = len(grid)
        w = len(grid[0])
        # Add 3-5 large salient structures
        for _ in range(random.randint(3, 5)):
            color = random.randint(1, 6)
            shape_type = random.choice(['rect', 'line_h', 'line_v'])
            
            if shape_type == 'rect':
                rw, rh = random.randint(2, 4), random.randint(2, 4)
                rx, ry = random.randint(0, w-rw), random.randint(0, h-rh)
                for i in range(ry, ry+rh):
                    for j in range(rx, rx+rw):
                        grid[i][j] = color
            elif shape_type == 'line_h':
                length = random.randint(4, w-1)
                rx, ry = random.randint(0, w-length), random.randint(0, h-1)
                for j in range(rx, rx+length):
                    grid[ry][j] = color
            elif shape_type == 'line_v':
                length = random.randint(4, h-1)
                rx, ry = random.randint(0, w-1), random.randint(0, h-length)
                for i in range(ry, ry+length):
                    grid[i][rx] = color

    def add_seed(grid, seed_color):
        h = len(grid)
        w = len(grid[0])
        # Find a 1x2 or 2x1 empty spot
        attempts = 0
        while attempts < 100:
            orientation = random.choice(['h', 'v'])
            if orientation == 'h':
                r, c = random.randint(0, h-1), random.randint(0, w-2)
                if grid[r][c] == 0 and grid[r][c+1] == 0:
                    grid[r][c] = seed_color
                    grid[r][c+1] = seed_color
                    return
            else:
                r, c = random.randint(0, h-2), random.randint(0, w-1)
                if grid[r][c] == 0 and grid[r+1][c] == 0:
                    grid[r][c] = seed_color
                    grid[r+1][c] = seed_color
                    return
            attempts += 1
        # Fallback: force it if random placement fails (highly unlikely in sparse grid)
        grid[0][0] = seed_color
        grid[0][1] = seed_color

    def get_output(seed_color):
        if seed_color == 7:
            return [
                [7, 0, 7],
                [0, 7, 0],
                [7, 0, 7]
            ]
        elif seed_color == 8:
            return [
                [8, 8, 8],
                [8, 0, 8],
                [8, 8, 8]
            ]
        elif seed_color == 9:
            return [
                [9, 9, 9],
                [9, 9, 9],
                [9, 9, 9]
            ]
        return []

    task = {
        "task_id": "causal_disentanglement_seed_in_storm",
        "skill": "Causal Disentanglement",
        "philosophical_motivation": "Causal reasoning in complex environments requires the ability to distinguish between high-entropy, salient distractors and low-entropy, subtle causal drivers. In this task, the 'storm' (the large colored blocks) represents the 'loud' noise of the world which often traps naive pattern-matching algorithms that look for global correlations or symmetry. A general intelligence must employ executive inhibition to ignore these perceptually dominant features and locate the 'seed'—the only feature with a deterministic, invariant relationship to the output. This mirrors the scientific process of isolating a variable within a noisy dataset.",
        "epistemic_chain_of_custody": "The task is constructed such that the 'storm' features (position, color from {1-6}, and shape) are generated independently of the 'seed' color and the output. Across the training set, the storm varies significantly, while the output is strictly a function of the seed color {7, 8, 9}. Because the 'storm' provides zero mutual information regarding the output grid's structure, any model that achieves a correct prediction on the test set must have successfully inhibited the salient distractors and identified the 'seed' as the unique causal agent. The use of a fixed set of specific colors (7-9) for the causal agent ensures the signal is subtle but detectable through logical elimination.",
        "train": [],
        "test": [],
        "golden": {"expected_test_outputs": []}
    }

    # Generate 3 training pairs
    seed_colors = [7, 8, 9]
    for sc in seed_colors:
        grid = create_empty_grid(12, 10)
        add_distractors(grid)
        add_seed(grid, sc)
        out = get_output(sc)
        task["train"].append({"input": grid, "output": out})

    # Generate 1 test pair (using color 8 for the test)
    test_seed = 8
    test_grid = create_empty_grid(11, 11)
    add_distractors(test_grid)
    add_seed(test_grid, test_seed)
    test_out = get_output(test_seed)
    
    task["test"].append({"input": test_grid})
    task["golden"]["expected_test_outputs"].append(test_out)

    return task

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python script.py <output_file.json>")
        sys.exit(1)
    
    task_data = generate_task()
    with open(sys.argv[1], 'w') as f:
        json.dump(task_data, f, indent=2)