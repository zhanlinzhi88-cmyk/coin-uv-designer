#!/usr/bin/env python3
"""Remove a user-approved outer border band from a UV CMYK print candidate.

Use this only when the user explicitly says the outer ring is unwanted physical
border or rim-like residue and the interior design itself is approved. The tool
crops the approved inner disk by radius and remaps that whole inner disk to the
final circle. It does not invent pixels or locally stretch only a few points.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from PIL import Image


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Remove an approved unwanted outer circular border band by remapping the inner disk."
    )
    parser.add_argument("input", help="Approved raw CMYK candidate image containing an unwanted outer border band.")
    parser.add_argument("output", help="Output RGBA PNG with the inner artwork remapped to the full circle.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--inner-radius-ratio",
        type=float,
        help="Source radius fraction to keep, for example 0.88 keeps the inner 88%% and removes the outer 12%%.",
    )
    group.add_argument(
        "--remove-outer-percent",
        type=float,
        help="Outer radial percent to remove, for example 12 removes the outside 12%% radius band.",
    )
    parser.add_argument(
        "--size",
        type=int,
        default=0,
        help="Output square size in pixels. Defaults to the input size.",
    )
    parser.add_argument(
        "--circle-margin",
        type=int,
        default=0,
        help="Transparent margin inside the output square before the circular artwork starts.",
    )
    parser.add_argument(
        "--report",
        help="Optional JSON report path.",
    )
    return parser.parse_args()


def clamp(value: int) -> int:
    return max(0, min(255, value))


def sample_rgba_bilinear(rgba: Image.Image, x: float, y: float) -> tuple[int, int, int, int]:
    width, height = rgba.size
    x = max(0.0, min(width - 1.0, x))
    y = max(0.0, min(height - 1.0, y))
    x0 = int(math.floor(x))
    y0 = int(math.floor(y))
    x1 = min(width - 1, x0 + 1)
    y1 = min(height - 1, y0 + 1)
    fx = x - x0
    fy = y - y0
    pixels = rgba.load()
    result = []
    for channel in range(4):
        top = pixels[x0, y0][channel] * (1.0 - fx) + pixels[x1, y0][channel] * fx
        bottom = pixels[x0, y1][channel] * (1.0 - fx) + pixels[x1, y1][channel] * fx
        result.append(clamp(int(round(top * (1.0 - fy) + bottom * fy))))
    return tuple(result)  # type: ignore[return-value]


def expected_circle_alpha(size: int, margin: int) -> Image.Image:
    center = (size - 1) / 2
    radius = max(0.0, center - margin)
    alpha = Image.new("L", (size, size), 0)
    pixels = alpha.load()
    radius_squared = radius * radius
    for y in range(size):
        dy = y - center
        for x in range(size):
            dx = x - center
            if dx * dx + dy * dy <= radius_squared:
                pixels[x, y] = 255
    return alpha


def mismatch_count(actual: Image.Image, expected: Image.Image) -> int:
    actual_bytes = actual.tobytes()
    expected_bytes = expected.tobytes()
    return sum(1 for left, right in zip(actual_bytes, expected_bytes) if left != right)


def ratio_from_args(args: argparse.Namespace) -> float:
    if args.inner_radius_ratio is not None:
        ratio = args.inner_radius_ratio
    else:
        ratio = 1.0 - (args.remove_outer_percent / 100.0)
    if ratio < 0.5 or ratio > 0.98:
        raise SystemExit("Border removal ratio must keep between 50% and 98% of the source radius.")
    return ratio


def remove_outer_border_band(args: argparse.Namespace) -> tuple[Image.Image, dict[str, object]]:
    with Image.open(args.input) as image:
        source = image.convert("RGBA")

    source_width, source_height = source.size
    if source_width != source_height:
        raise SystemExit("remove_uv_outer_border_band.py requires a square input image.")

    output_size = args.size or source_width
    if output_size <= 0:
        raise SystemExit("Output size must be positive.")
    if args.circle_margin < 0 or args.circle_margin >= output_size // 2:
        raise SystemExit("--circle-margin must leave a visible circular artwork area.")

    inner_ratio = ratio_from_args(args)
    source_center = (source_width - 1) / 2
    source_radius = source_center - args.circle_margin
    source_inner_radius = source_radius * inner_ratio
    output_center = (output_size - 1) / 2
    output_radius = output_center - args.circle_margin
    if source_inner_radius <= 1 or output_radius <= 1:
        raise SystemExit("Border removal leaves no usable artwork radius.")

    output = Image.new("RGBA", (output_size, output_size), (0, 0, 0, 0))
    out_pixels = output.load()
    output_radius_squared = output_radius * output_radius

    for y in range(output_size):
        dy = y - output_center
        for x in range(output_size):
            dx = x - output_center
            distance_squared = dx * dx + dy * dy
            if distance_squared > output_radius_squared:
                continue
            target_distance = math.sqrt(distance_squared)
            if target_distance == 0:
                source_x = source_center
                source_y = source_center
            else:
                scale = source_inner_radius / output_radius
                source_x = source_center + dx * scale
                source_y = source_center + dy * scale
            red, green, blue, _alpha = sample_rgba_bilinear(source, source_x, source_y)
            out_pixels[x, y] = (red, green, blue, 255)

    expected_alpha = expected_circle_alpha(output_size, args.circle_margin)
    actual_alpha = output.getchannel("A")
    mismatch = mismatch_count(actual_alpha, expected_alpha)
    report = {
        "method": "inner_disk_radius_remap",
        "input": str(Path(args.input)),
        "output": str(Path(args.output)),
        "input_size": [source_width, source_height],
        "output_size": [output_size, output_size],
        "inner_radius_ratio": round(inner_ratio, 6),
        "remove_outer_percent": round((1.0 - inner_ratio) * 100.0, 4),
        "source_radius_px": round(source_radius, 4),
        "source_inner_radius_px": round(source_inner_radius, 4),
        "removed_outer_band_px": round(source_radius - source_inner_radius, 4),
        "circle_margin_px": args.circle_margin,
        "final_circle_alpha_mismatch_pixels": mismatch,
        "pixel_perfect_circle_alpha": mismatch == 0,
        "approval_rule": (
            "Use only after explicit user approval that the outer band is an unwanted physical/rim-like border. "
            "Do not use on approved printed decorative rings or text bands."
        ),
    }
    return output, report


def main() -> None:
    args = parse_args()
    output, report = remove_outer_border_band(args)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output.save(output_path, format="PNG")
    if args.report:
        report_path = Path(args.report)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    main()