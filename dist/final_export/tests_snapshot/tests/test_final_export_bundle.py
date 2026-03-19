from __future__ import annotations

import json
import unittest
from pathlib import Path


class FinalExportBundleTest(unittest.TestCase):
    def setUp(self) -> None:
        self.repo_root = Path(__file__).resolve().parents[1]
        self.export_root = self.repo_root / "dist" / "final_export"

    def test_required_export_files_exist(self) -> None:
        required = [
            self.export_root / "README_EXPORT.md",
            self.export_root / "PROJECT_SUMMARY.md",
            self.export_root / "METHOD_AND_THEORY.md",
            self.export_root / "BENCHMARK_AND_PROTOCOL.md",
            self.export_root / "RESULTS_AND_VERDICTS.md",
            self.export_root / "REPRODUCIBILITY.md",
            self.export_root / "LIMITATIONS_AND_NEGATIVE_RESULTS.md",
            self.export_root / "FILE_MANIFEST.json",
            self.export_root / "RUNBOOK.md",
            self.export_root / "LICENSE_NOTICE.md",
            self.export_root / "checksums.sha256",
            self.export_root / "reports",
            self.export_root / "manifests",
            self.export_root / "src_snapshot",
            self.export_root / "tools_snapshot",
            self.export_root / "tests_snapshot",
            self.export_root / "metadata",
            self.export_root / "archive",
            self.export_root / "archive" / "final_export.zip",
            self.export_root / "metadata" / "export_metadata.json",
        ]
        missing = [str(path.relative_to(self.repo_root)) for path in required if not path.exists()]
        self.assertEqual([], missing, f"Missing export paths: {missing}")

    def test_manifest_is_nonempty_json_list(self) -> None:
        manifest_path = self.export_root / "FILE_MANIFEST.json"
        payload = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertIsInstance(payload, list)
        self.assertTrue(payload, "FILE_MANIFEST.json is empty")
        for entry in payload:
            self.assertIn("relative_path", entry)
            self.assertIn("sha256", entry)
            self.assertIn("file_size", entry)
            self.assertIn("category", entry)
            self.assertIn("description", entry)

    def test_checksums_file_mentions_manifest_and_archive(self) -> None:
        checksums = (self.export_root / "checksums.sha256").read_text(encoding="utf-8")
        self.assertIn("checksums.sha256 itself", checksums)
        self.assertIn("archive/final_export.zip", checksums)


if __name__ == "__main__":
    unittest.main()
