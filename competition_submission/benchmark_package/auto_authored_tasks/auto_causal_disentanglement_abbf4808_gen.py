import sys
import json
import random

def generate_task():
    """
    Generates a task for the 'causal_disentanglement' family.
    
    The rule:
    1. Identify the only two pixels of color 1 (Blue) in the input grid.
    2. Calculate the Manhattan distance between these two pixels: d = |r1 - r2| + |c1 - c2|.
    3. If the distance 'd' is even, the output is a 2x2 grid of color 2 (Red).
    4. If the distance 'd' is odd, the output is a 2x2 grid of color 3 (Green).
    
    Distractors:
    - The input grid contains several large (2x2 to 4x4) blocks of random colors (4-9).
    - These distractors are salient and occupy much of the grid, but they have zero 
      mutual information with the output.
    - The '1' pixels are structurally subtle (single pixels).
    """
    
    task_id = "causal_disentanglement_parity_anchor"
    
    def create_example(parity_target, seed):
        random.seed(seed)
        grid_size = 10
        grid = [[0 for _ in range(grid_size)] for _ in range(grid_size)]
        
        # 1. Place distractors (Salient but irrelevant)
        # Colors 4-9 are used for distractors.
        num_distractors = random.randint(3, 5)
        for _ in range(num_distractors):
            d_color = random.randint(4, 9)
            w = random.randint(2, 4)
            h = random.randint(2, 4)
            r_start = random.randint(0, grid_size - h)
            c_start = random.randint(0, grid_size - w)
            for r in range(r_start, r_start + h):
                for c in range(c_start, c_start + w):
                    grid[r][c] = d_color
        
        # 2. Place causal signals (Subtle pixels of color 1)
        # We need to find two positions (r1, c1) and (r2, c2) such that 
        # (|r1-r2| + |c1-c2|) % 2 == parity_target.
        placed = False
        while not placed:
            r1, c1 = random.randint(0, grid_size - 1), random.randint(0, grid_size - 1)
            r2, c2 = random.randint(0, grid_size - 1), random.randint(0, grid_size - 1)
            if (r1, c1) == (r2, c2):
                continue
            
            dist = abs(r1 - r2) + abs(c1 - c2)
            if dist % 2 == parity_target:
                grid[r1][c1] = 1
                grid[r2][c2] = 1
                placed = True
        
        # 3. Create output
        # Even (0) -> 2x2 Red (2)
        # Odd (1) -> 2x2 Green (3)
        out_color = 2 if parity_target == 0 else 3
        output = [[out_color, out_color], [out_color, out_color]]
        
        return grid, output

    # Construct Train and Test sets
    # Train 0: Even -> Red
    # Train 1: Odd -> Green
    # Train 2: Even -> Red
    # Test: Odd -> Green
    
    train = []
    # Parity: 0 (Even), 1 (Odd), 0 (Even)
    for i, p in enumerate([0, 1, 0]):
        inp, outp = create_example(p, seed=42 + i)
        train.append({"input": inp, "output": outp})
        
    test_inp, test_outp = create_example(1, seed=99)
    test = [{"input": test_inp}]
    golden = {"expected_test_outputs": [test_outp]}

    # Philosophical Motivation & Epistemic Chain of Custody
    motivation = (
        "This task evaluates the capacity for Executive Inhibition and Figure/Ground Segregation. "
        "In complex environments, salient features (like large colorful blocks) often act as 'supernormal stimuli' "
        "that hijack attention but contain no causal utility. An AGI must demonstrate 'causal disentanglement' "
        "by suppressing the impulse to model the salient distractors and instead identifying the subtle, "
        "low-magnitude signals (single pixels) that actually govern the transformation logic. "
        "The ability to ignore 'big' noise in favor of 'small' truth is a hallmark of advanced reasoning."
    )
    
    custody = (
        "1. Invariance: The distractor generation process (colors 4-9, random shapes/positions) is "
        "statistically independent of the output generation process (parity of color 1 distance). "
        "2. Zero Mutual Information: Knowing the state of the distractors provides zero bits of information "
        "about the output grid, satisfying the Structural Invariant. "
        "3. Saliency Hierarchy: Distractors are 4x-16x larger than the causal markers, ensuring that "
        "naive visual heuristics or CNN-style pooling will prioritize the noise over the signal. "
        "4. Formal Proof: The transformation T(Input) is mathematically defined as f(p1, p2) where p1, p2 are "
        "indices of color 1. For any configuration of distractors D, T(S + D) = T(S), proving the "
        "disentanglement requirement."
    )

    task = {
        "task_id": task_id,
        "skill": "Causal Disentanglement",
        "philosophical_motivation": motivation,
        "epistemic_chain_of_custody": custody,
        "train": train,
        "test": test,
        "golden": golden
    }
    
    return task

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python script.py <output_filename>")
        sys.exit(1)
        
    task_data = generate_task()
    with open(sys.argv[1], 'w') as f:
        json.dump(task_data, f, indent=2)