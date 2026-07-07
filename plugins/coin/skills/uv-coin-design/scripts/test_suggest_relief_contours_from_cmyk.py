#!/usr/bin/env python3
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

SCRIPT = Path(__file__).with_name("suggest_relief_contours_from_cmyk.py")


class SuggestReliefContoursFromCmykTest(unittest.TestCase):
    def _make_print_layer(self, path: Path) -> None:
        size = 160
        cmyk = Image.new("RGBA", (size, size), (92, 70, 48, 0))
        alpha = Image.new("L", (size, size), 0)
        alpha_draw = ImageDraw.Draw(alpha)
        alpha_draw.ellipse((0, 0, size - 1, size - 1), fill=255)
        cmyk.putalpha(alpha)
        draw = ImageDraw.Draw(cmyk)

        # Approved outer printed decoration. It is inside the print layer, not a physical metal rim.
        draw.ellipse((4, 4, size - 5, size - 5), outline=(232, 198, 120, 255), width=4)

        # Approved background texture. It can also become raised relief when the design calls for it.
        for y in range(18, 142, 10):
            draw.line((16, y, 144, y), fill=(210, 170, 96, 255), width=2)

        # Subject: cup-like body with outline and vertical grooves.
        draw.rectangle((54, 44, 106, 112), fill=(170, 118, 72, 255), outline=(48, 30, 18, 255), width=3)
        for x in range(62, 101, 8):
            draw.line((x, 48, x, 108), fill=(36, 22, 14, 255), width=3)
        draw.ellipse((50, 36, 110, 52), outline=(40, 25, 16, 255), width=3)
        cmyk.save(path)

    def _run_script(self, tmp_path: Path, *extra_args: str) -> tuple[Image.Image, np.ndarray, dict[str, object]]:
        cmyk_path = tmp_path / "front_CMYK_Color_Print_Layer.png"
        self._make_print_layer(cmyk_path)
        out = tmp_path / "front_relief_suggested.png"
        proof = tmp_path / "front_relief_overlay.png"
        report = tmp_path / "front_relief_report.json"
        result = subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                str(cmyk_path),
                str(out),
                "--overlay-proof",
                str(proof),
                "--report",
                str(report),
                *extra_args,
            ],
            check=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        final = Image.open(out)
        self.assertTrue(proof.is_file())
        payload = json.loads(report.read_text(encoding="utf-8"))
        return final, np.array(final), payload

    def test_default_includes_approved_background_texture_and_outer_printed_decoration(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            final, arr, payload = self._run_script(Path(tmp))

            self.assertEqual(final.size, (160, 160))
            self.assertEqual(final.mode, "L")
            self.assertEqual(sorted(set(final.getdata())), [0, 255])
            self.assertGreater(int(arr[70:104, 62:101].sum()), 0, "subject grooves should be suggested")
            self.assertGreater(int(arr[18:30, 40:120].sum()), 0, "approved background texture should be suggested")
            self.assertGreater(int(arr[4:10, 76:84].sum()), 0, "approved outer printed decoration should be suggested")
            self.assertEqual(payload["exclude_outer_radius_ratio"], 1.0)
            self.assertTrue(payload["requires_user_approval"])
            self.assertIn("includes the full printable CMYK layer", " ".join(payload["warnings"]))

    def test_explicit_object_zone_and_radius_can_suppress_background_and_outer_ring(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            final, arr, payload = self._run_script(
                Path(tmp),
                "--object-zone",
                "rect:0.30,0.20,0.70,0.76",
                "--exclude-outer-radius-ratio",
                "0.88",
            )

            self.assertEqual(final.size, (160, 160))
            self.assertEqual(final.mode, "L")
            self.assertEqual(sorted(set(final.getdata())), [0, 255])
            self.assertGreater(int(arr[70:104, 62:101].sum()), 0, "subject grooves should be suggested")
            self.assertGreater(int(arr[42:55, 52:108].sum()), 0, "subject outline should be suggested")
            self.assertEqual(int(arr[18:30, 40:120].sum()), 0, "background texture outside object zone should be suppressed")
            self.assertEqual(int(arr[4:10, 76:84].sum()), 0, "outer decoration should be suppressed only when radius excludes it")
            self.assertEqual(payload["method"], "quick_cmyk_relief_contour_suggestion")
            self.assertTrue(payload["same_canvas_as_cmyk"])
            self.assertTrue(payload["requires_user_approval"])
            self.assertGreater(payload["white_pixels"], 0)
            self.assertLess(payload["coverage_inside_print_area"], 0.20)
    def test_object_contour_zones_and_plain_zones_are_combined_not_intersected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            final, arr, payload = self._run_script(
                Path(tmp),
                "--object-contour-zone",
                "rect:0.30,0.20,0.70,0.76",
                "--object-zone",
                "rect:0.08,0.08,0.92,0.22",
                "--coverage-target",
                "0.12",
                "--line-width",
                "1",
            )

            self.assertEqual(final.size, (160, 160))
            self.assertEqual(sorted(set(final.getdata())), [0, 255])
            self.assertGreater(int(arr[70:104, 62:101].sum()), 0, "object contour zone should keep subject grooves")
            self.assertGreater(int(arr[18:30, 40:120].sum()), 0, "plain object zone should add approved background texture")
            self.assertEqual(payload["object_contour_zones"], ["rect:0.30,0.20,0.70,0.76"])

    def test_object_contour_zone_suppresses_background_noise_outside_person_silhouette(self) -> None:
        size = 180
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            cmyk_path = tmp_path / "person_CMYK_Color_Print_Layer.png"
            cmyk = Image.new("RGBA", (size, size), (82, 58, 36, 255))
            draw = ImageDraw.Draw(cmyk)

            # Background engraving/noise inside the broad object-zone. This must not become relief
            # when the person silhouette does not contain it.
            for y in range(20, 170, 14):
                draw.line((32, y, 148, y), fill=(225, 180, 96, 255), width=2)

            # Person-like closed silhouette with internal raised folds.
            draw.ellipse((52, 26, 128, 112), fill=(170, 112, 66, 255), outline=(34, 22, 14, 255), width=5)
            draw.rectangle((62, 86, 118, 154), fill=(160, 104, 62, 255), outline=(34, 22, 14, 255), width=5)
            for x in (72, 86, 100, 112):
                draw.line((x, 58, x - 8, 144), fill=(42, 24, 14, 255), width=3)
            cmyk.save(cmyk_path)

            out = tmp_path / "person_relief.png"
            report = tmp_path / "person_relief_report.json"
            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    str(cmyk_path),
                    str(out),
                    "--object-contour-zone",
                    "rect:0.18,0.08,0.82,0.92",
                    "--coverage-target",
                    "0.16",
                    "--line-width",
                    "1",
                    "--min-component-pixels",
                    "4",
                    "--report",
                    str(report),
                ],
                check=False,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            final = Image.open(out)
            arr = np.array(final)
            payload = json.loads(report.read_text(encoding="utf-8"))

            self.assertEqual(final.size, (size, size))
            self.assertEqual(sorted(set(final.getdata())), [0, 255])
            self.assertGreater(int(arr[55:145, 68:116].sum()), 0, "internal person folds should become relief")
            self.assertGreater(int(arr[28:112, 50:130].sum()), 0, "person outer contour should become relief")
            self.assertEqual(int(arr[20:25, 42:138].sum()), 0, "background noise above the silhouette should be suppressed")
            self.assertEqual(payload["object_contour_zones"], ["rect:0.18,0.08,0.82,0.92"])
            self.assertGreater(payload["object_contour_zone_pixels"], 0)

if __name__ == "__main__":
    unittest.main()