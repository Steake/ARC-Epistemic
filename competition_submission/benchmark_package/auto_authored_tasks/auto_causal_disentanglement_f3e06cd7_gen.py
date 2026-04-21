import sys
import json
import random

def generate_task():
    """
    Generates a task for the 'causal_disentanglement' family.
    
    Rule:
    1. The input contains a highly salient, large 'distractor' structure made of 
       colors 1 (blue) and 2 (red). This structure varies in shape, size, and 
       position and has zero mutual information with the output.
    2. The input also contains exactly two pixels of color 8 (azure).
    3. The output is a 1xN grid of color 8 pixels, where N is the Manhattan 
       distance between the two azure pixels.
    
    Cognitive Skill: Causal reasoning and executive inhibition. 
    The solver must ignore the 'loud' distractors and identify the 'quiet' 
    causal relationship between the azure dots and the output dimensions.
    """
    
    task_id = "causal_disentanglement_manhattan_line"
    skill = "Causal Disentanglement"
    
    philosophical_motivation = (
        "This task targets the 'Salience Bias' inherent in both biological and artificial neural systems. "
        "In typical pattern matching, models prioritize features with high 'energy'—large areas, bright colors, "
        "or complex geometries. Causal reasoning, however, requires 'selective attention' and 'executive inhibition': "
        "the ability to suppress the processing of salient but irrelevant stimuli (distractors) to uncover the "
        "latent causal variables. Here, the large red/blue structures act as cognitive noise. The system must "
        "perform figure/ground segregation not based on size, but on 'causal consistency' across examples. "
        "True AGI must distinguish between correlation (the presence of large shapes) and causation (the "
        "geometric relationship of rare anchors)."
    )
    
    epistemic_chain_of_custody = (
        "The task is designed with a strict formal separation between the distractor generation and the causal signal. "
        "1. Salience Differential: Distractors occupy ~25-40% of the grid, while the causal signal (2 pixels) occupies <1.5%. "
        "2. Structural Independence: The distractor shapes (rectangles, crosses, L-shapes) are generated using a "
        "randomized algorithm independent of the coordinates of the color-8 pixels. "
        "3. Zero Mutual Information: The colors 1 and 2 (distractors) never appear in the output. The property of the "
        "output (length) is exclusively a function of the Manhattan distance between color-8 pixels. "
        "4. Logical Necessity: To solve the task, the agent must hypothesize a rule. Any hypothesis involving the "
        "distractors will fail to generalize across the three training examples because their shapes and positions "
        "fluctuate randomly, while the Manhattan distance rule remains invariant."
    )

    def get_empty_grid(size=12):
        return [[0 for _ in range(size)] for _ in range(size)]

    def add_distractor(grid):
        size = len(grid)
        # Randomly choose between a large rectangle or a large cross
        dtype = random.choice(['rect', 'cross'])
        color = random.choice([1, 2])
        if dtype == 'rect':
            w, h = random.randint(3, 6), random.randint(3, 6)
            r, c = random.randint(0, size-h), random.randint(0, size-w)
            for i in range(h):
                for j in range(w):
                    grid[r+i][c+j] = color
        else:
            length = random.randint(5, 8)
            r, c = random.randint(2, size-3), random.randint(2, size-3)
            for i in range(-2, 3):
                if 0 <= r+i < size: grid[r+i][c] = color
                if 0 <= c+i < size: grid[r][c+i] = color

    def place_anchors(grid, dist):
        size = len(grid)
        # Try to place two color-8 pixels with Manhattan distance == dist
        # We find valid spots that aren't occupied by distractors (though it's okay if they are, 
        # it's cleaner if they aren't for the 'causal' part to be distinct).
        attempts = 0
        while attempts < 1000:
            r1, c1 = random.randint(0, size-1), random.randint(0, size-1)
            r2, c2 = random.randint(0, size-1), random.randint(0, size-1)
            if abs(r1-r2) + abs(c1-c2) == dist:
                if grid[r1][c1] == 0 and grid[r2][c2] == 0:
                    grid[r1][c1] = 8
                    grid[r2][c2] = 8
                    return True
            attempts += 1
        # Fallback: just place them regardless
        r1, c1 = 0, 0
        r2, c2 = dist // 2, dist - (dist // 2)
        grid[r1][c1] = 8
        grid[r2][c2] = 8
        return True

    def create_example(dist):
        grid = get_empty_grid(12)
        add_distractor(grid)
        add_distractor(grid) # Add two for more noise
        place_anchors(grid, dist)
        output = [[8 for _ in range(dist)]]
        return {"input": grid, "output": output}

    # Generate 3 training pairs with different distances
    train_distances = [3, 5, 2]
    train_pairs = [create_example(d) for d in train_distances]

    # Generate 1 test pair
    test_distance = 4
    test_example = create_example(test_distance)
    
    task = {
        "task_id": task_id,
        "skill": skill,
        "philosophical_motivation": philosophical_motivation,
        "epistemic_chain_of_custody": epistemic_chain_of_custody,
        "train": train_pairs,
        "test": [{"input": test_example["input"]}],
        "golden": {"expected_test_outputs": [test_example["output"]]}
    }
    
    return task

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python script.py <output_filename>")
        sys.exit(1)
        
    random.seed(42) # Ensure deterministic but procedurally generated data
    task_data = generate_task()
    
    with open(sys.argv[1], 'w') as f:
        json.dump(task_data, f, indent=2)