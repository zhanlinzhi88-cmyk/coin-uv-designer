#!/usr/bin/env python3
"""Suggest white-ink stacking contours from raised-looking CMYK image texture.

This creates a review draft, not a final factory channel. The output is binary
and same-canvas as the CMYK layer so the draft can be approved, edited, or used
as input to the final white/relief channel workflow.
"""

from __future__ import annotations

import argparse
from collections import deque
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

from generate_white_relief_channel import (
    build_subject_zone_mask,
    min_max_normalize,
    normalized_radius_mask,
    odd_filter_size,
)
from prepare_ai_relief_linework_channel import remove_small_components


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Create a same-size binary white-ink stacking suggestion from raised-looking "
            "CMYK print texture/contours. This is a draft for user approval, not a final production channel."
        )
    )
    parser.add_argument("cmyk_layer", help="Approved CMYK Color Print Layer PNG.")
    parser.add_argument("out", help="Output binary L PNG contour suggestion.")
    parser.add_argument(
        "--object-zone",
        action="append",
        default=[],
        help=(
            "Limit contour extraction to a subject/object zone. Repeatable. "
            "Format: rect:left,top,right,bottom or ellipse:left,top,right,bottom. "
            "Coordinates may be normalized 0..1 or absolute pixels."
        ),
    )
    parser.add_argument(
        "--object-contour-zone",
        action="append",
        default=[],
        help=(
            "Object-first relief zone. Repeatable. The script first separates the object silhouette "
            "inside this broad zone, then extracts the object outer contour and raised-looking texture "
            "inside the silhouette. Use for people, objects, vessels, bread, ornaments, and other subjects "
            "where background texture inside the bounding area must not become relief. Same coordinate "
            "format as --object-zone."
        ),
    )
    parser.add_argument(
        "--exclude-outer-radius-ratio",
        type=float,
        default=1.0,
        help="Clear suggested marks outside this centered radius ratio only when intentionally excluding physical-rim residue or unwanted outer regions. Use 1.0 to include the full printable CMYK layer.",
    )
    parser.add_argument(
        "--coverage-target",
        type=float,
        default=0.18,
        help="Target maximum white coverage inside the visible print area for the draft suggestion. Higher values keep more approved background texture and printed outer decorations.",
    )
    parser.add_argument(
        "--min-luma",
        type=float,
        default=24.0,
        help="Ignore very dark areas below this luma before contour scoring.",
    )
    parser.add_argument(
        "--line-width",
        type=int,
        default=3,
        help="Odd pixel width used to make suggested contours visible for review.",
    )
    parser.add_argument(
        "--min-component-pixels",
        type=int,
        default=18,
        help="Remove connected white specks smaller than this many pixels. Use 0 to disable.",
    )
    parser.add_argument("--overlay-proof", help="Optional red overlay proof on the CMYK layer.")
    parser.add_argument("--report", help="Optional JSON report path.")
    return parser.parse_args()


def _zone_boundary(zone: np.ndarray) -> np.ndarray:
    padded = np.pad(zone, 1, constant_values=False)
    up = padded[:-2, 1:-1]
    down = padded[2:, 1:-1]
    left = padded[1:-1, :-2]
    right = padded[1:-1, 2:]
    return zone & ~(up & down & left & right)


def _flood_fill_from_boundary(passable: np.ndarray, zone: np.ndarray) -> np.ndarray:
    starts = np.argwhere(passable & _zone_boundary(zone))
    visited = np.zeros(passable.shape, dtype=bool)
    queue: deque[tuple[int, int]] = deque((int(y), int(x)) for y, x in starts)
    height, width = passable.shape
    while queue:
        y, x = queue.popleft()
        if visited[y, x] or not passable[y, x]:
            continue
        visited[y, x] = True
        if y > 0:
            queue.append((y - 1, x))
        if y + 1 < height:
            queue.append((y + 1, x))
        if x > 0:
            queue.append((y, x - 1))
        if x + 1 < width:
            queue.append((y, x + 1))
    return visited


