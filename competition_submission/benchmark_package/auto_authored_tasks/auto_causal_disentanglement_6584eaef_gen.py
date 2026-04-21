import sys
import json
import random

def generate_task():
    """
    Generates a task for the 'causal_disentanglement' family.
    The rule is 'The Offset Cipher': 
    - The input contains exactly two pixels of color 1 (blue).
    - The relative position (offset) of these two pixels determines a 3x3 pattern in the output.
    - The input also contains a large, salient distractor blob of a random color (2-9).
    - The distractor blob varies in shape, size, and color across examples but has no relation to the output.
    """

    def get_output_grid(case_type):
        """Returns a 3x3 grid based on the causal case."""
        if case_type == "horizontal":
            # Cross shape
            return [
                [0, 1, 0],
                [1, 1, 1],
                [0, 1, 0]
            ]
        elif case_type == "vertical":
            # Hollow square
            return [
                [1, 1, 1],
                [1, 0, 1],
                [1, 1, 1]
            ]
        elif case_type == "diagonal":
            # X shape
            return [
                [1, 0, 1],
                [0, 1, 0],
                [1, 0, 1]
            ]
        return [[0]*3 for _ in range(3)]

    def create_input_grid(case_type, distractor_color, size=10):
        grid = [[0 for _ in range(size)] for _ in range(size)]
        
        # 1. Place the Causal Signal (Two Blue Pixels)
        # We pick a random starting position and apply the offset
        r1, c1 = random.randint(1, size-3), random.randint(1, size-3)
        if case_type == "horizontal":
            r2, c2 = r1, c1 + 1
        elif case_type == "vertical":
            r2, c2 = r1 + 1, c1
        elif case_type == "diagonal":
            r2, c2 = r1 + 1, c1 + 1
        
        grid[r1][c1] = 1
        grid[r2][c2] = 1
        
        # 2. Generate Distractor Blob
        # Use a simple random walk/growth to create a salient blob
        blob_size = random.randint(15, 25)
        blob_pixels = []
        
        # Start blob away from the signal
        br, bc = random.randint(0, size-1), random.randint(0, size-1)
        while (br, bc) == (r1, c1) or (br, bc) == (r2, c2):
             br, bc = random.randint(0, size-1), random.randint(0, size-1)
        
        blob_pixels.append((br, bc))
        grid[br][bc] = distractor_color
        
        for _ in range(blob_size):
            curr_r, curr_c = random.choice(blob_pixels)
            for dr, dc in [(0,1), (0,-1), (1,0), (-1,0)]:
                nr, nc = curr_r + dr, curr_c + dc
                if 0 <= nr < size and 0 <= nc < size:
                    if grid[nr][nc] == 0: # Only place on empty
                        grid[nr][nc] = distractor_color
                        blob_pixels.append((nr, nc))
                        break
        return grid

    # Construct the task examples
    # Train 1 & 2 show that different distractors (color/shape) result in the same output if offset is the same.
    # Train 3 shows a different offset results in a different output.
    
    train_data = []
    # Train 0: Horizontal, Red distractor
    train_data.append({
        "input": create_input_grid("horizontal", 2),
        "output": get_output_grid("horizontal")
    })
    # Train 1: Horizontal, Green distractor (demonstrates invariance to distractor)
    train_data.append({
        "input": create_input_grid("horizontal", 3),
        "output": get_output_grid("horizontal")
    })
    # Train 2: Vertical, Yellow distractor
    train_data.append({
        "input": create_input_grid("vertical", 4),
        "output": get_output_grid("vertical")
    })
    
    # Test: Vertical, Magenta distractor
    test_input = create_input_grid("vertical", 5)
    test_output = get_output_grid("vertical")

    task = {
        "task_id": "cd_offset_cipher_2024",
        "skill": "Causal Disentanglement",
        "philosophical_motivation": (
            "This task evaluates the ability of an agent to distinguish between 'salience' and 'causality'. "
            "In natural environments, the most perceptually dominant features (large, bright objects) "
            "are often distractors, while the causal mechanism is governed by subtle, sparse signals. "
            "A system that relies on statistical correlations of surface features will fail here because "
            "the dominant color and shape of the input change randomly. To solve this, the agent must "
            "exercise executive inhibition, suppressing the impulse to process the large blob, "
            "and identify the sparse invariant: the spatial relationship between color-1 pixels."
        ),
        "epistemic_chain_of_custody": (
            "1. The output pattern is determined uniquely by the vector between two color-1 pixels. "
            "2. The distractor blob is generated via a stochastic growth algorithm that does not "
            "take the causal vector as an input, ensuring zero mutual information between the distractor "
            "geometry and the target output. "
            "3. The color of the distractor is varied across every example, preventing the model "
            "from associating a specific color with a specific transformation. "
            "4. The 3x3 output is color-invariant (always color 1), which further decouples the "
            "salient input colors from the output logic. "
            "5. The solver MUST identify the minimal set of causal features and ignore the high-variance "
            "distractor, which is the formal definition of causal disentanglement."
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
    
    # Set seed for reproducibility in generation
    random.seed(42)
    task_json = generate_task()
    
    with open(sys.argv[1], 'w') as f:
        json.dump(task_json, f, indent=2)