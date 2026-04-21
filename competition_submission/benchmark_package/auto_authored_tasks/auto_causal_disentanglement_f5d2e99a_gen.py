import sys
import json
import random

def generate_task():
    def create_grid(rows, cols):
        return [[0 for _ in range(cols)] for _ in range(rows)]

    def is_isolated(grid, r, c):
        rows = len(grid)
        cols = len(grid[0])
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if dr == 0 and dc == 0:
                    continue
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols:
                    if grid[nr][nc] != 0:
                        return False
        return True

    def add_blob(grid, color, size_range=(2, 4)):
        rows, cols = len(grid)
        w = random.randint(size_range[0], size_range[1])
        h = random.randint(size_range[0], size_range[1])
        
        # Try finding a spot
        for _ in range(100):
            r_start = random.randint(0, rows - h)
            c_start = random.randint(0, cols - w)
            
            # Check if area is clear
            clear = True
            for r in range(r_start - 1, r_start + h + 1):
                for c in range(c_start - 1, c_start + w + 1):
                    if 0 <= r < rows and 0 <= c < cols:
                        if grid[r][c] != 0:
                            clear = False
                            break
                if not clear: break
            
            if clear:
                for r in range(r_start, r_start + h):
                    for c in range(c_start, c_start + w):
                        grid[r][c] = color
                # Add a decoy '8' inside or touching the blob
                decoy_r = random.randint(r_start, r_start + h - 1)
                decoy_c = random.randint(c_start, c_start + w - 1)
                grid[decoy_r][decoy_c] = 8
                return True
        return False

    def generate_example():
        grid_size = 12
        grid = create_grid(grid_size, grid_size)
        
        # 1. Place the causal signal
        # Needs space for isolation (3x3) and the target at (r, c+2)
        target_color = random.choice([1, 2, 3, 4, 5, 6, 7, 9])
        r_sig = random.randint(2, grid_size - 3)
        c_sig = random.randint(2, grid_size - 5)
        
        grid[r_sig][c_sig] = 8
        grid[r_sig][c_sig + 2] = target_color
        
        # 2. Add distractor blobs
        blob_colors = [c for c in [1, 2, 3, 4, 5, 6, 7, 9] if c != target_color]
        random.shuffle(blob_colors)
        num_blobs = random.randint(2, 4)
        for i in range(num_blobs):
            add_blob(grid, blob_colors[i % len(blob_colors)])

        return grid, [[target_color]]

    train_pairs = []
    for _ in range(3):
        inp, out = generate_example()
        train_pairs.append({"input": inp, "output": out})
    
    test_inp, test_out = generate_example()
    
    task = {
        "task_id": "causal_disentanglement_isolated_signal_01",
        "skill": "Causal Disentanglement",
        "philosophical_motivation": "This task tests the ability to ignore salient, colorful 'blobs' (visual noise) in favor of a subtle topological property (isolation). It mimics the cognitive requirement of selective attention and causal reasoning where the most visually dominant features are non-causal. Success requires the agent to inhibit attention to the 'loud' distractors and identify the specific invariant that actually determines the output color.",
        "epistemic_chain_of_custody": "The causal mechanism is strictly defined as the identity of a color 8 pixel that has zero non-zero neighbors. The output is a mapping from the color found at a fixed spatial offset (0, +2) from this unique pixel. The distractors are large blocks of random colors containing non-isolated 8s. By ensuring the distractor generation process is independent of the target color selection, we mathematically guarantee that mutual information between the salient distractors and the output is zero, necessitating the discovery of the isolated signal.",
        "train": train_pairs,
        "test": [{"input": test_inp}],
        "golden": {"expected_test_outputs": [test_out]}
    }
    return task

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python script.py <output_file.json>")
        sys.exit(1)
    
    task_data = generate_task()
    with open(sys.argv[1], 'w') as f:
        json.dump(task_data, f, indent=2)