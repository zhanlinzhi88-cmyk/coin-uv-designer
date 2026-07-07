#!/usr/bin/env python3
"""Regression tests for pixel-level circular line-ring removal."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
import uuid
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw


SCRIPT = Path(__file__).with_name("remove_uv_circular_line_rings.py")


class RemoveUvCircularLineRingsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.work_dir = Path.cwd() / "qa_tmp_tests" / f"remove_line_rings_{uuid.uuid4().hex}"
        self.work_dir.mkdir(parents=True, exist_ok=True)

    def tearDown(self) -> None:
        for path in sorted(self.work_dir.rglob("*"), reverse=True):
            if path.is_file():
                path.unlink()
            elif path.is_dir():
                path.rmdir()
        self.work_dir.rmdir()

    def make_source(self, path: Path) -> None:
        image = Image.new("RGBA", (160, 160), (90, 120, 150, 255))
        draw = ImageDraw.Draw(image)
        draw.ellipse((0, 0, 159, 159), fill=(90, 120, 150, 255))
        draw.ellipse((42, 52, 118, 108), fill=(230, 190, 120, 255))
        draw.ellipse((148, 148, 152, 152), fill=(20, 20, 20, 255))
        center = 79.5
        for radius, color, width in ((70, (235, 235, 225, 255), 3), (62, (20, 20, 20, 255), 3)):
            bbox = (center - radius, center - radius, center + radius, center + radius)
            draw.ellipse(bbox, outline=color, width=width)
        image.save(path)

    def test_explicit_ring_removal_changes_only_masked_ring_pixels(self) -> None:
        source = self.work_dir / "rings.png"
        output = self.work_dir / "removed.png"
        mask = self.work_dir / "mask.png"
        report = self.work_dir / "report.json"
        self.make_source(source)

        subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                str(source),
                str(output),
                "--ring",
                "0.88",
                "5",
                "--mask-output",
                str(mask),
                "--report",
                str(report),
            ],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

        payload = json.loads(report.read_text(encoding="utf-8"))
        self.assertFalse(payload["geometry_changed"])
        self.assertFalse(payload["crop_or_scale_used"])
        self.assertGreater(payload["edited_pixel_count"], 0)
        with Image.open(source) as src, Image.open(output) as out, Image.open(mask) as mask_img:
            self.assertEqual(src.size, out.size)
            self.assertEqual(ImageChops.difference(src.getchannel("A"), out.getchannel("A")).getbbox(), None)
            self.assertNotEqual(src.getpixel((80, 9))[:3], out.getpixel((80, 9))[:3])
            self.assertEqual(src.getpixel((80, 80)), out.getpixel((80, 80)))
            self.assertEqual(mask_img.getpixel((80, 80)), 0)

    def test_auto_detects_two_outer_line_rings(self) -> None:
        source = self.work_dir / "rings.png"
        output = self.work_dir / "auto_removed.png"
        report = self.work_dir / "auto_report.json"
        self.make_source(source)

        subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                str(source),
                str(output),
                "--auto-outer-ring-count",
                "2",
                "--search-min-radius-ratio",
                "0.72",
                "--search-max-radius-ratio",
                "0.95",
                "--auto-ring-width-px",
                "5",
                "--report",
                str(report),
            ],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        payload = json.loads(report.read_text(encoding="utf-8"))
        self.assertEqual(len(payload["rings"]), 2)
        self.assertEqual(payload["alpha_changed_pixel_count"], 0)
        self.assertFalse(payload["crop_or_scale_used"])

    def test_outermost_selection_prefers_outer_ring(self) -> None:
        source = self.work_dir / "rings.png"
        output = self.work_dir / "outermost_removed.png"
        report = self.work_dir / "outermost_report.json"
        self.make_source(source)

        subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                str(source),
                str(output),
                "--auto-outer-ring-count",
                "1",
                "--auto-selection",
                "outermost",
                "--search-min-radius-ratio",
                "0.72",
                "--search-max-radius-ratio",
                "0.95",
                "--auto-ring-width-px",
                "5",
                "--report",
                str(report),
            ],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        payload = json.loads(report.read_text(encoding="utf-8"))
        self.assertEqual(len(payload["rings"]), 1)
        self.assertGreater(payload["rings"][0]["center_radius_ratio"], 0.84)
        self.assertFalse(payload["crop_or_scale_used"])

    def test_edge_line_crop_keeps_inner_decorative_ring(self) -> None:
        source = self.work_dir / "rings.png"
        output = self.work_dir / "edge_line_cropped.png"
        report = self.work_dir / "edge_line_report.json"
        self.make_source(source)

        subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                str(source),
                str(output),
                "--mode",
                "crop-edge-line",
                "--edge-line-crop-px",
                "3",
                "--report",
                str(report),
            ],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        payload = json.loads(report.read_text(encoding="utf-8"))
        self.assertEqual(payload["method"], "outermost_edge_line_alpha_crop")
        self.assertTrue(payload["alpha_edge_line_crop_used"])
        self.assertFalse(payload["destructive_inner_diameter_crop_used"])
        with Image.open(source) as src, Image.open(output) as out:
            self.assertEqual(src.size, out.size)
            self.assertEqual(out.getpixel((80, 0))[3], 0)
            self.assertEqual(out.getpixel((80, 9))[3], 255, "inner decorative ring should remain opaque")
            self.assertEqual(src.getpixel((80, 9))[:3], out.getpixel((80, 9))[:3])
            self.assertEqual(src.getpixel((80, 80)), out.getpixel((80, 80)))

    def test_crop_outer_requires_destructive_confirmation(self) -> None:
        source = self.work_dir / "rings.png"
        output = self.work_dir / "cropped_without_confirmation.png"
        self.make_source(source)

        result = subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                str(source),
                str(output),
                "--mode",
                "crop-outer",
                "--auto-outer-ring-count",
                "1",
            ],
            check=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--confirm-destructive-outer-crop", result.stderr)

    def test_crop_outer_cuts_by_detected_ring_radius_after_circle_normalization(self) -> None:
        source = self.work_dir / "rings.png"
        output = self.work_dir / "cropped.png"
        mask = self.work_dir / "crop_mask.png"
        report = self.work_dir / "crop_report.json"
        self.make_source(source)

        subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                str(source),
                str(output),
                "--mode",
                "crop-outer",
                "--confirm-destructive-outer-crop",
                "--auto-outer-ring-count",
                "1",
                "--auto-selection",
                "outermost",
                "--search-min-radius-ratio",
                "0.72",
                "--search-max-radius-ratio",
                "0.95",
                "--auto-ring-width-px",
                "5",
                "--crop-style",
                "bounds",
                "--crop-output-size",
                "160",
                "--mask-output",
                str(mask),
                "--report",
                str(report),
            ],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        payload = json.loads(report.read_text(encoding="utf-8"))
        self.assertEqual(payload["method"], "post_normalization_circular_line_ring_inner_diameter_crop")
        self.assertEqual(payload["processing_mode"], "crop-outer")
        self.assertTrue(payload["destructive_outer_crop_confirmed"])
        self.assertEqual(payload["crop_style"], "bounds")
        self.assertEqual(payload["final_size"], [160, 160])
        self.assertEqual(payload["crop_boundary_source"], "selected_ring_inner_diameter")
        self.assertAlmostEqual(payload["crop_radius_px"], payload["selected_ring_inner_radius_px"], places=4)
        self.assertGreater(payload["selected_ring_inner_diameter_px"], 0)
        self.assertIn("ring_inner_radius_px", payload["rings"][0])
        self.assertGreater(payload["cropped_pixel_count"], 0)
        self.assertTrue(payload["crop_or_scale_used"])
        self.assertFalse(payload["nonuniform_scale_used"])
        with Image.open(output) as out, Image.open(mask) as mask_img:
            self.assertEqual(out.size, (160, 160))
            self.assertEqual(mask_img.size, (160, 160))
            self.assertLessEqual(sum(1 for count in out.getchannel("A").histogram() if count), 2)
    def test_crop_outer_final_canvas_trim_and_padding(self) -> None:
        source = self.work_dir / "rings.png"
        output = self.work_dir / "cropped_trimmed.png"
        report = self.work_dir / "crop_trimmed_report.json"
        self.make_source(source)

        subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                str(source),
                str(output),
                "--mode",
                "crop-outer",
                "--confirm-destructive-outer-crop",
                "--auto-outer-ring-count",
                "2",
                "--auto-selection",
                "outermost",
                "--search-min-radius-ratio",
                "0.72",
                "--search-max-radius-ratio",
                "0.95",
                "--auto-ring-width-px",
                "5",
                "--crop-padding-px",
                "3",
                "--crop-style",
                "alpha",
                "--crop-min-radius-ratio",
                "0.70",
                "--crop-output-size",
                "160",
                "--report",
                str(report),
            ],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        payload = json.loads(report.read_text(encoding="utf-8"))
        self.assertEqual(payload["crop_padding_px"], 3.0)
        self.assertEqual(payload["crop_boundary_source"], "selected_ring_inner_diameter")
        self.assertAlmostEqual(payload["crop_radius_px"], payload["selected_ring_inner_radius_px"] - 3.0, places=4)
        self.assertTrue(payload["final_canvas_trim_applied"])
        self.assertEqual(payload["final_size"], [160, 160])
        self.assertTrue(payload["final_alpha_bbox_touches_canvas"])
        self.assertEqual(payload["partial_alpha_pixel_count"], 0)
        with Image.open(output) as out:
            self.assertEqual(out.size, (160, 160))
            self.assertEqual(out.getchannel("A").getbbox(), (0, 0, 160, 160))

if __name__ == "__main__":
    unittest.main()
