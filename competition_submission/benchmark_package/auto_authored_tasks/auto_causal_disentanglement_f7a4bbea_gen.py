import sys
import json
import random

def generate_task():
    """
    Generates a task for the 'causal_disentanglement' mechanism.
    The rule:
    1. Identify the 'causal lever': a horizontal 1x2 bar of color 1 (blue).
    2. Identify the 'causal target': the color of the pixel exactly two rows below the 
       leftmost pixel of that 1x2 blue bar.
    3. The output is a 3x3 grid of that target color, with the center pixel set to 0 (background).
    
    Distractors:
    - Large, colorful, random shapes (rectangles and L-shapes) populate the grid.
    - These shapes are salient and vary in position, size, and color across examples.
    - The 'target color' is always present in one of these shapes, but which color 
      is selected as the target is determined solely by the position of the 1x2 blue bar.
    """
    
    def create_grid(rows, cols, fill=0):
        return [[fill for _ in range(cols)] for _ in range(rows)]

    def place_shape(grid, color):
        rows = len(grid)
        cols = len(grid[0])
        shape_type = random.choice(['rect', 'L'])
        if shape_type == 'rect':
            w, h = random.randint(2, 5), random.randint(2, 5)
            r, c = random.randint(0, rows - h), random.randint(0, cols - w)
            for i in range(r, r + h):
                for j in range(c, c + w):
                    grid[i][j] = color
        else: # L-shape
            w, h = random.randint(3, 5), random.randint(3, 5)
            r, c = random.randint(0, rows - h), random.randint(0, cols - w)
            for i in range(r, r + h): grid[i][c] = color
            for j in range(c, c + w): grid[r + h - 1][j] = color

    def get_sample(target_color):
        # Grid dimensions
        R, C = random.randint(12, 15), random.randint(12, 15)
        grid = create_grid(R, C)
        
        # Available distractor colors (excluding background 0 and signal 1)
        colors = [2, 3, 4, 5, 6, 7, 8, 9]
        
        # Place distractors
        for _ in range(6):
            clr = random.choice(colors)
            place_shape(grid, clr)
            
        # Place the signal (the lever)
        # We need to find a coordinate (r, c) such that grid[r+2][c] == target_color
        # and we can place [1, 1] at (r, c) and (r, c+1)
        valid_spots = []
        for r in range(R - 2):
            for c in range(C - 1):
                if grid[r+2][c] == target_color:
                    # Check if we can place the signal without overwriting target (usually yes)
                    if not (r == r+2 and c == c):
                        valid_spots.append((r, c))
        
        if not valid_spots:
            # Fallback: force it
            r, c = random.randint(0, R-3), random.randint(0, C-2)
            grid[r+2][c] = target_color
            valid_spots = [(r, c)]
            
        sr, sc = random.choice(valid_spots)
        grid[sr][sc] = 1
        grid[sr][sc+1] = 1
        
        # Output is 3x3 of target_color with 0 in center
        output = [[target_color for _ in range(3)] for _ in range(3)]
        output[1][1] = 0
        
        return grid, output

    # Generate 3 train and 1 test
    # Ensure distinct target colors for train to show the mapping
    train_colors = random.sample([2, 3, 4, 6, 7, 8, 9], 3)
    test_color = random.choice([c for c in [2, 3, 4, 6, 7, 8, 9] if c not in train_colors])
    
    train_data = []
    for tc in train_colors:
        inp, outp = get_sample(tc)
        train_data.append({"input": inp, "output": outp})
        
    test_inp, test_outp = get_sample(test_color)
    
    task = {
        "task_id": "causal_disentanglement_pinpoint_extraction",
        "skill": "Causal Disentanglement",
        "philosophical_motivation": "This task tests the ability of an agent to distinguish between 'causal' and 'incidental' features. In many complex environments, the most salient features (large, colorful objects) are merely distractors, while the true logic is governed by subtle markers. Solving this requires executive inhibition—the ability to suppress the instinct to map the large objects directly to the output—and figure/ground segregation to isolate the 1x2 signal bar. It mirrors the scientific process of isolating a specific variable (the lever) from a noisy background.",
        "epistemic_chain_of_custody": "The task is constructed such that the large objects (distractors) are generated randomly in every instance. Their shapes, colors, and counts vary, ensuring they share zero mutual information with the output across the dataset. The only invariant relationship is the 'pointer' logic: the 1x2 blue bar (the lever) points to a specific pixel whose color determines the output. A solver cannot succeed via simple pattern matching of the large shapes because their relationship to the output is non-existent. The solver MUST identify the blue bar as the causal agent and deduce the spatial relationship (offset of 2 rows) to extract the correct color parameter.",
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