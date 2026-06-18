#!/usr/bin/env python3
"""Verify that Stage 3 has a real local confirmed Stage 2 source image."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image


CONFIRMED_NAME = "stage2-confirmed-mockup.png"
RECORD_NAME = "stage2_confirmed_mockup.json"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Stop Stage 3 unless the confirmed Stage 2 mockup exists locally."
    )
    parser.add_argument("project_folder", help="Path to the UV coin product folder.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    project_dir = Path(args.project_folder).expanduser().resolve()
    concept_dir = project_dir / "concept"
    confirmed = concept_dir / CONFIRMED_NAME
    record_path = concept_dir / RECORD_NAME

    if not confirmed.is_file():
        raise SystemExit(
            "Stage 3 blocked: no local confirmed Stage 2 mockup found. "
            f"Expected {confirmed}. Use confirm_stage2_mockup.py with a real local image file first."
        )
    if not record_path.is_file():
        raise SystemExit(
            "Stage 3 blocked: confirmed mockup record is missing. "
            f"Expected {record_path}."
        )

    record = json.loads(record_path.read_text(encoding="utf-8"))
    if Path(record.get("confirmed_mockup", "")).resolve() != confirmed.resolve():
        raise SystemExit("Stage 3 blocked: confirmation record does not match confirmed mockup path.")

    with Image.open(confirmed) as image:
        width, height = image.size
        if width <= 0 or height <= 0:
            raise SystemExit("Stage 3 blocked: confirmed mockup has invalid image dimensions.")
        print(f"Stage 3 ready: {confirmed}")
        print(f"confirmed mockup size: {width}x{height}")


if __name__ == "__main__":
    main()
