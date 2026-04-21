import sys
import json
import random

def generate_task():
    """
    Generates a task for the 'causal_disentanglement' family.
    
    The rule:
    1. Identify all pixels of color 1 (blue). In this task, there are always exactly two.
    2. Sort these two pixels by their coordinates (row then column) to identify 'Point A' and 'Point B'.
    3. Calculate the relative direction from Point A to Point B.
    4. The output is a 3x3 grid of color 0 (black), with a single pixel of color 1 (blue) 
       placed at the position representing the unit direction (dx, dy) from the center.
    5. The input grid is filled with 'distractors': large, colorful, randomly placed 
       rectangles of colors 2-9. These distractors have no relationship to the output.
    """

    def create_grid(rows, cols, fill=0):
        return [[fill for _ in range(cols)] for _ in range(rows)]

    def get_direction(p1, p2):
        r1, c1 = p1
        r2, c2 = p2
        dr = r2 - r1
        dc = c2 - c1
        
        # Unit step
        sr = 0 if dr == 0 else (1 if dr > 0 else -1)
        sc = 0 if dc == 0 else (1 if dc > 0 else -1)
        return sr, sc

    def generate_example():
        rows, cols = random.randint(12, 16), random.randint(12, 16)
        grid = create_grid(rows, cols)
        
        # 1. Place Distractors (Salient but irrelevant)
        num_distractors = random.randint(3, 5)
        for _ in range(num_distractors):
            d_color = random.randint(2, 9)
            h = random.randint(2, 5)
            w = random.randint(2, 5)
            r = random.randint(0, rows - h)
            c = random.randint(0, cols - w)
            for i in range(r, r + h):
                for j in range(c, c + w):
                    grid[i][j] = d_color

        # 2. Place Causal Signals (Subtle color 1 pixels)
        # Ensure they don't overlap existing distractors (to keep them visible)
        # and aren't at the same location.
        pixels_1 = []
        attempts = 0
        while len(pixels_1) < 2 and attempts < 100:
            r, c = random.randint(0, rows - 1), random.randint(0, cols - 1)
            if grid[r][c] == 0:
                grid[r][c] = 1
                pixels_1.append((r, c))
            attempts += 1
            
        # Sort pixels to ensure deterministic direction
        pixels_1.sort()
        p1, p2 = pixels_1[0], pixels_1[1]
        
        # 3. Create Output
        sr, sc = get_direction(p1, p2)
        output = create_grid(3, 3)
        # Center of 3x3 is (1, 1). Offset by (sr, sc).
        output[1 + sr][1 + sc] = 1
        
        return grid, output

    # Generate 3 training pairs
    train_pairs = []
    for _ in range(3):
        inp, out = generate_example()
        train_pairs.append({"input": inp, "output": out})

    # Generate 1 test pair
    test_inp, test_out = generate_example()

    task = {
        "task_id": "causal_disentanglement_directional_vector",
        "skill": "Causal Disentanglement",
        "philosophical_motivation": "This task tests the 'Signal vs. Noise' bottleneck of general intelligence. In complex environments, the most perceptually salient features (large, colorful blocks) are often causally inert. A truly agentic system must demonstrate 'executive inhibition'—the ability to suppress the natural tendency to process high-entropy, salient patterns and instead isolate low-entropy, subtle signals (the lone pixels). This mirrors the scientific process of isolating a variable within a noisy dataset.",
        "epistemic_chain_of_custody": "The geometric construction guarantees the requirement: 1. The distractors (colors 2-9) are generated using a random process that does not take the coordinates of the color 1 pixels as input, ensuring zero mutual information between distractors and the output. 2. The output dimensionality (3x3) is significantly smaller than the input, forcing a bottleneck that requires a specific spatial transformation (vector unitization). 3. No local filter or simple convolution can solve this because the 'causal' pixels can be at any distance from each other, requiring the solver to first globally segment the grid and then specifically select the 'blue' class while ignoring 'loud' classes.",
        "train": train_pairs,
        "test": [{"input": test_inp}],
        "golden": {"expected_test_outputs": [test_out]}
    }
    
    return task

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python script.py <output_filename>")
        sys.exit(1)
        
    task_data = generate_task()
    with open(sys.argv[1], 'w') as f:
        json.dump(task_data, f, indent=2)