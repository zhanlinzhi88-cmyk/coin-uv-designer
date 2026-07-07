#!/usr/bin/env python3
"""Regression tests for approved UV outer border band removal."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
import uuid
from pathlib import Path

from PIL import Image, ImageDraw


SCRIPT = Path(__file__).with_name("remove_uv_outer_border_band.py")


class RemoveUvOuterBorderBandTests(unittest.TestCase):
    def setUp(self) -> None:
        self.work_dir = Path.cwd() / "qa_tmp_tests" / f"remove_outer_{uuid.uuid4().hex}"
        self.work_dir.mkdir(parents=True, exist_ok=True)

    def tearDown(self) -> None:
        for path in sorted(self.work_dir.rglob("*"), reverse=True):
            if path.is_file():
                path.unlink()
            elif path.is_dir():
                path.rmdir()
        self.work_dir.rmdir()

    def make_ring_source(self, path: Path) -> None:
        image = Image.new("RGBA", (128, 128), (0, 255, 0, 255))
        draw = ImageDraw.Draw(image)
        draw.ellipse((0, 0, 127, 127), fill=(180, 40, 30, 255))
        draw.ellipse((16, 16, 111, 111), fill=(52, 112, 170, 255))
        draw.rectangle((48, 52, 80, 76), fill=(242, 220, 160, 255))
        image.save(path)

    def test_remaps_inner_disk_and_removes_outer_ring(self) -> None:
        source = self.work_dir / "ring.png"
        output = self.work_dir / "removed.png"
        report = self.work_dir / "report.json"
        self.make_ring_source(source)

        subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                str(source),
                str(output),
                "--inner-radius-ratio",
                "0.75",
                "--report",
                str(report),
            ],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

        payload = json.loads(report.read_text(encoding="utf-8"))
        self.assertEqual(payload["final_circle_alpha_mismatch_pixels"], 0)
        self.assertTrue(payload["pixel_perfect_circle_alpha"])
        with Image.open(output) as result:
            rgba = result.convert("RGBA")
            self.assertEqual(rgba.getpixel((0, 0))[3], 0)
            self.assertEqual(rgba.getpixel((64, 64))[3], 255)
            self.assertNotEqual(rgba.getpixel((64, 1))[:3], (180, 40, 30))

    def test_rejects_implicit_or_extreme_ratio(self) -> None:
        source = self.work_dir / "ring.png"
        output = self.work_dir / "removed.png"
        self.make_ring_source(source)

        result = subprocess.run(
            [sys.executable, str(SCRIPT), str(source), str(output), "--inner-radius-ratio", "0.99"],
            check=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("must keep between 50% and 98%", result.stderr)


if __name__ == "__main__":
    unittest.main()