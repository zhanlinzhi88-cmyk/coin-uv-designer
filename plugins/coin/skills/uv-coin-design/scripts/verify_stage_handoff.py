#!/usr/bin/env python3
"""Verify approved handoff files before advancing a UV coin workflow stage."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


TEMPLATE_MARKERS = ("[TODO:", "TBD", "TODO", "placeholder")


def read_json(path: Path) -> dict[str, Any]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path} is not valid JSON: {exc}") from exc
    if not isinstance(payload, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return payload


def is_nonempty_text(path: Path) -> bool:
    if not path.is_file():
        return False
    text = path.read_text(encoding="utf-8").strip()
    if len(text) < 20:
        return False
    lowered = text.lower()
    return not any(marker.lower() in lowered for marker in TEMPLATE_MARKERS)


def require_file(path: Path, errors: list[str]) -> None:
    if not path.is_file():
        errors.append(f"missing required file: {path}")


def require_nonempty_markdown(path: Path, errors: list[str]) -> None:
    if not is_nonempty_text(path):
        errors.append(f"missing, blank, or template markdown file: {path}")


def require_approved_json(path: Path, errors: list[str], stage: str | None = None) -> None:
    if not path.is_file():
        errors.append(f"missing required approval record: {path}")
        return
    try:
        payload = read_json(path)
    except ValueError as exc:
        errors.append(str(exc))
        return
    if payload.get("status") != "approved":
        errors.append(f"{path} must have status='approved'")
    if stage is not None and payload.get("stage") != stage:
        errors.append(f"{path} must have stage='{stage}'")
    if not str(payload.get("confirmed_at", "")).strip():
        errors.append(f"{path} must record confirmed_at")


def newest_approved_raw_dir(project: Path) -> Path | None:
    qa_dir = project / "qa"
    candidates = sorted(
        [path for path in qa_dir.glob("approved_raw_cmyk_*") if path.is_dir()],
        key=lambda path: path.name,
    )
    return candidates[-1] if candidates else None


def verify_to_stage1(project: Path, errors: list[str]) -> None:
    require_nonempty_markdown(project / "brief" / "stage0_material_reading.md", errors)
    require_approved_json(
        project / "brief" / "stage0_material_reading_approval.json",
        errors,
        "stage0_material_reading",
    )


def verify_to_stage1_5(project: Path, errors: list[str]) -> None:
    verify_to_stage1(project, errors)
    require_nonempty_markdown(project / "concept" / "stage1_three_concepts.md", errors)
    require_approved_json(
        project / "brief" / "stage1_selected_concept.json",
        errors,
        "stage1_selected_concept",
    )


def verify_to_stage2(project: Path, errors: list[str]) -> None:
    require_approved_json(
        project / "brief" / "stage1_selected_concept.json",
        errors,
        "stage1_selected_concept",
    )
    require_nonempty_markdown(project / "brief" / "approved_design_plan.md", errors)


def verify_to_stage3(project: Path, errors: list[str]) -> None:
    verify_to_stage2(project, errors)
    require_nonempty_markdown(project / "production" / "stage2_cmyk_ai_prompt.md", errors)
    approved_dir = newest_approved_raw_dir(project)
    if approved_dir is None:
        errors.append(f"missing approved raw CMYK folder under: {project / 'qa'}")
        return
    require_approved_json(approved_dir / "approval_record.json", errors)
    approved_raw_pngs = list(approved_dir.glob("*.approved-raw.png"))
    if not approved_raw_pngs:
        errors.append(f"missing approved raw PNG files in: {approved_dir}")


def verify_to_stage4(project: Path, errors: list[str]) -> None:
    verify_to_stage3(project, errors)
    require_file(project / "production" / "front_CMYK_Color_Print_Layer.png", errors)
    require_file(project / "production" / "reverse_CMYK_Color_Print_Layer.png", errors)
    require_file(project / "production" / "cmyk_source_manifest.json", errors)
    require_file(project / "qa" / "uv_layer_qa_report_cmyk.json", errors)
    require_approved_json(
        project / "qa" / "stage3_cmyk_manual_approval.json",
        errors,
        "stage3_cmyk_manual_approval",
    )


def verify_to_final(project: Path, errors: list[str]) -> None:
    verify_to_stage4(project, errors)
    require_approved_json(
        project / "delivery" / "stage4_white_channel_decision.json",
        errors,
        "stage4_white_channel_decision",
    )
    require_file(project / "production" / "front_White_Raised_Relief_Channel.png", errors)
    require_file(project / "production" / "reverse_White_Raised_Relief_Channel.png", errors)
    require_file(project / "qa" / "uv_layer_qa_report_full.json", errors)


TARGETS = {
    "stage1": verify_to_stage1,
    "concepts": verify_to_stage1,
    "stage1.5": verify_to_stage1_5,
    "stage1_5": verify_to_stage1_5,
    "approved-plan": verify_to_stage1_5,
    "stage2": verify_to_stage2,
    "cmyk-candidates": verify_to_stage2,
    "stage3": verify_to_stage3,
    "cmyk-production": verify_to_stage3,
    "stage4": verify_to_stage4,
    "white-handoff": verify_to_stage4,
    "final": verify_to_final,
}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project_folder", type=Path)
    parser.add_argument("--to-stage", required=True, choices=sorted(TARGETS))
    args = parser.parse_args()

    project = args.project_folder.resolve()
    errors: list[str] = []
    if not project.is_dir():
        errors.append(f"project folder does not exist: {project}")
    else:
        TARGETS[args.to_stage](project, errors)

    if errors:
        print("Stage handoff verification failed:")
        for error in errors:
            print(f"- {error}")
        raise SystemExit(1)

    print(f"Stage handoff verification passed for {args.to_stage}: {project}")


if __name__ == "__main__":
    main()
