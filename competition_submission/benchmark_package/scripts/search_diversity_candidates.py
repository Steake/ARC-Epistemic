from __future__ import annotations

import json
import random
from pathlib import Path

from arc_epistemic.eval.epistemic_redesign import _frozen_task_method_rows
from arc_epistemic.eval.fixtures import FixtureTask
from arc_epistemic.solver.parser import Example, Task, TestCase
from arc_epistemic.solver.transforms import crop_transform, largest_object_transform, translate_to_origin_transform
from arc_epistemic.primitives.objects import extract_objects
from arc_epistemic.primitives.symmetry import flip_horizontal, flip_vertical, rotate180
from arc_epistemic.utils.grid import Grid

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "candidate_diversity_tasks.json"
RNG = random.Random(43)
BACKGROUND = 0


def _grid(rows: list[list[int]]) -> Grid:
    return Grid.from_list(rows)


def _task_payload(task_id: str, train: list[tuple[Grid, Grid]], test_input: Grid, expected: Grid, notes: str) -> dict[str, object]:
    return {
        "task_id": task_id,
        "train": [{"input": x.to_list(), "output": y.to_list()} for x, y in train],
        "test": [{"input": test_input.to_list()}],
        "golden": {
            "expected_test_outputs": [expected.to_list()],
            "ranking_prefix": [],
            "notes": notes,
            "expect_exact": True,
            "failure_tags": [],
        },
    }


def _fixture(task_id: str, train: list[tuple[Grid, Grid]], test_input: Grid, expected: Grid, notes: str) -> FixtureTask:
    task = Task(
        task_id=task_id,
        train=tuple(Example(input=x, output=y) for x, y in train),
        test=(TestCase(input=test_input),),
    )
    return FixtureTask(
        task_id=task_id,
        task=task,
        expected_outputs=(expected,),
        ranking_prefix=tuple(),
        notes=notes,
        expect_exact=True,
        failure_tags=tuple(),
    )


def _cache_differs(a: Grid, b: Grid) -> bool:
    return a.cache_key() != b.cache_key()


def _shape_cells(height: int, width: int, min_cells: int = 2, max_cells: int = 5) -> list[tuple[int, int]]:
    target = RNG.randint(min_cells, min(max_cells, height * width))
    start = (RNG.randrange(height), RNG.randrange(width))
    cells = {start}
    frontier = [start]
    while len(cells) < target and frontier:
        row, col = RNG.choice(frontier)
        moves = [(row - 1, col), (row + 1, col), (row, col - 1), (row, col + 1)]
        RNG.shuffle(moves)
        added = False
        for nr, nc in moves:
            if 0 <= nr < height and 0 <= nc < width and (nr, nc) not in cells:
                cells.add((nr, nc))
                frontier.append((nr, nc))
                added = True
                break
        if not added:
            frontier.remove((row, col))
    return sorted(cells)


def _normalize(cells: list[tuple[int, int]]) -> list[tuple[int, int]]:
    min_row = min(r for r, _ in cells)
    min_col = min(c for _, c in cells)
    return sorted((r - min_row, c - min_col) for r, c in cells)


def _symmetrize(cells: list[tuple[int, int]], height: int, width: int, symmetry: str) -> list[tuple[int, int]]:
    full = set(cells)
    for row, col in list(full):
        if symmetry == "flip_horizontal":
            full.add((row, width - 1 - col))
        elif symmetry == "flip_vertical":
            full.add((height - 1 - row, col))
        elif symmetry == "rotate180":
            full.add((height - 1 - row, width - 1 - col))
        else:
            raise ValueError(symmetry)
    return _normalize(sorted(full))


