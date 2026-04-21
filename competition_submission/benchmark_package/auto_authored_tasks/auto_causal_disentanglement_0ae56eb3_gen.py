import sys
import json

def generate_task():
    """
    Generates a task for 'Causal Disentanglement' focusing on subtle parity
    between two pixels while ignoring large salient distractors.
    """
    
    def get_cross():
        return [
            [0, 1, 0],
            [1, 1, 1],
            [0, 1, 0]
        ]

    def get_square():
        return [
            [2, 2, 2],
            [2, 0, 2],
            [2, 2, 2]
        ]

    def create_grid(size=10):
        return [[0 for _ in range(size)] for _ in range(size)]

    def add_distractor(grid, color, type_id):
        size = len(grid)
        if type_id == 0: # Large Block
            start_r, start_c = (size // 2, size // 4)
            for r in range(start_r, start_r + 3):
                for c in range(start_c, start_c + 4):
                    if 0 <= r < size and 0 <= c < size:
                        grid[r][c] = color
        elif type_id == 1: # Scattered dots
            for i in range(5):
                r, c = (i * 2, (i * 3) % size)
                grid[r][c] = color
        elif type_id == 2: # L-Shape
            for i in range(4):
                grid[7][i+2] = color
                grid[6][2] = color

    def place_causal_pixels(grid, p1, p2):
        grid[p1[0]][p1[1]] = 1
        grid[p2[0]][p2[1]] = 1

    # Train 1: Distance 4 (Even) -> Cross
    # (1,1) to (3,3) = |1-3| + |1-3| = 4
    g1 = create_grid()
    add_distractor(g1, 5, 0)
    place_causal_pixels(g1, (1, 1), (3, 3))
    
    # Train 2: Distance 1 (Odd) -> Square
    # (0,0) to (0,1) = 1
    g2 = create_grid()
    add_distractor(g2, 6, 1)
    place_causal_pixels(g2, (0, 0), (0, 1))

    # Train 3: Distance 2 (Even) -> Cross
    # (8,8) to (9,9) = 2
    g3 = create_grid()
    add_distractor(g3, 5, 2)
    place_causal_pixels(g3, (8, 8), (9, 9))

    # Test 1: Distance 3 (Odd) -> Square
    # (5,5) to (5,8) = 3
    gt = create_grid()
    # Very salient distractor
    for r in range(3):
        for c in range(8):
            gt[r+1][c+1] = 6
    place_causal_pixels(gt, (5, 5), (5, 8))

    task = {
        "task_id": "causal_disentanglement_parity_inhibition",
        "skill": "Causal Disentanglement",
        "philosophical_motivation": "This task measures the system's ability to perform executive inhibition. The agent must ignore salient, high-entropy distractors (large colorful shapes) that have zero mutual information with the target, and instead focus on subtle relational features (Manhattan distance between two specific pixels). This distinguishes causal reasoning from heuristic pattern matching.",
        "epistemic_chain_of_custody": "The distractors are generated independently of the causal logic. In Train 1 and 3, even distances produce the same Cross pattern despite totally different distractor shapes (Block vs L-shape). In Train 2 and the Test, odd distances produce the Square pattern. The agent cannot solve the Test case without identifying that only the color-1 pixels are relevant, calculating their distance parity, and mapping that parity bit to the correct 3x3 template.",
        "train": [
            {"input": g1, "output": get_cross()},
            {"input": g2, "output": get_square()},
            {"input": g3, "output": get_cross()}
        ],
        "test": [
            {"input": gt}
        ],
        "golden": {
            "expected_test_outputs": [get_square()]
        }
    }
    return task

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python script.py <output_file>")
        sys.exit(1)
        
    task_data = generate_task()
    with open(sys.argv[1], 'w') as f:
        json.dump(task_data, f, indent=2)