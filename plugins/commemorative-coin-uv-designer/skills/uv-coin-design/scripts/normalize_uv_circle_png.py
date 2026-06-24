#!/usr/bin/env python3
"""Lock a UV print layer to a square PNG with a hard circular alpha mask.

This tool fixes production geometry only. It does not make a CMYK master acceptable
when the printable artwork already contains a real white/pale ring.
"""

from __future__ import annotations

import argparse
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
        choices=("radial-warp", "edge-bleed", "none"),
        default="radial-warp",
        help=(
            "How to fit AI artwork with an imperfect circular edge into the final "
            "production circle. radial-warp lightly remaps the source contour to a "
            "true circle; edge-bleed extends nearby color; none only applies alpha."
        ),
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
    if args.trim_to_artwork_edge:
        trim_bbox = square_bbox(artwork_bbox(rgba, args.alpha_threshold), rgba.size)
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
        mask = Image.new("L", (size, size), 0)
        draw = ImageDraw.Draw(mask)
        draw.ellipse((margin, margin, size - margin - 1, size - margin - 1), fill=255)

    clean = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    if args.soft_edge:
        clean.paste(canvas, (0, 0), mask)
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
    output_path.parent.mkdir(parents=True, exist_ok=True)
    clean.save(output_path, format="PNG")
    print(f"normalized png: {output_path}")
    print(f"canvas: {size}x{size}")
    print(f"bleed scale: {args.bleed_scale}")
    if not args.soft_edge and args.edge_fit_mode == "edge-bleed":
        print(f"edge bleed pixels: {args.edge_bleed_pixels}")
    if not args.soft_edge:
        print(f"edge fit mode: {args.edge_fit_mode}")
    if not args.soft_edge and args.edge_fit_mode == "radial-warp":
        print(f"radial warp inner ratio: {args.radial_warp_inner_ratio}")
    if trim_bbox:
        print(f"trimmed artwork bbox: {trim_bbox}")
    edge = "soft anti-aliased" if args.soft_edge else "hard binary alpha"
    print(f"printable area: centered perfect circle, {edge}")


if __name__ == "__main__":
    main()
