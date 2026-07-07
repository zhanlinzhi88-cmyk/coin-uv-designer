#!/usr/bin/env python3
"""Create a local UV commemorative coin project folder."""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime
from pathlib import Path


PROJECT_DIRS = ("reference", "brief", "concept", "production", "delivery", "qa", "series")


def slugify(value: str) -> str:
    normalized = value.strip().lower()
    normalized = re.sub(r"[^\w]+", "-", normalized, flags=re.UNICODE).replace("_", "-")
    normalized = re.sub(r"-{2,}", "-", normalized).strip("-")
    if not normalized:
        raise ValueError("Project name must include at least one letter or digit.")
    return normalized


def default_root() -> Path:
    return Path.home() / "Documents" / "Product Design" / "projects"


def parse_numeric_mm(value: str) -> float | None:
    try:
        return float(value)
    except ValueError:
        return None


def format_mm(value: float | None) -> str:
    if value is None:
        return "factory template required"
    if value.is_integer():
        return str(int(value))
    return f"{value:g}"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create an independent local project folder for a UV printed coin."
    )
    parser.add_argument("name", help="Project name, for example 'moon phase starry sky coin'")
    parser.add_argument(
        "--root",
        default=None,
        help="Local project root. Defaults to %%USERPROFILE%%/Documents/Product Design/projects.",
    )
    parser.add_argument("--size-mm", default="40", help="Coin diameter or primary size in mm.")
    parser.add_argument("--shape", default="round", help="Coin shape, for example round or shaped.")
    parser.add_argument("--market", default="Europe and North America", help="Target market.")
    parser.add_argument(
        "--white-channel-mode",
        choices=("flat_white_support", "raised_white_build"),
        default="flat_white_support",
        help="Meaning of white pixels in the compatibility-named White_Raised_Relief_Channel.",
    )
    parser.add_argument(
        "--production-pixel-size",
        type=int,
        default=None,
        help="Optional fixed square pixel size for final front/reverse CMYK and white-channel layers.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Allow an existing project folder and add only missing starter files; never overwrite existing files.",
    )
    return parser.parse_args()


def write_once(path: Path, contents: str) -> None:
    if path.exists():
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(contents, encoding="utf-8")


