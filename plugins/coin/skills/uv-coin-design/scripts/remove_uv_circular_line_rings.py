#!/usr/bin/env python3
"""Remove unwanted circular line rings from UV CMYK print artwork.

The script first identifies explicit or auto-detected circular line rings. It can
then repair only those ring pixels, crop only a narrow outermost edge line, or
perform an explicitly confirmed destructive crop at the inner edge of identified
outer rings. It never scales the whole image.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from PIL import Image


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Detect thin unwanted circular line rings and repair them, crop only the outermost edge line, or perform a confirmed destructive outer crop."
    )
    parser.add_argument("input", help="Input RGBA/RGB candidate image.")
    parser.add_argument("output", help="Output PNG after ring repair, outermost edge-line crop, or confirmed ring-inner-diameter outer crop.")
    parser.add_argument(
        "--mode",
        choices=("repair", "crop-edge-line", "crop-outer"),
        default="repair",
        help="repair replaces only ring pixels; crop-edge-line clears only a narrow outer alpha edge; crop-outer destructively crops by the innermost selected ring edge after circle normalization.",
    )
    parser.add_argument(
        "--ring",
        nargs=2,
        action="append",
        metavar=("CENTER_RADIUS_RATIO", "WIDTH_PX"),
        type=float,
        help="Explicit ring to remove. Example: --ring 0.965 5. Repeat for multiple rings.",
    )
    parser.add_argument(
        "--auto-outer-ring-count",
        type=int,
        default=0,
        help="Automatically detect this many strongest continuous outer line rings.",
    )
    parser.add_argument(
        "--search-min-radius-ratio",
        type=float,
        default=0.78,
        help="Minimum radius ratio for auto ring search.",
    )
    parser.add_argument(
        "--search-max-radius-ratio",
        type=float,
        default=0.985,
        help="Maximum radius ratio for auto ring search; keep below 1 to avoid the crop edge.",
    )
    parser.add_argument(
        "--auto-ring-width-px",
        type=float,
        default=5.0,
        help="Full radial width used for each auto-detected line ring mask.",
    )
    parser.add_argument(
        "--auto-min-separation-px",
        type=float,
        default=6.0,
        help="Minimum radial separation between auto-detected rings.",
    )
    parser.add_argument(
        "--auto-selection",
        choices=("strongest", "outermost"),
        default="strongest",
        help="Choose auto rings by strongest contrast or by outermost radius among detected line candidates.",
    )
    parser.add_argument(
        "--samples",
        type=int,
        default=1440,
        help="Angular samples used for auto ring detection.",
    )
    parser.add_argument(
        "--sample-gap-px",
        type=float,
        default=3.0,
        help="Radial gap beyond the ring mask before sampling replacement color.",
    )
    parser.add_argument(
        "--fill-source",
        choices=("inner", "both"),
        default="inner",
        help="Use inner same-angle pixels only, or blend inner and outer samples when both are valid.",
    )
    parser.add_argument(
        "--circle-margin",
        type=float,
        default=0.0,
        help="Optional transparent margin used when calculating the artwork radius.",
    )
    parser.add_argument(
        "--crop-padding-px",
        type=float,
        default=0.0,
        help="For --mode crop-outer, optional extra inward padding after the detected ring inner diameter; default uses the inner diameter exactly.",
    )
    parser.add_argument(
        "--edge-line-crop-px",
        type=float,
        default=0.0,
        help="For --mode crop-edge-line, clear only this many pixels from the outermost alpha edge. Must be a narrow line crop.",
    )
    parser.add_argument(
        "--confirm-destructive-outer-crop",
        action="store_true",
        help="Required for --mode crop-outer. Confirms the user explicitly approved removing the outer decorative/border area, not just a thin line.",
    )
    parser.add_argument(
        "--crop-style",
        choices=("bounds", "alpha"),
        default="bounds",
        help="For --mode crop-outer, bounds crops the square image to the kept radius; alpha keeps canvas size and clears outside the kept radius.",
    )
    parser.add_argument(
        "--crop-output-size",
        type=int,
        default=0,
        help="For --mode crop-outer --crop-style bounds, optionally resize the cropped square uniformly to this pixel size.",
    )
    parser.add_argument(
        "--no-final-canvas-trim",
        action="store_false",
        dest="final_canvas_trim",
        help="Disable the final alpha-bounds canvas trim after ring-inner-diameter crop.",
    )
    parser.add_argument(
        "--crop-min-radius-ratio",
        type=float,
        default=0.80,
        help="For --mode crop-outer, stop if the calculated crop radius is smaller than this artwork-radius ratio.",
    )
    parser.add_argument("--mask-output", help="Optional grayscale PNG mask of edited ring pixels.")
    parser.add_argument("--proof-output", help="Optional checkerboard PNG proof for transparency review.")
    parser.add_argument("--report", help="Optional JSON report path.")
    return parser.parse_args()


def clamp_byte(value: float) -> int:
    return max(0, min(255, int(round(value))))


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
    px = rgba.load()
    channels = []
    for channel in range(4):
        top = px[x0, y0][channel] * (1 - fx) + px[x1, y0][channel] * fx
        bottom = px[x0, y1][channel] * (1 - fx) + px[x1, y1][channel] * fx
        channels.append(clamp_byte(top * (1 - fy) + bottom * fy))
    return tuple(channels)  # type: ignore[return-value]


def luminance(rgb: tuple[int, int, int]) -> float:
    red, green, blue = rgb
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def harden_alpha(rgba: Image.Image, threshold: int = 128) -> tuple[Image.Image, int, int]:
    output = rgba.convert("RGBA")
    px = output.load()
    width, height = output.size
    partial_before = 0
    changed = 0
    for y in range(height):
        for x in range(width):
            red, green, blue, alpha = px[x, y]
            if 0 < alpha < 255:
                partial_before += 1
            hardened = 255 if alpha >= threshold else 0
            if hardened != alpha:
                changed += 1
            px[x, y] = (red, green, blue, hardened) if hardened else (0, 0, 0, 0)
    return output, partial_before, changed


def trim_to_alpha_bounds(rgba: Image.Image, mask: Image.Image) -> tuple[Image.Image, Image.Image, list[int], bool]:
    bbox = rgba.getchannel("A").getbbox()
    if bbox is None:
        return rgba, mask, [0, 0, rgba.size[0], rgba.size[1]], False
    full_box = (0, 0, rgba.size[0], rgba.size[1])
    if bbox == full_box:
        return rgba, mask, list(bbox), False
    return rgba.crop(bbox), mask.crop(bbox), list(bbox), True


def alpha_summary(rgba: Image.Image) -> dict[str, object]:
    alpha = rgba.getchannel("A")
    histogram = alpha.histogram()
    bbox = alpha.getbbox()
    width, height = rgba.size
    transparent = histogram[0]
    opaque = histogram[255]
    partial = (width * height) - transparent - opaque
    return {
        "final_alpha_bbox": list(bbox) if bbox else None,
        "final_alpha_bbox_touches_canvas": bbox == (0, 0, width, height),
        "transparent_pixel_count": transparent,
        "opaque_pixel_count": opaque,
        "partial_alpha_pixel_count": partial,
        "alpha_value_count": sum(1 for count in histogram if count),
    }


def save_checkerboard_proof(rgba: Image.Image, path: Path, tile: int = 24) -> None:
    width, height = rgba.size
    background = Image.new("RGBA", (width, height), (238, 238, 238, 255))
    px = background.load()
    for y in range(height):
        for x in range(width):
            if ((x // tile) + (y // tile)) % 2:
                px[x, y] = (188, 188, 188, 255)
    proof = Image.alpha_composite(background, rgba.convert("RGBA"))
    path.parent.mkdir(parents=True, exist_ok=True)
    proof.save(path, format="PNG")


def average_luminance_at_radius(
    rgba: Image.Image,
    center: float,
    radius_px: float,
    samples: int,
) -> float:
    total = 0.0
    for index in range(samples):
        theta = math.tau * index / samples
        red, green, blue, _alpha = sample_rgba_bilinear(
            rgba,
            center + math.cos(theta) * radius_px,
            center + math.sin(theta) * radius_px,
        )
        total += luminance((red, green, blue))
    return total / samples


def auto_detect_rings(
    rgba: Image.Image,
    center: float,
    artwork_radius: float,
    count: int,
    min_ratio: float,
    max_ratio: float,
    width_px: float,
    min_separation_px: float,
    samples: int,
    selection: str,
) -> list[dict[str, float | str]]:
    if count <= 0:
        return []
    if samples < 72:
        raise SystemExit("--samples must be at least 72 for auto ring detection.")
    if not 0 < min_ratio < max_ratio < 1.0:
        raise SystemExit("Auto ring search ratios must satisfy 0 < min < max < 1.")
    start = max(2, int(math.floor(artwork_radius * min_ratio)))
    end = min(int(math.ceil(artwork_radius * max_ratio)), int(artwork_radius) - 2)
    if end <= start + 8:
        raise SystemExit("Auto ring search band is too narrow.")

    profile: dict[int, float] = {}
    for radius in range(start, end + 1):
        profile[radius] = average_luminance_at_radius(rgba, center, float(radius), samples)

    gap = max(2, int(round(max(width_px, 4.0))))
    candidates: list[tuple[float, int]] = []
    for radius in range(start + gap, end - gap + 1):
        local = profile[radius]
        inside = profile[radius - gap]
        outside = profile[radius + gap]
        contrast = abs(local - ((inside + outside) / 2.0))
        gradient = abs(profile[radius + 1] - profile[radius - 1])
        score = contrast + 0.35 * gradient
        if score <= 0.25:
            continue
        candidates.append((score, radius))

    selected: list[tuple[float, int]] = []
    candidate_order = (
        sorted(candidates, reverse=True)
        if selection == "strongest"
        else sorted(candidates, key=lambda item: item[1], reverse=True)
    )
    for score, radius in candidate_order:
        if all(abs(radius - existing_radius) >= min_separation_px for _s, existing_radius in selected):
            selected.append((score, radius))
            if len(selected) == count:
                break
    if len(selected) < count:
        raise SystemExit(f"Could detect only {len(selected)} ring(s), requested {count}.")

    rings = []
    for score, radius in sorted(selected, key=lambda item: item[1]):
        rings.append(
            {
                "center_radius_ratio": round(radius / artwork_radius, 6),
                "center_radius_px": float(radius),
                "width_px": float(width_px),
                "source": "auto",
                "score": round(score, 4),
            }
        )
    return rings


def add_ring_inner_outer_metrics(
    rings: list[dict[str, float | str]], artwork_radius: float
) -> list[dict[str, float | str]]:
    enriched: list[dict[str, float | str]] = []
    for ring in rings:
        center_px = float(ring["center_radius_px"])
        width_px = float(ring["width_px"])
        half_width = width_px / 2.0
        inner_radius_px = max(0.0, center_px - half_width)
        outer_radius_px = min(artwork_radius, center_px + half_width)
        next_ring = dict(ring)
        next_ring.update(
            {
                "ring_inner_radius_px": round(inner_radius_px, 4),
                "ring_inner_radius_ratio": round(inner_radius_px / artwork_radius, 6),
                "ring_inner_diameter_px": round(inner_radius_px * 2.0, 4),
                "ring_outer_radius_px": round(outer_radius_px, 4),
                "ring_outer_radius_ratio": round(outer_radius_px / artwork_radius, 6),
                "ring_outer_diameter_px": round(outer_radius_px * 2.0, 4),
            }
        )
        enriched.append(next_ring)
    return enriched


def explicit_rings(raw_rings: list[list[float]] | None, artwork_radius: float) -> list[dict[str, float | str]]:
    rings: list[dict[str, float | str]] = []
    for raw in raw_rings or []:
        ratio, width_px = raw
        if ratio <= 0 or ratio >= 1:
            raise SystemExit("Explicit ring radius ratio must be between 0 and 1.")
        if width_px <= 0 or width_px > 80:
            raise SystemExit("Explicit ring width must be > 0 and <= 80 px.")
        rings.append(
            {
                "center_radius_ratio": round(ratio, 6),
                "center_radius_px": ratio * artwork_radius,
                "width_px": width_px,
                "source": "explicit",
            }
        )
    return rings


def is_in_ring(distance: float, rings: list[dict[str, float | str]]) -> bool:
    for ring in rings:
        center_px = float(ring["center_radius_px"])
        half_width = float(ring["width_px"]) / 2.0
        if abs(distance - center_px) <= half_width:
            return True
    return False


def find_sample_radius(
    start_radius: float,
    direction: int,
    artwork_radius: float,
    rings: list[dict[str, float | str]],
) -> float | None:
    radius = start_radius
    while 0.0 <= radius <= artwork_radius:
        if not is_in_ring(radius, rings):
            return radius
        radius += direction
    return None


def blend_rgba(left: tuple[int, int, int, int], right: tuple[int, int, int, int]) -> tuple[int, int, int, int]:
    return tuple(clamp_byte((left[channel] + right[channel]) / 2.0) for channel in range(4))  # type: ignore[return-value]


def prepare_image_and_rings(
    args: argparse.Namespace,
) -> tuple[Image.Image, int, int, float, float, list[dict[str, float | str]]]:
    with Image.open(args.input) as image:
        rgba = image.convert("RGBA")

    width, height = rgba.size
    if width != height:
        raise SystemExit("remove_uv_circular_line_rings.py requires a square input image.")
    if args.circle_margin < 0 or args.circle_margin >= width / 2:
        raise SystemExit("--circle-margin must leave a visible circle.")
    if args.crop_padding_px < 0:
        raise SystemExit("--crop-padding-px must be >= 0.")
    if args.crop_output_size < 0:
        raise SystemExit("--crop-output-size must be >= 0.")
    if not 0 < args.crop_min_radius_ratio < 1:
        raise SystemExit("--crop-min-radius-ratio must be between 0 and 1.")

    center = (width - 1) / 2.0
    artwork_radius = center - float(args.circle_margin)
    rings = explicit_rings(args.ring, artwork_radius)
    rings.extend(
        auto_detect_rings(
            rgba,
            center,
            artwork_radius,
            args.auto_outer_ring_count,
            args.search_min_radius_ratio,
            args.search_max_radius_ratio,
            args.auto_ring_width_px,
            args.auto_min_separation_px,
            args.samples,
            args.auto_selection,
        )
    )
    if not rings:
        raise SystemExit("Specify at least one --ring or use --auto-outer-ring-count.")
    rings = sorted(rings, key=lambda item: float(item["center_radius_px"]))
    rings = add_ring_inner_outer_metrics(rings, artwork_radius)
    return rgba, width, height, center, artwork_radius, rings


def remove_ring_pixels(args: argparse.Namespace) -> tuple[Image.Image, Image.Image, dict[str, object]]:
    rgba, width, height, center, artwork_radius, rings = prepare_image_and_rings(args)

    output = rgba.copy()
    out_px = output.load()
    mask = Image.new("L", (width, height), 0)
    mask_px = mask.load()
    edited = 0
    alpha_changed = 0
    radius_squared = artwork_radius * artwork_radius

    for y in range(height):
        dy = y - center
        for x in range(width):
            dx = x - center
            distance_squared = dx * dx + dy * dy
            if distance_squared > radius_squared:
                continue
            distance = math.sqrt(distance_squared)
            if not is_in_ring(distance, rings):
                continue
            theta = math.atan2(dy, dx) if distance > 0 else 0.0
            inner_start = distance - (args.sample_gap_px + 1.0)
            inner_radius = find_sample_radius(inner_start, -1, artwork_radius, rings)
            outer_color = None
            if args.fill_source == "both":
                outer_start = distance + (args.sample_gap_px + 1.0)
                outer_radius = find_sample_radius(outer_start, 1, artwork_radius, rings)
                if outer_radius is not None:
                    outer_color = sample_rgba_bilinear(
                        rgba,
                        center + math.cos(theta) * outer_radius,
                        center + math.sin(theta) * outer_radius,
                    )
            if inner_radius is None and outer_color is None:
                continue
            if inner_radius is not None:
                inner_color = sample_rgba_bilinear(
                    rgba,
                    center + math.cos(theta) * inner_radius,
                    center + math.sin(theta) * inner_radius,
                )
                replacement = blend_rgba(inner_color, outer_color) if outer_color is not None else inner_color
            else:
                replacement = outer_color  # type: ignore[assignment]
            original_alpha = out_px[x, y][3]
            out_px[x, y] = (replacement[0], replacement[1], replacement[2], original_alpha)
            if replacement[3] != original_alpha:
                alpha_changed += 1
            mask_px[x, y] = 255
            edited += 1

    report = {
        "method": "pixel_level_circular_line_ring_removal",
        "input": str(Path(args.input)),
        "output": str(Path(args.output)),
        "size": [width, height],
        "circle_margin_px": args.circle_margin,
        "artwork_radius_px": round(artwork_radius, 4),
        "rings": rings,
        "edited_pixel_count": edited,
        "alpha_changed_pixel_count": alpha_changed,
        "geometry_changed": False,
        "crop_or_scale_used": False,
        "whole_image_scale_used": False,
        "processing_mode": args.mode,
        "fill_source": args.fill_source,
        "sample_gap_px": args.sample_gap_px,
    }
    return output, mask, report


def centered_crop_box(width: int, center: float, crop_radius: float) -> tuple[int, int, int, int]:
    side = max(2, int(math.ceil(crop_radius * 2.0)))
    if width % 2 == 0 and side % 2 == 1:
        side += 1
    if width % 2 == 1 and side % 2 == 0:
        side += 1
    side = min(side, width)
    left = int(round(center - ((side - 1) / 2.0)))
    left = max(0, min(width - side, left))
    top = left
    return left, top, left + side, top + side


def crop_outer_rings(args: argparse.Namespace) -> tuple[Image.Image, Image.Image, dict[str, object]]:
    if not args.confirm_destructive_outer_crop:
        raise SystemExit(
            "--mode crop-outer is destructive and requires --confirm-destructive-outer-crop. "
            "For a request like '裁掉最外一条线', use --mode crop-edge-line instead."
        )
    rgba, width, height, center, artwork_radius, rings = prepare_image_and_rings(args)
    selected_ring_inner_radius = min(float(ring["ring_inner_radius_px"]) for ring in rings)
    crop_radius = selected_ring_inner_radius - float(args.crop_padding_px)
    crop_ratio = crop_radius / artwork_radius
    if crop_ratio < args.crop_min_radius_ratio:
        raise SystemExit(
            f"Calculated crop radius ratio {crop_ratio:.4f} is below --crop-min-radius-ratio {args.crop_min_radius_ratio:.4f}."
        )
    if crop_radius <= 1:
        raise SystemExit("Calculated crop radius is too small.")

    alpha_cut = rgba.copy()
    out_px = alpha_cut.load()
    mask = Image.new("L", (width, height), 0)
    mask_px = mask.load()
    cropped = 0
    alpha_changed = 0
    for y in range(height):
        dy = y - center
        for x in range(width):
            dx = x - center
            distance_squared = dx * dx + dy * dy
            if math.sqrt(distance_squared) <= crop_radius:
                continue
            original = out_px[x, y]
            mask_px[x, y] = 255
            cropped += 1
            if original[3] != 0:
                alpha_changed += 1
            out_px[x, y] = (0, 0, 0, 0)

    crop_box = [0, 0, width, height]
    uniform_resize_used = False
    if args.crop_style == "bounds":
        crop_box_tuple = centered_crop_box(width, center, crop_radius)
        crop_box = list(crop_box_tuple)
        output = alpha_cut.crop(crop_box_tuple)
        mask = mask.crop(crop_box_tuple)
        if args.crop_output_size:
            if args.crop_output_size < 8:
                raise SystemExit("--crop-output-size must be >= 8 when provided.")
            if output.size != (args.crop_output_size, args.crop_output_size):
                output = output.resize((args.crop_output_size, args.crop_output_size), Image.Resampling.LANCZOS)
                mask = mask.resize((args.crop_output_size, args.crop_output_size), Image.Resampling.NEAREST)
                uniform_resize_used = True
    else:
        output = alpha_cut

    output, partial_alpha_before_hardening, alpha_hardened_pixel_count = harden_alpha(output)
    final_canvas_trim_box = [0, 0, output.size[0], output.size[1]]
    final_canvas_trim_applied = False
    if args.final_canvas_trim:
        output, mask, final_canvas_trim_box, final_canvas_trim_applied = trim_to_alpha_bounds(output, mask)
    if args.crop_output_size:
        if args.crop_output_size < 8:
            raise SystemExit("--crop-output-size must be >= 8 when provided.")
        if output.size != (args.crop_output_size, args.crop_output_size):
            output = output.resize((args.crop_output_size, args.crop_output_size), Image.Resampling.LANCZOS)
            mask = mask.resize((args.crop_output_size, args.crop_output_size), Image.Resampling.NEAREST)
            uniform_resize_used = True
            output, partial_after_resize, alpha_hardened_after_resize = harden_alpha(output)
            partial_alpha_before_hardening += partial_after_resize
            alpha_hardened_pixel_count += alpha_hardened_after_resize
    final_alpha_summary = alpha_summary(output)

    report = {
        "method": "post_normalization_circular_line_ring_inner_diameter_crop",
        "input": str(Path(args.input)),
        "output": str(Path(args.output)),
        "source_size": [width, height],
        "final_size": [output.size[0], output.size[1]],
        "circle_margin_px": args.circle_margin,
        "artwork_radius_px": round(artwork_radius, 4),
        "rings": rings,
        "crop_boundary_source": "selected_ring_inner_diameter",
        "selected_ring_inner_radius_px": round(selected_ring_inner_radius, 4),
        "selected_ring_inner_radius_ratio": round(selected_ring_inner_radius / artwork_radius, 6),
        "selected_ring_inner_diameter_px": round(selected_ring_inner_radius * 2.0, 4),
        "crop_radius_px": round(crop_radius, 4),
        "crop_radius_ratio": round(crop_ratio, 6),
        "crop_padding_px": args.crop_padding_px,
        "crop_style": args.crop_style,
        "crop_box": crop_box,
        "final_canvas_trim_applied": final_canvas_trim_applied,
        "final_canvas_trim_box": final_canvas_trim_box,
        "cropped_pixel_count": cropped,
        "alpha_changed_pixel_count": alpha_changed,
        "geometry_changed": True,
        "crop_or_scale_used": True,
        "whole_image_scale_used": False,
        "uniform_output_resize_used": uniform_resize_used,
        "nonuniform_scale_used": False,
        "hard_alpha_applied": True,
        "partial_alpha_pixels_before_hardening": partial_alpha_before_hardening,
        "alpha_hardened_pixel_count": alpha_hardened_pixel_count,
        "processing_mode": args.mode,
        "destructive_outer_crop_confirmed": args.confirm_destructive_outer_crop,
        **final_alpha_summary,
    }
    return output, mask, report


def crop_outermost_edge_line(args: argparse.Namespace) -> tuple[Image.Image, Image.Image, dict[str, object]]:
    with Image.open(args.input) as image:
        rgba = image.convert("RGBA")

    width, height = rgba.size
    if width != height:
        raise SystemExit("remove_uv_circular_line_rings.py requires a square input image.")
    if args.circle_margin < 0 or args.circle_margin >= width / 2:
        raise SystemExit("--circle-margin must leave a visible circle.")
    if args.edge_line_crop_px <= 0:
        raise SystemExit("--mode crop-edge-line requires --edge-line-crop-px > 0.")

    center = (width - 1) / 2.0
    artwork_radius = center - float(args.circle_margin)
    max_safe_width = max(2.0, min(32.0, artwork_radius * 0.04))
    if args.edge_line_crop_px > max_safe_width:
        raise SystemExit(
            f"--edge-line-crop-px {args.edge_line_crop_px:g} is too large for a thin edge-line crop; "
            f"max safe width is {max_safe_width:.2f}px. Use --mode crop-outer only with explicit destructive approval."
        )

    crop_radius = artwork_radius - float(args.edge_line_crop_px)
    if crop_radius <= 1:
        raise SystemExit("Calculated edge-line crop leaves no usable artwork radius.")

    output = rgba.copy()
    out_px = output.load()
    mask = Image.new("L", (width, height), 0)
    mask_px = mask.load()
    cleared = 0
    alpha_changed = 0
    for y in range(height):
        dy = y - center
        for x in range(width):
            dx = x - center
            if math.sqrt(dx * dx + dy * dy) <= crop_radius:
                continue
            red, green, blue, alpha = out_px[x, y]
            mask_px[x, y] = 255
            cleared += 1
            if alpha != 0:
                alpha_changed += 1
            out_px[x, y] = (red, green, blue, 0)

    output, partial_alpha_before_hardening, alpha_hardened_pixel_count = harden_alpha(output)
    final_alpha_summary = alpha_summary(output)
    report = {
        "method": "outermost_edge_line_alpha_crop",
        "input": str(Path(args.input)),
        "output": str(Path(args.output)),
        "size": [width, height],
        "circle_margin_px": args.circle_margin,
        "artwork_radius_px": round(artwork_radius, 4),
        "edge_line_crop_px": float(args.edge_line_crop_px),
        "crop_radius_px": round(crop_radius, 4),
        "crop_radius_ratio": round(crop_radius / artwork_radius, 6),
        "cleared_pixel_count": cleared,
        "alpha_changed_pixel_count": alpha_changed,
        "geometry_changed": True,
        "crop_or_scale_used": False,
        "whole_image_scale_used": False,
        "destructive_inner_diameter_crop_used": False,
        "alpha_edge_line_crop_used": True,
        "hard_alpha_applied": True,
        "partial_alpha_pixels_before_hardening": partial_alpha_before_hardening,
        "alpha_hardened_pixel_count": alpha_hardened_pixel_count,
        "processing_mode": args.mode,
        "approval_rule": (
            "Use for explicit thin-edge requests such as 裁掉最外一条线. "
            "This keeps approved printed decorative rings, bead rings, text bands, leaves, and star ornaments."
        ),
        **final_alpha_summary,
    }
    return output, mask, report


def main() -> None:
    args = parse_args()
    if args.mode == "crop-outer":
        output, mask, report = crop_outer_rings(args)
    elif args.mode == "crop-edge-line":
        output, mask, report = crop_outermost_edge_line(args)
    else:
        output, mask, report = remove_ring_pixels(args)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output.save(output_path, format="PNG")
    if args.mask_output:
        mask_path = Path(args.mask_output)
        mask_path.parent.mkdir(parents=True, exist_ok=True)
        mask.save(mask_path, format="PNG")
        report["mask_output"] = str(mask_path)
    if args.proof_output:
        proof_path = Path(args.proof_output)
        save_checkerboard_proof(output, proof_path)
        report["proof_output"] = str(proof_path)
    if args.report:
        report_path = Path(args.report)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    main()
