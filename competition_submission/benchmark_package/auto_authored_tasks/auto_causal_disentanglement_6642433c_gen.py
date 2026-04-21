import sys
import json
import random

def generate_task(task_id):
    """
    Generates a task for the 'causal_disentanglement' family.
    The rule: Identify the 4 isolated pixels (single pixels with no 8-way neighbors).
    Ignore all large 'distractor' blocks.
    The output is a 2x2 grid containing the colors of these 4 pixels, 
    sorted by their (row, column) coordinates in the input.
    """
    
    def get_isolated_pixels(grid):
        rows = len(grid)
        cols = len(grid[0])
        isolated = []
        for r in range(rows):
            for c in range(cols):
                if grid[r][c] == 0:
                    continue
                
                is_isolated = True
                for dr in [-1, 0, 1]:
                    for dc in [-1, 0, 1]:
                        if dr == 0 and dc == 0:
                            continue
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < rows and 0 <= nc < cols:
                            if grid[nr][nc] != 0:
                                is_isolated = False
                                break
                    if not is_isolated:
                        break
                if is_isolated:
                    isolated.append(((r, c), grid[r][c]))
        return isolated

    def create_example(causal_colors, seed):
        random.seed(seed)
        grid_size = 15
        grid = [[0 for _ in range(grid_size)] for _ in range(grid_size)]
        
        # 1. Place 4 causal pixels
        # We need to ensure they are isolated from each other and later distractors
        causal_coords = []
        occupied = set()
        
        attempts = 0
        while len(causal_coords) < 4 and attempts < 1000:
            r = random.randint(1, grid_size - 2)
            c = random.randint(1, grid_size - 2)
            
            # Check 8-neighbors for existing causal pixels or proximity
            conflict = False
            for dr in [-2, -1, 0, 1, 2]: # Use 2-radius to ensure isolation even after distractors
                for dc in [-2, -1, 0, 1, 2]:
                    if (r + dr, c + dc) in occupied:
                        conflict = True
                        break
                if conflict: break
            
            if not conflict:
                causal_coords.append((r, c))
                for dr in [-1, 0, 1]:
                    for dc in [-1, 0, 1]:
                        occupied.add((r + dr, c + dc))
            attempts += 1

        # Assign colors to causal pixels
        for i in range(4):
            r, c = causal_coords[i]
            grid[r][c] = causal_colors[i]

        # Sort for the output mapping
        sorted_causal = sorted(list(zip(causal_coords, causal_colors)), key=lambda x: (x[0][0], x[0][1]))
        output = [
            [sorted_causal[0][1], sorted_causal[1][1]],
            [sorted_causal[2][1], sorted_causal[3][1]]
        ]

        # 2. Place distractors
        # Distractor colors should be different from causal colors to emphasize disentanglement
        distractor_colors = [i for i in range(1, 10) if i not in causal_colors]
        
        for _ in range(random.randint(2, 4)):
            d_color = random.choice(distractor_colors)
            d_h = random.randint(2, 4)
            d_w = random.randint(2, 4)
            
            placed = False
            d_attempts = 0
            while not placed and d_attempts < 100:
                dr_start = random.randint(0, grid_size - d_h)
                dc_start = random.randint(0, grid_size - d_w)
                
                # Check if this rectangle overlaps with any occupied area (causal pixels + buffer)
                overlap = False
                for dr in range(-1, d_h + 1):
                    for dc in range(-1, d_w + 1):
                        curr_r, curr_c = dr_start + dr, dc_start + dc
                        if (curr_r, curr_c) in occupied:
                            overlap = True
                            break
                        if not (0 <= curr_r < grid_size and 0 <= curr_c < grid_size):
                            continue
                    if overlap: break
                
                if not overlap:
                    # Place the block
                    for r_idx in range(d_h):
                        for c_idx in range(d_w):
                            grid[dr_start + r_idx][dc_start + c_idx] = d_color
                            # Mark as occupied so next distractors don't touch
                            occupied.add((dr_start + r_idx, dc_start + c_idx))
                    placed = True
                d_attempts += 1
                
        return grid, output

    # Define metadata
    philosophical_motivation = (
        "This task evaluates 'Causal Disentanglement' by forcing the agent to resolve a Salience-Logic Gap. "
        "In visual reasoning, humans and naive models are naturally biased towards large, high-contrast, or colorful 'figure' structures. "
        "Here, the large salient blocks (distractors) are stochastically generated and hold zero mutual information with the target output. "
        "The 'causal lever' is a set of four structurally subtle, isolated pixels. To solve the task, the agent must exercise executive "
        "inhibition to suppress attention to the salient distractors and perform figure/ground segregation to isolate the causal features. "
        "The requirement to sort these features spatially into a 2x2 grid ensures that the agent understands the latent geometric "
        "organization of the signal, independent of the noise."
    )
    
    epistemic_chain_of_custody = (
        "The geometric invariant is the 'Isolated Single Pixel' property. A pixel is defined as causal if and only if its Moore neighborhood "
        "contains only zeros. 1. Isolation: The generator ensures that only exactly 4 pixels satisfy this condition across all training and test cases. "
        "2. Zero Mutual Information: The colors, positions, and dimensions of the non-isolated blocks are randomized independently of the output colors. "
        "3. Mapping: The transformation from the set of isolated pixels to the 2x2 grid follows a strict topological sort (top-to-bottom, left-to-right). "
        "By varying the distractors wildly across training examples while keeping the isolation-logic constant, we guarantee that any system "
        "successfully predicting the test output has learned to ignore salient noise and identify the latent causal mechanism."
    )

    # Generate pairs
    # Train 1
    c1, o1 = create_example([1, 2, 3, 4], seed=42)
    # Train 2
    c2, o2 = create_example([5, 6, 7, 8], seed=43)
    # Train 3
    c3, o3 = create_example([2, 4, 6, 8], seed=44)
    # Test
    c_test, o_test = create_example([1, 3, 5, 7], seed=45)

    task = {
        "task_id": task_id,
        "skill": "Causal Disentanglement",
        "philosophical_motivation": philosophical_motivation,
        "epistemic_chain_of_custody": epistemic_chain_of_custody,
        "train": [
            {"input": c1, "output": o1},
            {"input": c2, "output": o2},
            {"input": c3, "output": o3}
        ],
        "test": [
            {"input": c_test}
        ],
        "golden": {
            "expected_test_outputs": [o_test]
        }
    }
    return task

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python script.py <output_path>")
        sys.exit(1)
    
    task_data = generate_task("causal_disentanglement_isolated_quadrant")
    with open(sys.argv[1], 'w') as f:
        json.dump(task_data, f, indent=2)