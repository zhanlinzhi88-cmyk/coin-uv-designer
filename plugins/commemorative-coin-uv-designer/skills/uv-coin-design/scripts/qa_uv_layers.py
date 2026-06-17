#!/usr/bin/env python3
"""Validate UV commemorative coin production layer basics."""

from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Any

try:
    from PIL import Image
except ImportError as exc:  # pragma: no cover
    raise SystemExit(
        "Pillow is required for image QA. Install Pillow or use the Codex bundled Python runtime."
    ) from exc


SIDES = ("front", "reverse")
LAYER_TYPES = ("CMYK_Color_Print_Layer", "White_Raised_Relief_Channel")
EXTENSIONS = (".png", ".tif", ".tiff", ".jpg", ".jpeg")
REQUIRED_CMYK_METHOD = "ai_image_generation_from_confirmed_mockup"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Check UV coin production layer files.")
    parser.add_argument("project_folder", help="Path to a UV coin product folder.")
    parser.add_argument(
        "--strict-png",
        action="store_true",
        help="Require the default PNG filenames instead of accepting TIFF/JPEG variants.",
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


def inspect_image(path: Path) -> dict[str, Any]:
    with Image.open(path) as image:
        return {
            "path": str(path),
            "size": list(image.size),
            "mode": image.mode,
            "format": image.format,
        }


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


def main() -> None:
    args = parse_args()
    project_dir = Path(args.project_folder).expanduser().resolve()
    production_dir = project_dir / "production"
    qa_dir = project_dir / "qa"
    qa_dir.mkdir(parents=True, exist_ok=True)

    errors: list[str] = []
    warnings: list[str] = []
    layers: dict[str, dict[str, Any]] = {}

    if not project_dir.is_dir():
        raise SystemExit(f"Project folder does not exist: {project_dir}")
    if not production_dir.is_dir():
        errors.append(f"Missing production folder: {production_dir}")
    else:
        manifest_path = production_dir / "cmyk_source_manifest.json"
        if not manifest_path.is_file():
            errors.append(
                "Missing production/cmyk_source_manifest.json. CMYK masters must record the user-confirmed effect image source."
            )
        else:
            try:
                manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as exc:
                errors.append(f"Cannot read cmyk_source_manifest.json: {exc}")
            else:
                source_image = manifest.get("source_image")
                if not isinstance(source_image, str) or not source_image.strip():
                    errors.append("cmyk_source_manifest.json missing non-empty source_image.")
                elif not Path(source_image).expanduser().is_file():
                    warnings.append(
                        f"CMYK source image path is recorded but not readable on this machine: {source_image}"
                    )
                generation_method = manifest.get("generation_method")
                if generation_method != REQUIRED_CMYK_METHOD:
                    errors.append(
                        "cmyk_source_manifest.json generation_method must be "
                        f"{REQUIRED_CMYK_METHOD}; script crops or cutouts are not final CMYK masters."
                    )
                for field in ("front_output", "reverse_output", "generation_method", "prompt_file"):
                    value = manifest.get(field)
                    if not isinstance(value, str) or not value.strip():
                        errors.append(f"cmyk_source_manifest.json missing non-empty {field}.")
                        continue
                    if field in {"front_output", "reverse_output", "prompt_file"}:
                        field_path = Path(value).expanduser()
                        if not field_path.is_file():
                            errors.append(f"cmyk_source_manifest.json {field} is not readable: {value}")

    for side in SIDES:
        layers[side] = {}
        for layer_type in LAYER_TYPES:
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

            if layer_type == "White_Raised_Relief_Channel":
                ok, messages = is_binary_channel(layer_path)
                info["binary_channel"] = ok
                if not ok:
                    errors.extend(f"{layer_path.name}: {message}" for message in messages)

    for side in SIDES:
        cmyk = layers.get(side, {}).get("CMYK_Color_Print_Layer")
        white = layers.get(side, {}).get("White_Raised_Relief_Channel")
        if cmyk and white and cmyk["size"] != white["size"]:
            errors.append(
                f"{side} canvas mismatch: CMYK {cmyk['size']} vs white channel {white['size']}."
            )

    warnings.extend(
        [
            "Manual check still required: no coin rim, bevel, shadow, lighting, or display background.",
            "Manual check still required: CMYK and white channel centers, artwork scale, and text positions align.",
            "Manual check still required: spelling, safe margins, copyright/IP, and cultural risks.",
        ]
    )

    report = {
        "project_folder": str(project_dir),
        "checked_at": datetime.now().isoformat(timespec="seconds"),
        "passed": not errors,
        "errors": errors,
        "warnings": warnings,
        "layers": layers,
    }
    json_path = qa_dir / "uv_layer_qa_report.json"
    md_path = qa_dir / "uv_layer_qa_report.md"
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
            suffix = "" if binary is None else f", binary channel: {binary}"
            lines.append(f"- {layer_name}: {info['size']}, mode {info['mode']}{suffix}")
    lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    main()
