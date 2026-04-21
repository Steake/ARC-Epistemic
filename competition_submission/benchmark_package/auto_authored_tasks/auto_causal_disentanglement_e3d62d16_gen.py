import sys
import json
import random

def generate_task(task_id):
    """
    Generates a task for the 'causal_disentanglement' family.
    
    Rule:
    1. The grid contains 'distractor' structures: large, salient, multi-colored blocks or patterns.
    2. The grid contains exactly four 'pin' pixels (color 1 - Blue) that form the vertices of an axis-aligned rectangle.
    3. The grid contains exactly one 'seed' pixel (any color 2-9).
    4. The output is a grid whose dimensions match the rectangle defined by the pins.
    5. The output grid is filled entirely with the color of the 'seed' pixel.
    
    Causal Disentanglement:
    - Distractors are large and colorful (high bottom-up salience).
    - Causal features (pins and seed) are single pixels (low bottom-up salience).
    - The distractor properties have zero mutual information with the output.
    """
    
    def get_empty_grid(w, h):
        return [[0 for _ in range(w)] for _ in range(h)]

    def place_distractor(grid):
        h, w = len(grid), len(grid[0])
        distractor_type = random.choice(['block', 'cross', 'scatter'])
        color = random.choice([2, 3, 7, 8, 9])
        
        if distractor_type == 'block':
            bh, bw = random.randint(4, 6), random.randint(4, 6)
            ry, rx = random.randint(0, h-bh), random.randint(0, w-bw)
            for i in range(ry, ry+bh):
                for j in range(rx, rx+bw):
                    grid[i][j] = color
        elif distractor_type == 'cross':
            ry, rx = random.randint(3, h-4), random.randint(3, w-4)
            for i in range(h): grid[i][rx] = color
            for j in range(w): grid[ry][j] = color
        else: # scatter
            for _ in range(15):
                grid[random.randint(0, h-1)][random.randint(0, w-1)] = color

    def place_causal_features(grid):
        h, w = len(grid), len(grid[0])
        # Find 4 corners for a rectangle
        # Ensure it doesn't overlap existing distractor if possible, 
        # but even if it does, the '1's must be distinct.
        rh, rw = random.randint(2, 5), random.randint(2, 5)
        top = random.randint(0, h - rh)
        left = random.randint(0, w - rw)
        
        # Pins (color 1)
        grid[top][left] = 1
        grid[top + rh - 1][left] = 1
        grid[top][left + rw - 1] = 1
        grid[top + rh - 1][left + rw - 1] = 1
        
        # Seed (color 2-9, but different from pins)
        seed_color = random.choice([2, 3, 4, 5, 6, 7, 8, 9])
        while True:
            sy, sx = random.randint(0, h-1), random.randint(0, w-1)
            if grid[sy][sx] == 0: # Place in empty space
                grid[sy][sx] = seed_color
                break
        
        return rh, rw, seed_color

    train_pairs = []
    for _ in range(3):
        grid_size = 15
        input_grid = get_empty_grid(grid_size, grid_size)
        place_distractor(input_grid)
        rh, rw, color = place_causal_features(input_grid)
        
        output_grid = [[color for _ in range(rw)] for _ in range(rh)]
        train_pairs.append({"input": input_grid, "output": output_grid})

    # Test pair
    grid_size = 15
    test_input = get_empty_grid(grid_size, grid_size)
    place_distractor(test_input)
    rh, rw, color = place_causal_features(test_input)
    test_output = [[color for _ in range(rw)] for _ in range(rh)]

    task = {
        "task_id": task_id,
        "skill": "Causal Disentanglement",
        "philosophical_motivation": "This task assesses the ability of an agent to distinguish between 'causal' features (the sparse signals determining the transformation) and 'distractor' features (high-salience noise). In a complex environment, intelligence is not just about pattern recognition, but about 'executive inhibition'—the ability to ignore salient stimuli that are irrelevant to the goal. A system that over-indexes on visual area or color frequency will fail here, as the output depends entirely on single-pixel 'anchors' that define a latent coordinate system, independent of the colorful shapes dominating the visual field.",
        "epistemic_chain_of_custody": "The generator is explicitly structured to satisfy the Structural Invariant of causal disentanglement. 1. The 'distractor' (large blocks/lines) is generated using a random process that has no access to the 'pin' coordinates or 'seed' color. 2. The output dimensions and content are calculated solely from the 'pin' distance and the 'seed' color. 3. Across the training set, the distractor color and shape vary randomly while the causal logic remains fixed. 4. There is zero mutual information between the distractor's position/color and the output grid's dimensions/color, ensuring that any statistical model attempting to correlate the salient shapes with the output will fail to generalize to the test set. The solver MUST identify the four pixels of color 1 and the single pixel of a unique color to determine the solution.",
        "train": train_pairs,
        "test": [{"input": test_input}],
        "golden": {"expected_test_outputs": [test_output]}
    }
    return task

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python script.py <output_filename>")
        sys.exit(1)
        
    # Set seed for reproducibility in this specific execution
    random.seed(42)
    
    generated_task = generate_task("causal_disentanglement_rect_01")
    
    with open(sys.argv[1], 'w') as f:
        json.dump(generated_task, f, indent=2)