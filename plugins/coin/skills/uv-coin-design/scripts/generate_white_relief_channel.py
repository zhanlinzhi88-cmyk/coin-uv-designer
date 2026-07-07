#!/usr/bin/env python3
"""Generate a binary white/relief channel from approved CMYK texture for white ink stacking."""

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
        help="Override luma threshold for gold/bronze artwork selection in flat_white_support mode.",
    )
    parser.add_argument(
        "--bright-luma-threshold",
        type=float,
        default=None,
        help="Override luma threshold for bright highlight selection in flat_white_support mode.",
    )
    parser.add_argument(
        "--close-size",
        type=int,
        default=3,
        help="Odd pixel size for closing small gaps in selected text/lines. Use 1 to disable.",
    )
    parser.add_argument(
        "--raised-coverage-target",
        type=float,
        default=0.14,
        help=(
            "Target white coverage inside the print area for raised_white_build. "
            "Raised relief should be white ink stacking on visually raised/protruding texture, not broad brightness support."
        ),
    )
    parser.add_argument(
        "--raised-exclude-outer-radius-ratio",
        type=float,
        default=1.0,
        help=(
            "For raised_white_build, include full printable CMYK artwork by default. "
            "Use a value below 1.0 only to suppress physical-rim residue or unwanted outer artifacts."
        ),
    )
    parser.add_argument(
        "--raised-min-luma",
        type=float,
        default=34.0,
        help="For raised_white_build, ignore very dark flat texture below this luma.",
    )
    parser.add_argument(
        "--object-zone",
        action="append",
        default=[],
        help=(
            "Limit raised_white_build extraction to a subject/object zone. Repeatable. "
            "Format: rect:left,top,right,bottom or ellipse:left,top,right,bottom. "
            "Coordinates may be normalized 0..1 or absolute pixels."
        ),
    )
    return parser.parse_args()


def odd_filter_size(value: int) -> int:
    if value <= 1:
        return 1
    return value if value % 2 == 1 else value + 1


def normalized_radius_mask(alpha: np.ndarray, outer_ratio: float) -> np.ndarray:
    if outer_ratio >= 1:
        return alpha > 0
    height, width = alpha.shape
    ys, xs = np.ogrid[:height, :width]
    center_x = (width - 1) / 2.0
    center_y = (height - 1) / 2.0
    radius = min(width, height) / 2.0
    distance = np.sqrt((xs - center_x) ** 2 + (ys - center_y) ** 2)
    return distance <= radius * outer_ratio


def parse_zone_value(value: float, size: int) -> int:
    if 0 <= value <= 1:
        return int(round(value * (size - 1)))
    return int(round(value))


def build_subject_zone_mask(size: tuple[int, int], zone_specs: list[str]) -> np.ndarray | None:
    if not zone_specs:
        return None
    width, height = size
    mask = np.zeros((height, width), dtype=bool)
    ys, xs = np.ogrid[:height, :width]
    for spec in zone_specs:
        if ":" not in spec:
            raise SystemExit(f"Invalid --object-zone {spec!r}; expected shape:left,top,right,bottom")
        shape, raw_coords = spec.split(":", 1)
        shape = shape.strip().lower()
        coords = [float(part.strip()) for part in raw_coords.split(",")]
        if len(coords) != 4:
            raise SystemExit(f"Invalid --object-zone {spec!r}; expected four coordinates")
        left = max(0, min(width - 1, parse_zone_value(coords[0], width)))
        top = max(0, min(height - 1, parse_zone_value(coords[1], height)))
        right = max(0, min(width - 1, parse_zone_value(coords[2], width)))
        bottom = max(0, min(height - 1, parse_zone_value(coords[3], height)))
        if right < left:
            left, right = right, left
        if bottom < top:
            top, bottom = bottom, top
        if shape == "rect":
            mask[top : bottom + 1, left : right + 1] = True
        elif shape == "ellipse":
            center_x = (left + right) / 2.0
            center_y = (top + bottom) / 2.0
            radius_x = max((right - left) / 2.0, 1.0)
            radius_y = max((bottom - top) / 2.0, 1.0)
            ellipse = (((xs - center_x) / radius_x) ** 2 + ((ys - center_y) / radius_y) ** 2) <= 1
            mask |= ellipse
        else:
            raise SystemExit(f"Invalid --object-zone shape {shape!r}; expected rect or ellipse")
    return mask


def min_max_normalize(values: np.ndarray, inside: np.ndarray) -> np.ndarray:
    result = np.zeros(values.shape, dtype=np.float32)
    selected = values[inside]
    if selected.size == 0:
        return result
    low = float(np.percentile(selected, 1))
    high = float(np.percentile(selected, 99))
    if high <= low:
        return result
    return ((values.astype(np.float32) - low) / (high - low)).clip(0, 1)


