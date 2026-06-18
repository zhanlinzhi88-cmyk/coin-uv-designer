#!/usr/bin/env python3
"""Save a user-approved Stage 2 mockup as the local source for Stage 3."""

from __future__ import annotations

import argparse
import json
import shutil
from datetime import datetime
from pathlib import Path

from PIL import Image


CONFIRMED_NAME = "stage2-confirmed-mockup.png"
RECORD_NAME = "stage2_confirmed_mockup.json"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Copy a real local Stage 2 mockup image into concept/ and record approval."
    )
    parser.add_argument("project_folder", help="Path to the UV coin product folder.")
    parser.add_argument("--source", required=True, help="Local image file approved by the user.")
    parser.add_argument(
        "--approval-note",
        default="User approved this Stage 2 visual mockup for Stage 3 source-lock.",
        help="Short approval note to store with the confirmed mockup record.",
    )
    parser.add_argument(
        "--replace",
        action="store_true",
        help="Replace an existing confirmed mockup record.",
    )
    return parser.parse_args()


def inspect_image(path: Path) -> dict[str, object]:
    with Image.open(path) as image:
        width, height = image.size
        return {
            "format": image.format,
            "mode": image.mode,
            "size": [width, height],
        }


def main() -> None:
    args = parse_args()
    project_dir = Path(args.project_folder).expanduser().resolve()
    concept_dir = project_dir / "concept"
    source = Path(args.source).expanduser().resolve()
    out = concept_dir / CONFIRMED_NAME
    record_path = concept_dir / RECORD_NAME

    if not source.is_file():
        raise SystemExit(f"Approved Stage 2 source image does not exist: {source}")
    if out.exists() and not args.replace:
        raise SystemExit(f"Confirmed mockup already exists: {out}. Use --replace to overwrite.")

    source_info = inspect_image(source)
    if source_info["format"] not in {"PNG", "JPEG", "WEBP"}:
        raise SystemExit(f"Unsupported approved mockup format: {source_info['format']}")

    concept_dir.mkdir(parents=True, exist_ok=True)
    # Convert to PNG for stable downstream processing, even if the approved source was JPEG/WEBP.
    with Image.open(source) as image:
        image.convert("RGBA").save(out, format="PNG")
    confirmed_info = inspect_image(out)

    record = {
        "confirmed_mockup": str(out),
        "original_source": str(source),
        "source_info": source_info,
        "confirmed_info": confirmed_info,
        "approval_note": args.approval_note,
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "stage3_gate": "Stage 3 may start only from this local confirmed mockup file.",
    }
    record_path.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"confirmed mockup: {out}")
    print(f"confirmation record: {record_path}")


if __name__ == "__main__":
    main()
