from __future__ import annotations

import argparse
import json
from pathlib import Path

from arc_epistemic.eval.epistemic_redesign import (
    build_benchmark_quality_gates,
    build_efficiency_gating_analysis,
    build_epistemic_process_verdict,
    build_freeze_manifest,
    build_output_selection_causal_analysis,
    build_task_level_epistemic_attribution,
    efficiency_gating_markdown,
    experiment_markdown,
    freeze_manifest_markdown,
    load_manifest,
    method_setup_experiment_summary,
    method_setup_summary_markdown,
    output_selection_causal_markdown,
    quality_gates_markdown,
    run_frozen_experiment,
    run_native_experiment,
    summarize_experiment,
    task_epistemic_detail_markdown,
    task_level_attribution_markdown,
    verdict_markdown,
)
from arc_epistemic.eval.fixtures import load_fixture_tasks, load_fixture_split


ROOT = Path(__file__).resolve().parents[1]
TASK_DIR = ROOT / "tasks_seed_v0"
SPLIT_DIR = ROOT / "splits"
MANIFEST_PATH = ROOT / "family_manifest.seed_v0.json"
FREEZE_DIR = ROOT / "freeze"
RESULTS_DIR = ROOT.parent / "benchmark_results" / "seed_v0"


def _write_json(path: Path, payload: dict | list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text + ("" if text.endswith("\n") else "\n"), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", type=str, default="all", help="Split to run")
    args = parser.parse_args()

    split_name = args.split
    entries = load_manifest(MANIFEST_PATH)
    fixtures = load_fixture_tasks(TASK_DIR)

    split_path = SPLIT_DIR / f"{split_name}.json"
    freeze_payload = build_freeze_manifest(split_name, split_path, MANIFEST_PATH)
    _write_json(FREEZE_DIR / f"{split_name}.freeze_manifest.json", freeze_payload)
    _write_text(FREEZE_DIR / f"{split_name}.freeze_manifest.md", freeze_manifest_markdown(freeze_payload))

    split_fixtures = load_fixture_split(TASK_DIR, split=split_name, split_directory=SPLIT_DIR)
    frozen = run_frozen_experiment(split_fixtures, entries, split=split_name, freeze_manifest=freeze_payload)
    native = run_native_experiment(split_fixtures, entries, split=split_name, freeze_manifest=freeze_payload)

    frozen_summary = summarize_experiment(frozen)
    native_summary = summarize_experiment(native)
    causal = build_output_selection_causal_analysis(frozen_summary, native_summary)
    efficiency = build_efficiency_gating_analysis(frozen_summary, native_summary)
    attribution = build_task_level_epistemic_attribution(frozen_summary, native_summary)
    quality_gates = build_benchmark_quality_gates(frozen_summary, native_summary)
    verdict = build_epistemic_process_verdict(
        frozen_summary,
        native_summary,
        quality_gates,
        causal,
        efficiency,
        attribution,
    )
    method_summary = method_setup_experiment_summary(
        frozen_summary,
        native_summary,
        quality_gates,
        causal,
        efficiency,
        verdict,
    )

    _write_json(RESULTS_DIR / "frozen_experiment.json", frozen)
    _write_json(RESULTS_DIR / "native_experiment.json", native)
    _write_json(RESULTS_DIR / "frozen_summary.json", frozen_summary)
    _write_json(RESULTS_DIR / "native_summary.json", native_summary)
    _write_json(RESULTS_DIR / "output_selection_causal_analysis.json", causal)
    _write_json(RESULTS_DIR / "efficiency_gating_analysis.json", efficiency)
    _write_json(RESULTS_DIR / "task_level_epistemic_attribution.json", attribution)
    _write_json(RESULTS_DIR / "benchmark_quality_gates.json", quality_gates)
    _write_json(RESULTS_DIR / "epistemic_process_verdict.json", verdict)
    _write_json(RESULTS_DIR / "method_setup_experiment_summary.json", method_summary)

    _write_text(RESULTS_DIR / "frozen_experiment.md", experiment_markdown(frozen_summary, title="Seed Benchmark Frozen Experiment"))
    _write_text(RESULTS_DIR / "native_experiment.md", experiment_markdown(native_summary, title="Seed Benchmark Native Experiment"))
    _write_text(RESULTS_DIR / "output_selection_causal_analysis.md", output_selection_causal_markdown(causal))
    _write_text(RESULTS_DIR / "efficiency_gating_analysis.md", efficiency_gating_markdown(efficiency))
    _write_text(RESULTS_DIR / "task_level_epistemic_attribution.md", task_level_attribution_markdown(attribution))
    _write_text(RESULTS_DIR / "task_epistemic_details.md", task_epistemic_detail_markdown(split_fixtures))
    _write_text(RESULTS_DIR / "benchmark_quality_gates.md", quality_gates_markdown(quality_gates))
    _write_text(RESULTS_DIR / "epistemic_process_verdict.md", verdict_markdown(verdict))
    _write_text(RESULTS_DIR / "method_setup_experiment_summary.md", method_setup_summary_markdown(method_summary))

    summary_text = "\n".join([
        "# Seed Benchmark Result Summary",
        "",
        f"- Tasks: {len(fixtures)}",
        f"- Split run: {split_name}",
        f"- Frozen solve rate M4: {frozen_summary['overall']['M4']['solve_rate']:.3f}",
        f"- Native solve rate M4: {native_summary['overall']['M4']['solve_rate']:.3f}",
        f"- Methodology status: {quality_gates['methodology_status']}",
        f"- Verdict status: {verdict['status']}",
        "",
        "This is a pilot benchmark result set. It proves the benchmark package, manifests, and reporting pipeline are real.",
        "It does not by itself establish final competition-level benchmark quality.",
    ])
    _write_text(RESULTS_DIR / "README.md", summary_text)
    print(summary_text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
