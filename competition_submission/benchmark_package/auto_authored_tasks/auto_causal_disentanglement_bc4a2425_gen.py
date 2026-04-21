import sys
import json
import random

def generate_task():
    """
    Generates a task for the 'causal_disentanglement' family.
    
    Rule:
    1. Identify two 'anchor' objects in the grid: 
       - Anchor A: A horizontal 1x2 block of color 1 (blue).
       - Anchor B: A vertical 2x1 block of color 1 (blue).
    2. Ignore the 'salient distractor': A large 4x4 block of high-entropy color (2-7).
    3. The output is a 2x2 grid representing the relative vector between Anchor A and Anchor B.
       - Output[0][0] = abs(Row_A - Row_B) mod 10
       - Output[0][1] = abs(Col_A - Col_B) mod 10
       - Output[1][0] = (abs(Row_A - Row_B) + abs(Col_A - Col_B)) mod 10
       - Output[1][1] = 1 (the color of the anchors)
    """
    
    def create_grid(size=12):
        return [[0 for _ in range(size)] for _ in range(size)]

    def can_place(grid, r, c, h, w):
        if r < 0 or r + h > len(grid) or c < 0 or c + w > len(grid[0]):
            return False
        for i in range(r, r + h):
            for j in range(c, c + w):
                if grid[i][j] != 0:
                    return False
        return True

    def place(grid, r, c, h, w, color):
        for i in range(r, r + h):
            for j in range(c, c + w):
                grid[i][j] = color

    def get_example():
        grid_size = 12
        grid = create_grid(grid_size)
        
        # 1. Place the anchors (The Causal Signal)
        # Anchor A: 1x2 horizontal
        while True:
            r1, c1 = random.randint(0, grid_size - 1), random.randint(0, grid_size - 2)
            if can_place(grid, r1, c1, 1, 2):
                place(grid, r1, c1, 1, 2, 1)
                break
        
        # Anchor B: 2x1 vertical
        while True:
            r2, c2 = random.randint(0, grid_size - 2), random.randint(0, grid_size - 1)
            if can_place(grid, r2, c2, 2, 1):
                place(grid, r2, c2, 2, 1, 1)
                break
                
        # 2. Place the salient distractor (Large 4x4 block of random color 2-7)
        distractor_color = random.randint(2, 7)
        while True:
            rd, cd = random.randint(0, grid_size - 4), random.randint(0, grid_size - 4)
            if can_place(grid, rd, cd, 4, 4):
                place(grid, rd, cd, 4, 4, distractor_color)
                break
        
        # 3. Calculate Output
        dy = abs(r1 - r2) % 10
        dx = abs(c1 - c2) % 10
        out_grid = [
            [dy, dx],
            [(dy + dx) % 10, 1]
        ]
        
        return grid, out_grid

    train_pairs = []
    for _ in range(3):
        inp, out = get_example()
        train_pairs.append({"input": inp, "output": out})
        
    test_inp, test_out = get_example()
    
    task = {
        "task_id": "causal_disentanglement_spatial_vector",
        "skill": "Causal Disentanglement",
        "philosophical_motivation": "This task assesses the 'signal-to-noise' resolution capabilities of an agent. In complex environments, the most salient features (size, brightness, area) are often evolutionarily or perceptually distracting but causally irrelevant. A general intelligence must exhibit executive inhibition, suppressing the impulse to process the large, colorful distractor (the 4x4 block) and instead isolate the sparse, invariant markers (the blue anchors) that actually govern the transition function. This is a pure test of identifying the 'latent causal graph' amidst high-entropy background noise.",
        "epistemic_chain_of_custody": "The geometric structure is strictly bipartite: (1) A high-variance distractor set with randomized position, color, and high visual area, and (2) A low-variance causal set with fixed color and fixed shape. Because the distractor varies independently of the anchors and the output grid, there is zero mutual information between the distractor's properties and the transformation. Therefore, any solver that successfully predicts the output across diverse training examples must have formally disentangled the blue pixels from the rest of the grid. Bypassing this through simple pattern matching is impossible because the distractor is the dominant feature in any naive spatial convolution or global statistics.",
        "train": train_pairs,
        "test": [{"input": test_inp}],
        "golden": {"expected_test_outputs": [test_out]}
    }
    return task

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python script.py <output_filename>")
        sys.exit(1)
    
    random.seed(42) # Ensure reproducibility for this specific generation
    task_data = generate_task()
    
    with open(sys.argv[1], 'w') as f:
        json.dump(task_data, f, indent=2)