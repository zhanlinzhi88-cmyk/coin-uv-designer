#!/usr/bin/env python3
"""Render a local-overlay series variant from an approved ordinary-version project."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont


SIDES = ("front", "reverse")
CMYK_LAYER = "CMYK_Color_Print_Layer"
WHITE_LAYER = "White_Raised_Relief_Channel"
SERIES_METHOD = "series_local_overlay_from_approved_master"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create a year/month/series variant by changing only one approved variable zone."
    )
    parser.add_argument("project_folder", help="Finished ordinary-version project folder.")
    parser.add_argument(
        "--variant",
        action="append",
        required=True,
        help='Variant text to render, for example "1 YEAR". Repeat for a batch.',
    )
    parser.add_argument(
        "--side",
        choices=SIDES,
        required=True,
        help="Side where the variable text should be added.",
    )
    parser.add_argument(
        "--bbox-pct",
        required=True,
        help="Variable zone as left,top,right,bottom percentages from 0 to 1.",
    )
    parser.add_argument(
        "--out-root",
        default=None,
        help="Output root. Defaults to <project-folder>/series.",
    )
    parser.add_argument(
        "--font",
        default=None,
        help="Optional .ttf/.otf font path. Defaults to a bold system font when available.",
    )
    parser.add_argument(
        "--font-size-pct",
        type=float,
        default=0.064,
        help="Starting font size as a fraction of image width before fitting to the bbox.",
    )
    parser.add_argument("--fill", default="#f4d073", help="CMYK overlay text fill color.")
    parser.add_argument("--stroke-fill", default="#3b2612", help="CMYK overlay text stroke color.")
    parser.add_argument(
        "--stroke-width-pct",
        type=float,
        default=0.004,
        help="Stroke width as a fraction of image width.",
    )
    parser.add_argument(
        "--no-white-channel-text",
        action="store_true",
        help="Do not add the variant text to an existing white/relief channel.",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace an existing series/<variant> folder.",
    )
    return parser.parse_args()


def parse_bbox_pct(value: str) -> tuple[float, float, float, float]:
    parts = [part.strip() for part in value.split(",")]
    if len(parts) != 4:
        raise SystemExit("--bbox-pct must contain four comma-separated numbers.")
    try:
        left, top, right, bottom = [float(part) for part in parts]
    except ValueError as exc:
        raise SystemExit("--bbox-pct values must be numbers.") from exc
    if not (0 <= left < right <= 1 and 0 <= top < bottom <= 1):
        raise SystemExit("--bbox-pct must satisfy 0 <= left < right <= 1 and 0 <= top < bottom <= 1.")
    return left, top, right, bottom


def bbox_pct_to_px(size: tuple[int, int], bbox_pct: tuple[float, float, float, float]) -> tuple[int, int, int, int]:
    width, height = size
    left, top, right, bottom = bbox_pct
    return (
        round(left * width),
        round(top * height),
        round(right * width),
        round(bottom * height),
    )


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    if slug:
        return slug
    digest = hashlib.sha1(text.encode("utf-8")).hexdigest()[:8]
    return f"variant-{digest}"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def parse_hex_color(value: str) -> tuple[int, int, int]:
    normalized = value.strip().lstrip("#")
    if len(normalized) != 6:
        raise SystemExit(f"Color must be #RRGGBB: {value}")
    try:
        return tuple(int(normalized[index : index + 2], 16) for index in (0, 2, 4))  # type: ignore[return-value]
    except ValueError as exc:
        raise SystemExit(f"Color must be #RRGGBB: {value}") from exc


def font_candidates(explicit: str | None) -> list[Path]:
    candidates: list[Path] = []
    if explicit:
        candidates.append(Path(explicit).expanduser())
    candidates.extend(
        [
            Path(r"C:\Windows\Fonts\arialbd.ttf"),
            Path(r"C:\Windows\Fonts\Arial.ttf"),
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
            Path("/Library/Fonts/Arial Bold.ttf"),
        ]
    )
    return candidates


def load_font(size: int, explicit: str | None) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for candidate in font_candidates(explicit):
        if candidate.is_file():
            return ImageFont.truetype(str(candidate), size=size)
    return ImageFont.load_default()


def text_size(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, stroke_width: int) -> tuple[int, int]:
    bbox = draw.textbbox((0, 0), text, font=font, stroke_width=stroke_width)
    return bbox[2] - bbox[0], bbox[3] - bbox[1]


def fit_font(
    text: str,
    box_size: tuple[int, int],
    start_size: int,
    stroke_width: int,
    explicit_font: str | None,
) -> ImageFont.ImageFont:
    probe = Image.new("RGBA", (10, 10), (0, 0, 0, 0))
    draw = ImageDraw.Draw(probe)
    max_width, max_height = box_size
    for size in range(max(start_size, 6), 5, -1):
        font = load_font(size, explicit_font)
        width, height = text_size(draw, text, font, stroke_width)
        if width <= max_width * 0.92 and height <= max_height * 0.82:
            return font
    return load_font(6, explicit_font)


def clip_overlay_to_base_alpha(overlay: Image.Image, base: Image.Image, bbox_px: tuple[int, int, int, int]) -> Image.Image:
    alpha = overlay.getchannel("A")
    base_alpha = base.getchannel("A")
    zone_mask = Image.new("L", overlay.size, 0)
    ImageDraw.Draw(zone_mask).rectangle(bbox_px, fill=255)
    alpha = Image.composite(alpha, Image.new("L", overlay.size, 0), zone_mask)
    alpha = Image.composite(alpha, Image.new("L", overlay.size, 0), base_alpha)
    overlay.putalpha(alpha)
    return overlay


def render_cmyk_text(
    source: Path,
    output: Path,
    text: str,
    bbox_px: tuple[int, int, int, int],
    fill: tuple[int, int, int],
    stroke_fill: tuple[int, int, int],
    stroke_width_pct: float,
    font_size_pct: float,
    font_path: str | None,
) -> dict[str, Any]:
    with Image.open(source) as image:
        base = image.convert("RGBA")
    width, height = base.size
    left, top, right, bottom = bbox_px
    stroke_width = max(1, round(width * stroke_width_pct))
    start_size = max(6, round(width * font_size_pct))
    font = fit_font(text, (right - left, bottom - top), start_size, stroke_width, font_path)
    overlay = Image.new("RGBA", base.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    text_width, text_height = text_size(draw, text, font, stroke_width)
    x = left + ((right - left) - text_width) / 2
    y = top + ((bottom - top) - text_height) / 2
    draw.text(
        (x, y),
        text,
        font=font,
        fill=(*fill, 255),
        stroke_width=stroke_width,
        stroke_fill=(*stroke_fill, 255),
    )
    overlay = clip_overlay_to_base_alpha(overlay, base, bbox_px)
    result = Image.alpha_composite(base, overlay)
    result.save(output, format="PNG")
    return {
        "font_size_px": getattr(font, "size", None),
        "stroke_width_px": stroke_width,
        "text_box_px": [round(x), round(y), round(x + text_width), round(y + text_height)],
    }


def cmyk_alpha_mask(path: Path) -> Image.Image:
    with Image.open(path) as image:
        return image.convert("RGBA").getchannel("A")


def render_white_text(
    source: Path,
    output: Path,
    cmyk_alpha: Image.Image,
    text: str,
    bbox_px: tuple[int, int, int, int],
    font_size_pct: float,
    font_path: str | None,
) -> dict[str, Any]:
    with Image.open(source) as image:
        white = image.convert("L").point(lambda value: 255 if value >= 128 else 0)
    width, _height = white.size
    left, top, right, bottom = bbox_px
    start_size = max(6, round(width * font_size_pct))
    font = fit_font(text, (right - left, bottom - top), start_size, 0, font_path)
    overlay = Image.new("L", white.size, 0)
    draw = ImageDraw.Draw(overlay)
    text_width, text_height = text_size(draw, text, font, 0)
    x = left + ((right - left) - text_width) / 2
    y = top + ((bottom - top) - text_height) / 2
    draw.text((x, y), text, font=font, fill=255)

    zone_mask = Image.new("L", white.size, 0)
    ImageDraw.Draw(zone_mask).rectangle(bbox_px, fill=255)
    overlay = Image.composite(overlay, Image.new("L", white.size, 0), zone_mask)
    overlay = Image.composite(overlay, Image.new("L", white.size, 0), cmyk_alpha)
    result = Image.composite(Image.new("L", white.size, 255), white, overlay)
    result = result.point(lambda value: 255 if value >= 128 else 0)
    result.save(output, format="PNG")
    return {
        "font_size_px": getattr(font, "size", None),
        "text_box_px": [round(x), round(y), round(x + text_width), round(y + text_height)],
    }


def copy_if_exists(source: Path, target: Path) -> bool:
    if not source.is_file():
        return False
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)
    return True


def safe_prepare_variant_dir(path: Path, overwrite: bool) -> None:
    if path.exists():
        if not overwrite:
            raise SystemExit(f"Variant folder already exists; pass --overwrite to replace it: {path}")
        if path.name in {"", ".", ".."}:
            raise SystemExit(f"Unsafe variant folder: {path}")
        shutil.rmtree(path)
    (path / "brief").mkdir(parents=True, exist_ok=True)
    (path / "production").mkdir(parents=True, exist_ok=True)
    (path / "qa").mkdir(parents=True, exist_ok=True)


def read_json(path: Path) -> dict[str, Any]:
    if not path.is_file():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def write_variant_plan(source_plan: Path, target_plan: Path, variant_text: str, side: str, bbox_pct: tuple[float, float, float, float]) -> None:
    if source_plan.is_file():
        text = source_plan.read_text(encoding="utf-8")
    else:
        text = "# Approved Design Plan\n\nSource approved design plan was not found.\n"
    note = (
        "\n\n## Series Variant Overlay\n\n"
        f"- Variant text: `{variant_text}`\n"
        f"- Modified side: `{side}`\n"
        f"- Variable zone percent box: `{bbox_pct}`\n"
        "- Rendering rule: local overlay only; ordinary master remains unchanged.\n"
    )
    target_plan.write_text(text.rstrip() + note + "\n", encoding="utf-8")


def render_variant(args: argparse.Namespace, source_project: Path, out_root: Path, variant_text: str) -> Path:
    source_production = source_project / "production"
    source_brief = source_project / "brief"
    variant_slug = slugify(variant_text)
    variant_dir = out_root / variant_slug
    safe_prepare_variant_dir(variant_dir, args.overwrite)

    variant_brief = variant_dir / "brief"
    variant_production = variant_dir / "production"
    copy_if_exists(source_brief / "project_meta.json", variant_brief / "project_meta.json")
    write_variant_plan(
        source_brief / "approved_design_plan.md",
        variant_brief / "approved_design_plan.md",
        variant_text,
        args.side,
        parse_bbox_pct(args.bbox_pct),
    )

    source_files: dict[str, Path] = {}
    for side in SIDES:
        for layer in (CMYK_LAYER, WHITE_LAYER):
            filename = f"{side}_{layer}.png"
            source_path = source_production / filename
            target_path = variant_production / filename
            if copy_if_exists(source_path, target_path):
                source_files[f"production/{filename}"] = source_path

    copy_if_exists(source_production / "stage2_cmyk_ai_prompt.md", variant_production / "stage2_cmyk_ai_prompt.md")

    target_cmyk = variant_production / f"{args.side}_{CMYK_LAYER}.png"
    source_cmyk = source_production / f"{args.side}_{CMYK_LAYER}.png"
    if not source_cmyk.is_file() or not target_cmyk.is_file():
        raise SystemExit(f"Missing source CMYK layer for side {args.side}: {source_cmyk}")

    with Image.open(source_cmyk) as source_image:
        bbox_px = bbox_pct_to_px(source_image.size, parse_bbox_pct(args.bbox_pct))

    cmyk_render = render_cmyk_text(
        source_cmyk,
        target_cmyk,
        variant_text,
        bbox_px,
        parse_hex_color(args.fill),
        parse_hex_color(args.stroke_fill),
        args.stroke_width_pct,
        args.font_size_pct,
        args.font,
    )

    white_render: dict[str, Any] | None = None
    source_white = source_production / f"{args.side}_{WHITE_LAYER}.png"
    target_white = variant_production / f"{args.side}_{WHITE_LAYER}.png"
    if source_white.is_file() and not args.no_white_channel_text:
        white_render = render_white_text(
            source_white,
            target_white,
            cmyk_alpha_mask(source_cmyk),
            variant_text,
            bbox_px,
            args.font_size_pct,
            args.font,
        )

    source_manifest = read_json(source_production / "cmyk_source_manifest.json")
    source_hashes = {
        relative: sha256_file(path)
        for relative, path in sorted(source_files.items())
    }
    front_output = variant_production / f"front_{CMYK_LAYER}.png"
    reverse_output = variant_production / f"reverse_{CMYK_LAYER}.png"
    manifest = {
        **source_manifest,
        "generation_method": SERIES_METHOD,
        "series_source_project": str(source_project),
        "series_source_manifest": str(source_production / "cmyk_source_manifest.json"),
        "series_source_hashes": source_hashes,
        "series_variant_text": variant_text,
        "series_modified_side": args.side,
        "series_variable_zone_pct": list(parse_bbox_pct(args.bbox_pct)),
        "series_variable_zone_px": list(bbox_px),
        "series_rendering_rule": "local overlay; CMYK only changes inside the approved variable zone",
        "series_white_channel_rule": (
            "white channel updated only inside the variable zone"
            if white_render is not None
            else "source white channel absent or disabled for variable text"
        ),
        "design_plan_file": str(variant_brief / "approved_design_plan.md"),
        "prompt_file": str(variant_production / "stage2_cmyk_ai_prompt.md"),
        "front_output": str(front_output),
        "reverse_output": str(reverse_output),
        "confirmation_note": "Series variant rendered as local overlay from approved ordinary-version master.",
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }
    (variant_production / "cmyk_source_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    variant_record = {
        "variant_text": variant_text,
        "variant_slug": variant_slug,
        "source_project": str(source_project),
        "variant_folder": str(variant_dir),
        "ordinary_version_rule": "do not overwrite",
        "modified_side": args.side,
        "variable_zone_pct": list(parse_bbox_pct(args.bbox_pct)),
        "variable_zone_px": list(bbox_px),
        "cmyk_render": cmyk_render,
        "white_channel_render": white_render,
        "source_hashes": source_hashes,
        "created_at": manifest["created_at"],
    }
    (variant_brief / "series_variant.json").write_text(
        json.dumps(variant_record, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"series variant: {variant_dir}")
    return variant_dir


def main() -> None:
    args = parse_args()
    source_project = Path(args.project_folder).expanduser().resolve()
    if not source_project.is_dir():
        raise SystemExit(f"Project folder does not exist: {source_project}")
    out_root = Path(args.out_root).expanduser().resolve() if args.out_root else source_project / "series"
    out_root.mkdir(parents=True, exist_ok=True)

    for variant_text in args.variant:
        if not variant_text.strip():
            raise SystemExit("--variant cannot be empty.")
        render_variant(args, source_project, out_root, variant_text.strip())


if __name__ == "__main__":
    main()
