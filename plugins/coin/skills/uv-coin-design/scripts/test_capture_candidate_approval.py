#!/usr/bin/env python3
"""Regression tests for raw CMYK candidate approval staging."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
import uuid
from pathlib import Path

from PIL import Image


SCRIPT = Path(__file__).with_name("capture_builtin_imagegen_outputs.py")


class CaptureCandidateApprovalTests(unittest.TestCase):
    def setUp(self) -> None:
        self.work_dir = Path.cwd() / "qa_tmp_tests" / f"capture_{uuid.uuid4().hex}"
        self.work_dir.mkdir(parents=True, exist_ok=True)

    def tearDown(self) -> None:
        for path in sorted(self.work_dir.rglob("*"), reverse=True):
            if path.is_file():
                path.unlink()
            elif path.is_dir():
                path.rmdir()
        self.work_dir.rmdir()

    def test_pair_approval_stages_raw_images_outside_production(self) -> None:
        project = self.work_dir / "project"
        stage = self.work_dir / "candidate_stage"
        project.mkdir()
        stage.mkdir()

        front = stage / "front_CMYK_Color_Print_Layer.candidate.png"
        reverse = stage / "reverse_CMYK_Color_Print_Layer.candidate.png"
        Image.new("RGBA", (32, 32), (200, 120, 20, 255)).save(front)
        Image.new("RGBA", (32, 32), (20, 120, 200, 255)).save(reverse)

        manifest = stage / "candidate_manifest.json"
        manifest.write_text(
            json.dumps(
                {
                    "status": "candidate",
                    "candidate_type": "front_reverse_pair",
                    "project_folder": str(project.resolve()),
                    "front_candidate": str(front.resolve()),
                    "reverse_candidate": str(reverse.resolve()),
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )

        subprocess.run(
            [sys.executable, str(SCRIPT), str(project), "--approve-candidate", str(manifest)],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

        self.assertFalse((project / "production" / "front_CMYK_Color_Print_Layer.png").exists())
        self.assertFalse((project / "production" / "reverse_CMYK_Color_Print_Layer.png").exists())

        approved_dirs = list((project / "qa").glob("approved_raw_cmyk_*"))
        self.assertEqual(len(approved_dirs), 1)
        approved_dir = approved_dirs[0]
        self.assertTrue((approved_dir / "front_CMYK_Color_Print_Layer.approved-raw.png").is_file())
        self.assertTrue((approved_dir / "reverse_CMYK_Color_Print_Layer.approved-raw.png").is_file())


if __name__ == "__main__":
    unittest.main()
