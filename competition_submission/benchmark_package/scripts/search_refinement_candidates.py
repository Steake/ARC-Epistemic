from __future__ import annotations

import json
import random
from pathlib import Path

from arc_epistemic.eval.epistemic_redesign import _frozen_task_method_rows
from arc_epistemic.eval.fixtures import FixtureTask
from arc_epistemic.primitives.symmetry import flip_horizontal, flip_vertical, rotate180, rotate270, rotate90
from arc_epistemic.solver.parser import Example, Task, TestCase
from arc_epistemic.solver.transforms import color_map_transform, translate_to_origin_transform, crop_transform
from arc_epistemic.utils.grid import Grid

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "candidate_refinement_tasks.json"
RNG = random.Random(44)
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


def _shape_cells(height: int, width: int, min_cells: int = 3, max_cells: int = 6) -> list[tuple[int, int]]:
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


def _make_patch(force_asymmetric: bool) -> Grid:
    height = RNG.randint(2, 3)
    width = RNG.randint(2, 3)
    cells = _normalize(_shape_cells(height, width))
    if force_asymmetric:
        options = [(r, c) for r in range(height) for c in range(width)]
        RNG.shuffle(options)
        for row, col in options:
            candidate = set(cells)
            if (row, col) in candidate:
                candidate.remove((row, col))
            else:
                candidate.add((row, col))
            if candidate and candidate != {(height - 1 - r, width - 1 - c) for r, c in candidate}:
                cells = _normalize(sorted(candidate))
                break
    color = RNG.choice([1, 2, 3, 4, 5, 6, 7, 8, 9])
    data = [[BACKGROUND for _ in range(width)] for _ in range(height)]
    for row, col in cells:
        data[row][col] = color
    if len(cells) >= 3 and RNG.random() < 0.5:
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


def _crop_to_content(grid: Grid) -> Grid:
    rows = grid.to_list()
    nonzero = [(r, c) for r in range(grid.height) for c in range(grid.width) if rows[r][c] != BACKGROUND]
    if not nonzero:
        return grid
    min_row = min(r for r, _ in nonzero)
    max_row = max(r for r, _ in nonzero)
    min_col = min(c for _, c in nonzero)
    max_col = max(c for _, c in nonzero)
    return _grid([row[min_col : max_col + 1] for row in rows[min_row : max_row + 1]])


# ---------------------------------------------------------------------------
# Composition families
# ---------------------------------------------------------------------------

SYMMETRIES: tuple[tuple[str, callable], ...] = (
    ("rotate90", rotate90),
    ("rotate180", rotate180),
    ("rotate270", rotate270),
    ("flip_horizontal", flip_horizontal),
    ("flip_vertical", flip_vertical),
)


def _build_symmetry_crop_candidate(transform_name: str, transform: callable) -> tuple[str, list[tuple[Grid, Grid]], Grid, Grid, str] | None:
    """symmetry → crop: the original composition family."""
    train: list[tuple[Grid, Grid]] = []
    for _ in range(globals().get("NUM_TRAIN", 2)):
        patch = _make_patch(force_asymmetric=False)
        grid = _place_patch(patch)
        if RNG.random() < 0.7:
            grid = _with_distractors(grid, RNG.randint(1, 2))
        output = _crop_to_content(transform(grid))
        train.append((grid, output))
    test_patch = _make_patch(force_asymmetric=True)
    test_input = _place_patch(test_patch)
    if RNG.random() < 0.7:
        test_input = _with_distractors(test_input, RNG.randint(1, 2))
    expected = _crop_to_content(transform(test_input))
    if any(x.cache_key() == y.cache_key() for x, y in train):
        return None
    if test_input.cache_key() == expected.cache_key():
        return None
    family = f"{transform_name}_crop"
    notes = f"Refinement-composition search candidate: {transform_name} followed by crop_to_content."
    return (family, train, test_input, expected, notes)


def _build_colormap_symmetry_candidate(sym_name: str, sym_fn: callable) -> tuple[str, list[tuple[Grid, Grid]], Grid, Grid, str] | None:
    """color_map → symmetry: remap colors then apply symmetry."""
    domain = [1, 2, 3]
    image = [4, 5, 6]
    RNG.shuffle(image)
    mapping = dict(zip(domain, image, strict=True))
    cmap = color_map_transform(mapping)

    def composed(g: Grid) -> Grid:
        return sym_fn(cmap(g))

    train: list[tuple[Grid, Grid]] = []
    for _ in range(globals().get("NUM_TRAIN", 2)):
        patch = _make_patch(force_asymmetric=False)
        grid = _place_patch(patch, canvas_size=3)
        output = composed(grid)
        train.append((grid, output))
    test_patch = _make_patch(force_asymmetric=True)
    test_input = _place_patch(test_patch, canvas_size=3)
    expected = composed(test_input)
    if any(x.cache_key() == y.cache_key() for x, y in train):
        return None
    if test_input.cache_key() == expected.cache_key():
        return None
    family = f"colormap_{sym_name}"
    notes = f"Refinement-composition search candidate: color_map followed by {sym_name}."
    return (family, train, test_input, expected, notes)


