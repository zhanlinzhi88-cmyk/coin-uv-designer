#!/usr/bin/env python3
"""Prepare side-isolated Stage 3 reference sources from the confirmed mockup.

These files are not CMYK masters. They exist only to give the image model one
approved side at a time, reducing side mixing and prompt-only reinterpretation.
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path

from PIL import Image


CONFIRMED_MOCKUP = "stage2-confirmed-mockup.png"


def parse_box(value: str) -> tuple[int, int, int, int]:
    try:
        parts = [int(round(float(part.strip()))) for part in value.split(",")]
    except ValueError as exc:
        raise argparse.ArgumentTypeError("Use LEFT,TOP,RIGHT,BOTTOM in pixels.") from exc
    if len(parts) != 4:
        raise argparse.ArgumentTypeError("Use LEFT,TOP,RIGHT,BOTTOM in pixels.")
    left, top, right, bottom = parts
    if right <= left or bottom <= top:
        raise argparse.ArgumentTypeError("Crop box must have positive width and height.")
    return left, top, right, bottom


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Create single-side reference source images from concept/stage2-confirmed-mockup.png. "
            "Use these as AI image references only; never as final CMYK production layers."
        )
    )
    parser.add_argument("project_folder", help="Path to the UV coin product folder.")
    parser.add_argument(
        "--source",
        help="Confirmed Stage 2 mockup image. Defaults to concept/stage2-confirmed-mockup.png.",
    )
    parser.add_argument(
        "--layout",
        choices=("horizontal-pair", "manual-boxes"),
        default="horizontal-pair",
        help="How to isolate front/reverse sources. Default: horizontal-pair.",
    )
    parser.add_argument(
        "--split-x",
        type=int,
        help="X position for horizontal-pair split. Defaults to half the image width.",
    )
    parser.add_argument("--front-box", type=parse_box, help="Manual front crop box.")
    parser.add_argument("--reverse-box", type=parse_box, help="Manual reverse crop box.")
    parser.add_argument(
        "--no-square-pad",
        action="store_true",
        help="Keep rectangular crops instead of square padded reference images.",
    )
    return parser.parse_args()


def square_pad(image: Image.Image, color: tuple[int, int, int, int]) -> Image.Image:
    width, height = image.size
    if width == height:
        return image
    size = max(width, height)
    canvas = Image.new("RGBA", (size, size), color)
    offset = ((size - width) // 2, (size - height) // 2)
    canvas.alpha_composite(image, offset)
    return canvas


def clamp_box(box: tuple[int, int, int, int], size: tuple[int, int]) -> tuple[int, int, int, int]:
    width, height = size
    left, top, right, bottom = box
    left = max(0, min(left, width - 1))
    top = max(0, min(top, height - 1))
    right = max(left + 1, min(right, width))
    bottom = max(top + 1, min(bottom, height))
    return left, top, right, bottom


def main() -> None:
    args = parse_args()
    project_dir = Path(args.project_folder).expanduser().resolve()
    concept_dir = project_dir / "concept"
    source_path = (
        Path(args.source).expanduser().resolve()
        if args.source
        else (concept_dir / CONFIRMED_MOCKUP).resolve()
    )
    if not source_path.is_file():
        raise SystemExit(f"Confirmed Stage 2 mockup does not exist: {source_path}")

    with Image.open(source_path) as source_image:
        source = source_image.convert("RGBA")
    width, height = source.size

    if args.layout == "horizontal-pair":
        split_x = args.split_x if args.split_x is not None else width // 2
        if split_x <= 0 or split_x >= width:
            raise SystemExit(f"--split-x must be inside the image width 0..{width}: {split_x}")
        front_box = (0, 0, split_x, height)
        reverse_box = (split_x, 0, width, height)
    else:
        if not args.front_box or not args.reverse_box:
            raise SystemExit("--front-box and --reverse-box are required with --layout manual-boxes.")
        front_box = args.front_box
        reverse_box = args.reverse_box

    front_box = clamp_box(front_box, source.size)
    reverse_box = clamp_box(reverse_box, source.size)
    pad_color = source.getpixel((0, 0))

    front = source.crop(front_box)
    reverse = source.crop(reverse_box)
    if not args.no_square_pad:
        front = square_pad(front, pad_color)
        reverse = square_pad(reverse, pad_color)

    front_path = concept_dir / "stage3-front-source-reference.png"
    reverse_path = concept_dir / "stage3-reverse-source-reference.png"
    front.save(front_path, format="PNG")
    reverse.save(reverse_path, format="PNG")

    manifest = {
        "source_image": str(source_path),
        "source_rule": (
            "Side reference sources are derived from the user-confirmed Stage 2 mockup. "
            "They are for AI image reference isolation only and are not final CMYK masters."
        ),
        "generation_method": "side_isolated_reference_sources_not_final",
        "layout": args.layout,
        "front_reference_source": str(front_path),
        "reverse_reference_source": str(reverse_path),
        "front_box": list(front_box),
        "reverse_box": list(reverse_box),
        "front_size": list(front.size),
        "reverse_size": list(reverse.size),
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }
    manifest_path = concept_dir / "stage3_reference_sources_manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    print("Stage 3 side reference sources created.")
    print("These are AI reference sources only, not final CMYK masters.")
    print(f"front reference: {front_path}")
    print(f"reverse reference: {reverse_path}")
    print(f"manifest: {manifest_path}")


if __name__ == "__main__":
    main()
