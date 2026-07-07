#!/usr/bin/env python3
"""Create or update the white/raised relief intent manifest for a UV coin project."""

from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Any


SIDES = ("front", "reverse")
CATEGORIES = ("filled_raised_mass", "line_relief_texture", "black_non_relief")


def parse_items(values: list[str] | None) -> list[str]:
    if not values:
        return []
    items: list[str] = []
    for value in values:
        for item in value.split(";"):
            normalized = item.strip()
            if normalized:
                items.append(normalized)
    return items


def read_json(path: Path) -> dict[str, Any]:
    if not path.is_file():
        return {}
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SystemExit(f"Cannot parse existing intent manifest: {exc}") from exc
    if not isinstance(payload, dict):
        raise SystemExit("Existing intent manifest must contain a JSON object.")
    return payload


def load_project_meta(project_dir: Path) -> dict[str, Any]:
    meta_path = project_dir / "brief" / "project_meta.json"
    if not meta_path.is_file():
        raise SystemExit(f"Project metadata does not exist: {meta_path}")
    try:
        payload = json.loads(meta_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SystemExit(f"Cannot parse project metadata: {exc}") from exc
    if not isinstance(payload, dict):
        raise SystemExit("Project metadata must contain a JSON object.")
    return payload


def build_side_record(args: argparse.Namespace, side: str, existing: dict[str, Any]) -> dict[str, Any]:
    side_existing = existing.get(side)
    if not isinstance(side_existing, dict):
        side_existing = {}
    record = {
        "filled_raised_mass": list(side_existing.get("filled_raised_mass") or []),
        "line_relief_texture": list(side_existing.get("line_relief_texture") or []),
        "black_non_relief": list(side_existing.get("black_non_relief") or []),
        "recognition_hints": list(side_existing.get("recognition_hints") or []),
        "review_notes": str(side_existing.get("review_notes") or ""),
    }
    for category in CATEGORIES:
        option_name = f"{side}_{category}"
        items = parse_items(getattr(args, option_name))
        if items:
            record[category] = items
    hints = parse_items(getattr(args, f"{side}_recognition_hint"))
    if hints:
        record["recognition_hints"] = hints
    note = getattr(args, f"{side}_review_note")
    if note:
        record["review_notes"] = note.strip()
    return record


def validate_manifest(payload: dict[str, Any]) -> None:
    if payload.get("intent_source_stage") not in {"stage2_cmyk_candidate", "stage3_cmyk_production", "legacy_backfill"}:
        raise SystemExit("intent_source_stage must describe where the relief intent was approved.")
    for side in SIDES:
        side_payload = payload.get(side)
        if not isinstance(side_payload, dict):
            raise SystemExit(f"Manifest must contain a {side} object.")
        for category in CATEGORIES:
            items = side_payload.get(category)
            if not isinstance(items, list) or not all(isinstance(item, str) for item in items):
                raise SystemExit(f"{side}.{category} must be an array of strings.")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Record the semantic white/raised relief intent at CMYK candidate approval time. "
            "This manifest is not a production white channel; it is the source-of-truth object map for Stage 4."
        )
    )
    parser.add_argument("project_folder", help="Path to the UV coin product folder.")
    parser.add_argument(
        "--intent-source-stage",
        choices=("stage2_cmyk_candidate", "stage3_cmyk_production", "legacy_backfill"),
        default="stage2_cmyk_candidate",
        help="Stage where this relief intent was recorded or backfilled.",
    )
    parser.add_argument(
        "--approval-note",
        default="White relief intent recorded with CMYK candidate approval.",
        help="Human approval/provenance note.",
    )
    parser.add_argument(
        "--candidate-manifest",
        help="Optional raw CMYK candidate manifest used for candidate approval.",
    )
    parser.add_argument(
        "--cmyk-source-manifest",
        help="Optional CMYK production manifest. Defaults to production/cmyk_source_manifest.json when present.",
    )
    for side in SIDES:
        parser.add_argument(f"--{side}-filled-raised-mass", action="append", default=[])
        parser.add_argument(f"--{side}-line-relief-texture", action="append", default=[])
        parser.add_argument(f"--{side}-black-non-relief", action="append", default=[])
        parser.add_argument(f"--{side}-recognition-hint", action="append", default=[])
        parser.add_argument(f"--{side}-review-note", default="")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite an existing manifest. Without --force, values are merged side by side.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    project_dir = Path(args.project_folder).expanduser().resolve()
    production_dir = project_dir / "production"
    production_dir.mkdir(parents=True, exist_ok=True)
    project_meta = load_project_meta(project_dir)
    intent_path = production_dir / "white_relief_intent_manifest.json"
    existing = {} if args.force else read_json(intent_path)

    cmyk_manifest_path = (
        Path(args.cmyk_source_manifest).expanduser().resolve()
        if args.cmyk_source_manifest
        else production_dir / "cmyk_source_manifest.json"
    )
    cmyk_manifest = read_json(cmyk_manifest_path) if cmyk_manifest_path.is_file() else {}
    candidate_manifest = (
        Path(args.candidate_manifest).expanduser().resolve()
        if args.candidate_manifest
        else None
    )

    payload: dict[str, Any] = {
        "schema": "uv_coin_white_relief_intent_manifest_v1",
        "project_folder": str(project_dir),
        "white_channel_mode": project_meta.get("white_channel_mode"),
        "intent_source_stage": args.intent_source_stage,
        "approval_note": args.approval_note,
        "candidate_manifest": str(candidate_manifest) if candidate_manifest else existing.get("candidate_manifest"),
        "cmyk_source_manifest": str(cmyk_manifest_path) if cmyk_manifest_path.is_file() else existing.get("cmyk_source_manifest"),
        "canvas_size": cmyk_manifest.get("canvas_size") or existing.get("canvas_size"),
        "canvas_center_px": cmyk_manifest.get("canvas_center_px") or existing.get("canvas_center_px"),
        "rule": (
            "Stage 4 must use this object intent as the semantic source of truth before building "
            "a same-canvas binary white/raised relief mask. This JSON is not a production mask."
        ),
        "created_or_updated_at": datetime.now().isoformat(timespec="seconds"),
    }
    for side in SIDES:
        payload[side] = build_side_record(args, side, existing)

    validate_manifest(payload)
    intent_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"white relief intent manifest: {intent_path}")


if __name__ == "__main__":
    main()
