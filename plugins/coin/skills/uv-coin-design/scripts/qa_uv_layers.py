#!/usr/bin/env python3
"""Validate UV commemorative coin production layer basics."""

from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Any

try:
    from PIL import Image, ImageDraw
except ImportError as exc:  # pragma: no cover
    raise SystemExit(
        "Pillow is required for image QA. Install Pillow or use the Codex bundled Python runtime."
    ) from exc


SIDES = ("front", "reverse")
LAYER_TYPES = ("CMYK_Color_Print_Layer", "White_Raised_Relief_Channel")
CMYK_ONLY_LAYER_TYPES = ("CMYK_Color_Print_Layer",)
EXTENSIONS = (".png", ".tif", ".tiff", ".jpg", ".jpeg")
DIRECT_CMYK_METHOD = "ai_image_generation_from_approved_design_plan"
SERIES_OVERLAY_METHOD = "series_local_overlay_from_approved_master"
ACCEPTED_CMYK_METHODS = {DIRECT_CMYK_METHOD, SERIES_OVERLAY_METHOD}
WHITE_CHANNEL_MODES = {"flat_white_support", "raised_white_build"}
CMYK_CANVAS_MODES = {"trimmed_to_print_artwork", "full_coin_canvas"}
PrintGeometry = dict[str, float | str | None]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Check UV coin production layer files.")
    parser.add_argument("project_folder", help="Path to a UV coin product folder.")
    parser.add_argument(
        "--strict-png",
        action="store_true",
        help="Require the default PNG filenames instead of accepting TIFF/JPEG variants.",
    )
    parser.add_argument(
        "--stage",
        choices=("cmyk", "full"),
        default="full",
        help="Use 'cmyk' for CMYK-only QA, or 'full' for final four-layer QA.",
    )
    return parser.parse_args()


def find_layer(production_dir: Path, side: str, layer_type: str, strict_png: bool) -> Path | None:
    if strict_png:
        candidate = production_dir / f"{side}_{layer_type}.png"
        return candidate if candidate.is_file() else None

    for ext in EXTENSIONS:
        candidate = production_dir / f"{side}_{layer_type}{ext}"
        if candidate.is_file():
            return candidate
    return None


def metadata_float(value: Any) -> float | None:
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        try:
            return float(value)
        except ValueError:
            return None
    return None


def read_project_settings(project_dir: Path) -> tuple[str, str, PrintGeometry, list[str]]:
    meta_path = project_dir / "brief" / "project_meta.json"
    if not meta_path.is_file():
        return "unspecified", "unspecified", {}, [
            "Missing brief/project_meta.json; white-channel and geometry modes are unspecified."
        ]
    try:
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return "unspecified", "unspecified", {}, [f"Cannot read project_meta.json: {exc}"]
    errors: list[str] = []
    mode = meta.get("white_channel_mode")
    if mode not in WHITE_CHANNEL_MODES:
        errors.append(
            "project_meta.json must declare white_channel_mode as "
            "flat_white_support or raised_white_build."
        )
        mode = "unspecified"
    geometry_mode = meta.get("geometry_mode")
    if geometry_mode != "circular_uv":
        errors.append(
            "Bundled UV layer QA supports geometry_mode=circular_uv only; "
            "non-circular work requires the factory's template and adapted QA."
        )
        geometry_mode = str(geometry_mode or "unspecified")
    print_geometry = {
        "cmyk_canvas_mode": str(meta.get("cmyk_canvas_mode") or "full_coin_canvas"),
        "canvas_diameter_mm": metadata_float(
            meta.get("canvas_diameter_mm", meta.get("size_mm"))
        ),
        "physical_metal_border_mm": metadata_float(meta.get("physical_metal_border_mm")),
        "cmyk_inner_print_diameter_mm": metadata_float(
            meta.get("cmyk_inner_print_diameter_mm")
        ),
    }
    if print_geometry["cmyk_canvas_mode"] not in CMYK_CANVAS_MODES:
        errors.append(
            "project_meta.json cmyk_canvas_mode must be trimmed_to_print_artwork "
            "or full_coin_canvas."
        )
    return str(mode), geometry_mode, print_geometry, errors


