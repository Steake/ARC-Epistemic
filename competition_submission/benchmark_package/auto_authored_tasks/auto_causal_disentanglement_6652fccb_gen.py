import sys
import json
import random

def generate_task(task_id):
    """
    Generates a task for the 'causal_disentanglement' family.
    The rule: Identify two subtle pixels of color 5 (grey). 
    The output is a 3x3 pattern determined by their relative alignment (Same Row, Same Col, or Neither).
    Salient distractors (large multi-colored blocks) are placed randomly to draw attention away.
    """

    def get_output_grid(alignment_type):
        if alignment_type == "row":
            # Hollow Square
            return [
                [5, 5, 5],
                [5, 0, 5],
                [5, 5, 5]
            ]
        elif alignment_type == "col":
            # Plus Sign
            return [
                [0, 5, 0],
                [5, 5, 5],
                [0, 5, 0]
            ]
        else: # "neither"
            # X Shape
            return [
                [5, 0, 5],
                [0, 5, 0],
                [5, 0, 5]
            ]

    def create_input_grid(p1, p2, seed):
        random.seed(seed)
        grid_size = 12
        grid = [[0 for _ in range(grid_size)] for _ in range(grid_size)]
        
        # 1. Place the subtle causal signal
        grid[p1[0]][p1[1]] = 5
        grid[p2[0]][p2[1]] = 5
        
        # 2. Place salient distractors
        # We use colors 1, 2, 3, 4, 6, 7, 8 (avoid 0 and 5)
        distractor_colors = [1, 2, 3, 4, 6, 7, 8]
        
        for _ in range(4): # 4 large blocks
            color = random.choice(distractor_colors)
            w = random.randint(3, 5)
            h = random.randint(3, 5)
            r = random.randint(0, grid_size - h)
            c = random.randint(0, grid_size - w)
            
            # Draw block if it doesn't overwrite the signal
            for i in range(r, r + h):
                for j in range(c, c + w):
                    if (i, j) != p1 and (i, j) != p2:
                        grid[i][j] = color
                        
        return grid

    # Define signal positions for 3 train and 1 test cases
    # Train 0: Row Alignment
    p0_1, p0_2 = (2, 3), (2, 9)
    # Train 1: Column Alignment
    p1_1, p1_2 = (1, 5), (10, 5)
    # Train 2: Neither Alignment (Diagonal)
    p2_1, p2_2 = (3, 2), (8, 7)
    # Test: Column Alignment (different positions/distractors)
    pt_1, pt_2 = (2, 10), (8, 10)

    train_data = [
        {
            "input": create_input_grid(p0_1, p0_2, seed=101),
            "output": get_output_grid("row")
        },
        {
            "input": create_input_grid(p1_1, p1_2, seed=202),
            "output": get_output_grid("col")
        },
        {
            "input": create_input_grid(p2_1, p2_2, seed=303),
            "output": get_output_grid("neither")
        }
    ]

    test_input = create_input_grid(pt_1, pt_2, seed=404)
    test_output = get_output_grid("col")

    task = {
        "task_id": task_id,
        "skill": "Causal Disentanglement",
        "philosophical_motivation": (
            "This task probes the core of causal reasoning: the ability to distinguish between spurious correlation "
            "and causal mechanism. In complex environments, salient features (large, colorful, structured) often "
            "demand attention but may be irrelevant 'noise' (distractors). A truly agentic AI must exercise "
            "executive inhibition to suppress the impulse to process high-entropy, salient distractors and instead "
            "isolate subtle, low-entropy invariants that actually govern the system's transition function. "
            "This mimics real-world scientific discovery where the causal 'signal' is often hidden behind "
            "overwhelmingly obvious but irrelevant environmental data."
        ),
        "epistemic_chain_of_custody": (
            "1. Structural Invariant: The distractors (large blocks) are generated using a random seed and their "
            "geometric properties (area, color, position) are mathematically independent of the causal pixels (color 5). "
            "2. Mutual Information: Because the output only changes when the relative orientation of color-5 pixels "
            "changes, and the distractors change significantly across training examples without altering the "
            "output logic, there is zero mutual information between the distractor features and the output grid. "
            "3. Necessity of Inhibition: Any pattern-matching algorithm focused on the largest objects or most frequent "
            "colors will fail, as those objects are randomized. The solver MUST identify the specific, rare color "
            "(color 5) and analyze its spatial relationship (alignment) to determine which 3x3 kernel to produce."
        ),
        "train": train_data,
        "test": [{"input": test_input}],
        "golden": {"expected_test_outputs": [test_output]}
    }
    return task

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python script.py <output_file.json>")
        sys.exit(1)
    
    task_json = generate_task("causal_disentanglement_alignment_01")
    with open(sys.argv[1], 'w') as f:
        json.dump(task_json, f, indent=2)