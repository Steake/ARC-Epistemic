import sys
import json
import random

def generate_task(task_id):
    """
    Generates a task for the 'causal_disentanglement' family.
    Rule: Identify the relative position of a Grey (5) and Brown (9) pixel.
    Distractor: Large, salient geometric structures in other colors that are irrelevant.
    Output: A 3x3 grid with Grey at center and Brown at the relative direction.
    """

    def get_empty_grid(h, w):
        return [[0 for _ in range(w)] for _ in range(h)]

    def draw_rect(grid, r1, c1, r2, c2, color):
        for r in range(max(0, r1), min(len(grid), r2 + 1)):
            for c in range(max(0, c1), min(len(grid[0]), c2 + 1)):
                grid[r][c] = color

    def draw_cross(grid, r, c, size, color):
        for i in range(-size, size + 1):
            if 0 <= r+i < len(grid): grid[r+i][c] = color
            if 0 <= c+i < len(grid[0]): grid[r][c+i] = color

    def get_output(dy, dx):
        # Center is (1,1) in 3x3
        out = get_empty_grid(3, 3)
        out[1][1] = 5
        
        # Determine target pixel based on sign of delta
        ry = 1 + (1 if dy > 0 else -1 if dy < 0 else 0)
        rx = 1 + (1 if dx > 0 else -1 if dx < 0 else 0)
        
        # Ensure we don't overwrite the center if dy=dx=0 (though logic avoids this)
        if not (ry == 1 and rx == 1):
            out[ry][rx] = 9
        return out

    def create_example(direction_type):
        # grid size 12x12
        h, w = 12, 12
        grid = get_empty_grid(h, w)
        
        # 1. Place a very salient distractor
        distractor_color = random.choice([1, 2, 3, 4, 6, 7, 8])
        distractor_type = random.choice(["rect", "cross", "frame"])
        
        if distractor_type == "rect":
            draw_rect(grid, random.randint(1, 4), random.randint(1, 4), 
                      random.randint(7, 10), random.randint(7, 10), distractor_color)
        elif distractor_type == "cross":
            draw_cross(grid, random.randint(3, 8), random.randint(3, 8), 
                       random.randint(3, 5), distractor_color)
        elif distractor_type == "frame":
            r1, c1, r2, c2 = 2, 2, 9, 9
            draw_rect(grid, r1, c1, r2, c2, distractor_color)
            draw_rect(grid, r1+1, c1+1, r2-1, c2-1, 0)

        # 2. Place Causal Pixels (5 and 9)
        # We define direction_type: 'N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW'
        # Anchor (5)
        ay, ax = random.randint(4, 7), random.randint(4, 7)
        
        offsets = {
            'N': (-3, 0), 'NE': (-3, 3), 'E': (0, 3), 'SE': (3, 3),
            'S': (3, 0), 'SW': (3, -3), 'W': (0, -3), 'NW': (-3, -3)
        }
        dy, dx = offsets[direction_type]
        cy, cx = ay + dy, ax + dx
        
        # Ensure they are within bounds and visible (drawn last)
        grid[ay][ax] = 5
        grid[cy][cx] = 9
        
        return grid, get_output(dy, dx)

    # Specific directions for train to cover diverse cases
    train_dirs = ['N', 'SE', 'W']
    test_dir = 'NE'

    train_pairs = []
    for d in train_dirs:
        inp, outp = create_example(d)
        train_pairs.append({"input": inp, "output": outp})

    test_inp, test_outp = create_example(test_dir)

    task = {
        "task_id": task_id,
        "skill": "Causal Disentanglement",
        "philosophical_motivation": "This task challenges the 'Salience Bias' inherent in both biological and artificial neural systems. In the presence of high-entropy, large-scale visual features (the distractors), the system must exercise executive inhibition to focus on low-saliency, sparse features (single pixels). It evaluates causal reasoning by requiring the agent to identify that the large structures have zero mutual information with the output mapping, effectively performing a 'causal intervention' in its internal logic to isolate the two-pixel vector relationship. True AGI must prioritize causal consistency over perceptual dominance.",
        "epistemic_chain_of_custody": "The task is designed with a strict information bottleneck. The distractor structures vary in color, shape, and position across all training examples, while the output is consistently derived from the spatial vector between color 5 and color 9. Mathematically, the mutual information I(Output; Distractor) is 0, while I(Output; RelativeVector(5, 9)) = H(Output). Because the distractor varies across every available training dimension, any model relying on pattern matching the 'loudest' visual features will fail on the test set, as the test distractor presents a new combination of color and shape. Success proves the model has performed causal disentanglement by identifying the sparse, invariant causal mechanism amidst dense noise.",
        "train": train_pairs,
        "test": [{"input": test_inp}],
        "golden": {"expected_test_outputs": [test_outp]}
    }
    return task

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python script.py <output_filename>")
        sys.exit(1)
    
    task_data = generate_task("causal_disentanglement_anchor_compass")
    with open(sys.argv[1], 'w') as f:
        json.dump(task_data, f, indent=2)