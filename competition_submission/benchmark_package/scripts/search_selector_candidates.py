from __future__ import annotations

import json
import random
from collections.abc import Callable
from pathlib import Path
from typing import Any

from arc_epistemic.eval.epistemic_redesign import _frozen_task_method_rows
from arc_epistemic.eval.fixtures import FixtureTask
from arc_epistemic.primitives.objects import extract_objects
from arc_epistemic.primitives.symmetry import (
    flip_horizontal,
    flip_vertical,
    rotate90,
    rotate180,
    rotate270,
)
from arc_epistemic.solver.parser import Example, Task, TestCase
from arc_epistemic.solver.transforms import (
    crop_transform,
    largest_object_transform,
    translate_to_origin_transform,
)
from arc_epistemic.utils.grid import Grid

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "candidate_selector_tasks.json"
RNG = random.Random(42)
BACKGROUND = 0


# ---------------------------------------------------------------------------
# Utility helpers
# ---------------------------------------------------------------------------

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


def _distinct_examples(pairs: list[tuple[Grid, Grid]]) -> bool:
    seen = set()
    for x, y in pairs:
        key = (x.cache_key(), y.cache_key())
        if key in seen:
            return False
        seen.add(key)
    return True


# ---------------------------------------------------------------------------
# Coalition-pattern generators
#
# Strategy: training inputs are FIXED POINTS of the true transform T, so both
# identity and T score perfectly on training data.  The test input is NOT a
# fixed point of T, so T(test) != test.  Identity predicts test unchanged
# (wrong), but T and its coalition produce the correct output.  M0 picks
# identity (complexity 0, perfect score); M2 aggregates output-mass and may
# pick the coalition output.
# ---------------------------------------------------------------------------


def _spanning_grid(size: int, colors: tuple[int, ...] = (1, 2, 3, 4, 5)) -> Grid:
    """Grid where non-background content spans the full bounding box (crop = identity)
    but background (0) is the majority color so the solver infers background=0.
    Strategy: place non-zero cells at all 4 borders, fill interior mostly with 0."""
    data = [[BACKGROUND for _ in range(size)] for _ in range(size)]
    color = RNG.choice(colors)
    # Ensure content at all 4 borders
    data[0][RNG.randint(0, size - 1)] = RNG.choice(colors)             # top
    data[size - 1][RNG.randint(0, size - 1)] = RNG.choice(colors)      # bottom
    data[RNG.randint(0, size - 1)][0] = RNG.choice(colors)             # left
    data[RNG.randint(0, size - 1)][size - 1] = RNG.choice(colors)      # right
    # Sprinkle a few more non-zero cells for structure
    for _ in range(RNG.randint(1, max(1, size - 2))):
        r = RNG.randint(0, size - 1)
        c = RNG.randint(0, size - 1)
        data[r][c] = RNG.choice(colors)
    return _grid(data)


def _small_padded_grid(canvas: int = 4, colors: tuple[int, ...] = (1, 2, 3, 4, 5)) -> tuple[Grid, Grid]:
    """Grid with small (1x1 or 1x2/2x1) content padded by background.
    Returns (test_input, crop(test_input)).
    Small content ensures crop→symmetry compositions converge (rotating 1x1=1x1)."""
    data = [[BACKGROUND for _ in range(canvas)] for _ in range(canvas)]
    # 1x1 content: one non-background cell NOT at (0,0)
    content_size = RNG.choice(["1x1", "1x1", "1x1", "1x2", "2x1"])
    color = RNG.choice(colors)
    if content_size == "1x1":
        r = RNG.randint(0, canvas - 1)
        c = RNG.randint(0, canvas - 1)
        data[r][c] = color
    elif content_size == "1x2":
        r = RNG.randint(0, canvas - 1)
        c = RNG.randint(0, canvas - 2)
        data[r][c] = color
        data[r][c + 1] = color
    else:  # 2x1
        r = RNG.randint(0, canvas - 2)
        c = RNG.randint(0, canvas - 1)
        data[r][c] = color
        data[r + 1][c] = color
    grid = _grid(data)
    crop = crop_transform(background=BACKGROUND)
    cropped = crop(grid)
    return grid, cropped


