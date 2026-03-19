from __future__ import annotations

import json
from pathlib import Path

from arc_epistemic.eval.epistemic_redesign import build_freeze_manifest, freeze_manifest_markdown


ROOT = Path(__file__).resolve().parents[1]
SPLIT_DIR = ROOT / "splits"
MANIFEST_PATH = ROOT / "family_manifest.seed_v0.json"
FREEZE_DIR = ROOT / "freeze"


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text + ("" if text.endswith("\n") else "\n"), encoding="utf-8")


def main() -> int:
    generated = []
    for split_path in sorted(SPLIT_DIR.glob("*.json")):
        split_name = split_path.stem
        payload = build_freeze_manifest(split_name, split_path, MANIFEST_PATH)
        _write_json(FREEZE_DIR / f"{split_name}.freeze_manifest.json", payload)
        _write_text(FREEZE_DIR / f"{split_name}.freeze_manifest.md", freeze_manifest_markdown(payload))
        generated.append(split_name)
    print(f"generated_freeze_manifests={generated}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
