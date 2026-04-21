import sys
import json
import random

def generate_task(seed_val=42):
    random.seed(seed_val)
    
    def create_example(relation_type):
        grid_size = 15
        grid = [[0 for _ in range(grid_size)] for _ in range(grid_size)]
        
        # 1. Determine Anchor Positions based on relation_type
        # 0: Same Row, 1: Same Col, 2: Diagonal, 3: Other
        r1, c1 = random.randint(0, grid_size-1), random.randint(0, grid_size-1)
        
        if relation_type == 0: # Same Row
            r2 = r1
            c2 = (c1 + random.randint(1, grid_size-1)) % grid_size
        elif relation_type == 1: # Same Col
            c2 = c1
            r2 = (r1 + random.randint(1, grid_size-1)) % grid_size
        elif relation_type == 2: # Diagonal
            dist = random.randint(1, 5)
            # Try to keep it within bounds
            r2 = r1 + dist if r1 + dist < grid_size else r1 - dist
            c2 = c1 + dist if c1 + dist < grid_size else c1 - dist
        else: # Other
            r2 = (r1 + random.randint(2, 5)) % grid_size
            c2 = (c1 + random.randint(6, 9)) % grid_size
            # Ensure not diagonal
            if abs(r1-r2) == abs(c1-c2):
                c2 = (c2 + 1) % grid_size

        anchors = [(r1, c1), (r2, c2)]
        for r, c in anchors:
            grid[r][c] = 8
            
        # 2. Place Distractors (Large Blocks)
        # Distractor colors: 5, 6, 7, 9
        distractor_colors = [5, 6, 7, 9]
        num_distractors = random.randint(3, 5)
        
        for _ in range(num_distractors):
            d_color = random.choice(distractor_colors)
            d_w = random.randint(3, 5)
            d_h = random.randint(3, 5)
            d_r = random.randint(0, grid_size - d_h)
            d_c = random.randint(0, grid_size - d_w)
            
            # Fill block if it doesn't overwrite anchors
            can_place = True
            for i in range(d_r, d_r + d_h):
                for j in range(d_c, d_c + d_w):
                    if (i, j) in anchors:
                        can_place = False
            
            if can_place:
                for i in range(d_r, d_r + d_h):
                    for j in range(d_c, d_c + d_w):
                        grid[i][j] = d_color

        # 3. Create Output
        out_color = relation_type + 1 # 1, 2, 3, or 4
        output = [[out_color for _ in range(3)] for _ in range(3)]
        
        return {"input": grid, "output": output}

    # Generate 3 Training Pairs (covering different relations)
    # We'll pick 3 distinct relations for the training set
    train_types = [0, 1, 2] 
    train_pairs = [create_example(t) for t in train_types]
    
    # Generate 1 Test Pair (the 'Other' category or a repeated one)
    test_type = 3
    test_example = create_example(test_type)
    
    task = {
        "task_id": "causal_disentanglement_geo_anchors_001",
        "skill": "Causal Disentanglement",
        "philosophical_motivation": "This task measures the ability of an agent to ignore high-saliency, high-variance distractors in favor of subtle, low-variance causal anchors. It tests executive inhibition—the capacity to suppress processing of 'loud' features that provide zero information about the transformation rule.",
        "epistemic_chain_of_custody": "The generator explicitly decouples the generation of large shapes from the placement of the two Azure (color 8) pixels. The output is a deterministic function of the spatial vector between the two Azure pixels. Because the large shapes are generated via random noise after the anchors are set, they share zero mutual information with the output. Therefore, any successful solver must isolate the Azure pixels as the causal features.",
        "train": train_pairs,
        "test": [{"input": test_example["input"]}],
        "golden": {"expected_test_outputs": [test_example["output"]]}
    }
    return task

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python script.py <output_file.json>")
        sys.exit(1)
    
    task_data = generate_task()
    with open(sys.argv[1], 'w') as f:
        json.dump(task_data, f, indent=2)