def generate_crop_coalition() -> tuple[str, list[tuple[Grid, Grid]], Grid, Grid, str] | None:
    """Training: spanning grids (crop = identity).  Test: small padded grid (crop ≠ identity).
    Small test content maximizes coalition size: crop→sym all produce same 1x1."""
    size = RNG.randint(3, 5)
    train_inputs = [_spanning_grid(size) for _ in range(2)]
    # Verify crop = identity on training
    crop_fn = crop_transform(background=BACKGROUND)
    for g in train_inputs:
        if g.cache_key() != crop_fn(g).cache_key():
            return None
    train = [(g, g) for g in train_inputs]
    if not _distinct_examples(train):
        return None
    # Test: small content padded by background
    canvas = RNG.randint(3, 5)
    test_input, expected = _small_padded_grid(canvas)
    if test_input.cache_key() == expected.cache_key():
        return None
    notes = "Selector-divergence coalition: crop_to_content matches identity on spanning training, small test breaks degeneracy."
    return ("crop_to_content", train, test_input, expected, notes)


def _origin_spanning_grid(size: int, colors: tuple[int, ...] = (1, 2, 3, 4)) -> Grid:
    """Grid with content at origin spanning the full grid → translate_to_origin = identity.
    Background (0) is the majority color. Content touches all 4 edges and top-left is (0,0)."""
    data = [[BACKGROUND for _ in range(size)] for _ in range(size)]
    color = RNG.choice(colors)
    # Content at all 4 borders, including (0,0)
    data[0][0] = RNG.choice(colors)                                   # top-left (origin)
    data[0][RNG.randint(0, size - 1)] = RNG.choice(colors)            # top
    data[size - 1][RNG.randint(0, size - 1)] = RNG.choice(colors)     # bottom
    data[RNG.randint(0, size - 1)][0] = RNG.choice(colors)            # left
    data[RNG.randint(0, size - 1)][size - 1] = RNG.choice(colors)     # right
    # Sprinkle a few more
    for _ in range(RNG.randint(1, max(1, size - 2))):
        r = RNG.randint(0, size - 1)
        c = RNG.randint(0, size - 1)
        data[r][c] = RNG.choice(colors)
    return _grid(data)


def _offset_small_grid(size: int, colors: tuple[int, ...] = (1, 2, 3, 4)) -> Grid:
    """Grid with small content (1-2 cells) placed AWAY from origin → translate ≠ identity.
    Small content ensures translate→sym compositions converge."""
    data = [[BACKGROUND for _ in range(size)] for _ in range(size)]
    color = RNG.choice(colors)
    # Place 1 cell away from (0,0)
    r = RNG.randint(1, size - 1)
    c = RNG.randint(1, size - 1) if r > 0 else RNG.randint(1, size - 1)
    data[r][c] = color
    return _grid(data)


def generate_translate_coalition() -> tuple[str, list[tuple[Grid, Grid]], Grid, Grid, str] | None:
    """Training: origin-spanning grids (translate = identity).  Test: offset small content."""
    size = RNG.randint(4, 6)
    translate_fn = translate_to_origin_transform(background=BACKGROUND)
    train_inputs = [_origin_spanning_grid(size) for _ in range(2)]
    # Verify translate = identity on training
    for g in train_inputs:
        if g.cache_key() != translate_fn(g).cache_key():
            return None
    train = [(g, g) for g in train_inputs]
    if not _distinct_examples(train):
        return None
    test_input = _offset_small_grid(size)
    expected = translate_fn(test_input)
    if test_input.cache_key() == expected.cache_key():
        return None
    if all(v == BACKGROUND for row in expected.to_list() for v in row):
        return None
    notes = "Selector-divergence coalition: translate_to_origin matches identity on origin-spanning training, offset test breaks degeneracy."
    return ("translate_to_origin", train, test_input, expected, notes)