def build_raised_texture_mask(
    luma: np.ndarray,
    alpha: np.ndarray,
    target_coverage: float,
    outer_radius_ratio: float,
    min_luma: float,
    close_size: int,
    subject_zone_mask: np.ndarray | None = None,
) -> np.ndarray:
    inside = alpha > 0
    radius_zone = normalized_radius_mask(alpha, outer_radius_ratio)
    object_zone = inside & radius_zone & (luma > min_luma)
    if subject_zone_mask is not None:
        if subject_zone_mask.shape != alpha.shape:
            raise ValueError("subject_zone_mask shape must match image alpha shape")
        object_zone &= subject_zone_mask

    gray = Image.fromarray(luma.clip(0, 255).astype(np.uint8), "L")
    edge = np.array(gray.filter(ImageFilter.FIND_EDGES), dtype=np.float32)
    blur = np.array(gray.filter(ImageFilter.GaussianBlur(radius=2.0)), dtype=np.float32)
    luma_float = luma.astype(np.float32)
    detail = np.abs(luma_float - blur)
    valley = np.maximum(blur - luma_float, 0)
    ridge = np.maximum(luma_float - blur, 0)

    edge_score = min_max_normalize(edge, object_zone)
    detail_score = min_max_normalize(detail, object_zone)
    valley_score = min_max_normalize(valley, object_zone)
    ridge_score = min_max_normalize(ridge, object_zone)
    # Raised relief should follow visually raised/protruding grooves, folds, cracks, ridges, and contour transitions for white ink stacking.
    # Edge is useful, but it must not dominate over internal material texture.
    score = (edge_score * 0.28) + (valley_score * 0.42) + (detail_score * 0.20) + (ridge_score * 0.10)
    score[~object_zone] = 0

    selected_scores = score[object_zone]
    if selected_scores.size == 0:
        return np.zeros(alpha.shape, dtype=np.uint8)

    target_coverage = min(max(target_coverage, 0.01), 0.28)
    raw_multiplier = 0.85 if subject_zone_mask is not None else 0.58
    raw_target = min(max(target_coverage * raw_multiplier, 0.006), 0.16)
    threshold = float(np.quantile(selected_scores, 1.0 - raw_target))
    mask = (score >= threshold) & object_zone

    mask_image = Image.fromarray(mask.astype(np.uint8) * 255, "L")
    relief_close_size = odd_filter_size(close_size)
    if relief_close_size > 1:
        # Close tiny gaps in object texture without converting broad bright fields into relief.
        mask_image = mask_image.filter(ImageFilter.MaxFilter(relief_close_size)).filter(
            ImageFilter.MinFilter(relief_close_size)
        )
    mask_image = mask_image.filter(ImageFilter.MaxFilter(3))

    allowed_zone = inside & radius_zone
    if subject_zone_mask is not None:
        allowed_zone &= subject_zone_mask
    final_array = np.array(mask_image, dtype=np.uint8)
    final_array[~allowed_zone] = 0

    visible_pixels = int(inside.sum())
    if visible_pixels:
        coverage = float((final_array == 255).sum() / visible_pixels)
        if coverage > 0.30:
            tighter_threshold = float(np.quantile(selected_scores, 0.94))
            final_array = (((score >= tighter_threshold) & object_zone).astype(np.uint8) * 255)
            final_array[~allowed_zone] = 0
    return final_array


def build_flat_support_mask(
    red: np.ndarray,
    green: np.ndarray,
    blue: np.ndarray,
    luma: np.ndarray,
    alpha: np.ndarray,
    gold_luma_threshold: float | None,
    bright_luma_threshold: float | None,
) -> np.ndarray:
    inside = alpha > 0
    saturation = np.maximum.reduce([red, green, blue]) - np.minimum.reduce([red, green, blue])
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


def build_white_mask(
    rgba: np.ndarray,
    mode: str,
    gold_luma_threshold: float | None,
    bright_luma_threshold: float | None,
    raised_coverage_target: float,
    raised_exclude_outer_radius_ratio: float,
    raised_min_luma: float,
    close_size: int,
    subject_zone_mask: np.ndarray | None = None,
) -> np.ndarray:
    red = rgba[:, :, 0].astype(np.int16)
    green = rgba[:, :, 1].astype(np.int16)
    blue = rgba[:, :, 2].astype(np.int16)
    alpha = rgba[:, :, 3]
    luma = 0.299 * red + 0.587 * green + 0.114 * blue

    if mode == "raised_white_build":
        return build_raised_texture_mask(
            luma,
            alpha,
            raised_coverage_target,
            raised_exclude_outer_radius_ratio,
            raised_min_luma,
            close_size,
            subject_zone_mask,
        )

    return build_flat_support_mask(
        red,
        green,
        blue,
        luma,
        alpha,
        gold_luma_threshold,
        bright_luma_threshold,
    )


def main() -> None:
    args = parse_args()
    input_path = Path(args.cmyk_layer).expanduser().resolve()
    output_path = Path(args.out).expanduser().resolve()
    if output_path.suffix.lower() != ".png":
        raise SystemExit("Output must use .png extension.")

    with Image.open(input_path) as source:
        rgba_image = source.convert("RGBA")
        rgba = np.array(rgba_image)

    subject_zone_mask = None
    if args.white_channel_mode == "raised_white_build":
        if not args.object_zone:
            raise SystemExit(
                "raised_white_build requires at least one --object-zone. "
                "Pass ellipse:0,0,1,1 when the approved full printable layer, including background texture and outer printed ornament, should be considered for white ink stacking."
            )
        subject_zone_mask = build_subject_zone_mask(rgba_image.size, args.object_zone)

    mask = build_white_mask(
        rgba,
        args.white_channel_mode,
        args.gold_luma_threshold,
        args.bright_luma_threshold,
        args.raised_coverage_target,
        args.raised_exclude_outer_radius_ratio,
        args.raised_min_luma,
        args.close_size,
        subject_zone_mask=subject_zone_mask,
    )
    mask_image = Image.fromarray(mask, "L")
    close_size = odd_filter_size(args.close_size)
    if args.white_channel_mode == "flat_white_support" and close_size > 1:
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
    if args.white_channel_mode == "raised_white_build":
        print(f"object zones: {len(args.object_zone)}")
    print("colors: binary black/white")


if __name__ == "__main__":
    main()