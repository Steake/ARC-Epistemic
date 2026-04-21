import sys
import json
import random

def generate_task(seed=42):
    """
    Generates a 'causal_disentanglement' task where the causal mechanism depends 
    solely on the relative displacement of two subtle pixels, while large, 
    colorful distractors are irrelevant.
    """
    rng = random.Random(seed)
    
    def get_sign_coord(val):
        if val < 0: return 0
        if val == 0: return 1
        return 2

    def create_example():
        # Configuration
        grid_size = 14
        output_size = 3
        bg_color = 0
        causal_color = 8  # Azure
        distractor_colors = [1, 2, 3, 4, 6, 7, 9] # Excluding Azure and Black
        
        input_grid = [[bg_color for _ in range(grid_size)] for _ in range(grid_size)]
        
        # 1. Place large salient distractors (Irrelevant to the output)
        num_distractors = rng.randint(3, 5)
        for _ in range(num_distractors):
            d_color = rng.choice(distractor_colors)
            w, h = rng.randint(3, 6), rng.randint(3, 6)
            r, c = rng.randint(0, grid_size - h), rng.randint(0, grid_size - w)
            for i in range(h):
                for j in range(w):
                    input_grid[r+i][c+j] = d_color
                    
        # 2. Place subtle causal features (The two dots of color 8)
        # We find empty spots or just overwrite to ensure they exist.
        # We ensure they are not identical locations.
        p1_r, p1_c = rng.randint(0, grid_size-1), rng.randint(0, grid_size-1)
        p2_r, p2_c = rng.randint(0, grid_size-1), rng.randint(0, grid_size-1)
        while (p1_r, p1_c) == (p2_r, p2_c):
            p2_r, p2_c = rng.randint(0, grid_size-1), rng.randint(0, grid_size-1)
            
        input_grid[p1_r][p1_c] = causal_color
        input_grid[p2_r][p2_c] = causal_color
        
        # 3. Calculate Causal Transformation
        # The output is a 3x3 grid with a single azure pixel.
        # Its position is determined by the sign of the displacement from p1 to p2.
        dr = p2_r - p1_r
        dc = p2_c - p1_c
        
        out_r = get_sign_coord(dr)
        out_c = get_sign_coord(dc)
        
        output_grid = [[0 for _ in range(output_size)] for _ in range(output_size)]
        output_grid[out_r][out_c] = causal_color
        
        return input_grid, output_grid

    # Generate 3 training pairs and 1 test pair
    train_data = []
    for _ in range(3):
        inp, outp = create_example()
        train_data.append({"input": inp, "output": outp})
        
    test_inp, test_outp = create_example()
    
    task = {
        "task_id": "causal_disentanglement_displacement_vector",
        "skill": "Causal Disentanglement",
        "philosophical_motivation": (
            "This task evaluates the ability of a system to distinguish between 'salience' and 'causality'. "
            "In biological cognition, the ventral stream often prioritizes large, high-contrast objects (the distractors), "
            "but executive function must inhibit these salient features to identify the subtle signals (the dots) "
            "responsible for the transformation. This mirrors real-world scenarios where causal variables are "
            "computationally expensive to find among environmental noise. To solve this, a system must reject "
            "the hypothesis that the large objects matter and find the invariant relationship between the sparse elements."
        ),
        "epistemic_chain_of_custody": (
            "The ground truth transformation is defined as Y = f(X_causal), where X_causal is a set of two points {P1, P2} "
            "of color 8. The distractors D are generated such that their positions, sizes, and colors are statistically "
            "independent of P1 and P2. Mathematically, the mutual information I(D; Y) is zero. A solver relying on "
            "pattern-matching the most salient features (the colorful blocks) will find no consistent mapping to the output. "
            "The only consistent rule across all training instances is the mapping of the sign of the displacement vector "
            "(P2 - P1) to a 3x3 spatial grid. This necessitates a causal search for the specific color 8 and a "
            "spatial reasoning step that ignores the 'background' of large objects."
        ),
        "train": train_data,
        "test": [{"input": test_inp}],
        "golden": {"expected_test_outputs": [test_outp]}
    }
    return task

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python script.py <output_filename>")
        sys.exit(1)
        
    task_json = generate_task()
    with open(sys.argv[1], 'w') as f:
        json.dump(task_json, f, indent=2)