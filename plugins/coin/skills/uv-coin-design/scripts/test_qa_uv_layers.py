#!/usr/bin/env python3
"""Regression tests for UV layer QA source contracts."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
import uuid
from pathlib import Path

from PIL import Image, ImageDraw


SCRIPT = Path(__file__).with_name("qa_uv_layers.py")
DIRECT_METHOD = "ai_image_generation_from_approved_design_plan"


class QaUvLayersTests(unittest.TestCase):
    def setUp(self) -> None:
        self.work_dir = Path.cwd() / "qa_tmp_tests" / f"qa_layers_{uuid.uuid4().hex}"
        self.work_dir.mkdir(parents=True, exist_ok=True)

    def tearDown(self) -> None:
        for path in sorted(self.work_dir.rglob("*"), reverse=True):
            if path.is_file():
                path.unlink()
            elif path.is_dir():
                path.rmdir()
        self.work_dir.rmdir()

    def _write_circle_png(self, path: Path, size: int) -> None:
        image = Image.new("RGBA", (size, size), (120, 80, 35, 0))
        alpha = Image.new("L", (size, size), 0)
        ImageDraw.Draw(alpha).ellipse((0, 0, size - 1, size - 1), fill=255)
        fill = Image.new("RGBA", (size, size), (120, 80, 35, 255))
        image = Image.composite(fill, image, alpha)
        image.save(path)

    def _write_minimal_project(self, manifest_canvas_size: list[int]) -> Path:
        project = self.work_dir / "project"
        brief = project / "brief"
        production = project / "production"
        brief.mkdir(parents=True)
        production.mkdir()

        (brief / "project_meta.json").write_text(
            json.dumps(
                {
                    "white_channel_mode": "raised_white_build",
                    "geometry_mode": "circular_uv",
                    "cmyk_canvas_mode": "trimmed_to_print_artwork",
                    "canvas_diameter_mm": 35,
                    "physical_metal_border_mm": 1,
                    "cmyk_inner_print_diameter_mm": 33,
                }
            )
            + "\n",
            encoding="utf-8",
        )
        design_plan = brief / "approved_design_plan.md"
        design_plan.write_text("# Approved Design Plan\n", encoding="utf-8")
        prompt = production / "stage2_cmyk_ai_prompt.md"
        prompt.write_text("# Prompt\n", encoding="utf-8")
        front = production / "front_CMYK_Color_Print_Layer.png"
        reverse = production / "reverse_CMYK_Color_Print_Layer.png"
        self._write_circle_png(front, 32)
        self._write_circle_png(reverse, 32)
        (production / "cmyk_source_manifest.json").write_text(
            json.dumps(
                {
                    "design_plan_file": str(design_plan.resolve()),
                    "source_image": None,
                    "generation_method": DIRECT_METHOD,
                    "geometry_mode": "circular_uv",
                    "cmyk_canvas_mode": "trimmed_to_print_artwork",
                    "white_channel_mode": "raised_white_build",
                    "prompt_file": str(prompt.resolve()),
                    "front_output": str(front.resolve()),
                    "reverse_output": str(reverse.resolve()),
                    "canvas_size": manifest_canvas_size,
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        return project

    def test_cmyk_manifest_canvas_size_must_match_actual_layers(self) -> None:
        project = self._write_minimal_project([64, 64])

        result = subprocess.run(
            [sys.executable, str(SCRIPT), str(project), "--stage", "cmyk", "--strict-png"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("canvas_size", result.stdout)


if __name__ == "__main__":
    unittest.main()