def _keep_large_components(mask: np.ndarray, min_pixels: int, max_components: int = 12) -> np.ndarray:
    if min_pixels <= 1:
        return mask
    height, width = mask.shape
    visited = np.zeros(mask.shape, dtype=bool)
    components: list[tuple[int, list[tuple[int, int]]]] = []
    for start_y, start_x in np.argwhere(mask):
        y = int(start_y)
        x = int(start_x)
        if visited[y, x]:
            continue
        queue: deque[tuple[int, int]] = deque([(y, x)])
        visited[y, x] = True
        pixels: list[tuple[int, int]] = []
        while queue:
            cy, cx = queue.popleft()
            pixels.append((cy, cx))
            for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                if 0 <= ny < height and 0 <= nx < width and mask[ny, nx] and not visited[ny, nx]:
                    visited[ny, nx] = True
                    queue.append((ny, nx))
        if len(pixels) >= min_pixels:
            ys = [pixel[0] for pixel in pixels]
            xs = [pixel[1] for pixel in pixels]
            bbox_width = max(xs) - min(xs) + 1
            bbox_height = max(ys) - min(ys) + 1
            long_thin = (
                min(bbox_width, bbox_height) <= 9
                and max(bbox_width, bbox_height) / max(min(bbox_width, bbox_height), 1) >= 7.0
            )
            if not long_thin:
                components.append((len(pixels), pixels))
    components.sort(key=lambda item: item[0], reverse=True)
    kept = np.zeros(mask.shape, dtype=bool)
    for _, pixels in components[:max_components]:
        for y, x in pixels:
            kept[y, x] = True
    return kept


def build_object_contour_mask(
    rgba: np.ndarray,
    luma: np.ndarray,
    zone_specs: list[str],
) -> tuple[np.ndarray | None, dict[str, object]]:
    if not zone_specs:
        return None, {"object_contour_zone_pixels": 0, "object_contour_zones": []}

    size = (rgba.shape[1], rgba.shape[0])
    alpha = rgba[:, :, 3]
    inside = alpha > 0
    gray = Image.fromarray(luma.clip(0, 255).astype(np.uint8), "L")
    edge = np.array(gray.filter(ImageFilter.FIND_EDGES), dtype=np.float32)
    blur = np.array(gray.filter(ImageFilter.GaussianBlur(radius=1.8)), dtype=np.float32)
    luma_float = luma.astype(np.float32)
    detail = np.abs(luma_float - blur)
    valley = np.maximum(blur - luma_float, 0)

    object_mask = np.zeros(alpha.shape, dtype=bool)
    zone_reports: list[dict[str, int | str]] = []
    for spec in zone_specs:
        zone = build_subject_zone_mask(size, [spec])
        if zone is None:
            continue
        zone &= inside
        zone_pixels = int(zone.sum())
        if zone_pixels == 0:
            zone_reports.append({"zone": spec, "zone_pixels": 0, "kept_pixels": 0})
            continue

        edge_score = min_max_normalize(edge, zone)
        detail_score = min_max_normalize(detail, zone)
        valley_score = min_max_normalize(valley, zone)
        zone_luma_median = float(np.median(luma_float[zone]))
        dark_cutoff = max(0.0, zone_luma_median - 18.0)
        dark_edge = (edge_score >= 0.42) & (luma_float <= dark_cutoff)
        dark_valley = (valley_score >= 0.30) & (luma_float <= dark_cutoff)
        # Object separation should be driven by real silhouette/shadow boundaries, not every bright engraving line.
        # Bright texture is evaluated later only after the object silhouette is established.
        object_wall = zone & (dark_valley | dark_edge | ((detail_score >= 0.62) & dark_edge))
        if int(object_wall.sum()) < max(12, int(zone_pixels * 0.006)):
            # If the zone has weak edges, fall back to the full zone instead of silently losing the object.
            object_mask |= zone
            zone_reports.append({"zone": spec, "zone_pixels": zone_pixels, "kept_pixels": zone_pixels})
            continue

        wall_image = Image.fromarray(object_wall.astype(np.uint8) * 255, "L")
        wall = np.array(wall_image.filter(ImageFilter.MaxFilter(5)), dtype=np.uint8) > 0
        passable_background = zone & ~wall
        background = _flood_fill_from_boundary(passable_background, zone)
        object_candidate = zone & ~background
        min_component_pixels = max(32, int(zone_pixels * 0.050))
        kept = _keep_large_components(object_candidate, min_component_pixels)
        if int(kept.sum()) == 0:
            kept = object_candidate
        object_mask |= kept
        zone_reports.append({"zone": spec, "zone_pixels": zone_pixels, "kept_pixels": int(kept.sum())})

    return object_mask, {
        "object_contour_zone_pixels": int(object_mask.sum()),
        "object_contour_zones": zone_specs,
        "object_contour_zone_reports": zone_reports,
    }


