import sys
import json
import random

def generate_task():
    """
    Generates a 'causal_disentanglement' task focusing on the 'Anchor and Pointer' mechanism.
    The rule is:
    1. Find the Anchor (Grey pixel, color 5).
    2. Identify the Source Color (the pixel directly North of the Anchor).
    3. Find the Pointer (Maroon pixel, color 9).
    4. The relative orientation of the Pointer to the Anchor determines the output shape (3x3).
    5. The Source Color determines the color of that shape.
    6. A large, complex, colorful 6x6 'Behemoth' in the center is a salient distractor.
    """

    def get_shape(orientation, color):
        # 3x3 grids
        if orientation == 'NORTH': # PLUS
            pattern = [
                [0, 1, 0],
                [1, 1, 1],
                [0, 1, 0]
            ]
        elif orientation == 'SOUTH': # CROSS
            pattern = [
                [1, 0, 1],
                [0, 1, 0],
                [1, 0, 1]
            ]
        elif orientation == 'EAST': # SQUARE
            pattern = [
                [1, 1, 1],
                [1, 1, 1],
                [1, 1, 1]
            ]
        elif orientation == 'WEST': # BOX
            pattern = [
                [1, 1, 1],
                [1, 0, 1],
                [1, 1, 1]
            ]
        
        return [[(color if cell == 1 else 0) for cell in row] for row in pattern]

    def create_grid(anchor_pos, pointer_pos, source_color, orientation):
        # 14x14 grid
        grid = [[0 for _ in range(14)] for _ in range(14)]
        
        # 1. Place the Salient Distractor (The Behemoth)
        # 6x6 in the middle (rows 4-9, cols 4-9)
        distractor_colors = [1, 2, 3, 4, 6, 7, 8]
        for r in range(4, 10):
            for c in range(4, 10):
                # Create a complex-looking pattern (e.g., symmetric or checkerboard-ish)
                if (r + c) % 2 == 0:
                    grid[r][c] = random.choice(distractor_colors)
                else:
                    grid[r][c] = random.choice(distractor_colors)
        
        # 2. Place the Anchor (5)
        ar, ac = anchor_pos
        grid[ar][ac] = 5
        
        # 3. Place the Source Color (North of Anchor)
        grid[ar-1][ac] = source_color
        
        # 4. Place the Pointer (9)
        pr, pc = pointer_pos
        grid[pr][pc] = 9
        
        return grid

    # Define 4 scenarios (3 train, 1 test)
    # Positions must be outside the 4-9 range
    scenarios = [
        {
            'anchor': (2, 2),
            'pointer': (0, 2), # NORTH
            'source': 2,
            'orientation': 'NORTH'
        },
        {
            'anchor': (2, 11),
            'pointer': (3, 11), # SOUTH
            'source': 3,
            'orientation': 'SOUTH'
        },
        {
            'anchor': (11, 2),
            'pointer': (11, 3), # EAST
            'source': 4,
            'orientation': 'EAST'
        },
        {
            'anchor': (11, 11),
            'pointer': (11, 10), # WEST
            'source': 6,
            'orientation': 'WEST'
        }
    ]

    train = []
    for i in range(3):
        s = scenarios[i]
        inp = create_grid(s['anchor'], s['pointer'], s['source'], s['orientation'])
        out = get_shape(s['orientation'], s['source'])
        train.append({"input": inp, "output": out})
    
    test_s = scenarios[3]
    test_input = create_grid(test_s['anchor'], test_s['pointer'], test_s['source'], test_s['orientation'])
    test_output = get_shape(test_s['orientation'], test_s['source'])

    task = {
        "task_id": "causal_disentanglement_anchor_pointer_v1",
        "skill": "Causal Disentanglement",
        "philosophical_motivation": "This task targets the 'Salience Bias'—the cognitive tendency to prioritize large, colorful, and complex patterns over small, muted, but causal ones. In ARC-like reasoning, an AGI must demonstrate executive inhibition: the ability to suppress attention to the 'Behemoth' distractor in the center. While the distractor has high perceptual complexity, it has zero mutual information with the output. Causal disentanglement is proven when the agent ignores the salient noise and identifies the subtle relative geometry of the Anchor and Pointer pixels.",
        "epistemic_chain_of_custody": "The task is designed such that the central 6x6 block (D) varies significantly across all examples while the transformation rule remains invariant to its content. Formally, for any input I and output O, the conditional entropy H(O|D) = H(O), proving that D is information-theoretically irrelevant. The output is uniquely determined by the triple (A, P, S) where A is the position of color 5, P is the position of color 9, and S is the color of the pixel at A's northern neighbor. The relationship is f(A, P, S) -> O, where orientation(A, P) maps to shape and S maps to color. Memorization is impossible as the distractor and spatial locations of the anchor fluctuate, requiring the extraction of an abstract relative-geometric rule.",
        "train": train,
        "test": [{"input": test_input}],
        "golden": {"expected_test_outputs": [test_output]}
    }
    return task

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python script.py <output_file>")
        sys.exit(1)
    
    task_data = generate_task()
    with open(sys.argv[1], 'w') as f:
        json.dump(task_data, f, indent=2)