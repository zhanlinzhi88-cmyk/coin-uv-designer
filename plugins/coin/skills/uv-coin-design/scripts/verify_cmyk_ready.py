#!/usr/bin/env python3
"""Verify that direct CMYK print generation has an approved local source."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


WHITE_CHANNEL_MODES = {"flat_white_support", "raised_white_build"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Check direct CMYK readiness from an approved design plan."
    )
    parser.add_argument("project_folder", help="Path to the UV coin product folder.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    project_dir = Path(args.project_folder).expanduser().resolve()
    brief_dir = project_dir / "brief"
    meta_path = brief_dir / "project_meta.json"
    design_plan = brief_dir / "approved_design_plan.md"

    if not meta_path.is_file():
        raise SystemExit(f"CMYK readiness blocked: missing project metadata: {meta_path}")
    try:
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"CMYK readiness blocked: cannot read project metadata: {exc}") from exc
    if meta.get("geometry_mode") != "circular_uv":
        raise SystemExit(
            "CMYK readiness blocked: bundled production scripts support circular_uv only. "
            "Use the factory's template and an adapted workflow for non-circular geometry."
        )
    if meta.get("white_channel_mode") not in WHITE_CHANNEL_MODES:
        raise SystemExit(
            "CMYK readiness blocked: project_meta.json must declare flat_white_support "
            "or raised_white_build."
        )

    if not design_plan.is_file() or not design_plan.read_text(encoding="utf-8").strip():
        raise SystemExit(
            "CMYK readiness blocked: save the selected design in "
            f"{design_plan} before generating print artwork."
        )

    print(f"Direct CMYK ready: {design_plan}")


if __name__ == "__main__":
    main()
