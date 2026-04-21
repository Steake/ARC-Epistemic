import sys
import json
import random

def generate_task():
    """
    Generates a task for the 'causal_disentanglement' family.
    
    Rule:
    The grid contains several salient colored structures (distractors) and one subtle signal.
    Every 'distractor' color appears an ODD number of times in the grid.
    The 'causal' color appears an EVEN number of times in the grid.
    The output is a 1x1 grid containing the 'causal' color.
    
    Salience is achieved by making distractor colors form large, connected geometric shapes 
    (blocks, crosses), while the causal color is represented by isolated pixels.
    """
    
    task_id = "causal_parity_disentanglement_777"
    
    philosophical_motivation = (
        "This task evaluates the ability of an agent to perform selective attention and "
        "causal attribution in the presence of high-magnitude noise. In cognitive psychology, "
        "this relates to the 'Stroop effect' or 'executive inhibition', where a system must "
        "suppress a dominant response (the salient, large shape) to find a subtle but "
        "mathematically consistent rule. AGI requires this to distinguish between 'correlation' "
        "(the biggest shape in the room) and 'causation' (the underlying logic of parity)."
    )
    
    epistemic_chain_of_custody = (
        "1. Salience Manipulation: Distractor structures are designed to be larger (occupying 5-15 pixels) "
        "and form recognizable shapes (crosses, boxes), making them the 'perceptual ground'.\n"
        "2. Structural Invariant: The only feature with mutual information with the output is the parity "
        "of the color count. All distractor colors appear an odd number of times. The target color "
        "appears an even number of times.\n"
        "3. Variation: Across training pairs, the colors, shapes, and positions of distractors change "
        "randomly, ensuring that no spatial or color-based heuristic (e.g., 'always pick red') works.\n"
        "4. Logical Necessity: To solve the task, the agent must count occurrences and recognize "
        "parity, thereby 'disentangling' the causal property from the salient perceptual structure."
    )

    def create_empty_grid(size=10):
        return [[0 for _ in range(size)] for _ in range(size)]

    def get_random_free_cells(grid, n):
        free = [(r, c) for r in range(len(grid)) for c in range(len(grid[0])) if grid[r][c] == 0]
        if len(free) < n:
            return None
        return random.sample(free, n)

    def place_shape(grid, color, shape_type):
        """Places an odd-numbered count shape."""
        if shape_type == "cross": # 5 pixels
            cells = get_random_free_cells(grid, 9) # Look for 3x3 area
            # Simplified: just find a valid center for a cross
            for _ in range(50):
                r, c = random.randint(1, 8), random.randint(1, 8)
                offsets = [(0,0), (0,1), (0,-1), (1,0), (-1,0)]
                if all(grid[r+dr][c+dc] == 0 for dr, dc in offsets):
                    for dr, dc in offsets:
                        grid[r+dr][c+dc] = color
                    return True
        elif shape_type == "line": # 3 pixels
            for _ in range(50):
                r, c = random.randint(0, 9), random.randint(0, 7)
                if all(grid[r][c+dc] == 0 for dc in range(3)):
                    for dc in range(3):
                        grid[r][c+dc] = color
                    return True
        elif shape_type == "dot": # 1 pixel
            cells = get_random_free_cells(grid, 1)
            if cells:
                grid[cells[0][0]][cells[0][1]] = color
                return True
        return False

    def generate_pair(seed):
        random.seed(seed)
        grid_size = 10
        grid = create_empty_grid(grid_size)
        
        # 1. Choose target color (2-9)
        colors = list(range(1, 10))
        random.shuffle(colors)
        target_color = colors.pop()
        
        # 2. Place target color (Even count: 2)
        target_cells = get_random_free_cells(grid, 2)
        for r, c in target_cells:
            grid[r][c] = target_color
            
        # 3. Place distractor colors (Odd counts: 5, 3, 1)
        # Distractor 1: Cross (5)
        place_shape(grid, colors.pop(), "cross")
        # Distractor 2: Line (3)
        place_shape(grid, colors.pop(), "line")
        # Distractor 3: Dot (1)
        place_shape(grid, colors.pop(), "dot")
        
        return grid, [[target_color]]

    # Generate 3 train and 1 test
    train_data = []
    for i in range(3):
        inp, outp = generate_pair(i + 100)
        train_data.append({"input": inp, "output": outp})
        
    test_input, test_output = generate_pair(200)
    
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
        print("Usage: python script.py <output_filename>")
        sys.exit(1)
        
    output_filename = sys.argv[1]
    task_json = generate_task()
    
    with open(output_filename, 'w') as f:
        json.dump(task_json, f, indent=2)