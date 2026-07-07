#!/usr/bin/env python3
"""Tests for UV circle normalization geometry modes."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw


SCRIPT = Path(__file__).with_name("normalize_uv_circle_png.py")


class NormalizeUvCirclePngTest(unittest.TestCase):
    def make_ellipse_source(self, path: Path) -> None:
        image = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        draw.ellipse((18, 28, 142, 132), fill=(180, 70, 30, 255))
        image.save(path)

    def test_circle_fit_report_locks_pixel_perfect_alpha(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            source = temp / "source.png"
            output = temp / "out.png"
            report = temp / "roundness.json"
            self.make_ellipse_source(source)

            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    str(source),
                    str(output),
                    "--size",
                    "128",
                    "--trim-to-artwork-edge",
                    "--trim-fit-mode",
                    "circle-fit",
                    "--edge-fit-mode",
                    "none",
                    "--roundness-report",
                    str(report),
                ],
                text=True,
                capture_output=True,
                check=True,
            )
            self.assertIn("trim fit mode: circle-fit", result.stdout)
            self.assertIn("pixel-perfect circle alpha mismatch pixels: 0", result.stdout)
            payload = json.loads(report.read_text(encoding="utf-8"))
            self.assertTrue(payload["pixel_perfect_circle_alpha"])
            self.assertEqual(payload["final_circle_alpha_mismatch_pixels"], 0)

    def test_ray_stretch_locks_hard_circle_alpha_without_bleed_scale(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            source = temp / "source.png"
            output = temp / "out.png"
            report = temp / "ray-stretch.json"
            self.make_ellipse_source(source)

            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    str(source),
                    str(output),
                    "--size",
                    "128",
                    "--trim-to-artwork-edge",
                    "--trim-fit-mode",
                    "circle-fit",
                    "--edge-fit-mode",
                    "ray-stretch",
                    "--ray-stretch-max-pixels",
                    "24",
                    "--bleed-scale",
                    "1.0",
                    "--roundness-report",
                    str(report),
                ],
                text=True,
                capture_output=True,
                check=True,
            )
            self.assertIn("edge fit mode: ray-stretch", result.stdout)
            payload = json.loads(report.read_text(encoding="utf-8"))
            self.assertEqual(payload["bleed_scale"], 1.0)
            self.assertEqual(payload["final_circle_alpha_mismatch_pixels"], 0)
            self.assertIsNotNone(payload["ray_stretch"])

    def test_default_edge_fit_mode_uses_ray_stretch_standard_path(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            source = temp / "source.png"
            output = temp / "out.png"
            report = temp / "default-ray-stretch.json"
            self.make_ellipse_source(source)

            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    str(source),
                    str(output),
                    "--size",
                    "128",
                    "--trim-to-artwork-edge",
                    "--trim-fit-mode",
                    "circle-fit",
                    "--ray-stretch-max-pixels",
                    "24",
                    "--bleed-scale",
                    "1.0",
                    "--roundness-report",
                    str(report),
                ],
                text=True,
                capture_output=True,
                check=True,
            )
            self.assertIn("edge fit mode: ray-stretch", result.stdout)
            payload = json.loads(report.read_text(encoding="utf-8"))
            self.assertEqual(payload["edge_fit_mode"], "ray-stretch")
            self.assertEqual(payload["final_circle_alpha_mismatch_pixels"], 0)
            self.assertIsNotNone(payload["ray_stretch"])

    def test_edge_stretch_locks_hard_circle_alpha_without_bleed_scale(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            source = temp / "source.png"
            output = temp / "out.png"
            report = temp / "edge-stretch.json"
            self.make_ellipse_source(source)

            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    str(source),
                    str(output),
                    "--size",
                    "128",
                    "--trim-to-artwork-edge",
                    "--trim-fit-mode",
                    "circle-fit",
                    "--edge-fit-mode",
                    "edge-stretch",
                    "--edge-stretch-source-band-pixels",
                    "6",
                    "--edge-stretch-max-pixels",
                    "24",
                    "--bleed-scale",
                    "1.0",
                    "--roundness-report",
                    str(report),
                ],
                text=True,
                capture_output=True,
                check=True,
            )
            self.assertIn("edge fit mode: edge-stretch", result.stdout)
            payload = json.loads(report.read_text(encoding="utf-8"))
            self.assertEqual(payload["bleed_scale"], 1.0)
            self.assertEqual(payload["final_circle_alpha_mismatch_pixels"], 0)
            self.assertIsNotNone(payload["edge_stretch"])

    def test_global_affine_locks_hard_circle_alpha(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            source = temp / "source.png"
            output = temp / "out.png"
            self.make_ellipse_source(source)

            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    str(source),
                    str(output),
                    "--size",
                    "128",
                    "--trim-to-artwork-edge",
                    "--edge-fit-mode",
                    "global-affine",
                    "--global-affine-max-axis-correction-percent",
                    "30",
                ],
                text=True,
                capture_output=True,
                check=True,
            )
            self.assertIn("edge fit mode: global-affine", result.stdout)
            with Image.open(output) as image:
                rgba = image.convert("RGBA")
                self.assertEqual(rgba.size, (128, 128))
                alpha_values = set(rgba.getchannel("A").tobytes())
                self.assertLessEqual(alpha_values, {0, 255})
                self.assertEqual(rgba.getpixel((0, 0))[3], 0)
                self.assertEqual(rgba.getpixel((64, 64))[3], 255)

    def test_global_affine_guard_rejects_large_axis_correction(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            source = temp / "source.png"
            output = temp / "out.png"
            self.make_ellipse_source(source)

            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    str(source),
                    str(output),
                    "--size",
                    "128",
                    "--trim-to-artwork-edge",
                    "--edge-fit-mode",
                    "global-affine",
                    "--global-affine-max-axis-correction-percent",
                    "2",
                ],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("global-affine correction exceeds guard", result.stderr)


if __name__ == "__main__":
    unittest.main()