def _make_patch(symmetry: str | None, force_asymmetric: bool) -> Grid:
    height = RNG.randint(2, 3)
    width = RNG.randint(2, 3)
    base = _shape_cells(height, width)
    cells = _normalize(base)
    if symmetry is not None:
        cells = _symmetrize(cells, height, width, symmetry)
        max_row = max(r for r, _ in cells)
        max_col = max(c for _, c in cells)
        height = max_row + 1
        width = max_col + 1
    if force_asymmetric and symmetry is not None:
        options = [(r, c) for r in range(height) for c in range(width)]
        RNG.shuffle(options)
        for row, col in options:
            candidate = set(cells)
            if (row, col) in candidate:
                candidate.remove((row, col))
            else:
                candidate.add((row, col))
            if not candidate:
                continue
            transformed = {
                "flip_horizontal": {(r, width - 1 - c) for r, c in candidate},
                "flip_vertical": {(height - 1 - r, c) for r, c in candidate},
                "rotate180": {(height - 1 - r, width - 1 - c) for r, c in candidate},
            }[symmetry]
            if candidate != transformed:
                cells = _normalize(sorted(candidate))
                max_row = max(r for r, _ in cells)
                max_col = max(c for _, c in cells)
                height = max_row + 1
                width = max_col + 1
                break
    color = RNG.choice([1, 2, 3, 4, 5, 6, 7, 8, 9])
    data = [[BACKGROUND for _ in range(width)] for _ in range(height)]
    for row, col in cells:
        data[row][col] = color
    if len(cells) >= 3 and RNG.random() < 0.45:
        row, col = RNG.choice(cells)
        data[row][col] = RNG.choice([c for c in [1, 2, 3, 4, 5, 6, 7, 8, 9] if c != color])
    return _grid(data)


def _place_patch(patch: Grid, canvas_size: int = 5) -> Grid:
    data = [[BACKGROUND for _ in range(canvas_size)] for _ in range(canvas_size)]
    top = RNG.randint(0, canvas_size - patch.height)
    left = RNG.randint(0, canvas_size - patch.width)
    for row in range(patch.height):
        for col in range(patch.width):
            data[top + row][left + col] = int(patch.array[row, col])
    return _grid(data)


def _with_distractors(grid: Grid, count: int) -> Grid:
    data = grid.to_list()
    zeros = [(r, c) for r in range(grid.height) for c in range(grid.width) if data[r][c] == BACKGROUND]
    RNG.shuffle(zeros)
    for row, col in zeros[:count]:
        data[row][col] = RNG.choice([1, 2, 3, 4, 5, 6, 7, 8, 9])
    return _grid(data)


def _build_crop_candidate(symmetry: str) -> tuple[str, list[tuple[Grid, Grid]], Grid, Grid, str] | None:
    transform = crop_transform(background=BACKGROUND)
    train: list[tuple[Grid, Grid]] = []
    for _ in range(globals().get("NUM_TRAIN", 2)):
        patch = _make_patch(symmetry=symmetry, force_asymmetric=False)
        grid = _place_patch(patch)
        if RNG.random() < 0.65:
            grid = _with_distractors(grid, RNG.randint(1, 2))
        output = transform(grid)
        train.append((grid, output))
    test_patch = _make_patch(symmetry=symmetry, force_asymmetric=True)
    test_input = _place_patch(test_patch)
    if RNG.random() < 0.5:
        test_input = _with_distractors(test_input, RNG.randint(1, 2))
    expected = transform(test_input)
    if any(not _cache_differs(x, y) for x, y in train):
        return None
    if not _cache_differs(test_input, expected):
        return None
    notes = f"Diversity search candidate: crop_to_content with {symmetry}-ambiguous training and asymmetric test." 
    return ("crop_to_content", train, test_input, expected, notes)


def _build_largest_object_candidate(symmetry: str) -> tuple[str, list[tuple[Grid, Grid]], Grid, Grid, str] | None:
    transform = largest_object_transform(lambda grid: extract_objects(grid, background=BACKGROUND))

    def sample(force_asymmetric: bool) -> Grid:
        patch = _make_patch(symmetry=symmetry, force_asymmetric=force_asymmetric)
        canvas = _place_patch(patch)
        data = canvas.to_list()
        zeros = [(r, c) for r in range(canvas.height) for c in range(canvas.width) if data[r][c] == BACKGROUND]
        RNG.shuffle(zeros)
        # Add one or two distractor singleton objects so crop differs from largest-object more often.
        for row, col in zeros[: RNG.randint(1, 2)]:
            data[row][col] = RNG.choice([c for c in [1, 2, 3, 4, 5, 6, 7, 8, 9] if c != int(patch.array[0, 0])])
        return _grid(data)

    train = []
    for _ in range(2):
        grid = sample(force_asymmetric=False)
        output = transform(grid)
        train.append((grid, output))
    test_input = sample(force_asymmetric=True)
    expected = transform(test_input)
    if any(not _cache_differs(x, y) for x, y in train):
        return None
    if not _cache_differs(test_input, expected):
        return None
    notes = f"Diversity search candidate: largest_object with {symmetry}-ambiguous training and asymmetric test." 
    return ("largest_object", train, test_input, expected, notes)


