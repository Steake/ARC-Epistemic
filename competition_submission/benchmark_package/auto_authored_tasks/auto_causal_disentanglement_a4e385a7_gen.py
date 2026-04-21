import sys
import json

def generate_task():
    """
    Generates a task for the 'causal_disentanglement' mechanism family.
    Rule:
    1. Identify the only two pixels in the input grid that share color 8 (Azure).
       These are the 'Sentinels'.
    2. Ignore all other salient features (large blocks of colors 1-7).
    3. The output is a minimal bounding box grid of the two Sentinels.
    4. The dimensions of the output grid are (dr + 1) x (dc + 1), where dr is the row
       distance and dc is the column distance between the Sentinels.
    5. The output grid is 0 (black) everywhere except at the relative positions
       of the two Sentinels, where the color is 8.
    """

    def create_example(s1, s2, distractors, grid_size=(10, 10)):
        # Initialize grid with 0 (black)
        input_grid = [[0 for _ in range(grid_size[1])] for _ in range(grid_size[0])]
        
        # Place salient distractors (blocks/L-shapes)
        for d in distractors:
            dtype = d.get('type', 'rect')
            r, c = d['pos']
            h, w = d['size']
            color = d['color']
            if dtype == 'rect':
                for i in range(r, min(r + h, grid_size[0])):
                    for j in range(c, min(c + w, grid_size[1])):
                        input_grid[i][j] = color
            elif dtype == 'l-shape':
                # Vertical bar
                for i in range(r, min(r + h, grid_size[0])):
                    input_grid[i][c] = color
                # Horizontal bar
                for j in range(c, min(c + w, grid_size[1])):
                    input_grid[r + h - 1][j] = color

        # Place the subtle causal Sentinels (Color 8)
        # Note: They overwrite distractors to ensure they are always present and identifiable
        input_grid[s1[0]][s1[1]] = 8
        input_grid[s2[0]][s2[1]] = 8

        # Compute output: The relative bounding box
        r_min, r_max = min(s1[0], s2[0]), max(s1[0], s2[0])
        c_min, c_max = min(s1[1], s2[1]), max(s1[1], s2[1])
        
        out_h = r_max - r_min + 1
        out_w = c_max - c_min + 1
        output_grid = [[0 for _ in range(out_w)] for _ in range(out_h)]
        
        # Place sentinels in their relative positions in the output grid
        output_grid[s1[0] - r_min][s1[1] - c_min] = 8
        output_grid[s2[0] - r_min][s2[1] - c_min] = 8
        
        return input_grid, output_grid

    # Task Data construction
    # We use 3 Training pairs and 1 Test pair.
    # Distractors vary wildly in color, position, and shape to minimize mutual information.
    
    train = []
    
    # Train 1: Sentinels at (2,2) and (4,5). Output 3x4.
    # Distractor: Large red block in bottom right.
    input_1, output_1 = create_example(
        s1=(2, 2), s2=(4, 5),
        distractors=[{'pos': (6, 6), 'size': (3, 3), 'color': 2, 'type': 'rect'}],
        grid_size=(10, 10)
    )
    train.append({"input": input_1, "output": output_1})

    # Train 2: Sentinels at (1,7) and (5,7). Output 5x1 (Vertical).
    # Distractor: Large green L-shape and a yellow block.
    input_2, output_2 = create_example(
        s1=(1, 7), s2=(5, 7),
        distractors=[
            {'pos': (0, 0), 'size': (4, 4), 'color': 3, 'type': 'l-shape'},
            {'pos': (7, 1), 'size': (2, 5), 'color': 4, 'type': 'rect'}
        ],
        grid_size=(10, 10)
    )
    train.append({"input": input_2, "output": output_2})

    # Train 3: Sentinels at (8,1) and (7,3). Output 2x3.
    # Distractor: Massive blue block covering the center.
    input_3, output_3 = create_example(
        s1=(8, 1), s2=(7, 3),
        distractors=[{'pos': (2, 2), 'size': (5, 5), 'color': 1, 'type': 'rect'}],
        grid_size=(10, 10)
    )
    train.append({"input": input_3, "output": output_3})

    # Test Case: Sentinels at (2,1) and (4,4). Output 3x4.
    # Distractor: Completely different layout (Multiple small magenta and orange blocks).
    test_input, test_output = create_example(
        s1=(2, 1), s2=(4, 4),
        distractors=[
            {'pos': (0, 6), 'size': (2, 2), 'color': 6, 'type': 'rect'},
            {'pos': (7, 7), 'size': (3, 3), 'color': 7, 'type': 'rect'},
            {'pos': (1, 1), 'size': (1, 1), 'color': 5, 'type': 'rect'} # Distractor color 5
        ],
        grid_size=(11, 11)
    )

    task = {
        "task_id": "causal_disentanglement_sentinel_rect",
        "skill": "Causal Disentanglement",
        "philosophical_motivation": (
            "This task evaluates the ability of an agent to perform selective attention and executive inhibition. "
            "In natural environments, causal signals are often structurally subtle (e.g., a small spark) while "
            "irrelevant distractors are perceptually salient (e.g., a large bright cloud). A truly agentic "
            "intelligence must suppress the 'bottom-up' saliency of large colorful shapes to identify the "
            "underlying 'top-down' causal mechanism: the relative spatial relationship between rare, "
            "inconspicuous markers (the Sentinels). This mimics the cognitive shift from 'reactive' "
            "pattern matching to 'deliberative' causal discovery."
        ),
        "epistemic_chain_of_custody": (
            "The geometric structure of the task guarantees that the salient distractor blocks (colors 1-7) "
            "possess zero mutual information with the output grid. Specifically, the distractor generating "
            "process (parameters: position, color, shape-type) is sampled independently of the sentinel "
            "placement process. Because the distractor properties vary across all training examples while the "
            "Sentinel-to-Output mapping remains invariant, any model relying on the distractors (e.g., a "
            "standard CNN biased towards large features) will necessarily fail the test set. The only "
            "mathematically consistent solution requires identifying the color-8 pixels as the sole causal "
            "drivers of both the output's dimensions and its internal content."
        ),
        "train": train,
        "test": [{"input": test_input}],
        "golden": {"expected_test_outputs": [test_output]}
    }
    return task

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python script.py <output_json_path>")
        sys.exit(1)
    
    task_data = generate_task()
    with open(sys.argv[1], 'w') as f:
        json.dump(task_data, f, indent=2)