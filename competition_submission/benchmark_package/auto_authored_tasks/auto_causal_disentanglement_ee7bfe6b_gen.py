import sys
import json
import random

def generate_task():
    """
    Generates a 'causal_disentanglement' task.
    
    Rule: 
    1. Identify the 'subtle causal feature': A horizontal 'dyad' consisting of two 
       pixels of the same color separated by exactly one empty pixel (background color 0).
    2. There is exactly one such dyad in the grid.
    3. The output is a 2x2 square of the color of that dyad.
    
    Distractors:
    Large, salient 3x3 or 4x4 blocks of random colors are placed in the grid. 
    These distractors are much larger and more colorful than the dyad, but have no 
    relation to the output.
    """
    
    def create_grid(size=10):
        return [[0 for _ in range(size)] for _ in range(size)]

    def is_free(grid, r, c, h, w):
        if r < 0 or r + h > len(grid) or c < 0 or c + w > len(grid[0]):
            return False
        for i in range(r, r + h):
            for j in range(c, c + w):
                if grid[i][j] != 0:
                    return False
        return True

    def place_dyad(grid, color):
        # Place two pixels of 'color' at (r, c) and (r, c+2)
        # We need to ensure the space between (r, c+1) remains 0.
        size = len(grid)
        attempts = 0
        while attempts < 100:
            r = random.randint(0, size - 1)
            c = random.randint(0, size - 3)
            # Check (r,c), (r,c+1), (r,c+2)
            if grid[r][c] == 0 and grid[r][c+1] == 0 and grid[r][c+2] == 0:
                grid[r][c] = color
                grid[r][c+2] = color
                return r, c
            attempts += 1
        return None

    def place_distractor(grid, color, forbidden_coords):
        size = len(grid)
        attempts = 0
        while attempts < 100:
            shape_type = random.choice(['block', 'L'])
            h, w = (3, 3) if shape_type == 'block' else (3, 2)
            r = random.randint(0, size - h)
            c = random.randint(0, size - w)
            
            # Check if this overlaps with dyad or other distractors
            collision = False
            for i in range(r, r + h):
                for j in range(c, c + w):
                    if (i, j) in forbidden_coords or grid[i][j] != 0:
                        collision = True
                        break
                if collision: break
            
            if not collision:
                for i in range(r, r + h):
                    for j in range(c, c + w):
                        grid[i][j] = color
                return True
            attempts += 1
        return False

    def generate_example(causal_color, distractor_colors):
        grid_size = 10
        grid = create_grid(grid_size)
        
        # 1. Place the subtle dyad
        dyad_pos = place_dyad(grid, causal_color)
        r_d, c_d = dyad_pos
        forbidden = {(r_d, c_d), (r_d, c_d+1), (r_d, c_d+2)}
        
        # 2. Place salient distractors
        for d_color in distractor_colors:
            place_distractor(grid, d_color, forbidden)
            
        # 3. Create output (2x2 square of causal_color)
        output = [[causal_color, causal_color], [causal_color, causal_color]]
        return grid, output

    # Task configuration
    # Colors: 1: blue, 2: red, 3: green, 4: yellow, 5: grey, 6: pink, 7: orange, 8: azure, 9: maroon
    train_configs = [
        {"causal": 1, "distractors": [2, 3, 4]},
        {"causal": 5, "distractors": [6, 7]},
        {"causal": 8, "distractors": [9, 2, 4]}
    ]
    test_config = {"causal": 6, "distractors": [1, 3]}

    random.seed(42) # Ensure deterministic generation for this script execution
    
    train_data = []
    for config in train_configs:
        inp, out = generate_example(config["causal"], config["distractors"])
        train_data.append({"input": inp, "output": out})
        
    test_inp, test_out = generate_example(test_config["causal"], test_config["distractors"])
    
    task = {
        "task_id": "causal_disentanglement_subtle_dyad",
        "skill": "Causal Disentanglement",
        "philosophical_motivation": "This task assesses an agent's ability to perform 'causal discovery' in the presence of high-energy noise. In real-world data, the most visually salient features (large, bright, frequent) are often distractors or 'nuisance variables,' whereas the causal mechanism is governed by a sparse, subtle structural relationship. Solving this requires executive inhibition—the capacity to suppress the prepotent response to process large colorful shapes—and selective attention to find the low-frequency geometric invariant (the horizontal dyad gap).",
        "epistemic_chain_of_custody": "The geometric structure is strictly defined: the output color is a function f(x) = C, where C is the color of the unique pair of pixels P1, P2 such that distance(P1, P2) = 2 and all intermediate pixels are 0. The 'distractor structures' (3x3 blocks) are generated independently of this rule. Crucially, the mutual information between the presence/shape of the large blocks and the output is zero, because the blocks are randomized across examples while the dyad rule remains constant. A solver cannot succeed by color-counting (as distractor colors dominate) or by simple CNN-like spatial pooling (which would be overwhelmed by the salient blobs). It must specifically isolate the dyad relationship.",
        "train": train_data,
        "test": [{"input": test_inp}],
        "golden": {"expected_test_outputs": [test_out]}
    }
    return task

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python script.py <output_file.json>")
        sys.exit(1)
        
    task_data = generate_task()
    with open(sys.argv[1], 'w') as f:
        json.dump(task_data, f, indent=2)