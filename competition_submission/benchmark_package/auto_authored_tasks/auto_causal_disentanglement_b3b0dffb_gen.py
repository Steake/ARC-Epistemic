import sys
import json
import random

def generate_task():
    def get_shape(direction):
        # North: Cross
        if direction == 'N':
            return [[0, 8, 0], [8, 8, 8], [0, 8, 0]]
        # East: X-Shape
        elif direction == 'E':
            return [[8, 0, 8], [0, 8, 0], [8, 0, 8]]
        # South: Hollow Square
        elif direction == 'S':
            return [[8, 8, 8], [8, 0, 8], [8, 8, 8]]
        # West: Solid Block
        elif direction == 'W':
            return [[8, 8, 8], [8, 8, 8], [8, 8, 8]]

    def create_grid(size, pivot_pos, pointer_pos, distractor_cells):
        grid = [[0 for _ in range(size)] for _ in range(size)]
        # Place distractor first
        for r, c, color in distractor_cells:
            if 0 <= r < size and 0 <= c < size:
                grid[r][c] = color
        # Place causal signals (overwrite to ensure they are visible)
        grid[pivot_pos[0]][pivot_pos[1]] = 1
        grid[pointer_pos[0]][pointer_pos[1]] = 2
        return grid

    def generate_distractor(size, forbidden):
        cells = []
        # Create a "salient" blob of 15-25 pixels
        start_r, start_c = random.randint(0, size-1), random.randint(0, size-1)
        colors = [3, 4, 5, 6, 7]
        blob_color = random.choice(colors)
        
        curr_r, curr_c = start_r, start_c
        for _ in range(random.randint(15, 25)):
            if (curr_r, curr_c) not in forbidden:
                # Occasionally change color within the distractor for more salience
                if random.random() > 0.7:
                    blob_color = random.choice(colors)
                cells.append((curr_r, curr_c, blob_color))
            
            # Random walk
            curr_r = max(0, min(size-1, curr_r + random.choice([-1, 0, 1])))
            curr_c = max(0, min(size-1, curr_c + random.choice([-1, 0, 1])))
        return cells

    task = {
        "task_id": "causal_disentanglement_cardinal_sentinel",
        "skill": "Causal Disentanglement",
        "philosophical_motivation": "This task tests the ability to suppress salient but irrelevant visual information (distractors) to identify a subtle causal relationship. It mirrors the 'Cocktail Party Effect' in a spatial reasoning context, requiring the agent to perform executive inhibition to isolate the 'signal' (two single pixels) from the 'noise' (large colorful blobs).",
        "epistemic_chain_of_custody": "The generator ensures zero mutual information between the large colorful structure and the output by randomizing its shape, color, and placement independently of the causal signal. The output is a purely symbolic 3x3 mapping of the cardinal vector between the Blue (1) and Red (2) pixels. No pattern-matching on the large shapes can solve the test case.",
        "train": [],
        "test": [],
        "golden": {"expected_test_outputs": []}
    }

    # Define the 4 cardinal directions and their mappings
    directions = [
        ('N', -3, 0), # Red is 3 cells North of Blue
        ('E', 0, 3),  # Red is 3 cells East of Blue
        ('S', 3, 0),  # Red is 3 cells South of Blue
        ('W', 0, -3)  # Red is 3 cells West of Blue
    ]
    
    # Use first 3 for training
    for i in range(3):
        dir_name, dr, dc = directions[i]
        size = 12
        pivot_r, pivot_c = random.randint(3, 8), random.randint(3, 8)
        pointer_r, pointer_c = pivot_r + dr, pivot_c + dc
        
        distractor = generate_distractor(size, [(pivot_r, pivot_c), (pointer_r, pointer_c)])
        input_grid = create_grid(size, (pivot_r, pivot_c), (pointer_r, pointer_c), distractor)
        output_grid = get_shape(dir_name)
        
        task["train"].append({"input": input_grid, "output": output_grid})

    # Use the 4th for testing
    dir_name, dr, dc = directions[3] # West
    size = 12
    pivot_r, pivot_c = random.randint(3, 8), random.randint(3, 8)
    pointer_r, pointer_c = pivot_r + dr, pivot_c + dc
    distractor = generate_distractor(size, [(pivot_r, pivot_c), (pointer_r, pointer_c)])
    
    test_input = create_grid(size, (pivot_r, pivot_c), (pointer_r, pointer_c), distractor)
    test_output = get_shape(dir_name)
    
    task["test"].append({"input": test_input})
    task["golden"]["expected_test_outputs"].append(test_output)

    return task

if __name__ == '__main__':
    if len(sys.argv) > 1:
        task_data = generate_task()
        with open(sys.argv[1], 'w') as f:
            json.dump(task_data, f, indent=2)