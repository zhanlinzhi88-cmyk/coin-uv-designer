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

SCRIPT = Path(__file__).with_name("prepare_ai_relief_linework_channel.py")


class PrepareAiReliefLineworkChannelTest(unittest.TestCase):
    def test_aligns_binary_linework_to_cmyk_canvas_and_masks_outer_ring(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            cmyk = Image.new("RGBA", (100, 100), (120, 90, 50, 0))
            alpha = Image.new("L", (100, 100), 0)
            draw_a = ImageDraw.Draw(alpha)
            draw_a.ellipse((0, 0, 99, 99), fill=255)
            cmyk.putalpha(alpha)
            cmyk_path = tmp_path / "cmyk.png"
            cmyk.save(cmyk_path)

            ai = Image.new("L", (50, 50), 0)
            draw = ImageDraw.Draw(ai)
            draw.line((8, 25, 42, 25), fill=220, width=3)
            draw.ellipse((1, 1, 48, 48), outline=255, width=2)
            ai_path = tmp_path / "ai.png"
            ai.save(ai_path)

            out = tmp_path / "out.png"
            proof = tmp_path / "proof.png"
            report = tmp_path / "report.json"
            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    str(ai_path),
                    str(cmyk_path),
                    str(out),
                    "--threshold",
                    "100",
                    "--exclude-outer-radius-ratio",
                    "0.90",
                    "--overlay-proof",
                    str(proof),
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
            self.assertEqual(final.size, (100, 100))
            self.assertEqual(final.mode, "L")
            values = sorted(set(final.getdata()))
            self.assertEqual(values, [0, 255])
            arr = np.array(final)
            self.assertGreater(int(arr[50, 25:75].sum()), 0, "center line should remain after resize")
            self.assertEqual(int(arr[2, 50]), 0, "outer ring should be excluded")
            self.assertTrue(proof.is_file())
            self.assertTrue(report.is_file())

    def test_semantic_area_mask_keeps_filled_relief_and_removes_outer_line_band(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            cmyk = Image.new("RGBA", (100, 100), (120, 90, 50, 0))
            alpha = Image.new("L", (100, 100), 0)
            draw_a = ImageDraw.Draw(alpha)
            draw_a.ellipse((0, 0, 99, 99), fill=255)
            cmyk.putalpha(alpha)
            cmyk_path = tmp_path / "cmyk.png"
            cmyk.save(cmyk_path)

            ai = Image.new("L", (100, 100), 0)
            draw = ImageDraw.Draw(ai)
            draw.rectangle((36, 32, 64, 68), fill=255)
            draw.ellipse((2, 2, 97, 97), outline=255, width=3)
            ai_path = tmp_path / "ai_area_mask.png"
            ai.save(ai_path)

            out = tmp_path / "out.png"
            proof = tmp_path / "proof.png"
            removed = tmp_path / "removed.png"
            report = tmp_path / "report.json"
            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    str(ai_path),
                    str(cmyk_path),
                    str(out),
                    "--threshold",
                    "100",
                    "--exclude-outer-radius-ratio",
                    "1.0",
                    "--remove-outer-line-band",
                    "46.5,50.5",
                    "--removed-line-proof",
                    str(removed),
                    "--overlay-proof",
                    str(proof),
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
            self.assertEqual(final.size, (100, 100))
            self.assertEqual(final.mode, "L")
            self.assertEqual(sorted(set(final.getdata())), [0, 255])
            arr = np.array(final)
            self.assertGreater(int(arr[38:62, 40:60].sum()), 0, "filled relief mass should remain")
            self.assertEqual(int(arr[2, 50]), 0, "unwanted outer circle line should be removed")
            self.assertTrue(proof.is_file())
            self.assertTrue(removed.is_file())
            payload = json.loads(report.read_text(encoding="utf-8"))
            self.assertEqual(payload["remove_outer_line_bands"], [[46.5, 50.5]])
            self.assertGreater(payload["removed_outer_line_white_pixels"], 0)
            self.assertEqual(payload["channel_type"], "semantic_area_mask")

if __name__ == "__main__":
    unittest.main()