def _build_translate_candidate(symmetry: str) -> tuple[str, list[tuple[Grid, Grid]], Grid, Grid, str] | None:
    transform = translate_to_origin_transform(background=BACKGROUND)
    train = []
    for _ in range(globals().get("NUM_TRAIN", 2)):
        patch = _make_patch(symmetry=symmetry, force_asymmetric=False)
        grid = _place_patch(patch)
        output = transform(grid)
        train.append((grid, output))
    test_patch = _make_patch(symmetry=symmetry, force_asymmetric=True)
    test_input = _place_patch(test_patch)
    expected = transform(test_input)
    if any(not _cache_differs(x, y) for x, y in train):
        return None
    if not _cache_differs(test_input, expected):
        return None
    notes = f"Diversity search candidate: translate_to_origin with {symmetry}-ambiguous training and asymmetric test." 
    return ("translate_to_origin", train, test_input, expected, notes)


def score_candidate(task_id: str, candidate: tuple[str, list[tuple[Grid, Grid]], Grid, Grid, str]) -> dict[str, object]:
    family, train, test_input, expected, notes = candidate
    fixture = _fixture(task_id, train, test_input, expected, notes)
    rows = _frozen_task_method_rows(fixture)
    payload = _task_payload(task_id, train, test_input, expected, notes)
    return {
        "task_id": task_id,
        "latent_family": family,
        "payload": payload,
        "methods": {
            key: {
                "correct": rows[key]["correct"],
                "selected_hypothesis": rows[key]["selected_hypothesis"],
                "selected_output_fingerprint": rows[key]["selected_output_fingerprint"],
                "multiple_hypotheses_survived": rows[key]["multiple_hypotheses_survived"],
                "multiple_output_classes_survived": rows[key]["multiple_output_classes_survived"],
                "output_margin": rows[key]["output_margin"],
                "output_entropy": rows[key]["output_entropy"],
                "distinct_output_class_count": rows[key]["distinct_output_class_count"],
            }
            for key in ("M0", "M2", "M3", "M4", "R_anchor")
        },
    }


def good(record: dict[str, object]) -> bool:
    methods = record["methods"]
    m2 = methods["M2"]
    m3 = methods["M3"]
    anchor = methods["R_anchor"]
    return (
        m3["correct"]
        and not m2["correct"]
        and m2["selected_output_fingerprint"] != m3["selected_output_fingerprint"]
        and anchor["multiple_hypotheses_survived"]
        and anchor["multiple_output_classes_survived"]
        and anchor["output_margin"] <= 0.20
        and anchor["output_entropy"] > 0.0
    )


def main() -> int:
    generators = []
    for symmetry in ("flip_horizontal", "flip_vertical", "rotate180"):
        generators.append(lambda s=symmetry: _build_crop_candidate(s))
        generators.append(lambda s=symmetry: _build_largest_object_candidate(s))
        generators.append(lambda s=symmetry: _build_translate_candidate(s))
    found: list[dict[str, object]] = []
    attempts = 0
    seen_families: dict[str, int] = {}
    max_per_family = 10
    while attempts < 20000 and len(found) < 24:
        attempts += 1
        candidate = RNG.choice(generators)()
        if candidate is None:
            continue
        family = candidate[0]
        if seen_families.get(family, 0) >= max_per_family:
            continue
        task_id = f"diversity_search_{attempts:05d}"
        record = score_candidate(task_id, candidate)
        if good(record):
            seen_families[family] = seen_families.get(family, 0) + 1
            found.append(record)
            print(
                f"FOUND {task_id} latent={record['latent_family']} "
                f"M2={record['methods']['M2']['selected_hypothesis']} "
                f"M3={record['methods']['M3']['selected_hypothesis']} "
                f"margin={record['methods']['R_anchor']['output_margin']} "
                f"entropy={record['methods']['R_anchor']['output_entropy']}"
            )
        elif attempts % 5000 == 0:
            print(f"  ... attempt {attempts} found={len(found)} families={seen_families}")
    OUT.write_text(json.dumps({"attempts": attempts, "found": found}, indent=2), encoding="utf-8")
    print(f"wrote {OUT} found={len(found)} attempts={attempts} families={seen_families}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
