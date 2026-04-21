import sys
import json
import random

def generate_task():
    def get_sign(x):
        return (x > 0) - (x < 0)

    def create_example():
        # Grid size
        h, w = random.randint(12, 15), random.randint(12, 15)
        grid = [[0 for _ in range(w)] for _ in range(h)]
        
        # 1. Place distractors (Large colorful blocks)
        # These are noise and vary across examples.
        for _ in range(random.randint(3, 5)):
            color = random.randint(2, 9)
            bh = random.randint(3, 5)
            bw = random.randint(3, 5)
            br = random.randint(0, h - bh)
            bc = random.randint(0, w - bw)
            for r in range(br, br + bh):
                for c in range(bc, bc + bw):
                    grid[r][c] = color

        # 2. Place Causal Sentinels (Two blue pixels)
        # We must find empty spots (color 0) or overwrite distractors.
        # We'll just overwrite to ensure they exist.
        p1_r, p1_c = random.randint(0, h-1), random.randint(0, w-1)
        p2_r, p2_c = random.randint(0, h-1), random.randint(0, w-1)
        # Ensure they are not the same pixel
        while p1_r == p2_r and p1_c == p2_c:
            p2_r, p2_c = random.randint(0, h-1), random.randint(0, w-1)
        
        grid[p1_r][p1_c] = 1
        grid[p2_r][p2_c] = 1

        # 3. Calculate Output (3x3 Compass)
        # Find p1 and p2 again to mimic solver logic (top-left first)
        points = []
        for r in range(h):
            for c in range(w):
                if grid[r][c] == 1:
                    points.append((r, c))
        
        # If by luck they were on same row/col we might have < 2 if overwriting
        # but the logic above ensures 2 distinct coordinates.
        # Ensure we have exactly 2.
        p1 = points[0]
        p2 = points[1]
        
        dr = p2[0] - p1[0]
        dc = p2[1] - p1[1]
        
        out_grid = [[0 for _ in range(3)] for _ in range(3)]
        out_grid[1][1] = 1
        out_grid[1 + get_sign(dr)][1 + get_sign(dc)] = 1
        
        return grid, out_grid

    train_pairs = []
    for _ in range(3):
        inp, out = create_example()
        train_pairs.append({"input": inp, "output": out})
    
    test_inp, test_out = create_example()
    
    task = {
        "task_id": "causal_disentanglement_subtle_compass_01",
        "skill": "Causal Disentanglement",
        "philosophical_motivation": "This task tests the ability of an agent to disentangle causal signals from high-salience noise. The large, colorful blocks serve as 'perceptual traps' that draw attention but contain zero information relative to the goal. The agent must inhibit the impulse to process these blocks and instead isolate the two-pixel sentinel system that governs the output structure.",
        "epistemic_chain_of_custody": "The output is a 3x3 grid, which is significantly smaller than the input, implying a relational summary. The distractors change in color, shape, and count across all training sets while the output logic remains invariant to them. Mathematically, the output is a function f(P) where P is the set of coordinates of color 1. The distractors D are such that for any D', f(P, D) = f(P, D'), proving D is non-causal. A solver can only reach the correct 3x3 mapping by identifying and calculating the relative vector of the sparse Blue pixels.",
        "train": train_pairs,
        "test": [{"input": test_inp}],
        "golden": {"expected_test_outputs": [test_out]}
    }
    return task

if __name__ == '__main__':
    if len(sys.argv) > 1:
        task_data = generate_task()
        with open(sys.argv[1], 'w') as f:
            json.dump(task_data, f)