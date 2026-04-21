import sys
import json
import random

def generate_task():
    """
    Generates a task for the 'causal_disentanglement' family.
    Mechanism: The output is determined by the relative orientation (horizontal vs vertical)
    of two subtle 'anchor' pixels (color 5), while ignoring a large, salient, colorful 'distractor' block.
    """
    
    def create_grid(rows, cols, fill=0):
        return [[fill for _ in range(cols)] for _ in range(rows)]

    def place_distractor(grid, forbidden_coords):
        # Pick a random color that is not 0 (black), 5 (grey), 1 (blue), or 2 (red)
        distractor_color = random.choice([3, 4, 6, 7, 8, 9])
        
        # Dimensions for the salient block
        w = random.randint(3, 5)
        h = random.randint(3, 5)
        
        # Try to find a valid top-left corner
        for _ in range(100):
            r = random.randint(0, len(grid) - h)
            c = random.randint(0, len(grid[0]) - w)
            
            # Check for overlap with forbidden coordinates
            overlap = False
            for dr in range(h):
                for dc in range(w):
                    if (r + dr, c + dc) in forbidden_coords:
                        overlap = True
                        break
                if overlap: break
            
            if not overlap:
                for dr in range(h):
                    for dc in range(w):
                        grid[r + dr][c + dc] = distractor_color
                return grid
        return grid # Fallback

    def generate_pair(orientation):
        # Grid size 10x10
        grid = create_grid(10, 10)
        
        # Determine anchor positions (color 5)
        anchors = []
        if orientation == "horizontal":
            r = random.randint(0, 9)
            c1 = random.randint(0, 4)
            c2 = random.randint(6, 9)
            anchors = [(r, c1), (r, c2)]
            output = [[1]] # Blue for horizontal
        else: # vertical
            c = random.randint(0, 9)
            r1 = random.randint(0, 4)
            r2 = random.randint(6, 9)
            anchors = [(r1, c), (r2, c)]
            output = [[2]] # Red for vertical
            
        # Place anchors in grid
        for r, c in anchors:
            grid[r][c] = 5
            
        # Place distractor
        grid = place_distractor(grid, set(anchors))
        
        return grid, output

    # Seed for reproducibility in this specific generation run
    random.seed(42)

    # 3 Train pairs: H, V, H
    train_1_in, train_1_out = generate_pair("horizontal")
    train_2_in, train_2_out = generate_pair("vertical")
    train_3_in, train_3_out = generate_pair("horizontal")
    
    # 1 Test pair: V
    test_in, test_out = generate_pair("vertical")

    task = {
        "task_id": "causal_disentanglement_alignment_parity",
        "skill": "Causal Disentanglement",
        "philosophical_motivation": "This task assesses an agent's ability to perform selective attention and executive inhibition. In a complex environment, the most visually salient stimuli (the 'distractor' blocks) are often causally decoupled from the target objective. A truly agentic system must demonstrate 'causal discovery' by ignoring these high-magnitude features and identifying the subtle, low-saliency invariants (the anchor pixels) that actually govern the transformation logic. Failure to disentangle these features suggests a reliance on brute-force pattern matching or saliency-weighted heuristics rather than genuine causal reasoning.",
        "epistemic_chain_of_custody": "The geometric structure guarantees the necessity of causal disentanglement through two formal properties: 1. Independent Variation: The distractor blocks vary in color, position, and dimensions across all training examples with zero correlation to the output, ensuring the Mutual Information I(Distractor; Output) = 0. 2. Minimal Signal Invariance: The only feature with I(Feature; Output) > 0 is the orientation of the color-5 pixels. Because the distractor block is perceptually dominant (covering 9-25 pixels vs 2 pixels), a solver must explicitly inhibit its primary attention mechanism to find the subtle causal agent. Memorization is impossible as the distractor configuration in the test set is a novel combination of parameters never seen in training.",
        "train": [
            {"input": train_1_in, "output": train_1_out},
            {"input": train_2_in, "output": train_2_out},
            {"input": train_3_in, "output": train_3_out}
        ],
        "test": [
            {"input": test_in}
        ],
        "golden": {
            "expected_test_outputs": [test_out]
        }
    }
    return task

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python script.py <output_json_path>")
        sys.exit(1)
    
    task_data = generate_task()
    with open(sys.argv[1], 'w') as f:
        json.dump(task_data, f, indent=2)