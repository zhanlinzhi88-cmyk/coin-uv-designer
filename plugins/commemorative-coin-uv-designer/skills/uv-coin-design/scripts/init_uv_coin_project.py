#!/usr/bin/env python3
"""Create a local UV commemorative coin project folder."""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime
from pathlib import Path


PROJECT_DIRS = ("reference", "brief", "concept", "production", "delivery", "qa")


def slugify(value: str) -> str:
    normalized = value.strip().lower()
    normalized = re.sub(r"[^a-z0-9]+", "-", normalized)
    normalized = re.sub(r"-{2,}", "-", normalized).strip("-")
    if not normalized:
        raise ValueError("Project name must include at least one ASCII letter or digit.")
    return normalized


def default_root() -> Path:
    return Path.home() / "Documents" / "Product Design" / "projects"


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
        "--force",
        action="store_true",
        help="Allow using an existing project folder and fill missing starter files.",
    )
    return parser.parse_args()


def write_once(path: Path, contents: str, force: bool) -> None:
    if path.exists() and not force:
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
    meta = {
        "project_name": args.name,
        "project_slug": project_slug,
        "created_at": created_at,
        "production_process": "UV CMYK color print + White / Raised Relief Channel",
        "size_mm": args.size_mm,
        "shape": args.shape,
        "default_physical_metal_border_mm": "1 for normal 40 mm round coins unless user/factory specifies otherwise",
        "default_cmyk_inner_print_area": "38 mm centered circle for a 40 mm round coin with 1 mm physical metal border",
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
        args.force,
    )
    write_once(
        project_dir / "brief" / "brief.md",
        f"""# {args.name}

## Brief

- Production process: UV CMYK color print + White / Raised Relief Channel
- Size: {args.size_mm} mm
- Shape: {args.shape}
- Target market: {args.market}
- Required text:
- Candidate text from reference:
- Metal base / plating:
- Physical metal border width:
- Inner CMYK print area:
- Printed decorative border / inner ornament notes:
- Border identity rule: physical metal border is not CMYK artwork; printed decorative borders inside it must remain in CMYK.
- Reference image usage:
- User preferences:
- Assumptions / pending confirmations:

## Risk Review

- Copyright / IP / portrait / brand risk:
- Official emblem / badge risk:
- Religion / politics / race / war / historical trauma / extremist symbol risk:
- Detail hierarchy / viewing readability at {args.size_mm} mm:
- UV color risk:
- Risk mitigations / user confirmations needed:

## Stage Record

- Stage 0/1 concept selection:
- Stage 2 mockup approval:
- Stage 2 border identity confirmed: physical metal border vs printed decorative border:
- Stage 2 confirmed mockup saved to `concept/stage2-confirmed-mockup.png`:
- Stage 3 AI-generated CMYK + Raised Relief Strategy approval:
- Stage 4 white channel approval:
- Stage 5 final handoff:
""",
        args.force,
    )
    write_once(
        project_dir / "delivery" / "raised_relief_strategy.md",
        """# Raised Relief Strategy

## Front

- Include in white / raised relief channel:
- Exclude from white / raised relief channel:
- Colors needing white support:
- Confirm channel purpose: white = UV printer lays down white/raised ink; black = no white/raised ink:
- Production notes:

## Reverse

- Include in white / raised relief channel:
- Exclude from white / raised relief channel:
- Colors needing white support:
- Confirm channel purpose: white = UV printer lays down white/raised ink; black = no white/raised ink:
- Production notes:
""",
        args.force,
    )
    write_once(
        project_dir / "qa" / "manual_uv_checklist.md",
        """# Manual UV Layer Checklist

- [ ] Front and reverse both have CMYK and white raised relief layers.
- [ ] Approved Stage 2 mockup is saved locally as `concept/stage2-confirmed-mockup.png`.
- [ ] `concept/stage2_confirmed_mockup.json` records the approved mockup source.
- [ ] Stage 2 mockup clearly identifies the physical metal border and any printed decorative border.
- [ ] For normal 40 mm round coins, the physical metal border is approximately 1 mm and the CMYK print area is approximately 38 mm unless the project/factory says otherwise.
- [ ] Stage 3 readiness passed with `verify_stage3_ready.py <project-folder>`.
- [ ] CMYK source manifest records AI image generation/editing from `concept/stage2-confirmed-mockup.png`.
- [ ] CMYK layers are not script crops, threshold output, background-removal cutouts, or prompt-only redesigns.
- [ ] Stage 3 CMYK QA passed with `qa_uv_layers.py <project-folder> --stage cmyk --strict-png`.
- [ ] CMYK layers are PNG files on 1:1 square canvases with centered true circular alpha.
- [ ] CMYK artwork is full-bleed to the inner print circle before geometry locking.
- [ ] Printed decorative borders, text bands, pattern bands, rays, inner frames, and texture borders inside the physical metal border are preserved in CMYK.
- [ ] CMYK layers have no white border, white exterior, white fringe, gray halo, missing background near trim, perspective ellipse, or semi-transparent feathered edge.
- [ ] Production layers contain no physical metal rim, blank coin edge, bevel, shadow, lighting, or display background.
- [ ] Production layers do not remove intentional printed decorative borders merely because they are circular.
- [ ] Same-side CMYK and white channel dimensions match exactly.
- [ ] Same-side center, scale, text position, and artwork position match.
- [ ] White channels are raised relief / white ink construction maps, not grayscale previews.
- [ ] White channels are pure black/white only.
- [ ] White channels are based on approved CMYK masters and add no new elements.
- [ ] White channels exclude dense background texture, tiny dust, smoke, stars, hair, and large dark gradients.
- [ ] Final full QA passed with `qa_uv_layers.py <project-folder> --stage full --strict-png`.
- [ ] Required text spelling is correct and not cropped.
- [ ] UV color risks are documented.
- [ ] Copyright, cultural, official-symbol, and sensitive-topic risks are resolved or disclosed.
""",
        args.force,
    )

    print(f"Created UV coin project: {project_dir}")


if __name__ == "__main__":
    main()