def inspect_image(path: Path) -> dict[str, Any]:
    with Image.open(path) as image:
        rgba = image.convert("RGBA")
        alpha_bytes = rgba.getchannel("A").tobytes()
        alpha_values = sorted(set(alpha_bytes))
        width, height = rgba.size
        corner_alpha = [
            rgba.getpixel((0, 0))[3],
            rgba.getpixel((width - 1, 0))[3],
            rgba.getpixel((0, height - 1))[3],
            rgba.getpixel((width - 1, height - 1))[3],
        ]
        return {
            "path": str(path),
            "size": list(image.size),
            "mode": image.mode,
            "format": image.format,
            "alpha_values_count": len(alpha_values),
            "alpha_values_preview": alpha_values[:8],
            "corner_alpha": corner_alpha,
            "center_alpha": rgba.getpixel((width // 2, height // 2))[3],
        }


def print_circle_bbox(size: tuple[int, int], print_geometry: PrintGeometry) -> tuple[int, int, int, int]:
    width, height = size
    if print_geometry.get("cmyk_canvas_mode") == "trimmed_to_print_artwork":
        return (0, 0, width - 1, height - 1)
    canvas_mm = print_geometry.get("canvas_diameter_mm")
    inner_mm = print_geometry.get("cmyk_inner_print_diameter_mm")
    border_mm = print_geometry.get("physical_metal_border_mm")
    canvas_mm = canvas_mm if isinstance(canvas_mm, (int, float)) else None
    inner_mm = inner_mm if isinstance(inner_mm, (int, float)) else None
    border_mm = border_mm if isinstance(border_mm, (int, float)) else None
    if inner_mm is None and canvas_mm is not None and border_mm is not None:
        inner_mm = canvas_mm - (border_mm * 2)
    if canvas_mm is None or inner_mm is None or canvas_mm <= 0 or not 0 < inner_mm <= canvas_mm:
        return (0, 0, width - 1, height - 1)

    diameter_px = round(min(width, height) * (inner_mm / canvas_mm))
    diameter_px = max(1, min(min(width, height), diameter_px))
    left = (width - diameter_px) // 2
    top = (height - diameter_px) // 2
    return (left, top, left + diameter_px - 1, top + diameter_px - 1)


def expected_circle_alpha(size: tuple[int, int], print_geometry: PrintGeometry) -> Image.Image:
    width, height = size
    mask = Image.new("L", (width, height), 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse(print_circle_bbox(size, print_geometry), fill=255)
    return mask


def check_cmyk_circle_alpha(path: Path, print_geometry: PrintGeometry) -> tuple[bool, list[str]]:
    messages: list[str] = []
    with Image.open(path) as image:
        rgba = image.convert("RGBA")
        width, height = rgba.size
        if width != height:
            return False, [f"Canvas must be 1:1 square, got {width}x{height}."]
        alpha = rgba.getchannel("A")
        alpha_bytes = alpha.tobytes()
        alpha_values = set(alpha_bytes)
        if alpha_values - {0, 255}:
            messages.append("Alpha must be binary 0/255 only; semi-transparent edges can show as white fringe.")
        expected = expected_circle_alpha((width, height), print_geometry)
        mismatch = 0
        for actual, wanted in zip(alpha_bytes, expected.tobytes()):
            if actual != wanted:
                mismatch += 1
        if mismatch:
            pct = mismatch / (width * height) * 100
            messages.append(
                f"Alpha mask must be a perfect centered circle; {mismatch} pixels differ ({pct:.4f}%)."
            )
        corners = [
            rgba.getpixel((0, 0))[3],
            rgba.getpixel((width - 1, 0))[3],
            rgba.getpixel((0, height - 1))[3],
            rgba.getpixel((width - 1, height - 1))[3],
        ]
        if any(value != 0 for value in corners):
            messages.append("Corners must be transparent; white exterior/background is not allowed.")
        if rgba.getpixel((width // 2, height // 2))[3] != 255:
            messages.append("Center must be fully opaque.")
    return not messages, messages


def check_no_white_edge(path: Path, print_geometry: PrintGeometry) -> tuple[bool, list[str]]:
    messages: list[str] = []
    with Image.open(path) as image:
        rgba = image.convert("RGBA")
        width, height = rgba.size
        left, top, right, bottom = print_circle_bbox((width, height), print_geometry)
        center = ((left + right) / 2, (top + bottom) / 2)
        radius = min(right - left, bottom - top) / 2
        band = max(6, round(width * 0.006))
        edge_pixels = 0
        white_pixels = 0
        px = rgba.load()
        for y in range(height):
            dy = y - center[1]
            for x in range(width):
                dx = x - center[0]
                distance = (dx * dx + dy * dy) ** 0.5
                if radius - band <= distance <= radius and px[x, y][3] == 255:
                    edge_pixels += 1
                    red, green, blue, _alpha = px[x, y]
                    if red >= 235 and green >= 235 and blue >= 235 and max(red, green, blue) - min(red, green, blue) <= 20:
                        white_pixels += 1
        if edge_pixels:
            ratio = white_pixels / edge_pixels
            if ratio > 0.01:
                messages.append(
                    f"Visible neutral white edge detected near the CMYK print edge ({ratio:.2%} of edge band)."
                )
    return not messages, messages


def check_no_chroma_key_edge(path: Path, print_geometry: PrintGeometry) -> tuple[bool, list[str]]:
    messages: list[str] = []
    with Image.open(path) as image:
        rgba = image.convert("RGBA")
        width, height = rgba.size
        left, top, right, bottom = print_circle_bbox((width, height), print_geometry)
        center = ((left + right) / 2, (top + bottom) / 2)
        radius = min(right - left, bottom - top) / 2
        band = max(6, round(width * 0.006))
        edge_pixels = 0
        chroma_pixels = 0
        px = rgba.load()
        for y in range(height):
            dy = y - center[1]
            for x in range(width):
                dx = x - center[0]
                distance = (dx * dx + dy * dy) ** 0.5
                if radius - band <= distance <= radius and px[x, y][3] == 255:
                    edge_pixels += 1
                    red, green, blue, _alpha = px[x, y]
                    is_green_key = green >= 180 and red <= 120 and blue <= 120
                    is_magenta_key = red >= 180 and blue >= 180 and green <= 120
                    if is_green_key or is_magenta_key:
                        chroma_pixels += 1
        if edge_pixels:
            ratio = chroma_pixels / edge_pixels
            if ratio > 0.005:
                messages.append(
                    f"Visible chroma-key edge detected near the CMYK print edge ({ratio:.2%} of edge band)."
                )
    return not messages, messages


def is_binary_channel(path: Path) -> tuple[bool, list[str]]:
    messages: list[str] = []
    with Image.open(path) as image:
        rgba = image.convert("RGBA")
        colors = rgba.getcolors(maxcolors=rgba.size[0] * rgba.size[1] + 1)
        if colors is None:
            return False, ["Could not enumerate channel colors."]

        visible_values: set[tuple[int, int, int]] = set()
        alpha_values: set[int] = set()
        for _count, (red, green, blue, alpha) in colors:
            alpha_values.add(alpha)
            if alpha == 0:
                continue
            if alpha != 255:
                messages.append(f"Contains semi-transparent alpha value {alpha}.")
            visible_values.add((red, green, blue))

        allowed = {(0, 0, 0), (255, 255, 255)}
        unexpected = sorted(visible_values - allowed)
        if unexpected:
            preview = ", ".join(str(value) for value in unexpected[:8])
            messages.append(f"Contains non-binary visible colors: {preview}")
        if not visible_values:
            messages.append("Channel has no visible black or white pixels.")
        if alpha_values - {0, 255}:
            messages.append("Channel contains alpha values other than 0 or 255.")

    return not messages, messages


def white_channel_coverage(path: Path) -> float:
    with Image.open(path) as image:
        rgba = image.convert("RGBA")
        visible_count = 0
        white_count = 0
        pixels = rgba.get_flattened_data() if hasattr(rgba, "get_flattened_data") else rgba.getdata()
        for red, green, blue, alpha in pixels:
            if alpha == 0:
                continue
            visible_count += 1
            if red == 255 and green == 255 and blue == 255:
                white_count += 1
        if visible_count == 0:
            return 0.0
        return white_count / visible_count


def main() -> None:
    args = parse_args()
    project_dir = Path(args.project_folder).expanduser().resolve()
    production_dir = project_dir / "production"
    qa_dir = project_dir / "qa"
    qa_dir.mkdir(parents=True, exist_ok=True)

    errors: list[str] = []
    warnings: list[str] = []
    layers: dict[str, dict[str, Any]] = {}
    manifest_canvas_size: list[int] | None = None

    if not project_dir.is_dir():
        raise SystemExit(f"Project folder does not exist: {project_dir}")
    white_channel_mode, geometry_mode, print_geometry, settings_errors = read_project_settings(project_dir)
    errors.extend(settings_errors)
    if not production_dir.is_dir():
        errors.append(f"Missing production folder: {production_dir}")
    else:
        manifest_path = production_dir / "cmyk_source_manifest.json"
        if not manifest_path.is_file():
            errors.append(
                "Missing production/cmyk_source_manifest.json. CMYK masters must record the approved design plan, AI method, prompt, and outputs."
            )
        else:
            try:
                manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as exc:
                errors.append(f"Cannot read cmyk_source_manifest.json: {exc}")
            else:
                design_plan_file = manifest.get("design_plan_file")
                source_image = manifest.get("source_image")
                generation_method = manifest.get("generation_method")
                if generation_method in ACCEPTED_CMYK_METHODS:
                    if not isinstance(design_plan_file, str) or not design_plan_file.strip():
                        errors.append("cmyk_source_manifest.json missing non-empty design_plan_file.")
                    elif not Path(design_plan_file).expanduser().is_file():
                        errors.append(f"cmyk_source_manifest.json design_plan_file is not readable: {design_plan_file}")
                else:
                    errors.append(
                        "cmyk_source_manifest.json generation_method must be "
                        f"{DIRECT_CMYK_METHOD} or {SERIES_OVERLAY_METHOD}."
                    )
                if generation_method == SERIES_OVERLAY_METHOD:
                    source_project = manifest.get("series_source_project")
                    variant_text = manifest.get("series_variant_text")
                    variable_zone = manifest.get("series_variable_zone_px")
                    source_hashes = manifest.get("series_source_hashes")
                    if not isinstance(source_project, str) or not Path(source_project).expanduser().is_dir():
                        errors.append("Series manifest missing readable series_source_project.")
                    if not isinstance(variant_text, str) or not variant_text.strip():
                        errors.append("Series manifest missing non-empty series_variant_text.")
                    if not (isinstance(variable_zone, list) and len(variable_zone) == 4):
                        errors.append("Series manifest missing four-value series_variable_zone_px.")
                    if not isinstance(source_hashes, dict) or not source_hashes:
                        errors.append("Series manifest missing series_source_hashes for ordinary-version immutability check.")
                if (
                    isinstance(source_image, str)
                    and source_image.strip()
                    and not Path(source_image).expanduser().is_file()
                ):
                    warnings.append(
                        f"CMYK source image path is recorded but not readable on this machine: {source_image}"
                    )
                if manifest.get("geometry_mode") != geometry_mode:
                    errors.append("cmyk_source_manifest.json geometry_mode does not match project metadata.")
                if manifest.get("cmyk_canvas_mode", "full_coin_canvas") != print_geometry.get("cmyk_canvas_mode"):
                    errors.append("cmyk_source_manifest.json cmyk_canvas_mode does not match project metadata.")
                if manifest.get("white_channel_mode") != white_channel_mode:
                    errors.append(
                        "cmyk_source_manifest.json white_channel_mode does not match project metadata."
                    )
                canvas_size = manifest.get("canvas_size")
                if not (
                    isinstance(canvas_size, list)
                    and len(canvas_size) == 2
                    and all(isinstance(value, int) and value > 0 for value in canvas_size)
                ):
                    errors.append("cmyk_source_manifest.json missing valid canvas_size [width, height].")
                else:
                    manifest_canvas_size = [int(canvas_size[0]), int(canvas_size[1])]
                    if manifest_canvas_size[0] != manifest_canvas_size[1]:
                        errors.append(
                            "cmyk_source_manifest.json canvas_size must be a 1:1 square pixel size."
                        )
                    for info_field in ("front_output_info", "reverse_output_info"):
                        output_info = manifest.get(info_field)
                        if isinstance(output_info, dict) and output_info.get("size") != manifest_canvas_size:
                            errors.append(
                                f"cmyk_source_manifest.json {info_field}.size does not match canvas_size."
                            )
                required_manifest_fields = ["front_output", "reverse_output", "generation_method"]
                if generation_method == DIRECT_CMYK_METHOD:
                    required_manifest_fields.append("prompt_file")
                for field in required_manifest_fields:
                    value = manifest.get(field)
                    if not isinstance(value, str) or not value.strip():
                        errors.append(f"cmyk_source_manifest.json missing non-empty {field}.")
                        continue
                    if field in {"front_output", "reverse_output", "prompt_file"}:
                        field_path = Path(value).expanduser()
                        if not field_path.is_file():
                            errors.append(f"cmyk_source_manifest.json {field} is not readable: {value}")

    expected_layer_types = CMYK_ONLY_LAYER_TYPES if args.stage == "cmyk" else LAYER_TYPES

    for side in SIDES:
        layers[side] = {}
        for layer_type in expected_layer_types:
            layer_path = find_layer(production_dir, side, layer_type, args.strict_png)
            key = layer_type
            if layer_path is None:
                errors.append(f"Missing {side}_{layer_type} production layer.")
                continue
            try:
                info = inspect_image(layer_path)
            except Exception as exc:  # pragma: no cover
                errors.append(f"Cannot read {layer_path}: {exc}")
                continue
            layers[side][key] = info
            if layer_path.suffix.lower() != ".png":
                errors.append(f"{layer_path.name}: production layers must be PNG files.")
            if info["size"][0] != info["size"][1]:
                errors.append(f"{layer_path.name}: canvas must be 1:1 square, got {info['size']}.")
            if layer_type == "CMYK_Color_Print_Layer" and info["alpha_values_count"] > 2:
                errors.append(
                    f"{layer_path.name}: CMYK PNG alpha must be hard 0/255 only; semi-transparent edges can create white fringe."
                )
            if layer_type == "CMYK_Color_Print_Layer" and any(value != 0 for value in info["corner_alpha"]):
                errors.append(
                    f"{layer_path.name}: CMYK PNG corners must be transparent; white exterior/background is not allowed."
                )
            if layer_type == "CMYK_Color_Print_Layer" and info["center_alpha"] != 255:
                errors.append(f"{layer_path.name}: CMYK PNG center should be fully opaque.")
            if layer_type == "CMYK_Color_Print_Layer":
                ok, messages = check_cmyk_circle_alpha(layer_path, print_geometry)
                info["perfect_circle_alpha"] = ok
                if not ok:
                    errors.extend(f"{layer_path.name}: {message}" for message in messages)
                ok, messages = check_no_white_edge(layer_path, print_geometry)
                info["no_visible_white_edge"] = ok
                if not ok:
                    errors.extend(f"{layer_path.name}: {message}" for message in messages)
                ok, messages = check_no_chroma_key_edge(layer_path, print_geometry)
                info["no_visible_chroma_key_edge"] = ok
                if not ok:
                    errors.extend(f"{layer_path.name}: {message}" for message in messages)

            if layer_type == "White_Raised_Relief_Channel":
                ok, messages = is_binary_channel(layer_path)
                info["binary_channel"] = ok
                if not ok:
                    errors.extend(f"{layer_path.name}: {message}" for message in messages)
                coverage = white_channel_coverage(layer_path)
                info["white_coverage_ratio"] = coverage
                if coverage < 0.02:
                    warnings.append(
                        f"{layer_path.name}: white coverage is very low ({coverage:.2%}); confirm strategy elements are not missing."
                    )
                if white_channel_mode == "raised_white_build" and coverage > 0.30:
                    warnings.append(
                        f"{layer_path.name}: raised-white coverage is high ({coverage:.2%}); confirm large background areas are not being built up."
                    )
                elif white_channel_mode == "flat_white_support" and coverage > 0.85:
                    warnings.append(
                        f"{layer_path.name}: flat white-underbase coverage is very high ({coverage:.2%}); confirm a near-full flood is intentional."
                    )
                elif white_channel_mode == "unspecified" and coverage > 0.30:
                    warnings.append(
                        f"{layer_path.name}: white coverage is high ({coverage:.2%}); interpretation requires a declared white-channel mode."
                    )

    front_cmyk = layers.get("front", {}).get("CMYK_Color_Print_Layer")
    reverse_cmyk = layers.get("reverse", {}).get("CMYK_Color_Print_Layer")
    if front_cmyk and reverse_cmyk and front_cmyk["size"] != reverse_cmyk["size"]:
        errors.append(
            f"front/reverse CMYK canvas sizes differ: front {front_cmyk['size']} vs reverse {reverse_cmyk['size']}."
        )
    if manifest_canvas_size is not None:
        for side, cmyk in (("front", front_cmyk), ("reverse", reverse_cmyk)):
            if cmyk and cmyk["size"] != manifest_canvas_size:
                errors.append(
                    f"cmyk_source_manifest.json canvas_size {manifest_canvas_size} does not match {side}_CMYK_Color_Print_Layer.png actual size {cmyk['size']}."
                )

    for side in SIDES:
        cmyk = layers.get(side, {}).get("CMYK_Color_Print_Layer")
        white = layers.get(side, {}).get("White_Raised_Relief_Channel")
        if cmyk and white and cmyk["size"] != white["size"]:
            errors.append(
                f"{side} canvas mismatch: CMYK {cmyk['size']} vs white channel {white['size']}."
            )

    warnings.extend(
        [
            "Manual check still required: no physical metal rim, blank coin edge, bevel, shadow, lighting, or display background.",
            "Manual check still required: printed decorative borders, text bands, pattern bands, rays, inner frames, and texture borders inside the physical metal border are preserved in CMYK.",
            "Manual check still required: CMYK print artwork is trimmed to the actual printed artwork edge when cmyk_canvas_mode=trimmed_to_print_artwork, with no extra transparent reserve.",
            "Manual check still required: CMYK and white channel centers, artwork scale, and text positions align.",
            "Manual check still required: spelling, safe margins, copyright/IP, and cultural risks.",
        ]
    )

    report = {
        "project_folder": str(project_dir),
        "stage": args.stage,
        "white_channel_mode": white_channel_mode,
        "geometry_mode": geometry_mode,
        "print_geometry": print_geometry,
        "cmyk_manifest_canvas_size": manifest_canvas_size,
        "checked_at": datetime.now().isoformat(timespec="seconds"),
        "passed": not errors,
        "errors": errors,
        "warnings": warnings,
        "layers": layers,
    }
    json_path = qa_dir / f"uv_layer_qa_report_{args.stage}.json"
    md_path = qa_dir / f"uv_layer_qa_report_{args.stage}.md"
    json_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    md_path.write_text(render_markdown(report), encoding="utf-8")

    print(f"QA report: {json_path}")
    print("PASS" if report["passed"] else "FAIL")
    if errors:
        for error in errors:
            print(f"- {error}")

    if errors:
        raise SystemExit(1)


def render_markdown(report: dict[str, Any]) -> str:
    status = "PASS" if report["passed"] else "FAIL"
    lines = [
        "# UV Layer QA Report",
        "",
        f"- Project folder: `{report['project_folder']}`",
        f"- Stage: `{report['stage']}`",
        f"- White-channel mode: `{report['white_channel_mode']}`",
        f"- Geometry mode: `{report['geometry_mode']}`",
        f"- Print geometry: `{report['print_geometry']}`",
        f"- CMYK manifest canvas size: `{report.get('cmyk_manifest_canvas_size')}`",
        f"- Checked at: `{report['checked_at']}`",
        f"- Status: **{status}**",
        "",
        "## Errors",
        "",
    ]
    if report["errors"]:
        lines.extend(f"- {error}" for error in report["errors"])
    else:
        lines.append("- None")
    lines.extend(["", "## Warnings", ""])
    lines.extend(f"- {warning}" for warning in report["warnings"])
    lines.extend(["", "## Layers", ""])
    for side, side_layers in report["layers"].items():
        lines.append(f"### {side}")
        if not side_layers:
            lines.append("- No readable layers found.")
            continue
        for layer_name, info in side_layers.items():
            binary = info.get("binary_channel")
            circle = info.get("perfect_circle_alpha")
            suffix_parts = []
            if binary is not None:
                suffix_parts.append(f"binary channel: {binary}")
            if circle is not None:
                suffix_parts.append(f"perfect circle alpha: {circle}")
            no_white_edge = info.get("no_visible_white_edge")
            if no_white_edge is not None:
                suffix_parts.append(f"no visible white edge: {no_white_edge}")
            no_chroma_key_edge = info.get("no_visible_chroma_key_edge")
            if no_chroma_key_edge is not None:
                suffix_parts.append(f"no visible chroma-key edge: {no_chroma_key_edge}")
            coverage = info.get("white_coverage_ratio")
            if coverage is not None:
                suffix_parts.append(f"white coverage: {coverage:.2%}")
            suffix = "" if not suffix_parts else ", " + ", ".join(suffix_parts)
            lines.append(f"- {layer_name}: {info['size']}, mode {info['mode']}{suffix}")
    lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    main()
