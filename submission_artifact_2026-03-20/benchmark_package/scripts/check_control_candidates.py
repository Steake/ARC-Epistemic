from __future__ import annotations

import json
from pathlib import Path

from arc_epistemic.eval.epistemic_redesign import METHOD_CONFIGS_NATIVE, _frozen_task_method_rows, _native_method_row
from arc_epistemic.eval.fixtures import FixtureTask
from arc_epistemic.solver.parser import Example, Task, TestCase
from arc_epistemic.utils.grid import Grid


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "candidate_control_checks.json"


def _grid(rows: list[list[int]]) -> Grid:
    return Grid.from_list(rows)


def _fixture(task_id: str, train: list[tuple[list[list[int]], list[list[int]]]], test_input: list[list[int]], expected: list[list[int]]) -> FixtureTask:
    task = Task(
        task_id=task_id,
        train=tuple(Example(input=_grid(x), output=_grid(y)) for x, y in train),
        test=(TestCase(input=_grid(test_input)),),
    )
    return FixtureTask(
        task_id=task_id,
        task=task,
        expected_outputs=(_grid(expected),),
        ranking_prefix=tuple(),
        notes="candidate control replacement",
        expect_exact=True,
        failure_tags=tuple(),
    )


def _row_slice(row: dict[str, object]) -> dict[str, object]:
    return {
        "correct": row["correct"],
        "selected_hypothesis": row["selected_hypothesis"],
        "selected_output_fingerprint": row["selected_output_fingerprint"],
        "output_margin": row["output_margin"],
        "output_entropy": row["output_entropy"],
    }


CASES: dict[str, FixtureTask] = {
    "control_color_map_candidate": _fixture(
        "control_color_map_candidate",
        [
            (
                [[1, 2, 0], [0, 5, 1], [2, 0, 5]],
                [[3, 4, 0], [0, 6, 3], [4, 0, 6]],
            ),
            (
                [[5, 0, 1], [2, 5, 0], [0, 1, 2]],
                [[6, 0, 3], [4, 6, 0], [0, 3, 4]],
            ),
            (
                [[2, 1, 5], [0, 2, 0], [5, 1, 0]],
                [[4, 3, 6], [0, 4, 0], [6, 3, 0]],
            ),
        ],
        [[1, 5, 2], [0, 2, 1], [5, 0, 0]],
        [[3, 6, 4], [0, 4, 3], [6, 0, 0]],
    ),
    "control_translate_to_origin_candidate": _fixture(
        "control_translate_to_origin_candidate",
        [
            (
                [[0, 0, 0, 0, 0], [0, 0, 7, 0, 0], [0, 7, 7, 0, 0], [0, 0, 7, 5, 0], [0, 0, 0, 0, 0]],
                [[7, 0, 0, 0, 0], [7, 7, 0, 0, 0], [0, 7, 5, 0, 0], [0, 0, 0, 0, 0], [0, 0, 0, 0, 0]],
            ),
            (
                [[0, 0, 0, 0, 0], [0, 0, 0, 0, 0], [0, 8, 0, 0, 0], [0, 8, 8, 0, 0], [0, 0, 8, 2, 0]],
                [[8, 0, 0, 0, 0], [8, 8, 0, 0, 0], [0, 8, 2, 0, 0], [0, 0, 0, 0, 0], [0, 0, 0, 0, 0]],
            ),
            (
                [[0, 0, 0, 0, 0], [0, 0, 0, 9, 0], [0, 0, 9, 9, 0], [0, 0, 0, 9, 4], [0, 0, 0, 0, 0]],
                [[9, 0, 0, 0, 0], [9, 9, 0, 0, 0], [0, 9, 4, 0, 0], [0, 0, 0, 0, 0], [0, 0, 0, 0, 0]],
            ),
        ],
        [[0, 0, 0, 0, 0], [0, 0, 0, 0, 0], [0, 0, 6, 0, 0], [0, 6, 6, 0, 0], [0, 0, 6, 1, 0]],
        [[6, 0, 0, 0, 0], [6, 6, 0, 0, 0], [0, 6, 1, 0, 0], [0, 0, 0, 0, 0], [0, 0, 0, 0, 0]],
    ),
}


def main() -> int:
    results: dict[str, object] = {}
    for name, fixture in CASES.items():
        frozen = _frozen_task_method_rows(fixture)
        native = {
            method: _native_method_row(fixture, method, config)
            for method, config in METHOD_CONFIGS_NATIVE.items()
        }
        results[name] = {
            "frozen": {method: _row_slice(frozen[method]) for method in ("M0", "M2", "M3", "M4", "R_anchor")},
            "native": {method: _row_slice(native[method]) for method in ("M0", "M2", "M3", "M4", "R_anchor")},
        }
    OUT.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps(results, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
