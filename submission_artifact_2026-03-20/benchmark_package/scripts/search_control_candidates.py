from __future__ import annotations

import json
import random
from pathlib import Path
from typing import Any

from arc_epistemic.eval.epistemic_redesign import _frozen_task_method_rows
from arc_epistemic.eval.fixtures import FixtureTask
from arc_epistemic.primitives.symmetry import (
    flip_horizontal,
    flip_vertical,
    rotate90,
    rotate180,
    rotate270,
)
from arc_epistemic.solver.parser import Example, Task, TestCase
from arc_epistemic.solver.transforms import color_map_transform, translate_to_origin_transform, crop_transform
from arc_epistemic.utils.grid import Grid

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "candidate_control_tasks.json"
RNG = random.Random(45)
BACKGROUND = 0


def _grid(rows: list[list[int]]) -> Grid:
    return Grid.from_list(rows)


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


# ---------------------------------------------------------------------------
# Control-task generators
#
# Control tasks must be EASY: all selectors agree and all are correct.
# The transform is unambiguous from training examples. 3 training examples
# provide strong evidence.
# ---------------------------------------------------------------------------


def _random_mapping() -> dict[int, int]:
    domain = [1, 2, 3]
    image = [4, 5, 6]
    RNG.shuffle(image)
    return dict(zip(domain, image, strict=True))


def _nonempty_sparse_grid(size: int = 3) -> Grid:
    """Sparse grid with background=0 majority, cells in {1,2,3}."""
    data = [[0 for _ in range(size)] for _ in range(size)]
    count = RNG.randint(4, 6)
    for row, col in RNG.sample([(r, c) for r in range(size) for c in range(size)], count):
        data[row][col] = RNG.choice([1, 2, 3])
    return _grid(data)


def generate_color_candidate() -> tuple[str, list[tuple[Grid, Grid]], Grid, Grid, str]:
    """Color remapping — deterministic, no shape change, unambiguous."""
    mapping = _random_mapping()
    transform = color_map_transform(mapping)
    train_inputs = [_nonempty_sparse_grid(), _nonempty_sparse_grid(), _nonempty_sparse_grid()]
    test_input = _nonempty_sparse_grid()
    train = [(g, transform(g)) for g in train_inputs]
    expected = transform(test_input)
    notes = "Control search candidate: explicit per-cell color remapping with three supervised examples."
    return ("color_map", train, test_input, expected, notes)


def _translate_canvas() -> Grid:
    """Grid with an offset shape — translate_to_origin shifts it."""
    data = [[0 for _ in range(5)] for _ in range(5)]
    top = RNG.randint(1, 2)
    left = RNG.randint(1, 2)
    color = RNG.choice([4, 5, 6, 7, 8, 9])
    cells = [(0, 0), (1, 0), (1, 1)]
    if RNG.random() < 0.6:
        cells.append((2, 1))
    for dr, dc in cells:
        data[top + dr][left + dc] = color
    accent_r, accent_c = top + 1, left + 2
    if accent_c < 5:
        data[accent_r][accent_c] = RNG.choice([c for c in [1, 2, 3] if c != color])
    return _grid(data)


def generate_translate_candidate() -> tuple[str, list[tuple[Grid, Grid]], Grid, Grid, str]:
    """Translate to origin — unambiguous when 3 examples all show offset→origin."""
    transform = translate_to_origin_transform(background=BACKGROUND)
    train_inputs = [_translate_canvas(), _translate_canvas(), _translate_canvas()]
    test_input = _translate_canvas()
    train = [(g, transform(g)) for g in train_inputs]
    expected = transform(test_input)
    notes = "Control search candidate: same-shape translate_to_origin with three supervised examples."
    return ("translate_to_origin", train, test_input, expected, notes)


def _padded_object_grid(size: int = 5) -> Grid:
    """Grid with a small object surrounded by background — crop is obvious."""
    data = [[0 for _ in range(size)] for _ in range(size)]
    oh = RNG.randint(1, 2)
    ow = RNG.randint(1, 2)
    top = RNG.randint(1, size - oh - 1)
    left = RNG.randint(1, size - ow - 1)
    color = RNG.choice([1, 2, 3, 4])
    for r in range(top, top + oh):
        for c in range(left, left + ow):
            data[r][c] = color
    return _grid(data)


def generate_crop_candidate() -> tuple[str, list[tuple[Grid, Grid]], Grid, Grid, str]:
    """Crop to content — unambiguous when output clearly shrinks."""
    transform = crop_transform(background=BACKGROUND)
    train_inputs = [_padded_object_grid(), _padded_object_grid(), _padded_object_grid()]
    test_input = _padded_object_grid()
    train = [(g, transform(g)) for g in train_inputs]
    expected = transform(test_input)
    notes = "Control search candidate: crop_to_content with padded objects and three supervised examples."
    return ("crop_to_content", train, test_input, expected, notes)


