#!/usr/bin/env python3
"""Regression tests for UV print background removal."""

from __future__ import annotations

import subprocess
import sys
import unittest
import uuid
from pathlib import Path

from PIL import Image, ImageDraw


SCRIPT = Path(__file__).with_name("remove_uv_print_background.py")


class RemoveUvPrintBackgroundTests(unittest.TestCase):
    def setUp(self) -> None:
        self.work_dir = Path.cwd() / "qa_tmp_tests" / f"remove_bg_{uuid.uuid4().hex}"
        self.work_dir.mkdir(parents=True, exist_ok=True)

    def tearDown(self) -> None:
        for path in sorted(self.work_dir.rglob("*"), reverse=True):
            if path.is_file():
                path.unlink()
            elif path.is_dir():
                path.rmdir()
        self.work_dir.rmdir()

    def run_script(self, source: Path, target: Path) -> None:
        subprocess.run(
            [sys.executable, str(SCRIPT), str(source), str(target)],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

    def test_removes_baked_checkerboard_without_removing_internal_white(self) -> None:
        source = self.work_dir / "checker_candidate.png"
        target = self.work_dir / "checker_removed.png"

        image = Image.new("RGB", (96, 96), "white")
        draw = ImageDraw.Draw(image)
        for y in range(0, 96, 8):
            for x in range(0, 96, 8):
                color = (232, 232, 232) if (x // 8 + y // 8) % 2 else (255, 255, 255)
                draw.rectangle((x, y, x + 7, y + 7), fill=color)
        draw.ellipse((8, 8, 88, 88), fill=(178, 137, 42), outline=(70, 45, 10), width=2)
        draw.rectangle((38, 38, 58, 58), fill=(255, 255, 255))
        image.save(source)

        self.run_script(source, target)

        with Image.open(target) as result:
            rgba = result.convert("RGBA")
            alpha = rgba.getchannel("A")
            self.assertEqual(alpha.getpixel((0, 0)), 0)
            self.assertEqual(alpha.getpixel((95, 95)), 0)
            self.assertEqual(alpha.getpixel((48, 48)), 255)
            self.assertEqual(rgba.getpixel((48, 48))[:3], (255, 255, 255))

    def test_keeps_existing_transparent_alpha(self) -> None:
        source = self.work_dir / "transparent_candidate.png"
        target = self.work_dir / "transparent_removed.png"

        image = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        draw.ellipse((4, 4, 60, 60), fill=(210, 160, 50, 255))
        image.save(source)

        self.run_script(source, target)

        with Image.open(target) as result:
            alpha = result.convert("RGBA").getchannel("A")
            self.assertEqual(alpha.getpixel((0, 0)), 0)
            self.assertEqual(alpha.getpixel((32, 32)), 255)


if __name__ == "__main__":
    unittest.main()
