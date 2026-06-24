#!/usr/bin/env python3
"""Generate a binary white/relief channel from an approved CMYK UV print layer."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter


WHITE_MODES = {"flat_white_support", "raised_white_build"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create a pure black/white white-channel PNG from a matching CMYK print layer."
    )
    parser.add_argument("cmyk_layer", help="Approved CMYK Color Print Layer PNG.")
    parser.add_argument("out", help="Output White/Raised Relief Channel PNG.")
    parser.add_argument(
        "--white-channel-mode",
        choices=sorted(WHITE_MODES),
        default="flat_white_support",
        help="Interpretation of white pixels in the output channel.",
    )
    parser.add_argument(
        "--gold-luma-threshold",
        type=float,
        default=None,
        help="Override luma threshold for gold/bronze artwork selection.",
    )
    parser.add_argument(
        "--bright-luma-threshold",
        type=float,
        default=None,
        help="Override luma threshold for bright highlight selection.",
    )
    parser.add_argument(
        "--close-size",
        type=int,
        default=3,
        help="Odd pixel size for closing small gaps in selected text/lines. Use 1 to disable.",
    )
    return parser.parse_args()


def odd_filter_size(value: int) -> int:
    if value <= 1:
        return 1
    return value if value % 2 == 1 else value + 1


def build_white_mask(
    rgba: np.ndarray,
    mode: str,
    gold_luma_threshold: float | None,
    bright_luma_threshold: float | None,
) -> np.ndarray:
    red = rgba[:, :, 0].astype(np.int16)
    green = rgba[:, :, 1].astype(np.int16)
    blue = rgba[:, :, 2].astype(np.int16)
    alpha = rgba[:, :, 3]
    inside = alpha > 0
    luma = 0.299 * red + 0.587 * green + 0.114 * blue
    saturation = np.maximum.reduce([red, green, blue]) - np.minimum.reduce([red, green, blue])

    if mode == "raised_white_build":
        gold_threshold = 125.0 if gold_luma_threshold is None else gold_luma_threshold
        bright_threshold = 172.0 if bright_luma_threshold is None else bright_luma_threshold
        cream_threshold = 188.0
    else:
        gold_threshold = 105.0 if gold_luma_threshold is None else gold_luma_threshold
        bright_threshold = 150.0 if bright_luma_threshold is None else bright_luma_threshold
        cream_threshold = 168.0

    gold_art = (
        inside
        & (red > 85)
        & (green > 60)
        & (red > blue + 18)
        & (green > blue + 2)
        & (luma > gold_threshold)
        & (saturation > 24)
    )
    bright_art = inside & (luma > bright_threshold) & (red > 100) & (green > 75)
    cream_highlights = inside & (luma > cream_threshold) & (saturation > 12)
    return (gold_art | bright_art | cream_highlights).astype(np.uint8) * 255


def main() -> None:
    args = parse_args()
    input_path = Path(args.cmyk_layer).expanduser().resolve()
    output_path = Path(args.out).expanduser().resolve()
    if output_path.suffix.lower() != ".png":
        raise SystemExit("Output must use .png extension.")

    with Image.open(input_path) as source:
        rgba_image = source.convert("RGBA")
        rgba = np.array(rgba_image)

    mask = build_white_mask(
        rgba,
        args.white_channel_mode,
        args.gold_luma_threshold,
        args.bright_luma_threshold,
    )
    mask_image = Image.fromarray(mask, "L")
    close_size = odd_filter_size(args.close_size)
    if close_size > 1:
        mask_image = mask_image.filter(ImageFilter.MaxFilter(close_size)).filter(ImageFilter.MinFilter(close_size))

    inside = Image.fromarray(((rgba[:, :, 3] > 0).astype(np.uint8) * 255), "L")
    final_array = np.minimum(np.array(mask_image), np.array(inside)).astype(np.uint8)
    final = Image.fromarray(final_array, "L")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    final.save(output_path, format="PNG")

    visible_pixels = int((rgba[:, :, 3] > 0).sum())
    white_pixels = int((final_array == 255).sum())
    coverage = white_pixels / visible_pixels if visible_pixels else 0.0
    print(f"white channel: {output_path}")
    print(f"mode: {args.white_channel_mode}")
    print(f"canvas: {final.width}x{final.height}")
    print(f"white coverage inside print area: {coverage:.2%}")
    print("colors: binary black/white")


if __name__ == "__main__":
    main()
