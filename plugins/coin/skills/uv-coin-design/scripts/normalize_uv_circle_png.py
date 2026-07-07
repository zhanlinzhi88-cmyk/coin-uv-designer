#!/usr/bin/env python3
"""Lock a UV print layer to a square PNG with a hard circular alpha mask.

This tool fixes production geometry only. It does not make a CMYK master acceptable
when the printable artwork already contains a real white/pale ring. Standard production
uses alpha-boundary circle-fit plus full-radius ray-stretch: for each deficient
angular ray, stretch the whole radius proportionally to the target circle. Use
whole-image global-affine scaling only as an explicit exception for slight ellipse
correction when the user accepts that tradeoff.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw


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
        help="Use an anti-aliased edge for previews. Do not use for final CMYK production files.",
    )
    parser.add_argument(
        "--bleed-scale",
        type=float,
        default=1.0,
        help="Scale full-bleed artwork before applying the circle mask. Not a repair for a real white rim inside the art.",
    )
    parser.add_argument(
        "--trim-to-artwork-edge",
        action="store_true",
        help=(
            "Crop to the non-transparent artwork bounds before fitting. Use for "
            "CMYK print art that already excludes the physical metal border and "
            "should touch the output canvas edge."
        ),
    )
    parser.add_argument(
        "--trim-fit-mode",
        choices=("circle-fit", "bbox"),
        default="circle-fit",
        help=(
            "How to locate the artwork before trim. circle-fit uses alpha boundary "
            "pixels to fit a circle center/radius; bbox uses the older alpha bounds."
        ),
    )
    parser.add_argument(
        "--roundness-report",
        help="Optional JSON path for pixel-level crop and final alpha roundness details.",
    )
    parser.add_argument(
        "--alpha-threshold",
        type=int,
        default=8,
        help="Alpha value above which a pixel counts as artwork for --trim-to-artwork-edge.",
    )
    parser.add_argument(
        "--edge-bleed-pixels",
        type=int,
        default=24,
        help=(
            "For hard production alpha, extend nearby artwork color into transparent "
            "edge gaps before applying the circular alpha mask."
        ),
    )
    parser.add_argument(
        "--edge-bleed-alpha-threshold",
        type=int,
        default=254,
        help=(
            "Pixels at or below this alpha are treated as edge gaps during edge bleed. "
            "Use 254 to remove chroma-key matte fringe before hardening alpha."
        ),
    )
    parser.add_argument(
        "--edge-fit-mode",
        choices=("ray-stretch", "edge-stretch", "global-affine", "radial-warp", "edge-bleed", "none"),
        default="ray-stretch",
        help=(
            "How to fit AI artwork with an imperfect circular edge into the final "
            "production circle. ray-stretch is the default production path and "
            "proportionally stretches the whole deficient radius to the target circle; "
            "none only applies a hard circular alpha mask when the source already reaches the circle; "
            "edge-stretch extends only deficient outer-edge pixels and is kept for comparison only; "
            "global-affine applies one whole-image x/y scale like Photoshop Transform "
            "for explicit user-approved slight ellipse correction; radial-warp and edge-bleed are legacy repair "
            "modes and should not be standard production choices."
        ),
    )
    parser.add_argument(
        "--global-affine-max-axis-correction-percent",
        type=float,
        default=2.0,
        help=(
            "Maximum whole-image x/y correction allowed for global-affine mode, "
            "measured from the source artwork alpha bbox. Use 0 to disable this guard."
        ),
    )
    parser.add_argument(
        "--ray-stretch-samples",
        type=int,
        default=1440,
        help="Number of angular samples used to measure deficient radius gaps for ray-stretch.",
    )
    parser.add_argument(
        "--ray-stretch-alpha-threshold",
        type=int,
        default=128,
        help="Alpha threshold used to measure the source contour for ray-stretch.",
    )
    parser.add_argument(
        "--ray-stretch-max-pixels",
        type=float,
        default=16.0,
        help="Maximum full-radius stretch gap allowed before rejecting the source as too incomplete.",
    )
    parser.add_argument(
        "--edge-stretch-samples",
        type=int,
        default=1440,
        help="Number of angular samples used to measure deficient edge pixels for edge-stretch.",
    )
    parser.add_argument(
        "--edge-stretch-alpha-threshold",
        type=int,
        default=128,
        help="Alpha threshold used to measure the source contour for edge-stretch.",
    )
    parser.add_argument(
        "--edge-stretch-source-band-pixels",
        type=float,
        default=8.0,
        help="Visible outer band width to stretch into deficient edge gaps.",
    )
    parser.add_argument(
        "--edge-stretch-max-pixels",
        type=float,
        default=16.0,
        help="Maximum outward edge stretch allowed before rejecting the source as too incomplete.",
    )
    parser.add_argument(
        "--radial-warp-samples",
        type=int,
        default=1440,
        help="Number of angular samples used to measure the source contour for radial-warp.",
    )
    parser.add_argument(
        "--radial-warp-alpha-threshold",
        type=int,
        default=128,
        help="Alpha threshold used to measure the source contour for radial-warp.",
    )
    parser.add_argument(
        "--radial-warp-inner-ratio",
        type=float,
        default=0.0,
        help=(
            "Radius ratio that remains unwarped in radial-warp mode. "
            "Use 0 for full radial normalization; use a high value such as 0.92 "
            "only when preserving the interior is more important than a smooth outer transition."
        ),
    )
    return parser.parse_args()


def artwork_bbox(rgba: Image.Image, alpha_threshold: int) -> tuple[int, int, int, int]:
    alpha = rgba.getchannel("A").point(lambda value: 255 if value > alpha_threshold else 0)
    bbox = alpha.getbbox()
    if bbox is None:
        raise SystemExit("Input has no visible artwork after alpha thresholding.")
    left, top, right, bottom = bbox
    return left, top, right, bottom


def solve_3x3(matrix: list[list[float]], vector: list[float]) -> tuple[float, float, float]:
    rows = [matrix[index][:] + [vector[index]] for index in range(3)]
    for column in range(3):
        pivot = max(range(column, 3), key=lambda row: abs(rows[row][column]))
        if abs(rows[pivot][column]) < 1e-9:
            raise SystemExit("Could not solve circle fit from alpha boundary pixels.")
        if pivot != column:
            rows[column], rows[pivot] = rows[pivot], rows[column]
        pivot_value = rows[column][column]
        for item in range(column, 4):
            rows[column][item] /= pivot_value
        for row in range(3):
            if row == column:
                continue
            factor = rows[row][column]
            for item in range(column, 4):
                rows[row][item] -= factor * rows[column][item]
    return rows[0][3], rows[1][3], rows[2][3]


def alpha_boundary_points(rgba: Image.Image, alpha_threshold: int) -> list[tuple[int, int]]:
    alpha = rgba.getchannel("A")
    width, height = alpha.size
    px = alpha.load()
    points: list[tuple[int, int]] = []
    for y in range(height):
        for x in range(width):
            if px[x, y] <= alpha_threshold:
                continue
            is_boundary = x == 0 or y == 0 or x == width - 1 or y == height - 1
            if not is_boundary:
                for ny in (y - 1, y, y + 1):
                    for nx in (x - 1, x, x + 1):
                        if nx == x and ny == y:
                            continue
                        if px[nx, ny] <= alpha_threshold:
                            is_boundary = True
                            break
                    if is_boundary:
                        break
            if is_boundary:
                points.append((x, y))
    return points


def fit_circle_to_alpha_boundary(
    rgba: Image.Image,
    alpha_threshold: int,
) -> tuple[float, float, float, dict[str, float | int]]:
    points = alpha_boundary_points(rgba, alpha_threshold)
    if len(points) < 36:
        raise SystemExit("Need at least 36 alpha boundary pixels for circle-fit trim.")

    bbox = artwork_bbox(rgba, alpha_threshold)
    rough_center_x = (bbox[0] + bbox[2] - 1) / 2
    rough_center_y = (bbox[1] + bbox[3] - 1) / 2
    distances = sorted(math.hypot(x - rough_center_x, y - rough_center_y) for x, y in points)
    cutoff = distances[max(0, int(len(distances) * 0.55) - 1)]
    outer_points = [
        (float(x), float(y))
        for x, y in points
        if math.hypot(x - rough_center_x, y - rough_center_y) >= cutoff
    ]
    if len(outer_points) < 36:
        outer_points = [(float(x), float(y)) for x, y in points]

    sum_x = sum_y = sum_xx = sum_yy = sum_xy = 0.0
    sum_r2 = sum_xr2 = sum_yr2 = 0.0
    for x, y in outer_points:
        xx = x * x
        yy = y * y
        r2 = xx + yy
        sum_x += x
        sum_y += y
        sum_xx += xx
        sum_yy += yy
        sum_xy += x * y
        sum_r2 += r2
        sum_xr2 += x * r2
        sum_yr2 += y * r2
    count = float(len(outer_points))
    d_value, e_value, f_value = solve_3x3(
        [
            [sum_xx, sum_xy, sum_x],
            [sum_xy, sum_yy, sum_y],
            [sum_x, sum_y, count],
        ],
        [-sum_xr2, -sum_yr2, -sum_r2],
    )
    center_x = -d_value / 2
    center_y = -e_value / 2
    radius_sq = center_x * center_x + center_y * center_y - f_value
    if radius_sq <= 0:
        raise SystemExit("Circle fit produced a non-positive radius.")
    radius = math.sqrt(radius_sq)
    errors = [abs(math.hypot(x - center_x, y - center_y) - radius) for x, y in outer_points]
    errors_sorted = sorted(errors)
    p95 = errors_sorted[min(len(errors_sorted) - 1, int(len(errors_sorted) * 0.95))]
    p99 = errors_sorted[min(len(errors_sorted) - 1, int(len(errors_sorted) * 0.99))]
    stats: dict[str, float | int] = {
        "boundary_points": len(points),
        "outer_boundary_points": len(outer_points),
        "fit_center_x": round(center_x, 4),
        "fit_center_y": round(center_y, 4),
        "fit_radius_px": round(radius, 4),
        "fit_radial_error_p95_px": round(p95, 4),
        "fit_radial_error_p99_px": round(p99, 4),
        "fit_radial_error_max_px": round(max(errors), 4),
    }
    return center_x, center_y, radius, stats


def circle_fit_bbox(
    rgba: Image.Image,
    alpha_threshold: int,
) -> tuple[tuple[int, int, int, int], dict[str, float | int]]:
    center_x, center_y, radius, stats = fit_circle_to_alpha_boundary(rgba, alpha_threshold)
    left = round(center_x - radius)
    top = round(center_y - radius)
    side = round(radius * 2)
    if side <= 0:
        raise SystemExit("Circle-fit trim produced a non-positive side length.")
    return (left, top, left + side, top + side), stats


def crop_with_transparent_padding(rgba: Image.Image, bbox: tuple[int, int, int, int]) -> Image.Image:
    left, top, right, bottom = bbox
    width = right - left
    height = bottom - top
    if width <= 0 or height <= 0:
        raise SystemExit("Trim crop has non-positive dimensions.")
    output = Image.new("RGBA", (width, height), (255, 255, 255, 0))
    source_left = max(left, 0)
    source_top = max(top, 0)
    source_right = min(right, rgba.width)
    source_bottom = min(bottom, rgba.height)
    if source_left < source_right and source_top < source_bottom:
        output.alpha_composite(
            rgba.crop((source_left, source_top, source_right, source_bottom)),
            dest=(source_left - left, source_top - top),
        )
    return output


def expected_circle_alpha(size: int, margin: int) -> Image.Image:
    mask = Image.new("L", (size, size), 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse((margin, margin, size - margin - 1, size - margin - 1), fill=255)
    return mask


def circle_alpha_mismatch_count(alpha: Image.Image, expected: Image.Image) -> int:
    if alpha.size != expected.size:
        raise SystemExit("Alpha size mismatch while checking final circle mask.")
    return sum(1 for actual, wanted in zip(alpha.tobytes(), expected.tobytes()) if actual != wanted)


def square_bbox(bbox: tuple[int, int, int, int], size: tuple[int, int]) -> tuple[int, int, int, int]:
    left, top, right, bottom = bbox
    width, height = size
    box_width = right - left
    box_height = bottom - top
    side = max(box_width, box_height)
    center_x = (left + right) / 2
    center_y = (top + bottom) / 2
    square_left = round(center_x - side / 2)
    square_top = round(center_y - side / 2)
    square_right = square_left + side
    square_bottom = square_top + side

    if square_left < 0:
        square_right -= square_left
        square_left = 0
    if square_top < 0:
        square_bottom -= square_top
        square_top = 0
    if square_right > width:
        shift = square_right - width
        square_left -= shift
        square_right = width
    if square_bottom > height:
        shift = square_bottom - height
        square_top -= shift
        square_bottom = height

    square_left = max(square_left, 0)
    square_top = max(square_top, 0)
    square_right = min(square_right, width)
    square_bottom = min(square_bottom, height)
    return square_left, square_top, square_right, square_bottom


def shifted_rgba(image: Image.Image, dx: int, dy: int) -> Image.Image:
    width, height = image.size
    shifted = Image.new("RGBA", image.size, (0, 0, 0, 0))
    source_left = max(0, -dx)
    source_top = max(0, -dy)
    source_right = width - max(0, dx)
    source_bottom = height - max(0, dy)
    if source_left >= source_right or source_top >= source_bottom:
        return shifted
    dest = (max(0, dx), max(0, dy))
    shifted.alpha_composite(
        image.crop((source_left, source_top, source_right, source_bottom)),
        dest=dest,
    )
    return shifted


def bleed_edge_colors(
    rgba: Image.Image,
    target_mask: Image.Image,
    iterations: int,
    alpha_threshold: int,
) -> Image.Image:
    """Fill transparent edge gaps from nearby artwork before hard alpha is applied."""

    if iterations <= 0:
        return rgba

    source = rgba.convert("RGBA")
    visible = ImageChops.multiply(
        target_mask,
        source.getchannel("A").point(lambda value: 255 if value > alpha_threshold else 0),
    )
    source.putalpha(visible)
    shifts = ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1))

    for _ in range(iterations):
        alpha = source.getchannel("A")
        fill_target = ImageChops.multiply(
            target_mask,
            alpha.point(lambda value: 255 if value == 0 else 0),
        )
        if fill_target.getbbox() is None:
            break

        candidate = Image.new("RGBA", source.size, (0, 0, 0, 0))
        for dx, dy in shifts:
            candidate.alpha_composite(shifted_rgba(source, dx, dy))

        fill_mask = ImageChops.multiply(
            fill_target,
            candidate.getchannel("A").point(lambda value: 255 if value > 0 else 0),
        )
        if fill_mask.getbbox() is None:
            break

        source.paste(candidate.convert("RGB"), (0, 0), fill_mask)
        source.putalpha(ImageChops.lighter(alpha, fill_mask))

    return source


def smooth_radii(radii: list[float], window: int = 9) -> list[float]:
    if window <= 1:
        return radii
    radius = window // 2
    smoothed: list[float] = []
    total = len(radii)
    for index in range(total):
        values = [radii[(index + offset) % total] for offset in range(-radius, radius + 1)]
        smoothed.append(sum(values) / len(values))
    return smoothed


def source_contour_radii(
    rgba: Image.Image,
    samples: int,
    alpha_threshold: int,
) -> list[float]:
    if samples < 36:
        raise SystemExit("--radial-warp-samples must be at least 36.")

    width, height = rgba.size
    if width != height:
        raise SystemExit("radial-warp requires a square working canvas.")

    alpha = rgba.getchannel("A").load()
    center = (width - 1) / 2
    max_radius = center
    minimum_valid_radius = max_radius * 0.25
    radii: list[float] = []

    for index in range(samples):
        theta = math.tau * index / samples
        cos_t = math.cos(theta)
        sin_t = math.sin(theta)
        found = 0.0
        for radius in range(int(math.ceil(max_radius)) + 1):
            x = round(center + cos_t * radius)
            y = round(center + sin_t * radius)
            if 0 <= x < width and 0 <= y < height and alpha[x, y] > alpha_threshold:
                found = float(radius)
        radii.append(found)

    valid = [radius for radius in radii if radius >= minimum_valid_radius]
    if not valid:
        raise SystemExit("Could not measure a visible circular contour for radial-warp.")

    fallback = sorted(valid)[len(valid) // 2]
    radii = [radius if radius >= minimum_valid_radius else fallback for radius in radii]
    return smooth_radii(radii)


def interpolated_radius(radii: list[float], theta: float) -> float:
    total = len(radii)
    position = (theta % math.tau) / math.tau * total
    left = int(math.floor(position)) % total
    right = (left + 1) % total
    fraction = position - math.floor(position)
    return radii[left] * (1 - fraction) + radii[right] * fraction


def sample_rgb_alpha_weighted(rgba: Image.Image, x: float, y: float) -> tuple[int, int, int]:
    width, height = rgba.size
    x = min(max(x, 0.0), width - 1.0)
    y = min(max(y, 0.0), height - 1.0)
    x0 = int(math.floor(x))
    y0 = int(math.floor(y))
    x1 = min(x0 + 1, width - 1)
    y1 = min(y0 + 1, height - 1)
    fx = x - x0
    fy = y - y0
    weighted = (
        (x0, y0, (1 - fx) * (1 - fy)),
        (x1, y0, fx * (1 - fy)),
        (x0, y1, (1 - fx) * fy),
        (x1, y1, fx * fy),
    )

    pixels = rgba.load()
    red = green = blue = total = 0.0
    fallback_red = fallback_green = fallback_blue = fallback_total = 0.0
    for px, py, weight in weighted:
        r, g, b, alpha = pixels[px, py]
        fallback_red += r * weight
        fallback_green += g * weight
        fallback_blue += b * weight
        fallback_total += weight
        visible_weight = weight * (alpha / 255)
        red += r * visible_weight
        green += g * visible_weight
        blue += b * visible_weight
        total += visible_weight

    if total <= 0:
        total = fallback_total or 1.0
        red, green, blue = fallback_red, fallback_green, fallback_blue

    return round(red / total), round(green / total), round(blue / total)

def global_affine_to_circle(
    rgba: Image.Image,
    target_mask: Image.Image,
    margin: int,
    alpha_threshold: int,
    max_axis_correction_percent: float,
) -> tuple[Image.Image, dict[str, float | int]]:
    """Apply one whole-image x/y scale so a slight ellipse fits the target circle."""

    width, height = rgba.size
    if width != height:
        raise SystemExit("global-affine requires a square working canvas.")

    left, top, right, bottom = artwork_bbox(rgba, alpha_threshold)
    source_width = right - left
    source_height = bottom - top
    if source_width <= 0 or source_height <= 0:
        raise SystemExit("Could not measure visible artwork for global-affine.")

    target_side = width - 2 * margin
    if target_side <= 0:
        raise SystemExit("Circle margin leaves no printable area for global-affine.")

    axis_correction_percent = abs(source_width - source_height) / max(source_width, source_height) * 100.0
    if max_axis_correction_percent > 0 and axis_correction_percent > max_axis_correction_percent:
        raise SystemExit(
            "global-affine correction exceeds guard: "
            f"{axis_correction_percent:.2f}% > {max_axis_correction_percent:.2f}%. "
            "Regenerate the raw CMYK source instead of stretching this candidate."
        )

    cropped = rgba.crop((left, top, right, bottom))
    resized = cropped.resize((target_side, target_side), Image.Resampling.LANCZOS)
    transformed = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    transformed.alpha_composite(resized, dest=(margin, margin))

    output = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    output.paste(transformed.convert("RGB"), (0, 0))
    output.putalpha(target_mask)
    return output, {
        "source_width": source_width,
        "source_height": source_height,
        "target_side": target_side,
        "scale_x": target_side / source_width,
        "scale_y": target_side / source_height,
        "axis_correction_percent": axis_correction_percent,
    }


def ray_stretch_to_circle(
    rgba: Image.Image,
    target_mask: Image.Image,
    samples: int,
    alpha_threshold: int,
    margin: int,
    max_stretch_px: float,
) -> tuple[Image.Image, dict[str, float | int]]:
    """Proportionally stretch each deficient full radius to the target circle."""

    width, height = rgba.size
    if width != height:
        raise SystemExit("ray-stretch requires a square working canvas.")

    radii = source_contour_radii(rgba, samples, alpha_threshold)
    center = (width - 1) / 2
    target_radius = max(1.0, center - margin)
    max_stretch_px = max(float(max_stretch_px), 0.0)
    gaps = [max(0.0, target_radius - radius) for radius in radii]
    max_gap = max(gaps)
    if max_stretch_px > 0 and max_gap > max_stretch_px:
        raise SystemExit(
            "ray-stretch gap exceeds guard: "
            f"{max_gap:.2f}px > {max_stretch_px:.2f}px. "
            "Regenerate the raw CMYK source or rebuild the outer ring instead of over-stretching the full radius."
        )

    sorted_gaps = sorted(gaps)
    p95_gap = sorted_gaps[min(len(sorted_gaps) - 1, int(len(sorted_gaps) * 0.95))]
    stretched_angles = sum(1 for gap in gaps if gap > 0.25)
    mask_pixels = target_mask.load()
    output = Image.new("RGBA", rgba.size, (0, 0, 0, 0))
    output_pixels = output.load()

    for y in range(height):
        dy = y - center
        for x in range(width):
            final_alpha = mask_pixels[x, y]
            if final_alpha == 0:
                continue
            dx = x - center
            target_distance = math.hypot(dx, dy)
            theta = math.atan2(dy, dx)
            source_boundary = max(interpolated_radius(radii, theta) - 0.5, 1.0)
            if source_boundary >= target_radius - 0.25:
                source_radius = min(target_distance, source_boundary)
            else:
                source_radius = target_distance * (source_boundary / target_radius)
            source_x = center + math.cos(theta) * source_radius
            source_y = center + math.sin(theta) * source_radius
            red, green, blue = sample_rgb_alpha_weighted(rgba, source_x, source_y)
            output_pixels[x, y] = (red, green, blue, final_alpha)

    return output, {
        "ray_stretch_samples": samples,
        "ray_stretch_max_gap_px": round(max_gap, 4),
        "ray_stretch_p95_gap_px": round(p95_gap, 4),
        "ray_stretch_stretched_angle_count": stretched_angles,
        "ray_stretch_target_radius_px": round(target_radius, 4),
    }

def edge_stretch_to_circle(
    rgba: Image.Image,
    target_mask: Image.Image,
    samples: int,
    alpha_threshold: int,
    margin: int,
    source_band_px: float,
    max_stretch_px: float,
) -> tuple[Image.Image, dict[str, float | int]]:
    """Stretch only deficient outer-edge pixels to the target circle."""

    width, height = rgba.size
    if width != height:
        raise SystemExit("edge-stretch requires a square working canvas.")

    radii = source_contour_radii(rgba, samples, alpha_threshold)
    center = (width - 1) / 2
    target_radius = max(1.0, center - margin)
    source_band_px = max(float(source_band_px), 0.5)
    max_stretch_px = max(float(max_stretch_px), 0.0)
    gaps = [max(0.0, target_radius - radius) for radius in radii]
    max_gap = max(gaps)
    if max_stretch_px > 0 and max_gap > max_stretch_px:
        raise SystemExit(
            "edge-stretch gap exceeds guard: "
            f"{max_gap:.2f}px > {max_stretch_px:.2f}px. "
            "Regenerate the raw CMYK source or rebuild the outer ring instead of over-stretching pixels."
        )

    sorted_gaps = sorted(gaps)
    p95_gap = sorted_gaps[min(len(sorted_gaps) - 1, int(len(sorted_gaps) * 0.95))]
    stretched_angles = sum(1 for gap in gaps if gap > 0.25)
    mask_pixels = target_mask.load()
    output = Image.new("RGBA", rgba.size, (0, 0, 0, 0))
    output_pixels = output.load()

    for y in range(height):
        dy = y - center
        for x in range(width):
            final_alpha = mask_pixels[x, y]
            if final_alpha == 0:
                continue
            dx = x - center
            target_distance = math.hypot(dx, dy)
            theta = math.atan2(dy, dx)
            source_boundary = max(interpolated_radius(radii, theta) - 0.5, 1.0)
            if source_boundary >= target_radius - 0.25:
                source_radius = min(target_distance, source_boundary)
            else:
                stretch_start = max(0.0, source_boundary - source_band_px)
                if target_distance <= stretch_start:
                    source_radius = target_distance
                else:
                    span_target = max(target_radius - stretch_start, 1.0)
                    span_source = max(source_boundary - stretch_start, 0.5)
                    fraction = min(max((target_distance - stretch_start) / span_target, 0.0), 1.0)
                    source_radius = stretch_start + fraction * span_source
            source_x = center + math.cos(theta) * source_radius
            source_y = center + math.sin(theta) * source_radius
            red, green, blue = sample_rgb_alpha_weighted(rgba, source_x, source_y)
            output_pixels[x, y] = (red, green, blue, final_alpha)

    return output, {
        "edge_stretch_samples": samples,
        "edge_stretch_source_band_px": round(source_band_px, 4),
        "edge_stretch_max_gap_px": round(max_gap, 4),
        "edge_stretch_p95_gap_px": round(p95_gap, 4),
        "edge_stretch_stretched_angle_count": stretched_angles,
        "edge_stretch_target_radius_px": round(target_radius, 4),
    }

def radial_warp_to_circle(
    rgba: Image.Image,
    target_mask: Image.Image,
    samples: int,
    alpha_threshold: int,
    margin: int,
    inner_ratio: float,
) -> Image.Image:
    width, height = rgba.size
    if width != height:
        raise SystemExit("radial-warp requires a square working canvas.")

    radii = source_contour_radii(rgba, samples, alpha_threshold)
    center = (width - 1) / 2
    target_radius = max(1.0, center - margin)
    inner_ratio = min(max(inner_ratio, 0.0), 0.98)
    default_blend_start = target_radius * inner_ratio
    mask_pixels = target_mask.load()
    output = Image.new("RGBA", rgba.size, (0, 0, 0, 0))
    output_pixels = output.load()

    for y in range(height):
        dy = y - center
        for x in range(width):
            final_alpha = mask_pixels[x, y]
            if final_alpha == 0:
                continue
            dx = x - center
            target_distance = math.hypot(dx, dy)
            theta = math.atan2(dy, dx)
            source_boundary = max(interpolated_radius(radii, theta) - 0.75, 1.0)
            blend_start = min(default_blend_start, source_boundary * inner_ratio)
            if target_distance <= blend_start:
                source_radius = min(target_distance, source_boundary)
            else:
                band_fraction = (target_distance - blend_start) / max(target_radius - blend_start, 1.0)
                band_fraction = min(max(band_fraction, 0.0), 1.0)
                source_radius = blend_start + band_fraction * (source_boundary - blend_start)
            source_x = center + math.cos(theta) * source_radius
            source_y = center + math.sin(theta) * source_radius
            r, g, b = sample_rgb_alpha_weighted(rgba, source_x, source_y)
            output_pixels[x, y] = (r, g, b, final_alpha)

    return output


def main() -> None:
    args = parse_args()
    input_path = Path(args.input).expanduser().resolve()
    output_path = Path(args.output).expanduser().resolve()
    if output_path.suffix.lower() != ".png":
        raise SystemExit("Output must use .png extension.")

    with Image.open(input_path) as source:
        rgba = source.convert("RGBA")

    trim_bbox: tuple[int, int, int, int] | None = None
    trim_stats: dict[str, float | int | str] = {"trim_fit_mode": "none"}
    if args.trim_to_artwork_edge:
        if args.trim_fit_mode == "circle-fit":
            trim_bbox, circle_stats = circle_fit_bbox(rgba, args.alpha_threshold)
            trim_stats = {"trim_fit_mode": "circle-fit", **circle_stats}
            rgba = crop_with_transparent_padding(rgba, trim_bbox)
        else:
            trim_bbox = square_bbox(artwork_bbox(rgba, args.alpha_threshold), rgba.size)
            trim_stats = {"trim_fit_mode": "bbox"}
            rgba = rgba.crop(trim_bbox)

    size = args.size if args.size > 0 else max(rgba.size)
    if size <= 0:
        raise SystemExit("Output size must be positive.")

    # Fit the source into a square without changing its aspect ratio.
    scale = min(size / rgba.width, size / rgba.height) * args.bleed_scale
    if scale <= 0:
        raise SystemExit("Bleed scale must be positive.")
    resized = rgba.resize(
        (round(rgba.width * scale), round(rgba.height * scale)),
        Image.Resampling.LANCZOS,
    )
    if resized.width >= size and resized.height >= size:
        left = (resized.width - size) // 2
        top = (resized.height - size) // 2
        canvas = resized.crop((left, top, left + size, top + size))
    else:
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
        mask = expected_circle_alpha(size, margin)

    clean = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    global_affine_stats: dict[str, float | int] | None = None
    edge_stretch_stats: dict[str, float | int] | None = None
    ray_stretch_stats: dict[str, float | int] | None = None
    if args.soft_edge:
        clean.paste(canvas, (0, 0), mask)
    elif args.edge_fit_mode == "ray-stretch":
        clean, ray_stretch_stats = ray_stretch_to_circle(
            canvas,
            mask,
            args.ray_stretch_samples,
            args.ray_stretch_alpha_threshold,
            margin,
            args.ray_stretch_max_pixels,
        )
    elif args.edge_fit_mode == "edge-stretch":
        clean, edge_stretch_stats = edge_stretch_to_circle(
            canvas,
            mask,
            args.edge_stretch_samples,
            args.edge_stretch_alpha_threshold,
            margin,
            args.edge_stretch_source_band_pixels,
            args.edge_stretch_max_pixels,
        )
    elif args.edge_fit_mode == "global-affine":
        clean, global_affine_stats = global_affine_to_circle(
            canvas,
            mask,
            margin,
            args.alpha_threshold,
            args.global_affine_max_axis_correction_percent,
        )
    elif args.edge_fit_mode == "radial-warp":
        clean = radial_warp_to_circle(
            canvas,
            mask,
            args.radial_warp_samples,
            args.radial_warp_alpha_threshold,
            margin,
            args.radial_warp_inner_ratio,
        )
    elif args.edge_fit_mode == "edge-bleed":
        canvas = bleed_edge_colors(
            canvas,
            mask,
            args.edge_bleed_pixels,
            args.edge_bleed_alpha_threshold,
        )
        clean.paste(canvas.convert("RGB"), (0, 0))
        clean.putalpha(mask)
    else:
        clean.paste(canvas.convert("RGB"), (0, 0))
        clean.putalpha(mask)
    final_alpha_mismatch = None
    if not args.soft_edge:
        final_alpha_mismatch = circle_alpha_mismatch_count(clean.getchannel("A"), expected_circle_alpha(size, margin))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    clean.save(output_path, format="PNG")
    if args.roundness_report:
        report_path = Path(args.roundness_report).expanduser().resolve()
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report = {
            "input": str(input_path),
            "output": str(output_path),
            "output_size_px": size,
            "circle_margin_px": margin,
            "soft_edge": args.soft_edge,
            "bleed_scale": args.bleed_scale,
            "edge_fit_mode": args.edge_fit_mode,
            "ray_stretch": ray_stretch_stats,
            "edge_stretch": edge_stretch_stats,
            "trim_bbox": list(trim_bbox) if trim_bbox else None,
            "trim": trim_stats,
            "final_circle_alpha_mismatch_pixels": final_alpha_mismatch,
            "pixel_perfect_circle_alpha": final_alpha_mismatch == 0 if final_alpha_mismatch is not None else False,
        }
        report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"normalized png: {output_path}")
    print(f"canvas: {size}x{size}")
    print(f"bleed scale: {args.bleed_scale}")
    if not args.soft_edge and args.edge_fit_mode == "edge-bleed":
        print(f"edge bleed pixels: {args.edge_bleed_pixels}")
    if not args.soft_edge:
        print(f"edge fit mode: {args.edge_fit_mode}")
    if not args.soft_edge and args.edge_fit_mode == "ray-stretch" and ray_stretch_stats:
        print(
            "ray stretch: "
            f"max gap={ray_stretch_stats['ray_stretch_max_gap_px']}px, "
            f"p95 gap={ray_stretch_stats['ray_stretch_p95_gap_px']}px"
        )
    if not args.soft_edge and args.edge_fit_mode == "edge-stretch" and edge_stretch_stats:
        print(
            "edge stretch: "
            f"max gap={edge_stretch_stats['edge_stretch_max_gap_px']}px, "
            f"p95 gap={edge_stretch_stats['edge_stretch_p95_gap_px']}px, "
            f"source band={edge_stretch_stats['edge_stretch_source_band_px']}px"
        )
    if not args.soft_edge and args.edge_fit_mode == "global-affine" and global_affine_stats:
        print(
            "global affine source bbox: "
            f"{global_affine_stats['source_width']}x{global_affine_stats['source_height']}"
        )
        print(
            "global affine axis correction: "
            f"{global_affine_stats['axis_correction_percent']:.2f}%"
        )
    if not args.soft_edge and args.edge_fit_mode == "radial-warp":
        print(f"radial warp inner ratio: {args.radial_warp_inner_ratio}")
    if trim_bbox:
        print(f"trimmed artwork bbox: {trim_bbox}")
        print(f"trim fit mode: {trim_stats.get('trim_fit_mode')}")
        if trim_stats.get("trim_fit_mode") == "circle-fit":
            print(
                "circle-fit trim: "
                f"center=({trim_stats['fit_center_x']}, {trim_stats['fit_center_y']}), "
                f"radius={trim_stats['fit_radius_px']}px, "
                f"p95 error={trim_stats['fit_radial_error_p95_px']}px"
            )
    edge = "soft anti-aliased" if args.soft_edge else "hard binary alpha"
    print(f"printable area: centered perfect circle, {edge}")
    if final_alpha_mismatch is not None:
        print(f"pixel-perfect circle alpha mismatch pixels: {final_alpha_mismatch}")


if __name__ == "__main__":
    main()