def main() -> None:
    args = parse_args()
    root = Path(args.root).expanduser() if args.root else default_root()
    project_slug = slugify(args.name)
    project_dir = root / project_slug

    if project_dir.exists() and not args.force:
        raise SystemExit(
            f"Project already exists: {project_dir}\n"
            "Use --force to fill missing starter files in that folder."
        )

    for folder in PROJECT_DIRS:
        (project_dir / folder).mkdir(parents=True, exist_ok=True)

    created_at = datetime.now().isoformat(timespec="seconds")
    circular_shapes = {"round", "circle", "circular", "圆形", "正圆"}
    geometry_mode = (
        "circular_uv"
        if args.shape.strip().lower() in circular_shapes
        else "factory_template_required"
    )
    channel_label = (
        "flat white opacity/brightness support"
        if args.white_channel_mode == "flat_white_support"
        else "raised or built-up white ink"
    )
    size_value_mm = parse_numeric_mm(args.size_mm)
    physical_metal_border_mm = (
        1.0 if geometry_mode == "circular_uv" and size_value_mm is not None else None
    )
    cmyk_inner_print_diameter_mm = (
        size_value_mm - (physical_metal_border_mm * 2)
        if size_value_mm is not None and physical_metal_border_mm is not None
        else None
    )
    physical_border_label = format_mm(physical_metal_border_mm)
    inner_print_label = format_mm(cmyk_inner_print_diameter_mm)
    meta = {
        "project_name": args.name,
        "project_slug": project_slug,
        "created_at": created_at,
        "production_process": f"UV CMYK color print + {channel_label}",
        "white_channel_mode": args.white_channel_mode,
        "size_mm": args.size_mm,
        "shape": args.shape,
        "geometry_mode": geometry_mode,
        "cmyk_canvas_mode": "trimmed_to_print_artwork",
        "canvas_diameter_mm": size_value_mm,
        "physical_metal_border_mm": physical_metal_border_mm,
        "cmyk_inner_print_diameter_mm": cmyk_inner_print_diameter_mm,
        "production_pixel_size_px": args.production_pixel_size,
        "production_pixel_size_note": (
            "Optional fixed square pixel size for final CMYK and white-channel layers. "
            "If null, Stage 3 CMYK production chooses one shared pixel size and records it in production/cmyk_source_manifest.json."
        ),
        "print_geometry_note": (
            "Physical metal border is not CMYK artwork. Final CMYK PNGs are trimmed "
            "to the actual printed artwork edge; printed decorative borders inside "
            "the metal border remain part of the CMYK print layer."
        ),
        "target_market": args.market,
        "standard_layers": [
            "front_CMYK_Color_Print_Layer.png",
            "front_White_Raised_Relief_Channel.png",
            "reverse_CMYK_Color_Print_Layer.png",
            "reverse_White_Raised_Relief_Channel.png",
        ],
    }
    write_once(
        project_dir / "brief" / "project_meta.json",
        json.dumps(meta, indent=2, ensure_ascii=False) + "\n",
    )
    write_once(
        project_dir / "brief" / "brief.md",
        f"""# {args.name}

## Brief

- Production process: UV CMYK color print + {channel_label}
- White-channel mode: {args.white_channel_mode}
- Size: {args.size_mm} mm
- Shape: {args.shape}
- Geometry mode: {geometry_mode}
- CMYK canvas mode: trimmed_to_print_artwork
- Target geography: {args.market}
- Audience / sales tier / gift use:
- Theme and required elements:
- Required text:
- Candidate text from reference:
- Metal base / plating:
- Physical metal border width: {physical_border_label} mm physical rim, not CMYK artwork
- Inner CMYK print area: {inner_print_label} mm print artwork, delivered as a transparent PNG trimmed to the artwork edge
- Printed decorative border / inner ornament notes:
- Border identity rule: physical metal border is not CMYK artwork; printed decorative borders inside it must remain in CMYK.
- Reference image usage:
- User preferences:
- Assumptions / pending confirmations:
- Reference roles: authorized core / style / theme-mood
- Retain / transform / exclude decisions:
- Series or edition plan:
- Working assumptions:

## Risk Review

- Copyright / IP / portrait / brand risk:
- Official emblem / badge risk:
- Religion / politics / race / war / historical trauma / extremist symbol risk:
- Detail hierarchy / viewing readability at {args.size_mm} mm:
- UV color risk:
- Risk mitigations / user confirmations needed:

## Stage Record

- Stage 0/1 concept selection:
- Approved design plan saved to `brief/approved_design_plan.md`:
- Stage 2 direct CMYK print layers approval:
- Stage 2 border identity confirmed: physical metal border vs printed decorative border:
- Stage 3 white channel approval:
- Stage 4 final handoff:
""",
    )
    write_once(
        project_dir / "brief" / "approved_design_plan.md",
        f"""# Approved Design Plan

Project: {args.name}
Approved concept:
Date/user confirmation:
Finished size and shape: {args.size_mm} mm {args.shape}
Physical metal border: {physical_border_label} mm physical rim, not CMYK artwork
CMYK print area: {inner_print_label} mm print artwork, delivered as a transparent PNG trimmed to the artwork edge
White-channel mode: {args.white_channel_mode}
Target market: {args.market}
Reference roles and allowed use:
Exact required text:

## Front CMYK Design

- Main subject:
- Supporting elements:
- Printed decorative borders or rings:
- Background/texture:
- Color palette:
- Text placement:

## Reverse CMYK Design

- Main subject:
- Supporting elements:
- Printed decorative borders or rings:
- Background/texture:
- Color palette:
- Text placement:

## Production Constraints

- Generate direct raw CMYK candidate images from this approved design plan.
- Generate only the printable artwork that belongs inside the physical metal border.
- Preserve flat printed decorative lines, text rings, star rings, pattern rings, ornaments, and other decorative borders inside the physical metal border.
- Exclude the physical metal border itself: physical rim, blank coin edge, thick outer metal ring, raised rim, bevel, thickness, shadow, lighting, and display background.
- Do not create an accidental dark rim, pale rim, shadow rim, or outline that reads as a physical coin edge.
- UV fine detail requires visual control; preserve detail only when detail density, contrast, stroke separation, and 40 mm readability are controlled.
- For large black areas, use lower saturation, lifted shadows, separated midtones, and visible texture instead of crushed solid black.
- Stop for user approval before background removal. After approval, store the approved raw candidate in `qa/approved_raw_cmyk_*`, remove edge-connected background with `scripts/remove_uv_print_background.py`, then crop the transparent PNG canvas to the actual circular artwork edge. Do not add a 1 mm transparent reserve and do not shrink or crop away a ring of artwork.
- Do not place physical border width, print diameter, or crop math in the AI image prompt; enforce trimming locally after generation.

## Open Assumptions / User Confirmations

""",
    )
    write_once(
        project_dir / "delivery" / "white_channel_strategy.md",
        f"""# White-Channel Strategy

- Declared mode: {args.white_channel_mode}
- Meaning of white: {channel_label}
- Do not mix flat support and raised build without documented factory approval.
- First draft may be generated from the approved CMYK master using `scripts/generate_white_relief_channel.py`.
- Manual review must remove accidental background dust, dense texture, chroma-key residue, or unintended outer rim selections.

## Front

- Include in white channel:
- Exclude from white channel:
- Colors needing white support:
- Production notes:

## Reverse

- Include in white channel:
- Exclude from white channel:
- Colors needing white support:
- Production notes:
""",
    )
    write_once(
        project_dir / "qa" / "manual_uv_checklist.md",
        f"""# Manual UV Layer Checklist

- [ ] Front and reverse both have CMYK and white-channel layers.
- [ ] White-channel mode is `{args.white_channel_mode}` and the factory notes use the same meaning.
- [ ] Approved design plan is saved locally as `brief/approved_design_plan.md`.
- [ ] Direct CMYK prompts are saved in `production/stage2_cmyk_ai_prompt.md` or another recorded prompt file.
- [ ] Raw CMYK candidate images were shown to the user before background removal, crop, normalization, production write, manifest write, or QA.
- [ ] Approved raw CMYK candidates are stored in `qa/approved_raw_cmyk_*`; rejected/pending candidates are not in `production/`.
- [ ] Background removal was performed with `remove_uv_print_background.py` or an equivalent documented method before circle normalization.
- [ ] `production/` contains only final postprocessed transparent production layers, not raw AI outputs or background-removal drafts.
- [ ] The approved design plan clearly identifies the physical metal border and any printed decorative border.
- [ ] For normal 40 mm round coins, the physical metal border is approximately 1 mm and the CMYK print area is approximately 38 mm unless the project/factory says otherwise.
- [ ] CMYK PNG canvas is trimmed to the actual circular artwork edge; there is no extra transparent reserve around the print artwork.
- [ ] CMYK source manifest records AI image generation/editing from the approved design plan and authorized references.
- [ ] CMYK layers are not script crops, threshold output, background-removal cutouts, or unapproved prompt-only redesigns.
- [ ] Stage 2 CMYK QA passed with `qa_uv_layers.py <project-folder> --stage cmyk --strict-png`.
- [ ] CMYK layers are PNG files on 1:1 square canvases with centered true circular alpha touching the canvas edge.
- [ ] CMYK artwork is full-bleed to the printed artwork edge after background removal and trimming.
- [ ] Fine CMYK UV detail was preserved where it remains readable at actual size; detail was simplified only when it collapses into noise.
- [ ] Large black areas use lower saturation, lifted shadows, separated midtones, and visible texture rather than crushed solid black.
- [ ] Printed decorative borders, text bands, pattern bands, rays, inner frames, and texture borders inside the physical metal border are preserved in CMYK.
- [ ] CMYK layers have no white border, white exterior, white fringe, chroma-key/color-field residue, gray halo, missing background near trim, perspective ellipse, or semi-transparent feathered edge.
- [ ] Dark/pale edge issues were diagnosed by alpha and RGB pixels before changing artwork: viewer background, hidden RGB, real printed design, or actual residue.
- [ ] If radial normalization visibly distorted the design, the source was regenerated or the least disruptive acceptable normalization was selected; no invented rim was added.
- [ ] Production layers contain no physical metal rim, blank coin edge, thick outer metal ring, raised rim, bevel, shadow, lighting, or display background.
- [ ] Production layers do not remove intentional flat printed decorative lines, text rings, star rings, pattern rings, ornaments, or decorative borders merely because they are circular or close to the print edge.
- [ ] Same-side CMYK and white channel dimensions match exactly.
- [ ] Same-side center, scale, text position, and artwork position match.
- [ ] White channels implement only the declared project mode, not a mixed or grayscale preview.
- [ ] White channels are pure black/white only.
- [ ] White channels are based on approved CMYK masters and add no new elements.
- [ ] White channels exclude dense background texture, tiny dust, smoke, stars, hair, and large dark gradients.
- [ ] White-channel generation method is recorded or reproducible, for example `generate_white_relief_channel.py` with the declared white-channel mode.
- [ ] Final full QA passed with `qa_uv_layers.py <project-folder> --stage full --strict-png`.
- [ ] Required text spelling is correct and not cropped.
- [ ] UV color risks are documented.
- [ ] Copyright, cultural, official-symbol, and sensitive-topic risks are resolved or disclosed.
""",
    )

    print(f"Created UV coin project: {project_dir}")


if __name__ == "__main__":
    main()