def build_contour_suggestion(
    rgba: np.ndarray,
    object_zones: list[str],
    object_contour_zones: list[str],
    exclude_outer_radius_ratio: float,
    coverage_target: float,
    min_luma: float,
    line_width: int,
    min_component_pixels: int,
) -> tuple[np.ndarray, dict[str, object]]:
    red = rgba[:, :, 0].astype(np.float32)
    green = rgba[:, :, 1].astype(np.float32)
    blue = rgba[:, :, 2].astype(np.float32)
    alpha = rgba[:, :, 3]
    luma = (0.299 * red) + (0.587 * green) + (0.114 * blue)

    inside = alpha > 0
    radius_zone = normalized_radius_mask(alpha, exclude_outer_radius_ratio)
    candidate_zone = inside & radius_zone & (luma > min_luma)
    subject_zone = build_subject_zone_mask((rgba.shape[1], rgba.shape[0]), object_zones)
    object_contour_mask, object_contour_details = build_object_contour_mask(rgba, luma, object_contour_zones)
    selection_zone = None
    if subject_zone is not None or object_contour_mask is not None:
        selection_zone = np.zeros(alpha.shape, dtype=bool)
        if subject_zone is not None:
            selection_zone |= subject_zone
        if object_contour_mask is not None:
            selection_zone |= object_contour_mask
        candidate_zone &= selection_zone

    gray = Image.fromarray(luma.clip(0, 255).astype(np.uint8), "L")
    blur = np.array(gray.filter(ImageFilter.GaussianBlur(radius=1.6)), dtype=np.float32)
    edge = np.array(gray.filter(ImageFilter.FIND_EDGES), dtype=np.float32)
    detail = np.abs(luma - blur)
    valley = np.maximum(blur - luma, 0)
    ridge = np.maximum(luma - blur, 0)

    edge_score = min_max_normalize(edge, candidate_zone)
    detail_score = min_max_normalize(detail, candidate_zone)
    valley_score = min_max_normalize(valley, candidate_zone)
    ridge_score = min_max_normalize(ridge, candidate_zone)
    score = (edge_score * 0.40) + (valley_score * 0.34) + (detail_score * 0.18) + (ridge_score * 0.08)
    score[~candidate_zone] = 0

    selected_scores = score[candidate_zone]
    if selected_scores.size == 0:
        details: dict[str, object] = {
            "candidate_zone_pixels": 0,
            "threshold": None,
            "warnings": ["No eligible pixels found for contour suggestion."],
        }
        details.update(object_contour_details)
        return np.zeros(alpha.shape, dtype=np.uint8), details

    visible_pixels = int(inside.sum())
    candidate_pixels = int(candidate_zone.sum())
    coverage_target = min(max(coverage_target, 0.01), 0.20)
    target_pixels = max(1, int(visible_pixels * coverage_target))
    zone_fraction = min(max(target_pixels / max(candidate_pixels, 1), 0.015), 0.28)
    threshold = float(np.quantile(selected_scores, 1.0 - zone_fraction))
    mask = (score >= threshold) & candidate_zone

    mask = remove_small_components(mask, min_component_pixels)
    final = Image.fromarray(mask.astype(np.uint8) * 255, "L")
    contour_width = odd_filter_size(line_width)
    if contour_width > 1:
        final = final.filter(ImageFilter.MaxFilter(contour_width))

    final_array = np.array(final, dtype=np.uint8)
    allowed_zone = inside & radius_zone
    if selection_zone is not None:
        allowed_zone &= selection_zone
    final_array[~allowed_zone] = 0

    white_pixels = int((final_array == 255).sum())
    warnings: list[str] = []
    if subject_zone is None and object_contour_mask is None:
        warnings.append(
            "No --object-zone or --object-contour-zone supplied; suggestion includes the full printable CMYK layer, including approved background texture and printed outer decorations. Review carefully to remove non-design noise or physical-rim residue."
        )
    if object_contour_mask is not None:
        warnings.append(
            "Object-first contour mode used; review the overlay to confirm each object silhouette was captured before accepting internal raised texture."
        )
    if visible_pixels and (white_pixels / visible_pixels) > 0.20:
        warnings.append("Suggested contour coverage is high; tighten object zones or lower --coverage-target.")

    details = {
        "candidate_zone_pixels": candidate_pixels,
        "threshold": threshold,
        "warnings": warnings,
    }
    details.update(object_contour_details)
    return final_array, details