def _make_symmetric_grid(size: int, sym_fn: Callable[[Grid], Grid], colors: tuple[int, ...] = (1, 2, 3, 4)) -> Grid:
    """Generate a sparse grid (0-majority) that IS a fixed point of sym_fn."""
    for _ in range(100):
        # Start sparse — mostly 0, sprinkle a few colored cells
        data = [[BACKGROUND for _ in range(size)] for _ in range(size)]
        for r in range(size):
            for c in range(size):
                if RNG.random() < 0.3:
                    data[r][c] = RNG.choice(colors)
        g = _grid(data)
        t = sym_fn(g)
        if g.cache_key() == t.cache_key():
            return g
        # Force symmetry: overwrite source with transform
        t_list = t.to_list()
        if g.height == t.height and g.width == t.width:
            merged = g.to_list()
            for r in range(g.height):
                for c in range(g.width):
                    if RNG.random() < 0.5:
                        merged[r][c] = t_list[r][c]
            g2 = _grid(merged)
            if sym_fn(g2).cache_key() == g2.cache_key():
                return g2
    # Fallback: all-zero grid (always symmetric, 0 is majority)
    return _grid([[BACKGROUND] * size for _ in range(size)])


def _make_asymmetric_grid(size: int, sym_fn: Callable[[Grid], Grid], colors: tuple[int, ...] = (1, 2, 3, 4)) -> Grid | None:
    """Generate a sparse grid (0-majority) that is NOT a fixed point of sym_fn."""
    for _ in range(50):
        data = [[BACKGROUND for _ in range(size)] for _ in range(size)]
        for r in range(size):
            for c in range(size):
                if RNG.random() < 0.3:
                    data[r][c] = RNG.choice(colors)
        g = _grid(data)
        if g.cache_key() != sym_fn(g).cache_key():
            return g
    return None


SYMMETRY_TRANSFORMS: list[tuple[str, Callable[[Grid], Grid]]] = [
    ("flip_horizontal", flip_horizontal),
    ("flip_vertical", flip_vertical),
    ("rotate90", rotate90),
    ("rotate180", rotate180),
    ("rotate270", rotate270),
]


def generate_symmetry_coalition() -> tuple[str, list[tuple[Grid, Grid]], Grid, Grid, str] | None:
    """Training: symmetric grids (sym = identity).  Test: asymmetric grid.
    Training uses small grids (3x3) so identity/sym agree.
    Test also uses small grids for convergent coalitions."""
    name, sym_fn = RNG.choice(SYMMETRY_TRANSFORMS)
    size = RNG.randint(3, 4)
    train_inputs = [_make_symmetric_grid(size, sym_fn) for _ in range(2)]
    # Verify symmetry = identity on training
    for g in train_inputs:
        if g.cache_key() != sym_fn(g).cache_key():
            return None
    train = [(g, g) for g in train_inputs]
    if not _distinct_examples(train):
        return None
    test_input = _make_asymmetric_grid(size, sym_fn)
    if test_input is None:
        return None
    expected = sym_fn(test_input)
    if test_input.cache_key() == expected.cache_key():
        return None
    notes = f"Selector-divergence coalition: {name} matches identity on symmetric training, asymmetric test breaks degeneracy."
    return (name, train, test_input, expected, notes)


def _mono_object_grid(size: int, colors: tuple[int, ...] = (1, 2, 3, 4)) -> Grid:
    """Grid where a single connected object spans the full bounding box.
    Background (0) is majority. Object touches all 4 edges but grid is mostly 0."""
    data = [[BACKGROUND for _ in range(size)] for _ in range(size)]
    color = RNG.choice(colors)
    # Place a cross-like shape that touches all 4 edges
    mid = size // 2
    for r in range(size):
        data[r][mid] = color  # vertical bar
    for c in range(size):
        data[mid][c] = color  # horizontal bar
    return _grid(data)


def _two_object_grid(size: int, colors: tuple[int, ...] = (1, 2, 3, 4)) -> Grid:
    """Grid with a large primary object and a small distractor of different color.
    Background (0) is majority."""
    data = [[BACKGROUND for _ in range(size)] for _ in range(size)]
    # Primary object: 2x2 block
    primary_color = RNG.choice(colors)
    top = RNG.randint(0, size - 2)
    left = RNG.randint(0, size - 2)
    for r in range(top, top + 2):
        for c in range(left, left + 2):
            data[r][c] = primary_color
    # Distractor: 1 cell of different color
    other_colors = [c for c in colors if c != primary_color]
    if other_colors:
        dist_color = RNG.choice(other_colors)
        empties = [(r, c) for r in range(size) for c in range(size) if data[r][c] == BACKGROUND]
        if empties:
            r, c = RNG.choice(empties)
            data[r][c] = dist_color
    return _grid(data)


