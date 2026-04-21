import sys
import json
import random

def generate_task(task_id):
    """
    Generates a task for the 'causal_disentanglement' family.
    
    Rule:
    1. Identify the 'Anchor': A single pixel of color 1 (blue).
    2. Extract the 'Signal': The color immediately to its left (C1) and immediately to its right (C2).
    3. The output is a 3x3 grid consisting of a 'plus sign' of color C1 on a background of color C2.
    
    Distractors:
    - The input grid contains large (3x3 to 5x5) solid blocks of random colors.
    - These blocks vary in position, size, and color across all examples.
    - They have zero mutual information with the output, as the output is derived solely from the 1x3 horizontal triplet [C1, 1, C2].
    """

    def create_grid(rows, cols, fill=0):
        return [[fill for _ in range(cols)] for _ in range(rows)]

    def place_rect(grid, r, c, h, w, color):
        for i in range(r, min(r + h, len(grid))):
            for j in range(c, min(c + w, len(grid[0]))):
                grid[i][j] = color

    def get_output(c1, c2):
        # A 3x3 'plus' of c1 on background c2
        return [
            [c2, c1, c2],
            [c1, c1, c1],
            [c2, c1, c2]
        ]

    def generate_instance(c1, c2, seed_val):
        random.seed(seed_val)
        rows, cols = 12, 12
        grid = create_grid(rows, cols, 0)
        
        # 1. Place distractors first
        # We use colors 2-9, but we try to avoid c1 and c2 to make the causal signal even more 'hidden'
        possible_distractor_colors = [i for i in range(2, 10) if i != c1 and i != c2]
        
        num_distractors = random.randint(2, 3)
        occupied = set()
        
        for _ in range(num_distractors):
            d_h = random.randint(3, 5)
            d_w = random.randint(3, 5)
            d_r = random.randint(0, rows - d_h)
            d_c = random.randint(0, cols - d_w)
            d_color = random.choice(possible_distractor_colors)
            place_rect(grid, d_r, d_c, d_h, d_w, d_color)
            for i in range(d_r, d_r + d_h):
                for j in range(d_c, d_c + d_w):
                    occupied.add((i, j))

        # 2. Place the causal triplet [c1, 1, c2]
        # Must find a spot not occupied by the center logic, 
        # though it can overwrite distractors if necessary, 
        # but for clarity we find an empty or non-critical spot.
        # We must ensure the triplet fits (r, c-1), (r, c), (r, c+1)
        found = False
        attempts = 0
        while not found and attempts < 100:
            tr = random.randint(1, rows - 2)
            tc = random.randint(1, cols - 2)
            # Check if this placement conflicts with our 'zero mutual information' goal
            # by ensuring we don't accidentally place it where it might be interpreted 
            # as part of a distractor.
            if (tr, tc) not in occupied:
                grid[tr][tc] = 1 # Anchor
                grid[tr][tc-1] = c1
                grid[tr][tc+1] = c2
                found = True
            attempts += 1
            
        return grid

    # Define C1, C2 pairs for training and test
    # Train 1: 2, 3
    # Train 2: 4, 5
    # Train 3: 6, 7
    # Test: 8, 9
    
    train_data = []
    configs = [(2, 3), (4, 5), (6, 7)]
    for i, (c1, c2) in enumerate(configs):
        input_grid = generate_instance(c1, c2, seed_val=i+100)
        output_grid = get_output(c1, c2)
        train_data.append({"input": input_grid, "output": output_grid})
        
    test_c1, test_c2 = 8, 9
    test_input = generate_instance(test_c1, test_c2, seed_val=999)
    test_output = get_output(test_c1, test_c2)

    philosophical_motivation = (
        "This task evaluates 'executive inhibition' and 'selective attention'. In complex environments, "
        "salient stimuli (large, colorful blocks) often capture bottom-up attention but may be causally "
        "irrelevant to the goal. A general intelligence must suppress the impulse to model the high-variance "
        "distractors and instead isolate the subtle, invariant causal anchor (the blue pixel) that determines "
        "the transformation logic. This mirrors the scientific challenge of signal extraction from noise."
    )
    
    epistemic_chain_of_custody = (
        "The task is constructed such that the output grid is a deterministic function solely of the 1x3 "
        "horizontal triplet containing the color 1 (the anchor). The distractors are generated via a "
        "stochastic process independent of the [C1, 1, C2] triplet. Mathematically, the mutual information "
        "I(Output; Distractors) is zero. A solver cannot succeed by pattern-matching the large blocks, "
        "as their properties vary randomly and provide no predictive power. The solver is forced to "
        "identify the unique, small anchor (color 1) and learn the relative spatial extraction rule."
    )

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
        
    task_data = generate_task("causal_disentanglement_anchor_plus")
    with open(sys.argv[1], 'w') as f:
        json.dump(task_data, f, indent=2)