def main() -> None:
    args = parse_args()
    cmyk_path = Path(args.cmyk_layer).expanduser().resolve()
    out_path = Path(args.out).expanduser().resolve()
    if out_path.suffix.lower() != ".png":
        raise SystemExit("Output must use .png extension.")

    with Image.open(cmyk_path) as source:
        cmyk = source.convert("RGBA")
    rgba = np.array(cmyk)

    final_array, details = build_contour_suggestion(
        rgba,
        args.object_zone,
        args.object_contour_zone,
        args.exclude_outer_radius_ratio,
        args.coverage_target,
        args.min_luma,
        args.line_width,
        args.min_component_pixels,
    )
    final = Image.fromarray(final_array, "L")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    final.save(out_path, format="PNG")

    proof_path = None
    if args.overlay_proof:
        proof_path = Path(args.overlay_proof).expanduser().resolve()
        red = Image.new("RGBA", cmyk.size, (255, 0, 0, 0))
        red.putalpha(final.point(lambda v: 190 if v else 0))
        overlay = Image.alpha_composite(cmyk, red)
        proof_path.parent.mkdir(parents=True, exist_ok=True)
        overlay.save(proof_path, format="PNG")

    alpha = rgba[:, :, 3] > 0
    visible_pixels = int(alpha.sum())
    white_pixels = int((final_array == 255).sum())
    report = {
        "method": "quick_cmyk_relief_contour_suggestion",
        "cmyk_layer": str(cmyk_path),
        "output": str(out_path),
        "overlay_proof": str(proof_path) if proof_path else None,
        "size": [final.width, final.height],
        "mode": "L",
        "values": [0, 255],
        "same_canvas_as_cmyk": True,
        "center_source": "cmyk_canvas_center",
        "requires_user_approval": True,
        "not_final_factory_channel": True,
        "relief_basis": "white ink stacking on visually raised/protruding CMYK texture and contour lines",
        "object_zones": args.object_zone,
        "object_contour_zones": details.get("object_contour_zones", []),
        "object_contour_zone_pixels": details.get("object_contour_zone_pixels", 0),
        "object_contour_zone_reports": details.get("object_contour_zone_reports", []),
        "exclude_outer_radius_ratio": args.exclude_outer_radius_ratio,
        "coverage_target": args.coverage_target,
        "visible_pixels": visible_pixels,
        "white_pixels": white_pixels,
        "coverage_inside_print_area": white_pixels / visible_pixels if visible_pixels else 0,
        "candidate_zone_pixels": details["candidate_zone_pixels"],
        "threshold": details["threshold"],
        "warnings": details["warnings"],
    }
    if args.report:
        report_path = Path(args.report).expanduser().resolve()
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()