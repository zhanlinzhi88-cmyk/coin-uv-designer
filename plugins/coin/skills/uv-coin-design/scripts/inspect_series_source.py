#!/usr/bin/env python3
"""Inspect an ordinary-version project before creating series variants."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

try:
    from PIL import Image
except ImportError:  # pragma: no cover
    Image = None  # type: ignore[assignment]


SIDES = ("front", "reverse")
CMYK_LAYER = "CMYK_Color_Print_Layer"
WHITE_LAYER = "White_Raised_Relief_Channel"
STANDARD_LAYERS = [
    f"{side}_{layer}.png"
    for side in SIDES
    for layer in (CMYK_LAYER, WHITE_LAYER)
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Read a finished UV coin project folder and report whether it can be used as a series master."
    )
    parser.add_argument("project_folder", help="Finished ordinary-version project folder.")
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print only JSON for tooling. Default prints a human summary followed by JSON.",
    )
    parser.add_argument(
        "--max-candidates",
        type=int,
        default=80,
        help="Maximum PNG candidates to list for non-standard folders.",
    )
    return parser.parse_args()


def image_info(path: Path) -> dict[str, Any]:
    info: dict[str, Any] = {
        "path": str(path),
        "exists": path.is_file(),
        "bytes": path.stat().st_size if path.is_file() else None,
    }
    if not path.is_file() or Image is None:
        return info
    with Image.open(path) as image:
        rgba = image.convert("RGBA")
        width, height = rgba.size
        alpha_values = sorted(set(rgba.getchannel("A").tobytes()))
        info.update(
            {
                "size": [width, height],
                "mode": image.mode,
                "format": image.format,
                "alpha_values_count": len(alpha_values),
                "alpha_values_preview": alpha_values[:8],
                "corner_alpha": [
                    rgba.getpixel((0, 0))[3],
                    rgba.getpixel((width - 1, 0))[3],
                    rgba.getpixel((0, height - 1))[3],
                    rgba.getpixel((width - 1, height - 1))[3],
                ],
                "center_alpha": rgba.getpixel((width // 2, height // 2))[3],
            }
        )
    return info


def read_json(path: Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def candidate_hint(path: Path) -> list[str]:
    name = path.name.lower()
    hints: list[str] = []
    if "front" in name or "正" in name:
        hints.append("front-name-hint")
    if "reverse" in name or "back" in name or "背" in name:
        hints.append("reverse-name-hint")
    if "cmyk" in name or "print" in name:
        hints.append("cmyk-name-hint")
    if "white" in name or "relief" in name or "浮雕" in name or "白" in name:
        hints.append("white-channel-name-hint")
    return hints


def scan_png_candidates(project_dir: Path, max_candidates: int) -> list[dict[str, Any]]:
    candidates: list[dict[str, Any]] = []
    for path in sorted(project_dir.rglob("*.png")):
        relative_parts = {part.lower() for part in path.relative_to(project_dir).parts}
        if "series" in relative_parts:
            continue
        item = image_info(path)
        item["relative_path"] = str(path.relative_to(project_dir))
        item["hints"] = candidate_hint(path)
        candidates.append(item)
        if len(candidates) >= max_candidates:
            break
    return candidates


def build_report(project_dir: Path, max_candidates: int) -> dict[str, Any]:
    brief_dir = project_dir / "brief"
    production_dir = project_dir / "production"
    required_cmyk = [
        production_dir / f"{side}_{CMYK_LAYER}.png"
        for side in SIDES
    ]
    optional_white = [
        production_dir / f"{side}_{WHITE_LAYER}.png"
        for side in SIDES
    ]
    layer_paths = required_cmyk + optional_white

    production_layers = {
        path.name: image_info(path)
        for path in layer_paths
    }
    missing_cmyk = [str(path.relative_to(project_dir)) for path in required_cmyk if not path.is_file()]
    missing_white = [str(path.relative_to(project_dir)) for path in optional_white if not path.is_file()]
    standard_project = project_dir.is_dir() and not missing_cmyk

    meta = read_json(brief_dir / "project_meta.json")
    latest_qa = sorted((project_dir / "qa").glob("uv_layer_qa_report_*.json"))

    return {
        "project_folder": str(project_dir),
        "exists": project_dir.is_dir(),
        "standard_project": standard_project,
        "requires_front_reverse_confirmation": not standard_project,
        "ordinary_version_read_only": True,
        "brief": {
            "project_meta_json": str(brief_dir / "project_meta.json"),
            "project_meta_exists": (brief_dir / "project_meta.json").is_file(),
            "approved_design_plan": str(brief_dir / "approved_design_plan.md"),
            "approved_design_plan_exists": (brief_dir / "approved_design_plan.md").is_file(),
            "project_meta": meta,
        },
        "production": {
            "folder": str(production_dir),
            "exists": production_dir.is_dir(),
            "missing_cmyk": missing_cmyk,
            "missing_white_channel": missing_white,
            "layers": production_layers,
            "cmyk_source_manifest_exists": (production_dir / "cmyk_source_manifest.json").is_file(),
        },
        "qa": {
            "latest_report": str(latest_qa[-1]) if latest_qa else None,
        },
        "png_candidates": [] if standard_project else scan_png_candidates(project_dir, max_candidates),
        "next_step": (
            "Propose variable-zone options from the standard production layers."
            if standard_project
            else "Ask the user to confirm front/reverse mapping from candidate PNG files before rendering."
        ),
    }


def print_summary(report: dict[str, Any]) -> None:
    print(f"Project: {report['project_folder']}")
    print(f"Standard series source: {report['standard_project']}")
    print(f"Ordinary version read-only: {report['ordinary_version_read_only']}")
    missing_cmyk = report["production"]["missing_cmyk"]
    missing_white = report["production"]["missing_white_channel"]
    if missing_cmyk:
        print("Missing CMYK layers:")
        for item in missing_cmyk:
            print(f"- {item}")
    if missing_white:
        print("Missing white/relief channels:")
        for item in missing_white:
            print(f"- {item}")
    if report["requires_front_reverse_confirmation"]:
        print("PNG candidates needing front/reverse confirmation:")
        for item in report["png_candidates"]:
            hints = ", ".join(item.get("hints", [])) or "no filename hint"
            print(f"- {item['relative_path']} ({hints})")
    print(f"Next step: {report['next_step']}")


def main() -> None:
    args = parse_args()
    project_dir = Path(args.project_folder).expanduser().resolve()
    report = build_report(project_dir, args.max_candidates)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return
    print_summary(report)
    print("")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