def _build_symmetry_translate_candidate(sym_name: str, sym_fn: callable) -> tuple[str, list[tuple[Grid, Grid]], Grid, Grid, str] | None:
    """symmetry → translate_to_origin: apply symmetry then shift to origin."""
    translate = translate_to_origin_transform(background=BACKGROUND)

    def composed(g: Grid) -> Grid:
        return translate(sym_fn(g))

    train: list[tuple[Grid, Grid]] = []
    for _ in range(globals().get("NUM_TRAIN", 2)):
        patch = _make_patch(force_asymmetric=False)
        grid = _place_patch(patch)
        if RNG.random() < 0.5:
            grid = _with_distractors(grid, RNG.randint(1, 2))
        output = composed(grid)
        train.append((grid, output))
    test_patch = _make_patch(force_asymmetric=True)
    test_input = _place_patch(test_patch)
    if RNG.random() < 0.5:
        test_input = _with_distractors(test_input, RNG.randint(1, 2))
    expected = composed(test_input)
    if any(x.cache_key() == y.cache_key() for x, y in train):
        return None
    if test_input.cache_key() == expected.cache_key():
        return None
    family = f"{sym_name}_translate"
    notes = f"Refinement-composition search candidate: {sym_name} followed by translate_to_origin."
    return (family, train, test_input, expected, notes)


# ---------------------------------------------------------------------------
# Scoring
# ---------------------------------------------------------------------------


def _method_slice(row: dict[str, object]) -> dict[str, object]:
    return {
        "correct": row["correct"],
        "selected_hypothesis": row["selected_hypothesis"],
        "selected_output_fingerprint": row["selected_output_fingerprint"],
        "multiple_hypotheses_survived": row["multiple_hypotheses_survived"],
        "multiple_output_classes_survived": row["multiple_output_classes_survived"],
        "output_margin": row["output_margin"],
        "output_entropy": row["output_entropy"],
        "refinement_triggered": row["refinement_triggered"],
        "refinement_gate": row["refinement_gate"],
        "refined_hypotheses": row["refined_hypotheses"],
    }


def score_candidate(task_id: str, candidate: tuple[str, list[tuple[Grid, Grid]], Grid, Grid, str]) -> dict[str, object]:
    family, train, test_input, expected, notes = candidate
    fixture = _fixture(task_id, train, test_input, expected, notes)
    frozen = _frozen_task_method_rows(fixture)
    payload = _task_payload(task_id, train, test_input, expected, notes)
    return {
        "task_id": task_id,
        "latent_family": family,
        "payload": payload,
        "methods": {key: _method_slice(frozen[key]) for key in ("M0", "M2", "M3", "M4", "R_anchor")},
    }


def _composed_selected(methods: dict[str, dict[str, object]]) -> bool:
    selected = str(methods["R_anchor"]["selected_hypothesis"] or "")
    return " -> " in selected


def good(record: dict[str, object]) -> bool:
    methods = record["methods"]
    return (
        methods["R_anchor"]["correct"]
        and methods["R_anchor"]["multiple_hypotheses_survived"]
        and methods["R_anchor"]["multiple_output_classes_survived"]
        and methods["R_anchor"]["output_entropy"] > 0.0
        and methods["R_anchor"]["refined_hypotheses"] > 0
        and _composed_selected(methods)
    )


def main() -> int:
    generators = []
    for sym_name, sym_fn in SYMMETRIES:
        generators.append(lambda n=sym_name, f=sym_fn: _build_symmetry_crop_candidate(n, f))
        generators.append(lambda n=sym_name, f=sym_fn: _build_colormap_symmetry_candidate(n, f))
        generators.append(lambda n=sym_name, f=sym_fn: _build_symmetry_translate_candidate(n, f))

    found: list[dict[str, object]] = []
    attempts = 0
    seen_families: dict[str, int] = {}
    max_per_family = 4
    while attempts < 20000 and len(found) < 24:
        attempts += 1
        candidate = RNG.choice(generators)()
        if candidate is None:
            continue
        family = candidate[0]
        if seen_families.get(family, 0) >= max_per_family:
            continue
        task_id = f"refinement_search_{attempts:05d}"
        record = score_candidate(task_id, candidate)
        if good(record):
            seen_families[family] = seen_families.get(family, 0) + 1
            found.append(record)
            print(
                f"FOUND {task_id} family={family} "
                f"R_anchor={record['methods']['R_anchor']['selected_hypothesis']} "
                f"entropy={record['methods']['R_anchor']['output_entropy']}"
            )
        elif attempts % 5000 == 0:
            print(f"  ... attempt {attempts} found={len(found)} families={seen_families}")
    OUT.write_text(json.dumps({"attempts": attempts, "found": found}, indent=2), encoding="utf-8")
    print(f"wrote {OUT} found={len(found)} attempts={attempts} families={seen_families}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())