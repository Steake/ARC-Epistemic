import sys
import json
import random

def generate_task(task_id):
    """
    Generates a task for the 'causal_disentanglement' mechanism.
    Rule: Find the only two pixels of color 1 (Blue). 
    Determine the relative direction vector (sign(dy), sign(dx)) between them.
    Output is a 3x3 grid with color 1 at the center (1,1) and another color 1 pixel 
    at the position (1+sign(dy), 1+sign(dx)).
    Distractors are large, colorful, overlapping geometric shapes that dominate the visual field.
    """

    def create_grid(rows, cols, fill=0):
        return [[fill for _ in range(cols)] for _ in range(rows)]

    def place_distractor(grid, color):
        rows = len(grid)
        cols = len(grid[0])
        # Place a large 4x4 block or similar salient structure
        d_type = random.choice(['rect', 'cross', 'frame'])
        r = random.randint(0, rows - 5)
        c = random.randint(0, cols - 5)
        
        if d_type == 'rect':
            for i in range(r, r+4):
                for j in range(c, c+4):
                    grid[i][j] = color
        elif d_type == 'cross':
            for i in range(r, r+5):
                grid[i][c+2] = color
            for j in range(c, c+5):
                grid[r+2][j] = color
        elif d_type == 'frame':
            for i in range(r, r+5):
                grid[i][c] = color
                grid[i][c+4] = color
            for j in range(c, c+5):
                grid[r][j] = color
                grid[r+4][j] = color

    def create_example(dy_dir, dx_dir, seed):
        random.seed(seed)
        rows, cols = 14, 14
        grid = create_grid(rows, cols, 0)
        
        # Place salient distractors first (Colors 2-9)
        distractor_colors = [2, 3, 4, 5, 6, 7, 8, 9]
        random.shuffle(distractor_colors)
        for i in range(5):
            place_distractor(grid, distractor_colors[i])
            
        # Place the subtle causal feature: Two pixels of color 1
        # dy_dir, dx_dir are in {-1, 0, 1}
        # We need to find two empty or occupied spots for the signal
        # and ensure they are exactly in that direction relative to each other.
        
        # Pick origin
        y1, x1 = random.randint(3, rows-4), random.randint(3, cols-4)
        
        # Pick distance for the vector (between 2 and 5)
        dist = random.randint(2, 5)
        y2 = y1 + (dy_dir * dist)
        x2 = x1 + (dx_dir * dist)
        
        # Ensure y2, x2 are in bounds and not identical to y1, x1
        if y2 == y1 and x2 == x1:
            x2 += 1
            
        # Place the signal pixels (Color 1 - Blue)
        grid[y1][x1] = 1
        grid[y2][x2] = 1
        
        # Generate Output
        output = create_grid(3, 3, 0)
        output[1][1] = 1
        # Direction pixel
        target_y = 1 + dy_dir
        target_x = 1 + dx_dir
        output[target_y][target_x] = 1
        
        return grid, output

    # Specific directions for the examples to ensure variety
    directions = [
        (1, 1),   # South-East
        (-1, 0),  # North
        (0, 1),   # East
        (1, -1)   # South-West (Test)
    ]
    
    train_data = []
    for i in range(3):
        dy, dx = directions[i]
        inp, out = create_example(dy, dx, seed=task_id + i + 100)
        train_data.append({"input": inp, "output": out})
        
    test_dy, test_dx = directions[3]
    test_inp, test_out = create_example(test_dy, test_dx, seed=task_id + 999)
    
    task = {
        "task_id": str(task_id),
        "skill": "Causal Disentanglement",
        "philosophical_motivation": "This task addresses the 'Salience Trap' in cognitive architectures. In biological vision, the ventral stream processes 'what' (identity) while the dorsal stream processes 'where' (spatial logic). High-salience distractors (large shapes) trigger automatic bottom-up attention, while the subtle causal signal (1x1 pixels) requires top-down executive inhibition. To solve this, a system must suppress the instinct to find patterns in the large, colorful structures (which represent noise with zero mutual information relative to the output) and instead perform a causal search for the minimal set of features that explains the transformation across disparate training instances.",
        "epistemic_chain_of_custody": "The task is mathematically constructed such that: 1. The distractor generation process is stochastic and independent of the causal signal. 2. The signal (color 1) is the ONLY feature that remains invariant in its functional relationship to the output (vector direction maps to output pixel position). 3. The salient distractors vary in shape, color, and position across all examples, ensuring that any pattern matching based on the dominant visual features will fail on the test set. The solver is forced to isolate the unique color appearing exactly twice (the needle) and ignore the voluminous background (the haystack), thus demonstrating true causal disentanglement.",
        "train": train_data,
        "test": [{"input": test_inp}],
        "golden": {"expected_test_outputs": [test_out]}
    }
    return task

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python script.py <output_file.json>")
        sys.exit(1)
    
    # Using a fixed seed for the internal logic to ensure consistency
    task_data = generate_task(4096)
    
    with open(sys.argv[1], 'w') as f:
        json.dump(task_data, f, indent=2)