def generate_largest_object_coalition() -> tuple[str, list[tuple[Grid, Grid]], Grid, Grid, str] | None:
    """Training: mono-object grids (largest_object = identity).
    Test: two-object grid where largest_object extracts the primary."""
    size = RNG.randint(4, 5)
    transform = largest_object_transform(lambda grid: extract_objects(grid, background=BACKGROUND))
    # Training: single solid-color blocks (largest_object = identity)
    train_inputs = [_mono_object_grid(size) for _ in range(2)]
    for g in train_inputs:
        if g.cache_key() != transform(g).cache_key():
            return None
    train = [(g, g) for g in train_inputs]
    if not _distinct_examples(train):
        return None
    test_input = _two_object_grid(size)
    expected = transform(test_input)
    if test_input.cache_key() == expected.cache_key():
        return None
    if all(v == BACKGROUND for row in expected.to_list() for v in row):
        return None
    notes = "Selector-divergence coalition: largest_object matches identity on mono-object training, multi-object test breaks degeneracy."
    return ("largest_object", train, test_input, expected, notes)


# ---------------------------------------------------------------------------
# Scoring & selection
# ---------------------------------------------------------------------------


def score_candidate(task_id: str, candidate: tuple[str, list[tuple[Grid, Grid]], Grid, Grid, str]) -> dict[str, Any]:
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
                "selector_differs_from_m0": rows[key].get("selector_differs_from_m0", False),
                "multiple_hypotheses_survived": rows[key]["multiple_hypotheses_survived"],
                "multiple_output_classes_survived": rows[key]["multiple_output_classes_survived"],
                "output_margin": rows[key]["output_margin"],
            }
            for key in ("M0", "M2", "M3", "M4")
        },
    }


def good(record: dict[str, Any]) -> bool:
    methods = record["methods"]
    m0 = methods["M0"]
    m2 = methods["M2"]
    return (
        m2["correct"]
        and not m0["correct"]
        and m2["selector_differs_from_m0"]
        and m2["multiple_hypotheses_survived"]
        and m2["multiple_output_classes_survived"]
    )


def main() -> int:
    generators: list[Callable[[], tuple[str, list[tuple[Grid, Grid]], Grid, Grid, str] | None]] = [
        generate_crop_coalition,
        generate_crop_coalition,
        generate_translate_coalition,
        generate_translate_coalition,
        generate_symmetry_coalition,
        generate_symmetry_coalition,
        generate_symmetry_coalition,
        generate_largest_object_coalition,
    ]
    found: list[dict[str, Any]] = []
    attempts = 0
    seen_families: dict[str, int] = {}
    max_per_family = 8
    while attempts < 20000 and len(found) < 24:
        attempts += 1
        generator = RNG.choice(generators)
        candidate = generator()
        if candidate is None:
            continue
        family = candidate[0]
        if seen_families.get(family, 0) >= max_per_family:
            continue
        task_id = f"selector_search_{attempts:05d}"
        record = score_candidate(task_id, candidate)
        if good(record):
            seen_families[family] = seen_families.get(family, 0) + 1
            found.append(record)
            print(
                f"FOUND {task_id} latent={record['latent_family']} "
                f"M0={record['methods']['M0']['selected_hypothesis']} "
                f"M2={record['methods']['M2']['selected_hypothesis']} "
                f"margin={record['methods']['M2']['output_margin']}"
            )
        elif attempts % 2000 == 0:
            m0c = record['methods']['M0']['correct']
            m2c = record['methods']['M2']['correct']
            print(f"  ... attempt {attempts} M0_correct={m0c} M2_correct={m2c} family={family}")
    OUT.write_text(json.dumps({"attempts": attempts, "found": found}, indent=2), encoding="utf-8")
    print(f"wrote {OUT} found={len(found)} attempts={attempts}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