def _symmetry_grid(size: int = 3) -> Grid:
    """Sparse grid for symmetry transform."""
    data = [[0 for _ in range(size)] for _ in range(size)]
    count = RNG.randint(3, 5)
    for r, c in RNG.sample([(r, c) for r in range(size) for c in range(size)], count):
        data[r][c] = RNG.choice([1, 2, 3, 4])
    return _grid(data)


def generate_symmetry_candidate() -> tuple[str, list[tuple[Grid, Grid]], Grid, Grid, str] | None:
    """Symmetry transform — pick a random symmetry, 3 training examples."""
    transforms = [
        ("flip_horizontal", flip_horizontal),
        ("flip_vertical", flip_vertical),
        ("rotate90", rotate90),
        ("rotate180", rotate180),
        ("rotate270", rotate270),
    ]
    name, sym_fn = RNG.choice(transforms)
    train_inputs = [_symmetry_grid(), _symmetry_grid(), _symmetry_grid()]
    test_input = _symmetry_grid()
    train = [(g, sym_fn(g)) for g in train_inputs]
    expected = sym_fn(test_input)
    # Verify training is non-trivial (transform != identity on at least one)
    if all(g.cache_key() == sym_fn(g).cache_key() for g in train_inputs):
        return None
    notes = f"Control search candidate: {name} with three supervised examples."
    return (name, train, test_input, expected, notes)


def generate_identity_candidate() -> tuple[str, list[tuple[Grid, Grid]], Grid, Grid, str]:
    """Identity transform — easiest possible control."""
    train_inputs = [_nonempty_sparse_grid(), _nonempty_sparse_grid(), _nonempty_sparse_grid()]
    test_input = _nonempty_sparse_grid()
    train = [(g, g) for g in train_inputs]
    expected = test_input
    notes = "Control search candidate: identity transform with three supervised examples."
    return ("identity", train, test_input, expected, notes)


# ---------------------------------------------------------------------------
# Scoring & selection
# ---------------------------------------------------------------------------


def score_candidate(task_id: str, candidate: tuple[str, list[tuple[Grid, Grid]], Grid, Grid, str]) -> dict[str, Any]:
    family, train, test_input, expected, notes = candidate
    fixture = _fixture(task_id, train, test_input, expected, notes)
    frozen = _frozen_task_method_rows(fixture)
    return {
        "task_id": task_id,
        "latent_family": family,
        "payload": _task_payload(task_id, train, test_input, expected, notes),
        "methods": {
            k: {
                "correct": frozen[k]["correct"],
                "selected_hypothesis": frozen[k]["selected_hypothesis"],
                "selected_output_fingerprint": frozen[k]["selected_output_fingerprint"],
                "selector_differs_from_m0": frozen[k].get("selector_differs_from_m0", False),
                "output_margin": frozen[k]["output_margin"],
            }
            for k in ("M0", "M2", "M3", "M4", "R_anchor")
        },
    }


def good(record: dict[str, Any]) -> bool:
    """Control tasks: all selectors agree and all are correct."""
    methods = record["methods"]
    outputs = {methods[k]["selected_output_fingerprint"] for k in ("M0", "M2", "M3")}
    if len(outputs) != 1:
        return False
    if not all(methods[k]["correct"] for k in ("M0", "M2", "M3")):
        return False
    return True


def main() -> int:
    generators = [
        generate_color_candidate,
        generate_translate_candidate,
        generate_crop_candidate,
        generate_symmetry_candidate,
        generate_identity_candidate,
    ]
    found: list[dict[str, Any]] = []
    attempts = 0
    seen_families: dict[str, int] = {}
    max_per_family = 6
    while attempts < 10000 and len(found) < 24:
        attempts += 1
        generator = RNG.choice(generators)
        candidate = generator()
        if candidate is None:
            continue
        family = candidate[0]
        if seen_families.get(family, 0) >= max_per_family:
            continue
        task_id = f"control_search_{attempts:05d}"
        record = score_candidate(task_id, candidate)
        if good(record):
            seen_families[family] = seen_families.get(family, 0) + 1
            found.append(record)
            print(
                f"FOUND {task_id} latent={record['latent_family']} "
                f"hyp={record['methods']['M0']['selected_hypothesis']} "
                f"margin={record['methods']['M0']['output_margin']}"
            )
        elif attempts % 2000 == 0:
            print(f"  ... attempt {attempts} found={len(found)} families={seen_families}")
    OUT.write_text(json.dumps({"attempts": attempts, "found": found}, indent=2), encoding="utf-8")
    print(f"wrote {OUT} found={len(found)} attempts={attempts}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
