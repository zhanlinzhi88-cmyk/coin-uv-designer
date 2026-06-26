#!/usr/bin/env python3
"""Validate that the UV coin plugin cannot skip its workflow bootstrap."""

from __future__ import annotations

import json
from pathlib import Path


PLUGIN_ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = PLUGIN_ROOT / "skills" / "uv-coin-design"


REQUIRED_REFERENCES = [
    "references/fast_workflow.md",
    "references/prompt_templates.md",
    "references/manufacturability_checklist.md",
    "references/factory_delivery.md",
    "references/uv_color_risk_table.md",
    "references/series_conversion.md",
]

REQUIRED_SCRIPTS = [
    "scripts/remove_uv_print_background.py",
    "scripts/normalize_uv_circle_png.py",
    "scripts/write_cmyk_ai_manifest.py",
    "scripts/qa_uv_layers.py",
    "scripts/generate_white_relief_channel.py",
    "scripts/make_white_channel_template.py",
    "scripts/inspect_series_source.py",
    "scripts/render_series_variant.py",
    "scripts/validate_series_variants.py",
]


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def require(condition: bool, message: str, errors: list[str]) -> None:
    if not condition:
        errors.append(message)


def validate_skill_entry(errors: list[str]) -> None:
    skill_path = SKILL_DIR / "SKILL.md"
    require(skill_path.is_file(), f"Missing skill entry: {skill_path}", errors)
    if not skill_path.is_file():
        return

    text = read_text(skill_path)
    require("description: Use when " in text, "SKILL.md description must start with 'Use when'.", errors)
    require("## Mandatory Workflow Bootstrap" in text, "SKILL.md must contain Mandatory Workflow Bootstrap.", errors)
    require(
        "references/fast_workflow.md" in text,
        "SKILL.md bootstrap must require reading references/fast_workflow.md.",
        errors,
    )
    require(
        "Do not answer from `SKILL.md` alone" in text,
        "SKILL.md must forbid answering from the entry skill alone.",
        errors,
    )
    require(
        "Series Conversion From Folder" in text,
        "SKILL.md must route folder-path series requests to Series Conversion From Folder.",
        errors,
    )
    require(
        "CMYK Candidate Approval Gate" in text,
        "SKILL.md must contain the CMYK Candidate Approval Gate.",
        errors,
    )
    require(
        "user approval before background removal" in text.lower(),
        "SKILL.md must require user approval before background removal.",
        errors,
    )


def validate_fast_workflow(errors: list[str]) -> None:
    workflow_path = SKILL_DIR / "references" / "fast_workflow.md"
    require(workflow_path.is_file(), f"Missing fast workflow: {workflow_path}", errors)
    if not workflow_path.is_file():
        return

    text = read_text(workflow_path)
    required_phrases = [
        "## Mandatory Stage Reference Map",
        "Stage 0/1",
        "Stage 2/3",
        "Stage 4",
        "Series Conversion From Folder",
        "CMYK Candidate Approval Gate",
        "user approval before background removal",
        "Do not approve a candidate into `production/`",
        "approved raw candidate",
        "references/series_conversion.md",
        "references/prompt_templates.md",
        "references/manufacturability_checklist.md",
        "references/factory_delivery.md",
        "references/uv_color_risk_table.md",
        "scripts/remove_uv_print_background.py",
        "scripts/inspect_series_source.py",
        "scripts/render_series_variant.py",
        "scripts/validate_series_variants.py",
        "scripts/normalize_uv_circle_png.py",
        "scripts/generate_white_relief_channel.py",
        "stop and report the missing path",
    ]
    for phrase in required_phrases:
        require(phrase in text, f"fast_workflow.md missing required phrase: {phrase}", errors)


def validate_prompt_templates(errors: list[str]) -> None:
    template_path = SKILL_DIR / "references" / "prompt_templates.md"
    require(template_path.is_file(), f"Missing prompt templates: {template_path}", errors)
    if not template_path.is_file():
        return

    text = read_text(template_path)
    required_phrases = [
        "raw CMYK candidate",
        "user approval before background removal",
        "do not remove the background",
        "approved raw candidate",
    ]
    for phrase in required_phrases:
        require(phrase in text, f"prompt_templates.md missing candidate-gate phrase: {phrase}", errors)
    require(
        "After generation, remove the background" not in text,
        "prompt_templates.md must not tell agents to remove background immediately after generation.",
        errors,
    )


def validate_project_structure(errors: list[str]) -> None:
    structure_path = SKILL_DIR / "references" / "project_structure.md"
    require(structure_path.is_file(), f"Missing project structure reference: {structure_path}", errors)
    if not structure_path.is_file():
        return

    text = read_text(structure_path)
    required_phrases = [
        "qa/pending_cmyk_user_review_*",
        "qa/approved_raw_cmyk_*",
        "qa/rejected_cmyk_*",
        "production/ contains only final postprocessed production layers",
    ]
    for phrase in required_phrases:
        require(phrase in text, f"project_structure.md missing candidate storage phrase: {phrase}", errors)


