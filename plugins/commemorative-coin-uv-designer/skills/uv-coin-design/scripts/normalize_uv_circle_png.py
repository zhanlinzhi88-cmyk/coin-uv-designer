#!/usr/bin/env python3
"""Normalize a UV print layer to a square PNG with a hard circular alpha mask."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create a 1:1 square PNG whose printable area is a perfect centered circle."
    )
    parser.add_argument("input", help="Input print layer image.")
    parser.add_argument("output", help="Output PNG path.")
    parser.add_argument(
        "--size",
        type=int,
        default=0,
        help="Output square size in pixels. Defaults to the largest input side.",
    )
    parser.add_argument(
        "--circle-margin",
        type=int,
        default=0,
        help="Transparent margin inside the square canvas before the printable circle starts.",
    )
    parser.add_argument(
        "--soft-edge",
        action="store_true",
        help="Use an anti-aliased edge. Default is hard binary alpha to avoid white fringe.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    input_path = Path(args.input).expanduser().resolve()
    output_path = Path(args.output).expanduser().resolve()
    if output_path.suffix.lower() != ".png":
        raise SystemExit("Output must use .png extension.")

    with Image.open(input_path) as source:
        rgba = source.convert("RGBA")

    size = args.size if args.size > 0 else max(rgba.size)
    if size <= 0:
        raise SystemExit("Output size must be positive.")

    # Fit the source into a square without changing its aspect ratio.
    scale = min(size / rgba.width, size / rgba.height)
    resized = rgba.resize(
        (round(rgba.width * scale), round(rgba.height * scale)),
        Image.Resampling.LANCZOS,
    )
    canvas = Image.new("RGBA", (size, size), (255, 255, 255, 0))
    offset = ((size - resized.width) // 2, (size - resized.height) // 2)
    canvas.alpha_composite(resized, dest=offset)

    margin = max(args.circle_margin, 0)
    if args.soft_edge:
        supersample = 4
        mask_size = size * supersample
        scaled_margin = margin * supersample
        mask = Image.new("L", (mask_size, mask_size), 0)
        draw = ImageDraw.Draw(mask)
        draw.ellipse(
            (scaled_margin, scaled_margin, mask_size - scaled_margin - 1, mask_size - scaled_margin - 1),
            fill=255,
        )
        mask = mask.resize((size, size), Image.Resampling.LANCZOS)
    else:
        mask = Image.new("L", (size, size), 0)
        draw = ImageDraw.Draw(mask)
        draw.ellipse((margin, margin, size - margin - 1, size - margin - 1), fill=255)

    clean = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    clean.paste(canvas, (0, 0), mask)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    clean.save(output_path, format="PNG")
    print(f"normalized png: {output_path}")
    print(f"canvas: {size}x{size}")
    edge = "soft anti-aliased" if args.soft_edge else "hard binary alpha"
    print(f"printable area: centered perfect circle, {edge}")


if __name__ == "__main__":
    main()
