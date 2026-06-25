#!/usr/bin/env python3
"""Remove edge-connected preview background from a UV CMYK print candidate.

This tool is intentionally separate from normalize_uv_circle_png.py. It only
creates transparent exterior pixels from a raw candidate image. Cropping,
circle fitting, and hard production alpha are handled by the normalizer after
the user has approved the raw CMYK candidate.
"""

from __future__ import annotations

import argparse
from collections import deque
import json
from pathlib import Path

from PIL import Image


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Remove edge-connected white, gray, or checkerboard preview "
            "background from a UV print candidate PNG."
        )
    )
    parser.add_argument("input", help="Raw approved CMYK candidate image.")
    parser.add_argument("output", help="RGBA PNG with transparent exterior.")
    parser.add_argument(
        "--tolerance",
        type=int,
        default=34,
        help="Per-channel color tolerance against corner background samples.",
    )
    parser.add_argument(
        "--corner-sample",
        type=int,
        default=12,
        help="Corner patch size used to learn the background colors.",
    )
    parser.add_argument(
        "--alpha-threshold",
        type=int,
        default=8,
        help="Alpha at or below this value is treated as transparent.",
    )
    parser.add_argument(
        "--report",
        help="Optional JSON report path.",
    )
    return parser.parse_args()


def corner_sample_boxes(width: int, height: int, size: int) -> list[tuple[int, int, int, int]]:
    sample = max(1, min(size, width, height, max(1, width // 4), max(1, height // 4)))
    return [
        (0, 0, sample, sample),
        (width - sample, 0, width, sample),
        (0, height - sample, sample, height),
        (width - sample, height - sample, width, height),
    ]


def unique_corner_colors(rgba: Image.Image, sample_size: int) -> list[tuple[int, int, int]]:
    width, height = rgba.size
    pixels = rgba.load()
    colors: set[tuple[int, int, int]] = set()
    for left, top, right, bottom in corner_sample_boxes(width, height, sample_size):
        for y in range(top, bottom):
            for x in range(left, right):
                r, g, b, _alpha = pixels[x, y]
                colors.add((r, g, b))
    return sorted(colors)


def similar_to_any(
    rgb: tuple[int, int, int],
    samples: list[tuple[int, int, int]],
    tolerance: int,
) -> bool:
    r, g, b = rgb
    for sr, sg, sb in samples:
        if abs(r - sr) <= tolerance and abs(g - sg) <= tolerance and abs(b - sb) <= tolerance:
            return True
    return False


def has_useful_alpha(rgba: Image.Image, alpha_threshold: int) -> bool:
    alpha = rgba.getchannel("A")
    extrema = alpha.getextrema()
    if extrema[0] > alpha_threshold:
        return False
    width, height = rgba.size
    corners = [
        alpha.getpixel((0, 0)),
        alpha.getpixel((width - 1, 0)),
        alpha.getpixel((0, height - 1)),
        alpha.getpixel((width - 1, height - 1)),
    ]
    return any(value <= alpha_threshold for value in corners)


def apply_existing_alpha(rgba: Image.Image, alpha_threshold: int) -> tuple[Image.Image, dict[str, object]]:
    output = rgba.copy()
    alpha = output.getchannel("A").point(lambda value: 0 if value <= alpha_threshold else value)
    output.putalpha(alpha)
    extrema = alpha.getextrema()
    width, height = output.size
    report = {
        "method": "existing_alpha",
        "size": [width, height],
        "alpha_extrema": list(extrema),
        "removed_pixel_count": sum(1 for value in alpha.getdata() if value == 0),
    }
    return output, report


def edge_seed_points(width: int, height: int) -> list[tuple[int, int]]:
    points: list[tuple[int, int]] = []
    for x in range(width):
        points.append((x, 0))
        points.append((x, height - 1))
    for y in range(1, height - 1):
        points.append((0, y))
        points.append((width - 1, y))
    return points


def flood_edge_background(
    rgba: Image.Image,
    samples: list[tuple[int, int, int]],
    tolerance: int,
) -> list[bytearray]:
    width, height = rgba.size
    pixels = rgba.load()
    visited = [bytearray(width) for _ in range(height)]
    queue: deque[tuple[int, int]] = deque()

    for x, y in edge_seed_points(width, height):
        if visited[y][x]:
            continue
        r, g, b, _alpha = pixels[x, y]
        if similar_to_any((r, g, b), samples, tolerance):
            visited[y][x] = 1
            queue.append((x, y))

    while queue:
        x, y = queue.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if nx < 0 or ny < 0 or nx >= width or ny >= height or visited[ny][nx]:
                continue
            r, g, b, _alpha = pixels[nx, ny]
            if similar_to_any((r, g, b), samples, tolerance):
                visited[ny][nx] = 1
                queue.append((nx, ny))
    return visited


def apply_background_mask(
    rgba: Image.Image,
    mask: list[bytearray],
    alpha_threshold: int,
) -> tuple[Image.Image, int]:
    output = rgba.copy()
    pixels = output.load()
    width, height = output.size
    removed = 0
    for y in range(height):
        row = mask[y]
        for x in range(width):
            r, g, b, alpha = pixels[x, y]
            if row[x] or alpha <= alpha_threshold:
                pixels[x, y] = (r, g, b, 0)
                removed += 1
            else:
                pixels[x, y] = (r, g, b, 255)
    return output, removed


def remove_background(args: argparse.Namespace) -> tuple[Image.Image, dict[str, object]]:
    source = Path(args.input)
    with Image.open(source) as image:
        rgba = image.convert("RGBA")

    if has_useful_alpha(rgba, args.alpha_threshold):
        return apply_existing_alpha(rgba, args.alpha_threshold)

    samples = unique_corner_colors(rgba, args.corner_sample)
    mask = flood_edge_background(rgba, samples, args.tolerance)
    output, removed = apply_background_mask(rgba, mask, args.alpha_threshold)
    alpha = output.getchannel("A")
    width, height = output.size
    report = {
        "method": "edge_flood_corner_samples",
        "size": [width, height],
        "corner_sample_size": args.corner_sample,
        "tolerance": args.tolerance,
        "corner_color_count": len(samples),
        "removed_pixel_count": removed,
        "alpha_extrema": list(alpha.getextrema()),
        "alpha_bbox": list(alpha.getbbox() or []),
    }
    return output, report


def main() -> None:
    args = parse_args()
    output, report = remove_background(args)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output.save(output_path, format="PNG")
    report["output"] = str(output_path)

    if args.report:
        report_path = Path(args.report)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    main()