def validate_uv_print_detail_and_dark_color_rules(errors: list[str]) -> None:
    files_and_phrases = {
        "SKILL.md": [
            "UV fine detail requires visual control",
            "detail density",
            "40 mm readability",
            "large black areas",
            "lower saturation",
            "lifted shadows",
        ],
        "references/fast_workflow.md": [
            "UV fine detail requires visual control",
            "detail density",
            "40 mm readability",
            "large black areas",
            "lower saturation",
            "lifted shadows",
        ],
        "references/prompt_templates.md": [
            "UV fine detail requires visual control",
            "detail density",
            "40 mm readability",
            "large black areas",
            "lower saturation",
            "lifted shadows",
        ],
        "references/manufacturability_checklist.md": [
            "UV fine detail requires visual control",
            "detail density",
            "40 mm readability",
            "large black areas",
            "lower saturation",
            "lifted shadows",
        ],
        "references/uv_color_risk_table.md": [
            "UV fine detail requires visual control",
            "detail density",
            "40 mm readability",
            "large black areas",
            "lower saturation",
            "lifted shadows",
        ],
    }
    for relative, phrases in files_and_phrases.items():
        path = SKILL_DIR / relative
        require(path.is_file(), f"Missing UV print rule file: {relative}", errors)
        if not path.is_file():
            continue
        text = read_text(path)
        require(
            "UV detail is feasible" not in text,
            f"{relative} must not claim UV detail is broadly feasible without visual-control limits.",
            errors,
        )
        for phrase in phrases:
            require(phrase in text, f"{relative} missing UV detail/dark-color phrase: {phrase}", errors)


def validate_series_conversion_reference(errors: list[str]) -> None:
    reference_path = SKILL_DIR / "references" / "series_conversion.md"
    require(reference_path.is_file(), f"Missing series conversion reference: {reference_path}", errors)
    if not reference_path.is_file():
        return

    text = read_text(reference_path)
    required_phrases = [
        "Series Conversion From Folder",
        "ordinary version",
        "do not overwrite",
        "variable zone",
        "local overlay",
        "series/<variant>/production/",
        "CMYK only changes inside the variable zone",
        "white channel",
        "ask the user to confirm front/reverse mapping",
    ]
    for phrase in required_phrases:
        require(phrase in text, f"series_conversion.md missing required phrase: {phrase}", errors)


def validate_required_files(errors: list[str]) -> None:
    for relative in REQUIRED_REFERENCES + REQUIRED_SCRIPTS:
        path = SKILL_DIR / relative
        require(path.is_file(), f"Required workflow file missing: {relative}", errors)


def validate_script_contracts(errors: list[str]) -> None:
    capture_path = SKILL_DIR / "scripts" / "capture_builtin_imagegen_outputs.py"
    require(capture_path.is_file(), f"Missing capture script: {capture_path}", errors)
    if capture_path.is_file():
        text = read_text(capture_path)
        required_phrases = [
            "qa/approved_raw_cmyk_* only",
            "approved_raw_dir",
            "front_approved_raw",
            "reverse_approved_raw",
            "production/ is reserved",
        ]
        for phrase in required_phrases:
            require(phrase in text, f"capture_builtin_imagegen_outputs.py missing raw approval contract: {phrase}", errors)


def validate_default_prompts(errors: list[str]) -> None:
    plugin_json = PLUGIN_ROOT / ".codex-plugin" / "plugin.json"
    agent_yaml = SKILL_DIR / "agents" / "openai.yaml"

    require(plugin_json.is_file(), f"Missing plugin metadata: {plugin_json}", errors)
    if plugin_json.is_file():
        metadata = json.loads(read_text(plugin_json))
        default_prompt = metadata.get("interface", {}).get("defaultPrompt", "")
        require("$uv-coin-design" in default_prompt, "plugin.json defaultPrompt must mention $uv-coin-design.", errors)
        require(
            "mandatory workflow bootstrap" in default_prompt.lower(),
            "plugin.json defaultPrompt must mention mandatory workflow bootstrap.",
            errors,
        )
        require(
            "references/fast_workflow.md" in default_prompt,
            "plugin.json defaultPrompt must mention references/fast_workflow.md.",
            errors,
        )
        require(
            "candidate approval gate" in default_prompt.lower(),
            "plugin.json defaultPrompt must mention the candidate approval gate.",
            errors,
        )

    require(agent_yaml.is_file(), f"Missing agent config: {agent_yaml}", errors)
    if agent_yaml.is_file():
        text = read_text(agent_yaml)
        require("$uv-coin-design" in text, "openai.yaml default_prompt must mention $uv-coin-design.", errors)
        require(
            "mandatory workflow bootstrap" in text.lower(),
            "openai.yaml default_prompt must mention mandatory workflow bootstrap.",
            errors,
        )
        require(
            "references/fast_workflow.md" in text,
            "openai.yaml default_prompt must mention references/fast_workflow.md.",
            errors,
        )
        require(
            "candidate approval gate" in text.lower(),
            "openai.yaml default_prompt must mention the candidate approval gate.",
            errors,
        )


def main() -> None:
    errors: list[str] = []
    validate_skill_entry(errors)
    validate_fast_workflow(errors)
    validate_prompt_templates(errors)
    validate_project_structure(errors)
    validate_uv_print_detail_and_dark_color_rules(errors)
    validate_series_conversion_reference(errors)
    validate_required_files(errors)
    validate_script_contracts(errors)
    validate_default_prompts(errors)

    if errors:
        print("Workflow validation failed:")
        for error in errors:
            print(f"- {error}")
        raise SystemExit(1)

    print("Workflow validation passed.")


if __name__ == "__main__":
    main()
