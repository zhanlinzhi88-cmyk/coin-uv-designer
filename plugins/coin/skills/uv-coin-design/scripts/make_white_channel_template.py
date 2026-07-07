#!/usr/bin/env python3
"""Create a black white-channel template with the exact CMYK canvas size."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create a pure black template for the project-declared white-channel mode."
    )
    parser.add_argument("cmyk_layer", help="Matching CMYK Color Print Layer image.")
    parser.add_argument("out", help="Output white channel template path.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    cmyk_path = Path(args.cmyk_layer).expanduser().resolve()
    out_path = Path(args.out).expanduser().resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    with Image.open(cmyk_path) as image:
        template = Image.new("1", image.size, 0)
        template.save(out_path)

    print(f"Created same-size black channel template: {out_path}")


if __name__ == "__main__":
    main()
