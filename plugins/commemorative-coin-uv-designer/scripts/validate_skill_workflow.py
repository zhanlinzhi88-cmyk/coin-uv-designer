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
]

REQUIRED_SCRIPTS = [
    "scripts/normalize_uv_circle_png.py",
    "scripts/write_cmyk_ai_manifest.py",
    "scripts/qa_uv_layers.py",
    "scripts/generate_white_relief_channel.py",
    "scripts/make_white_channel_template.py",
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
        "references/prompt_templates.md",
        "references/manufacturability_checklist.md",
        "references/factory_delivery.md",
        "references/uv_color_risk_table.md",
        "scripts/normalize_uv_circle_png.py",
        "scripts/generate_white_relief_channel.py",
        "stop and report the missing path",
    ]
    for phrase in required_phrases:
        require(phrase in text, f"fast_workflow.md missing required phrase: {phrase}", errors)


def validate_required_files(errors: list[str]) -> None:
    for relative in REQUIRED_REFERENCES + REQUIRED_SCRIPTS:
        path = SKILL_DIR / relative
        require(path.is_file(), f"Required workflow file missing: {relative}", errors)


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


def main() -> None:
    errors: list[str] = []
    validate_skill_entry(errors)
    validate_fast_workflow(errors)
    validate_required_files(errors)
    validate_default_prompts(errors)

    if errors:
        print("Workflow validation failed:")
        for error in errors:
            print(f"- {error}")
        raise SystemExit(1)

    print("Workflow validation passed.")


if __name__ == "__main__":
    main()
