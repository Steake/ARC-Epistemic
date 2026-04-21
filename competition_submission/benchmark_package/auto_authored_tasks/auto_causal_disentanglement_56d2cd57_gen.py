import sys
import json
import random

def generate_task(task_id):
    """
    Generates a task for the 'causal_disentanglement' family.
    Rule: The output is a 1x1 grid. The color of the output is determined by the 
    Manhattan distance between two lone pixels of color 9 (maroon).
    If distance is even, output is color 1 (blue).
    If distance is odd, output is color 2 (red).
    Salient distractors (large rectangles of various colors 3-8) are placed 
    independently and provide no information.
    """
    
    def create_example(distance_parity, seed):
        random.seed(seed)
        grid_size = 12
        grid = [[0 for _ in range(grid_size)] for _ in range(grid_size)]
        
        # 1. Place distractors (large colorful rectangles)
        # We vary number, color, and size to ensure zero mutual information.
        num_distractors = random.randint(2, 4)
        distractor_colors = list(range(3, 9))
        random.shuffle(distractor_colors)
        
        occupied = set()
        
        for i in range(num_distractors):
            color = distractor_colors[i]
            w, h = random.randint(3, 5), random.randint(3, 5)
            r, c = random.randint(0, grid_size - h), random.randint(0, grid_size - w)
            
            for dr in range(h):
                for dc in range(w):
                    grid[r + dr][c + dc] = color
                    occupied.add((r + dr, c + dc))
                    
        # 2. Place causal features (two pixels of color 9)
        # Find empty spots
        empty_spots = [(r, c) for r in range(grid_size) for c in range(grid_size) if (r, c) not in occupied]
        random.shuffle(empty_spots)
        
        # Pick two spots that satisfy the distance parity
        p1 = empty_spots.pop()
        p2 = None
        for spot in empty_spots:
            dist = abs(p1[0] - spot[0]) + abs(p1[1] - spot[1])
            if dist % 2 == distance_parity:
                p2 = spot
                break
        
        # In the very unlikely case no spot is found, retry (though with 12x12 and few rectangles it's nearly impossible)
        if p2 is None:
            return create_example(distance_parity, seed + 1)
            
        grid[p1[0]][p1[1]] = 9
        grid[p2[0]][p2[1]] = 9
        
        output_color = 1 if distance_parity == 0 else 2
        return grid, [[output_color]]

    # Generate 3 training examples
    # Train 1: Even (Blue)
    # Train 2: Odd (Red)
    # Train 3: Even (Blue)
    train_data = []
    train_configs = [0, 1, 0]
    for i, parity in enumerate(train_configs):
        inp, outp = create_example(parity, seed=i + 100)
        train_data.append({"input": inp, "output": outp})
        
    # Generate 1 test example: Odd (Red)
    test_input, test_output = create_example(1, seed=999)
    
    task = {
        "task_id": task_id,
        "skill": "Causal Disentanglement",
        "philosophical_motivation": (
            "This task probes the cognitive ability of 'Executive Inhibition' and 'Selective Attention' within a causal "
            "framework. In human intelligence, the 'Cocktail Party Problem' describes the need to isolate a signal "
            "from overwhelming noise. Here, the 'noise' consists of high-entropy, perceptually salient objects "
            "(large colorful rectangles) that naturally draw the eye and provoke search for patterns (e.g., color "
            "frequency, shape area). However, the underlying causal law is governed by 'structurally subtle' "
            "elements—lone pixels whose spatial relationship is the sole determinant of the output. To solve this, "
            "an agent must inhibit the instinct to model the salient distractors and instead perform a "
            "disentangled search for invariant features that maintain zero mutual information with the distractors "
            "while perfectly predicting the output."
        ),
        "epistemic_chain_of_custody": (
            "1. Feature Isolation: The solver must first realize that the large colorful rectangles vary randomly in "
            "color, size, and position across examples, yet do not consistently predict the output color (which is "
            "restricted to 1 and 2). 2. Subtlety Detection: The solver must identify the color-9 pixels as the only "
            "elements present in all inputs that are not part of large blocks. 3. Causal Hypothesis: The solver "
            "must hypothesize a relationship between these pixels. Possible hypotheses (count, location, color) "
            "are narrowed down to spatial distance. 4. Parity Mapping: By comparing the training pairs, the solver "
            "observes that a Manhattan distance of 2 (even) maps to color 1, while a distance of 5 (odd) maps to "
            "color 2. 5. Verification: The third training example (even distance) confirms the parity rule. "
            "6. Execution: The solver applies this distance-parity-color mapping to the test input, ignoring the "
            "irrelevant large shapes."
        ),
        "train": train_data,
        "test": [{"input": test_input}],
        "golden": {"expected_test_outputs": [test_output]}
    }
    return task

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python script.py <output_filename>")
        sys.exit(1)
    
    task_result = generate_task("cd_parity_manhattan_99")
    with open(sys.argv[1], 'w') as f:
        json.dump(task_result, f, indent=2)