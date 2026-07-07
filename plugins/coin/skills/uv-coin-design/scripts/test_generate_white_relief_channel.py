#!/usr/bin/env python3
from __future__ import annotations

import unittest

import numpy as np

from generate_white_relief_channel import build_white_mask


class GenerateWhiteReliefChannelTest(unittest.TestCase):
    def test_raised_build_selects_texture_not_broad_brightness(self) -> None:
        rgba = np.zeros((128, 128, 4), dtype=np.uint8)
        rgba[:, :, 3] = 255
        rgba[:, :, :3] = [70, 55, 40]
        rgba[24:104, 24:104, :3] = [220, 190, 125]
        for x in range(38, 91, 13):
            rgba[30:98, x : x + 2, :3] = [75, 50, 30]
        for y in range(42, 87, 18):
            rgba[y : y + 2, 32:96, :3] = [245, 225, 165]

        flat = build_white_mask(
            rgba,
            "flat_white_support",
            None,
            None,
            raised_coverage_target=0.14,
            raised_exclude_outer_radius_ratio=1.0,
            raised_min_luma=34.0,
            close_size=3,
        )
        raised = build_white_mask(
            rgba,
            "raised_white_build",
            None,
            None,
            raised_coverage_target=0.12,
            raised_exclude_outer_radius_ratio=1.0,
            raised_min_luma=34.0,
            close_size=3,
        )

        flat_coverage = (flat == 255).sum() / (rgba[:, :, 3] > 0).sum()
        raised_coverage = (raised == 255).sum() / (rgba[:, :, 3] > 0).sum()

        self.assertGreater(flat_coverage, 0.35)
        self.assertLess(raised_coverage, flat_coverage * 0.75)
        self.assertEqual(int(raised[70, 70]), 0, "flat bright object interiors should not become raised fill")
        self.assertGreater(int(raised[:, 38:42].sum()), 0, "object texture lines should contribute to relief")

    def test_raised_build_respects_explicit_subject_zone(self) -> None:
        rgba = np.zeros((128, 128, 4), dtype=np.uint8)
        rgba[:, :, 3] = 255
        rgba[:, :, :3] = [80, 62, 45]

        # Background texture outside the subject zone: strong lines that must be ignored.
        for y in range(12, 116, 8):
            rgba[y : y + 2, 8:120, :3] = [230, 190, 120]

        # Subject object inside zone: vertical grooves that should be selected.
        rgba[36:96, 42:86, :3] = [185, 135, 78]
        for x in range(48, 81, 8):
            rgba[38:94, x : x + 2, :3] = [55, 35, 20]

        subject_zone = np.zeros((128, 128), dtype=bool)
        subject_zone[32:100, 36:92] = True

        raised = build_white_mask(
            rgba,
            "raised_white_build",
            None,
            None,
            raised_coverage_target=0.10,
            raised_exclude_outer_radius_ratio=1.0,
            raised_min_luma=20.0,
            close_size=3,
            subject_zone_mask=subject_zone,
        )

        self.assertEqual(int(raised[16, 64]), 0, "background texture outside subject zone must not become relief")
        self.assertGreater(int(raised[64, 48:52].sum()), 0, "subject grooves inside zone should become relief")


if __name__ == "__main__":
    unittest.main()