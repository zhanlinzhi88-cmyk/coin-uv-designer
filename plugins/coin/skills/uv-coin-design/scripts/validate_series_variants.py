#!/usr/bin/env python3
"""Validate that series variants only changed the approved variable zone."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image


SIDES = ("front", "reverse")
CMYK_LAYER = "CMYK_Color_Print_Layer"
WHITE_LAYER = "White_Raised_Relief_Channel"
SERIES_METHOD = "series_local_overlay_from_approved_master"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Check local-overlay series variants against their ordinary-version source."
    )
    parser.add_argument("source_project", help="Ordinary-version source project folder.")
    parser.add_argument(
        "variant_project",
        nargs="*",
        help="Variant folder(s). Defaults to all folders under <source>/series.",
    )
    return parser.parse_args()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_json(path: Path) -> dict[str, Any]:
    if not path.is_file():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def load_rgba(path: Path) -> np.ndarray:
    with Image.open(path) as image:
        return np.array(image.convert("RGBA"))


def allowed_mask(size: tuple[int, int], side: str, modified_side: str, bbox_px: list[int]) -> np.ndarray:
    width, height = size
    mask = np.zeros((height, width), dtype=bool)
    if side != modified_side:
        return mask
    left, top, right, bottom = [int(value) for value in bbox_px]
    left = max(0, min(width, left))
    right = max(0, min(width, right))
    top = max(0, min(height, top))
    bottom = max(0, min(height, bottom))
    mask[top:bottom, left:right] = True
    return mask


def visible_binary_errors(path: Path) -> list[str]:
    errors: list[str] = []
    with Image.open(path) as image:
        rgba = image.convert("RGBA")
        colors = rgba.getcolors(maxcolors=rgba.size[0] * rgba.size[1] + 1)
        if colors is None:
            return ["Could not enumerate channel colors."]
        visible_values: set[tuple[int, int, int]] = set()
        alpha_values: set[int] = set()
        for _count, (red, green, blue, alpha) in colors:
            alpha_values.add(alpha)
            if alpha == 0:
                continue
            visible_values.add((red, green, blue))
        unexpected = sorted(visible_values - {(0, 0, 0), (255, 255, 255)})
        if unexpected:
            errors.append(f"White channel contains non-binary visible colors: {unexpected[:8]}")
        if alpha_values - {0, 255}:
            errors.append("White channel contains alpha values other than 0 or 255.")
    return errors


def compare_layer(
    source_path: Path,
    variant_path: Path,
    side: str,
    modified_side: str,
    bbox_px: list[int],
    layer_type: str,
) -> tuple[list[str], dict[str, Any]]:
    errors: list[str] = []
    details: dict[str, Any] = {
        "source": str(source_path),
        "variant": str(variant_path),
        "layer_type": layer_type,
    }
    if not source_path.is_file() and not variant_path.is_file():
        details["status"] = "absent-in-source-and-variant"
        return errors, details
    if not source_path.is_file() or not variant_path.is_file():
        errors.append(f"{side}_{layer_type}: source/variant file presence does not match.")
        details["status"] = "missing"
        return errors, details

    source = load_rgba(source_path)
    variant = load_rgba(variant_path)
    if source.shape != variant.shape:
        errors.append(f"{side}_{layer_type}: size mismatch {source.shape} vs {variant.shape}.")
        details["status"] = "size-mismatch"
        return errors, details

    height, width = source.shape[:2]
    diff = np.any(source != variant, axis=2)
    mask = allowed_mask((width, height), side, modified_side, bbox_px)
    outside_diff = int(np.count_nonzero(diff & ~mask))
    inside_diff = int(np.count_nonzero(diff & mask))
    details.update(
        {
            "size": [width, height],
            "inside_variable_zone_diff_pixels": inside_diff,
            "outside_variable_zone_diff_pixels": outside_diff,
        }
    )
    if outside_diff:
        errors.append(f"{side}_{layer_type}: {outside_diff} pixels changed outside the approved variable zone.")
    if side == modified_side and layer_type == CMYK_LAYER and inside_diff == 0:
        errors.append(f"{side}_{layer_type}: no pixels changed inside the approved variable zone.")
    if layer_type == CMYK_LAYER:
        alpha_diff = int(np.count_nonzero(source[:, :, 3] != variant[:, :, 3]))
        details["alpha_diff_pixels"] = alpha_diff
        if alpha_diff:
            errors.append(f"{side}_{layer_type}: alpha channel changed in {alpha_diff} pixels.")
    if layer_type == WHITE_LAYER and variant_path.is_file():
        for error in visible_binary_errors(variant_path):
            errors.append(f"{side}_{layer_type}: {error}")
    return errors, details


def variant_dirs(source_project: Path, explicit_variants: list[str]) -> list[Path]:
    if explicit_variants:
        return [Path(item).expanduser().resolve() for item in explicit_variants]
    series_root = source_project / "series"
    if not series_root.is_dir():
        return []
    return sorted(path for path in series_root.iterdir() if (path / "production").is_dir())


def validate_variant(source_project: Path, variant_dir: Path) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    production_dir = variant_dir / "production"
    manifest = read_json(production_dir / "cmyk_source_manifest.json")
    record = read_json(variant_dir / "brief" / "series_variant.json")
    modified_side = str(manifest.get("series_modified_side") or record.get("modified_side") or "")
    bbox_px = manifest.get("series_variable_zone_px") or record.get("variable_zone_px")
    if manifest.get("generation_method") != SERIES_METHOD:
        errors.append("cmyk_source_manifest.json must declare generation_method=series_local_overlay_from_approved_master.")
    if modified_side not in SIDES:
        errors.append("Series manifest must declare series_modified_side as front or reverse.")
        modified_side = "front"
    if not (isinstance(bbox_px, list) and len(bbox_px) == 4):
        errors.append("Series manifest must declare series_variable_zone_px with four values.")
        bbox_px = [0, 0, 0, 0]

    hash_results: dict[str, Any] = {}
    source_hashes = manifest.get("series_source_hashes")
    if not isinstance(source_hashes, dict) or not source_hashes:
        errors.append("Series manifest must contain series_source_hashes.")
    else:
        for relative, expected_hash in sorted(source_hashes.items()):
            source_path = source_project / str(relative)
            if not source_path.is_file():
                errors.append(f"Source file missing during hash check: {relative}")
                continue
            actual_hash = sha256_file(source_path)
            ok = actual_hash == expected_hash
            hash_results[relative] = ok
            if not ok:
                errors.append(f"Ordinary version source file changed after rendering: {relative}")

    layer_details: dict[str, Any] = {}
    for side in SIDES:
        layer_details[side] = {}
        for layer_type in (CMYK_LAYER, WHITE_LAYER):
            filename = f"{side}_{layer_type}.png"
            layer_errors, details = compare_layer(
                source_project / "production" / filename,
                production_dir / filename,
                side,
                modified_side,
                [int(value) for value in bbox_px],
                layer_type,
            )
            errors.extend(layer_errors)
            layer_details[side][layer_type] = details

    if layer_details.get(modified_side, {}).get(WHITE_LAYER, {}).get("status") == "absent-in-source-and-variant":
        warnings.append("Source has no white/relief channel for the modified side; generate or confirm white strategy before handoff.")

    report = {
        "source_project": str(source_project),
        "variant_project": str(variant_dir),
        "variant_text": manifest.get("series_variant_text") or record.get("variant_text"),
        "modified_side": modified_side,
        "variable_zone_px": bbox_px,
        "checked_at": datetime.now().isoformat(timespec="seconds"),
        "passed": not errors,
        "errors": errors,
        "warnings": warnings,
        "source_hash_results": hash_results,
        "layers": layer_details,
    }
    qa_dir = variant_dir / "qa"
    qa_dir.mkdir(parents=True, exist_ok=True)
    (qa_dir / "series_variant_qa_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (qa_dir / "series_variant_qa_report.md").write_text(render_markdown(report), encoding="utf-8")
    return report


def render_markdown(report: dict[str, Any]) -> str:
    status = "PASS" if report["passed"] else "FAIL"
    lines = [
        "# Series Variant QA Report",
        "",
        f"- Source project: `{report['source_project']}`",
        f"- Variant project: `{report['variant_project']}`",
        f"- Variant text: `{report.get('variant_text')}`",
        f"- Modified side: `{report['modified_side']}`",
        f"- Variable zone px: `{report['variable_zone_px']}`",
        f"- Checked at: `{report['checked_at']}`",
        f"- Status: **{status}**",
        "",
        "## Errors",
        "",
    ]
    lines.extend(f"- {error}" for error in report["errors"]) if report["errors"] else lines.append("- None")
    lines.extend(["", "## Warnings", ""])
    lines.extend(f"- {warning}" for warning in report["warnings"]) if report["warnings"] else lines.append("- None")
    lines.extend(["", "## Layer Diffs", ""])
    for side, side_layers in report["layers"].items():
        lines.append(f"### {side}")
        for layer_name, details in side_layers.items():
            if "outside_variable_zone_diff_pixels" in details:
                lines.append(
                    f"- {layer_name}: inside diff {details['inside_variable_zone_diff_pixels']}, "
                    f"outside diff {details['outside_variable_zone_diff_pixels']}"
                )
            else:
                lines.append(f"- {layer_name}: {details.get('status', 'checked')}")
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    args = parse_args()
    source_project = Path(args.source_project).expanduser().resolve()
    if not source_project.is_dir():
        raise SystemExit(f"Source project folder does not exist: {source_project}")
    variants = variant_dirs(source_project, args.variant_project)
    if not variants:
        raise SystemExit(f"No variant folders found. Pass variants explicitly or create folders under {source_project / 'series'}")

    reports = [validate_variant(source_project, variant) for variant in variants]
    for report in reports:
        print(f"series QA: {report['variant_project']}")
        print("PASS" if report["passed"] else "FAIL")
        for error in report["errors"]:
            print(f"- {error}")
    if any(not report["passed"] for report in reports):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
