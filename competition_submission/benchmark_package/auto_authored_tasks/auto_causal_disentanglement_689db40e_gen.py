import sys
import json
import random

def create_grid(rows, cols, fill=0):
    return [[fill for _ in range(cols)] for _ in range(rows)]

def add_rect(grid, r, c, h, w, color):
    for i in range(r, min(r + h, len(grid))):
        for j in range(c, min(c + w, len(grid[0]))):
            grid[i][j] = color

def generate_task():
    """
    Task: The Constellation Distractor
    
    Logic:
    1. The input contains several large, salient colored rectangles (distractors, colors 3-9).
    2. The input also contains exactly two pixels of color 1 (Blue) and two pixels of color 2 (Red).
    3. The rule: Identify which color (1 or 2) has its two pixels sharing the same row (horizontal alignment).
    4. The output is a 2x2 grid of that color.
    
    Causal Disentanglement:
    - Salient Distractors: Large blocks (3x3 to 5x5) take up most of the space and use variety of colors.
    - Subtle Signal: Only four 1x1 pixels (two pairs) are the signal.
    - Invariance: Changing distractor blocks does not change the output.
    """
    
    def generate_example(aligned_color):
        size = 12
        grid = create_grid(size, size, 0)
        
        # 1. Place random distractor rectangles
        num_rects = random.randint(3, 5)
        for _ in range(num_rects):
            rh, rw = random.randint(3, 5), random.randint(3, 5)
            rr, rc = random.randint(0, size - rh), random.randint(0, size - rw)
            r_color = random.randint(3, 9)
            add_rect(grid, rr, rc, rh, rw, r_color)
            
        # 2. Determine signal coordinates
        # We need 4 points. 
        # For the aligned color, they must share a row.
        # For the non-aligned color, they must not share a row (and ideally not a column either).
        
        all_coords = [(r, c) for r in range(size) for c in range(size)]
        random.shuffle(all_coords)
        
        # Pick row for aligned
        row_a = random.randint(0, size - 1)
        cols_a = random.sample(range(size), 2)
        p1 = (row_a, cols_a[0])
        p2 = (row_a, cols_a[1])
        
        # Pick coordinates for non-aligned (ensure no shared row)
        rows_na = random.sample([r for r in range(size) if r != row_a], 2)
        cols_na = random.sample(range(size), 2)
        p3 = (rows_na[0], cols_na[0])
        p4 = (rows_na[1], cols_na[1])
        
        # Place signal pixels last to ensure they are on top of distractors
        if aligned_color == 1:
            grid[p1[0]][p1[1]] = 1
            grid[p2[0]][p2[1]] = 1
            grid[p3[0]][p3[1]] = 2
            grid[p4[0]][p4[1]] = 2
        else:
            grid[p1[0]][p1[1]] = 2
            grid[p2[0]][p2[1]] = 2
            grid[p3[0]][p3[1]] = 1
            grid[p4[0]][p4[1]] = 1
            
        output = [[aligned_color, aligned_color], [aligned_color, aligned_color]]
        return grid, output

    # Generate 3 training pairs
    train_data = []
    # Mix up which color is aligned
    train_colors = [1, 2, 1]
    for c in train_colors:
        inp, out = generate_example(c)
        train_data.append({"input": inp, "output": out})
        
    # Generate 1 test pair
    test_color = 2
    test_inp, test_out = generate_example(test_color)
    
    task = {
        "task_id": "causal_disentanglement_sparse_alignment",
        "skill": "Causal Disentanglement",
        "philosophical_motivation": (
            "This task evaluates the ability of an agent to perform 'executive inhibition'—the cognitive process "
            "of suppressing attention to salient but irrelevant stimuli. In biological intelligence, the "
            "bottom-up visual system is naturally attracted to large, bright, high-contrast shapes (the distractors). "
            "A general intelligence must override this instinct using a top-down causal model that identifies the "
            "minimal sufficient features (the sparse pixels) responsible for the transformation. This mimics "
            "real-world scientific discovery where the causal mechanism is often hidden beneath layers of noisy, "
            "larger-scale phenomena."
        ),
        "epistemic_chain_of_custody": (
            "1. Structural Invariance: The distractor blocks are generated with random colors, positions, and sizes "
            "sampled independently of the target color. This ensures they have zero mutual information with the output.\n"
            "2. Figure-Ground Segregation: To solve the task, the solver must distinguish 'figure' (sparse pixels 1 and 2) "
            "from 'ground' (the colorful blocks and background 0). Failure to do so results in a search space "
            "explosion involving thousands of irrelevant permutations of the blocks.\n"
            "3. Causal Necessity: Only the row-alignment property of the sparse pixels provides a consistent "
            "mapping to the output across all training instances. Any heuristic based on 'most frequent color', "
            "'largest shape', or 'central object' will fail, as those features are randomized in the distractors."
        ),
        "train": train_data,
        "test": [{"input": test_inp}],
        "golden": {"expected_test_outputs": [test_out]}
    }
    return task

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python script.py <output_file.json>")
        sys.exit(1)
        
    random.seed(42) # Ensure reproducibility for this specific generation
    task_json = generate_task()
    
    with open(sys.argv[1], 'w') as f:
        json.dump(task_json, f, indent=2)