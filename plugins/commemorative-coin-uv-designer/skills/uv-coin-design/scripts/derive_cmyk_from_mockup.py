#!/usr/bin/env python3
"""Create same-size reference crops from an approved two-sided mockup.

This helper is not a final CMYK master generator. Stage 3 formal CMYK masters
must be generated with an AI image generation/editing tool from the confirmed
mockup source.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter


def parse_point(value: str) -> tuple[float, float]:
    try:
        x_raw, y_raw = value.split(",", 1)
        return float(x_raw), float(y_raw)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("Use X,Y, for example 410,612.") from exc


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Create front/reverse reference crops from an approved mockup. "
            "These files are drafts for AI prompting or QA only, not final CMYK masters."
        )
    )
    parser.add_argument("mockup", help="Approved Stage 2 mockup image.")
    parser.add_argument("--out-dir", required=True, help="Folder for reference crop drafts.")
    parser.add_argument("--front-center", required=True, type=parse_point, help="Front coin center X,Y.")
    parser.add_argument("--reverse-center", required=True, type=parse_point, help="Reverse coin center X,Y.")
    parser.add_argument("--radius", required=True, type=float, help="Outer coin radius in source pixels.")
    parser.add_argument(
        "--rim-trim",
        type=float,
        default=0.035,
        help="Fraction of radius to trim from the outside rim. Default: 0.035.",
    )
    parser.add_argument("--output-size", type=int, default=2048, help="Square output pixels.")
    parser.add_argument(
        "--background",
        choices=("transparent", "white"),
        default="transparent",
        help="Canvas outside printable art.",
    )
    parser.add_argument(
        "--confirmation-note",
        default="Reference crop only; not a final CMYK production layer.",
        help="Confirmation note to store in cmyk_reference_crop_manifest.json.",
    )
    return parser.parse_args()


def derive_side(
    source: Image.Image,
    *,
    center: tuple[float, float],
    radius: float,
    rim_trim: float,
    output_size: int,
    background: str,
) -> Image.Image:
    effective_radius = radius * (1.0 - rim_trim)
    left = center[0] - effective_radius
    top = center[1] - effective_radius
    right = center[0] + effective_radius
    bottom = center[1] + effective_radius

    cropped = source.crop((round(left), round(top), round(right), round(bottom))).convert("RGBA")
    cropped = cropped.resize((output_size, output_size), Image.Resampling.LANCZOS)

    mask = Image.new("L", (output_size, output_size), 0)
    pad = round(output_size * 0.004)
    draw = ImageDraw.Draw(mask)
    draw.ellipse((pad, pad, output_size - pad - 1, output_size - pad - 1), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(radius=0.35))

    base_color = (255, 255, 255, 255) if background == "white" else (255, 255, 255, 0)
    output = Image.new("RGBA", (output_size, output_size), base_color)
    output.alpha_composite(cropped)
    output.putalpha(mask if background == "transparent" else Image.new("L", output.size, 255))

    if background == "white":
        white = Image.new("RGBA", output.size, (255, 255, 255, 255))
        white.alpha_composite(cropped)
        white.putalpha(255)
        return white
    return output


def main() -> None:
    args = parse_args()
    source_path = Path(args.mockup).expanduser().resolve()
    out_dir = Path(args.out_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    source = Image.open(source_path).convert("RGBA")
    front = derive_side(
        source,
        center=args.front_center,
        radius=args.radius,
        rim_trim=args.rim_trim,
        output_size=args.output_size,
        background=args.background,
    )
    reverse = derive_side(
        source,
        center=args.reverse_center,
        radius=args.radius,
        rim_trim=args.rim_trim,
        output_size=args.output_size,
        background=args.background,
    )

    front_path = out_dir / "front_CMYK_Source_Reference_Crop.png"
    reverse_path = out_dir / "reverse_CMYK_Source_Reference_Crop.png"
    front.save(front_path)
    reverse.save(reverse_path)

    manifest = {
        "source_image": str(source_path),
        "source_rule": "Reference crops may help AI prompting or QA, but final CMYK masters must be AI-generated or AI-edited from the confirmed mockup.",
        "generation_method": "script_reference_crop_not_final",
        "confirmation_note": args.confirmation_note,
        "front_output": str(front_path),
        "reverse_output": str(reverse_path),
        "front_center": list(args.front_center),
        "reverse_center": list(args.reverse_center),
        "source_radius": args.radius,
        "rim_trim": args.rim_trim,
        "canvas_size": [args.output_size, args.output_size],
        "background": args.background,
    }
    (out_dir / "cmyk_reference_crop_manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    print("WARNING: reference crops only; do not use these as final CMYK production layers.")
    print(f"front: {front_path}")
    print(f"reverse: {reverse_path}")
    print(f"reference manifest: {out_dir / 'cmyk_reference_crop_manifest.json'}")
    print(f"canvas: {args.output_size}x{args.output_size}")


if __name__ == "__main__":
    main()
