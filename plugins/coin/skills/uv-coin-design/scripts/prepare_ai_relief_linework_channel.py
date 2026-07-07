#!/usr/bin/env python3
"""Convert an AI semantic relief mask into a production-aligned binary channel."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Prepare an AI-extracted semantic relief mask as a same-size binary black/white "
            "white/raised channel aligned to the matching CMYK layer. White may be filled relief "
            "mass or line relief; black means no white ink."
        )
    )
    parser.add_argument("ai_linework", help="AI-generated black/white semantic relief mask draft.")
    parser.add_argument("cmyk_layer", help="Matching final CMYK layer whose canvas/center must be preserved.")
    parser.add_argument("out", help="Output binary L PNG channel.")
    parser.add_argument("--threshold", type=int, default=112, help="Luma threshold for white relief marks.")
    parser.add_argument(
        "--exclude-outer-radius-ratio",
        type=float,
        default=0.94,
        help="Clear white marks outside this centered radius ratio to suppress broad AI-added circular rims.",
    )
    parser.add_argument(
        "--remove-outer-line-band",
        action="append",
        default=[],
        help=(
            "Clear white marks only inside a centered radial band, for unwanted AI-added circular lines. "
            "Format: inner_radius_px,outer_radius_px. Repeatable."
        ),
    )
    parser.add_argument(
        "--min-component-pixels",
        type=int,
        default=12,
        help="Remove connected white specks smaller than this many pixels. Use 0 to disable.",
    )
    parser.add_argument("--overlay-proof", help="Optional red overlay proof on the CMYK layer.")
    parser.add_argument("--removed-line-proof", help="Optional cyan proof showing removed outer-line pixels on the CMYK layer.")
    parser.add_argument("--report", help="Optional JSON report path.")
    return parser.parse_args()


def radius_keep_mask(size: tuple[int, int], ratio: float) -> np.ndarray:
    width, height = size
    if ratio >= 1:
        return np.ones((height, width), dtype=bool)
    ys, xs = np.ogrid[:height, :width]
    cx = (width - 1) / 2.0
    cy = (height - 1) / 2.0
    radius = min(width, height) / 2.0 * ratio
    return ((xs - cx) ** 2 + (ys - cy) ** 2) <= radius**2


def centered_radius_grid(size: tuple[int, int]) -> np.ndarray:
    width, height = size
    ys, xs = np.ogrid[:height, :width]
    cx = (width - 1) / 2.0
    cy = (height - 1) / 2.0
    return np.sqrt((xs - cx) ** 2 + (ys - cy) ** 2)


def parse_outer_line_band(raw: str) -> tuple[float, float]:
    parts = [part.strip() for part in raw.split(",")]
    if len(parts) != 2:
        raise SystemExit(f"Invalid --remove-outer-line-band {raw!r}; expected inner_radius_px,outer_radius_px")
    try:
        inner = float(parts[0])
        outer = float(parts[1])
    except ValueError as exc:
        raise SystemExit(f"Invalid --remove-outer-line-band {raw!r}; radii must be numbers") from exc
    if inner < 0 or outer < 0 or outer < inner:
        raise SystemExit(f"Invalid --remove-outer-line-band {raw!r}; expected 0 <= inner <= outer")
    return inner, outer


def remove_small_components(mask: np.ndarray, min_pixels: int) -> np.ndarray:
    if min_pixels <= 0:
        return mask
    height, width = mask.shape
    result = mask.copy()
    seen = np.zeros(mask.shape, dtype=bool)
    for y in range(height):
        for x in range(width):
            if not result[y, x] or seen[y, x]:
                continue
            stack = [(x, y)]
            seen[y, x] = True
            pixels: list[tuple[int, int]] = []
            while stack:
                px, py = stack.pop()
                pixels.append((px, py))
                for nx in (px - 1, px, px + 1):
                    for ny in (py - 1, py, py + 1):
                        if nx == px and ny == py:
                            continue
                        if nx < 0 or nx >= width or ny < 0 or ny >= height:
                            continue
                        if seen[ny, nx] or not result[ny, nx]:
                            continue
                        seen[ny, nx] = True
                        stack.append((nx, ny))
            if len(pixels) < min_pixels:
                for px, py in pixels:
                    result[py, px] = False
    return result


def main() -> None:
    args = parse_args()
    ai_path = Path(args.ai_linework).expanduser().resolve()
    cmyk_path = Path(args.cmyk_layer).expanduser().resolve()
    out_path = Path(args.out).expanduser().resolve()
    if out_path.suffix.lower() != ".png":
        raise SystemExit("Output must be a PNG file.")

    remove_bands = [parse_outer_line_band(raw) for raw in args.remove_outer_line_band]

    with Image.open(cmyk_path) as cmyk_source:
        cmyk = cmyk_source.convert("RGBA")
    with Image.open(ai_path) as ai_source:
        ai = ai_source.convert("L")

    width, height = cmyk.size
    ai_fit = ai.resize((width, height), Image.Resampling.LANCZOS)
    relief_mask = np.array(ai_fit, dtype=np.uint8) >= args.threshold
    alpha = np.array(cmyk.getchannel("A"), dtype=np.uint8) > 0
    keep_radius = radius_keep_mask((width, height), args.exclude_outer_radius_ratio)
    relief_mask &= alpha
    relief_mask &= keep_radius

    removed_line_mask = np.zeros((height, width), dtype=bool)
    if remove_bands:
        radii = centered_radius_grid((width, height))
        for inner, outer in remove_bands:
            removed_line_mask |= relief_mask & (radii >= inner) & (radii <= outer)
        relief_mask &= ~removed_line_mask

    relief_mask = remove_small_components(relief_mask, args.min_component_pixels)

    final_array = relief_mask.astype(np.uint8) * 255
    final = Image.fromarray(final_array, "L")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    final.save(out_path, format="PNG")

    proof_path = None
    if args.overlay_proof:
        proof_path = Path(args.overlay_proof).expanduser().resolve()
        red = Image.new("RGBA", cmyk.size, (255, 0, 0, 0))
        red.putalpha(final.point(lambda v: 185 if v else 0))
        overlay = Image.alpha_composite(cmyk, red)
        proof_path.parent.mkdir(parents=True, exist_ok=True)
        overlay.save(proof_path, format="PNG")

    removed_proof_path = None
    if args.removed_line_proof:
        removed_proof_path = Path(args.removed_line_proof).expanduser().resolve()
        cyan = Image.new("RGBA", cmyk.size, (0, 210, 255, 0))
        cyan.putalpha(Image.fromarray(removed_line_mask.astype(np.uint8) * 255, "L").point(lambda v: 230 if v else 0))
        removed_overlay = Image.alpha_composite(cmyk, cyan)
        removed_proof_path.parent.mkdir(parents=True, exist_ok=True)
        removed_overlay.save(removed_proof_path, format="PNG")

    visible_pixels = int(alpha.sum())
    white_pixels = int(relief_mask.sum())
    report = {
        "method": "ai_semantic_relief_mask_aligned_to_cmyk_canvas",
        "channel_type": "semantic_area_mask",
        "ai_linework": str(ai_path),
        "cmyk_layer": str(cmyk_path),
        "output": str(out_path),
        "overlay_proof": str(proof_path) if proof_path else None,
        "removed_line_proof": str(removed_proof_path) if removed_proof_path else None,
        "size": [width, height],
        "mode": "L",
        "values": [0, 255],
        "threshold": args.threshold,
        "exclude_outer_radius_ratio": args.exclude_outer_radius_ratio,
        "remove_outer_line_bands": [[inner, outer] for inner, outer in remove_bands],
        "removed_outer_line_white_pixels": int(removed_line_mask.sum()),
        "min_component_pixels": args.min_component_pixels,
        "visible_pixels": visible_pixels,
        "white_pixels": white_pixels,
        "coverage_inside_print_area": white_pixels / visible_pixels if visible_pixels else 0,
        "same_canvas_as_cmyk": True,
        "center_source": "cmyk_canvas_center",
        "channel_meaning": "white=raised white ink stacking; black=no white ink",
    }
    if args.report:
        report_path = Path(args.report).expanduser().resolve()
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()