#!/usr/bin/env python3
"""Validate the UV coin plugin workflow and packaging without third-party deps.

This local validator intentionally avoids PyYAML so it can run in Codex bundled
Python environments where the generic plugin-creator validator is unavailable.
It is not a full replacement for the platform validator, but it covers this
plugin's packaging contract plus the workflow gates that matter for production.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any


PLUGIN_ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = PLUGIN_ROOT / "skills" / "uv-coin-design"
TODO_MARKER = "[TODO:"
SEMVER_RE = re.compile(
    r"^(0|[1-9]\d*)\."
    r"(0|[1-9]\d*)\."
    r"(0|[1-9]\d*)"
    r"(?:-(?:0|[1-9]\d*|\d*[A-Za-z-][0-9A-Za-z-]*)(?:\."
    r"(?:0|[1-9]\d*|\d*[A-Za-z-][0-9A-Za-z-]*))*)?"
    r"(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?$"
)
HEX_COLOR_RE = re.compile(r"^#[0-9A-F]{6}$", re.IGNORECASE)


REQUIRED_REFERENCES = [
    "references/end_to_end_control_flow.md",
    "references/fast_workflow.md",
    "references/stage_handoff_contract.md",
    "references/prompt_templates.md",
    "references/project_structure.md",
    "references/manufacturability_checklist.md",
    "references/factory_delivery.md",
    "references/uv_color_risk_table.md",
    "references/series_conversion.md",
]

REQUIRED_SCRIPTS = [
    "scripts/verify_stage_handoff.py",
    "scripts/verify_cmyk_ready.py",
    "scripts/capture_builtin_imagegen_outputs.py",
    "scripts/remove_uv_print_background.py",
    "scripts/remove_uv_circular_line_rings.py",
    "scripts/remove_uv_outer_border_band.py",
    "scripts/normalize_uv_circle_png.py",
    "scripts/write_cmyk_ai_manifest.py",
    "scripts/qa_uv_layers.py",
    "scripts/generate_white_relief_channel.py",
    "scripts/suggest_relief_contours_from_cmyk.py",
    "scripts/prepare_ai_relief_linework_channel.py",
    "scripts/make_white_channel_template.py",
    "scripts/inspect_series_source.py",
    "scripts/render_series_variant.py",
    "scripts/validate_series_variants.py",
]

EXPECTED_SKILLS = [
    "uv-coin-design",
    "uv-coin-concepts",
    "uv-coin-cmyk-candidates",
    "uv-coin-cmyk-production",
    "uv-coin-white-relief",
    "uv-coin-series",
]


class SimpleYamlError(ValueError):
    pass


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def require(condition: bool, message: str, errors: list[str]) -> None:
    if not condition:
        errors.append(message)


def reject_todo_markers(value: Any, path: str, errors: list[str]) -> None:
    if isinstance(value, str):
        if TODO_MARKER in value:
            errors.append(f"{path} still contains a `[TODO: ...]` placeholder")
        return
    if isinstance(value, list):
        for index, item in enumerate(value):
            reject_todo_markers(item, f"{path}[{index}]", errors)
        return
    if isinstance(value, dict):
        for key, item in value.items():
            reject_todo_markers(item, f"{path}.{key}", errors)


def require_non_empty_string(payload: dict[str, Any], key: str, errors: list[str], prefix: str) -> str | None:
    value = payload.get(key)
    field = f"{prefix}.{key}" if prefix else key
    if not isinstance(value, str) or not value.strip():
        errors.append(f"{field} must be a non-empty string")
        return None
    return value


def normalize_contract_path(raw_path: Any) -> str | None:
    if not isinstance(raw_path, str):
        return None
    path = Path(raw_path)
    if path.is_absolute():
        return None
    normalized = path.as_posix().rstrip("/")
    if normalized.startswith("./"):
        normalized = normalized[2:]
    return normalized or None


def parse_yaml_scalar(raw: str) -> Any:
    value = raw.strip()
    if not value:
        return ""
    if (value.startswith('"') and value.endswith('"')) or (value.startswith("'") and value.endswith("'")):
        return value[1:-1]
    lowered = value.lower()
    if lowered == "true":
        return True
    if lowered == "false":
        return False
    if lowered in {"null", "none"}:
        return None
    return value


def parse_simple_yaml_mapping(text: str, label: str) -> dict[str, Any]:
    """Parse the limited YAML shape used by this plugin.

    Supports top-level key/value pairs and one level of nested key/value pairs.
    This is deliberately small; if the plugin needs richer YAML, run the full
    PyYAML-based validator as an additional check.
    """

    root: dict[str, Any] = {}
    current_map_key: str | None = None

    for line_number, raw_line in enumerate(text.splitlines(), start=1):
        if not raw_line.strip() or raw_line.lstrip().startswith("#"):
            continue
        if "\t" in raw_line:
            raise SimpleYamlError(f"{label}:{line_number} uses tabs for indentation")
        indent = len(raw_line) - len(raw_line.lstrip(" "))
        line = raw_line.strip()
        if ":" not in line:
            raise SimpleYamlError(f"{label}:{line_number} is not a key/value line")
        key, raw_value = line.split(":", 1)
        key = key.strip()
        if not key:
            raise SimpleYamlError(f"{label}:{line_number} has an empty key")
        if indent == 0:
            if raw_value.strip() == "":
                root[key] = {}
                current_map_key = key
            else:
                root[key] = parse_yaml_scalar(raw_value)
                current_map_key = None
            continue
        if indent == 2 and current_map_key and isinstance(root.get(current_map_key), dict):
            root[current_map_key][key] = parse_yaml_scalar(raw_value)
            continue
        raise SimpleYamlError(f"{label}:{line_number} uses unsupported nesting")

    return root


def parse_skill_frontmatter(skill_path: Path, errors: list[str]) -> dict[str, Any] | None:
    try:
        contents = read_text(skill_path)
    except OSError:
        errors.append(f"unable to read skill manifest: {skill_path}")
        return None
    if not contents.startswith("---\n"):
        errors.append("SKILL.md must start with YAML frontmatter")
        return None
    frontmatter_end = contents.find("\n---", 4)
    if frontmatter_end == -1:
        errors.append("SKILL.md frontmatter is not closed")
        return None
    try:
        return parse_simple_yaml_mapping(contents[4:frontmatter_end], "SKILL.md frontmatter")
    except SimpleYamlError as exc:
        errors.append(f"SKILL.md frontmatter must be valid simple YAML: {exc}")
        return None


def validate_packaging_contract(errors: list[str]) -> None:
    plugin_json = PLUGIN_ROOT / ".codex-plugin" / "plugin.json"
    require(plugin_json.is_file(), f"Missing plugin metadata: {plugin_json}", errors)
    if not plugin_json.is_file():
        return

    try:
        metadata = json.loads(read_text(plugin_json))
    except json.JSONDecodeError as exc:
        errors.append(f"plugin.json must be valid JSON: {exc}")
        return

    if not isinstance(metadata, dict):
        errors.append("plugin.json must contain a JSON object")
        return

    reject_todo_markers(metadata, "plugin.json", errors)
    allowed_keys = {
        "id",
        "name",
        "version",
        "description",
        "skills",
        "apps",
        "mcpServers",
        "interface",
        "author",
        "homepage",
        "repository",
        "license",
        "keywords",
    }
    for key in sorted(set(metadata) - allowed_keys):
        errors.append(f"plugin.json field `{key}` is not accepted")

    name = require_non_empty_string(metadata, "name", errors, "plugin.json")
    if name is not None:
        allowed_plugin_folder_names = {PLUGIN_ROOT.name, PLUGIN_ROOT.parent.name}
        require(name in allowed_plugin_folder_names, "plugin.json name must match the plugin folder name", errors)
    version = require_non_empty_string(metadata, "version", errors, "plugin.json")
    if version is not None and SEMVER_RE.fullmatch(version) is None:
        errors.append("plugin.json version must be strict semver")
    require_non_empty_string(metadata, "description", errors, "plugin.json")

    skills_path = normalize_contract_path(metadata.get("skills"))
    require(skills_path == "skills", "plugin.json field `skills` must resolve to `skills`", errors)

    author = metadata.get("author")
    require(isinstance(author, dict), "plugin.json field `author` must be an object", errors)
    if isinstance(author, dict):
        require_non_empty_string(author, "name", errors, "plugin.json.author")

    interface = metadata.get("interface")
    require(isinstance(interface, dict), "plugin.json field `interface` must be an object", errors)
    if not isinstance(interface, dict):
        return

    for field in ("displayName", "shortDescription", "longDescription", "developerName", "category"):
        require_non_empty_string(interface, field, errors, "plugin.json.interface")
    default_prompt = interface.get("defaultPrompt") or interface.get("default_prompt")
    require(isinstance(default_prompt, str) and default_prompt.strip(), "plugin.json interface default prompt is required", errors)
    capabilities = interface.get("capabilities")
    require(
        isinstance(capabilities, list)
        and all(isinstance(item, str) and item.strip() for item in capabilities),
        "plugin.json interface.capabilities must be an array of strings",
        errors,
    )


def validate_split_skill_entries(errors: list[str]) -> None:
    skills_root = PLUGIN_ROOT / "skills"
    for skill_name in EXPECTED_SKILLS:
        skill_dir = skills_root / skill_name
        skill_path = skill_dir / "SKILL.md"
        require(skill_dir.is_dir(), f"Missing split skill folder: {skill_name}", errors)
        require(skill_path.is_file(), f"Missing split skill entry: {skill_name}/SKILL.md", errors)
        if skill_path.is_file():
            frontmatter = parse_skill_frontmatter(skill_path, errors)
            if frontmatter is not None:
                require(frontmatter.get("name") == skill_name, f"{skill_name}/SKILL.md frontmatter name mismatch", errors)
                description = frontmatter.get("description")
                require(
                    isinstance(description, str) and description.startswith("Use when "),
                    f"{skill_name}/SKILL.md description must start with 'Use when'.",
                    errors,
                )
            text = read_text(skill_path)
            require(TODO_MARKER not in text, f"{skill_name}/SKILL.md still contains a TODO marker", errors)
        agent_yaml = skill_dir / "agents" / "openai.yaml"
        require(agent_yaml.is_file(), f"Missing split skill agent config: {skill_name}/agents/openai.yaml", errors)
        if agent_yaml.is_file():
            try:
                payload = parse_simple_yaml_mapping(read_text(agent_yaml), f"{skill_name}/agents/openai.yaml")
            except SimpleYamlError as exc:
                errors.append(f"{skill_name}/agents/openai.yaml must be valid simple YAML: {exc}")
                continue
            interface = payload.get("interface")
            require(isinstance(interface, dict), f"{skill_name}/agents/openai.yaml interface must be an object", errors)
            if isinstance(interface, dict):
                for field in ("display_name", "short_description", "default_prompt"):
                    require_non_empty_string(interface, field, errors, f"{skill_name}.agents.openai.interface")

def validate_skill_agent_yaml(errors: list[str]) -> None:
    agent_yaml = SKILL_DIR / "agents" / "openai.yaml"
    require(agent_yaml.is_file(), f"Missing agent config: {agent_yaml}", errors)
    if not agent_yaml.is_file():
        return

    try:
        payload = parse_simple_yaml_mapping(read_text(agent_yaml), "agents/openai.yaml")
    except SimpleYamlError as exc:
        errors.append(f"agents/openai.yaml must be valid simple YAML: {exc}")
        return

    interface = payload.get("interface")
    require(isinstance(interface, dict), "agents/openai.yaml field `interface` must be an object", errors)
    if not isinstance(interface, dict):
        return

    for field in ("display_name", "short_description", "default_prompt"):
        require_non_empty_string(interface, field, errors, "agents.openai.interface")
    brand_color = interface.get("brand_color")
    if brand_color is not None and (not isinstance(brand_color, str) or HEX_COLOR_RE.fullmatch(brand_color) is None):
        errors.append("agents/openai.yaml interface.brand_color must use #RRGGBB")


def validate_skill_entry(errors: list[str]) -> None:
    skill_path = SKILL_DIR / "SKILL.md"
    require(skill_path.is_file(), f"Missing skill entry: {skill_path}", errors)
    if not skill_path.is_file():
        return

    frontmatter = parse_skill_frontmatter(skill_path, errors)
    if frontmatter is not None:
        require(frontmatter.get("name") == "uv-coin-design", "SKILL.md frontmatter name must be uv-coin-design", errors)
        description = frontmatter.get("description")
        require(isinstance(description, str) and description.startswith("Use when "), "SKILL.md description must start with 'Use when'.", errors)

    text = read_text(skill_path)
    require("## Mandatory Workflow Bootstrap" in text, "SKILL.md must contain Mandatory Workflow Bootstrap.", errors)
    require(
        "references/fast_workflow.md" in text,
        "SKILL.md bootstrap must require reading references/fast_workflow.md.",
        errors,
    )
    require(
        "references/end_to_end_control_flow.md" in text,
        "SKILL.md bootstrap must mention references/end_to_end_control_flow.md.",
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
        "references/end_to_end_control_flow.md",
        "references/stage_handoff_contract.md",
        "Approved Handoff Summary",
        "verify_stage_handoff.py",
        "stage0_material_reading_approval.json",
        "scripts/remove_uv_print_background.py",
        "scripts/inspect_series_source.py",
        "scripts/render_series_variant.py",
        "scripts/validate_series_variants.py",
        "scripts/normalize_uv_circle_png.py",
        "scripts/generate_white_relief_channel.py",
        "scripts/suggest_relief_contours_from_cmyk.py",
        "scripts/prepare_ai_relief_linework_channel.py",
        "Default Gemini raised-white path",
        "Gemini same-canvas semantic mask generation",
        "--remove-outer-line-band",
        "filled raised mass",
        "visible non-relief edges",
        "stop and report the missing path",
    ]
    for phrase in required_phrases:
        require(phrase in text, f"fast_workflow.md missing required phrase: {phrase}", errors)


def validate_end_to_end_control_flow(errors: list[str]) -> None:
    reference_path = SKILL_DIR / "references" / "end_to_end_control_flow.md"
    require(reference_path.is_file(), f"Missing end-to-end control flow: {reference_path}", errors)
    if not reference_path.is_file():
        return

    text = read_text(reference_path)
    required_phrases = [
        "End-to-End Control Flow",
        "Approved Artifact Chain",
        "stage_handoff_contract.md",
        "stage0_material_reading_approval.json",
        "Material Reading Gate",
        "Concept Selection Gate",
        "CMYK Candidate Approval Gate",
        "CMYK Print Approval Gate",
        "White Relief Approval Gate",
        "Factory Handoff Gate",
        "Contradiction Resolution",
        "Built-in image generation creates CMYK candidate drafts; Gemini creates white-channel approval drafts; local scripts create production files",
        "production/ contains only approved final layers",
        "generation independence",
        "physical metal border",
        "printed decorative border",
        "full-radius ray-stretch",
        "Gemini same-canvas semantic mask generation",
        "filled raised mass",
        "visible non-relief edges",
        "--remove-outer-line-band",
        "same canvas",
        "Do not continue from chat memory",
    ]
    for phrase in required_phrases:
        require(phrase in text, f"end_to_end_control_flow.md missing required phrase: {phrase}", errors)


def validate_stage_handoff_contract(errors: list[str]) -> None:
    reference_path = SKILL_DIR / "references" / "stage_handoff_contract.md"
    require(reference_path.is_file(), f"Missing stage handoff contract: {reference_path}", errors)
    if not reference_path.is_file():
        return

    text = read_text(reference_path)
    required_phrases = [
        "Approved-Artifact Rule",
        "Chat",
        "stage0_material_reading_approval.json",
        "stage1_selected_concept.json",
        "approval_record.json",
        "stage3_cmyk_manual_approval.json",
        "stage4_white_channel_decision.json",
        "verify_stage_handoff.py",
        "must not accept chat memory as a substitute",
    ]
    for phrase in required_phrases:
        require(phrase in text, f"stage_handoff_contract.md missing required phrase: {phrase}", errors)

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
        "Stage 4 White / Raised Channel",
        "1024 x 1024 px",
        "x=512, y=512",
        "1000 px",
        "Gemini same-canvas semantic mask generation",
        "filled raised mass",
        "Do not use blind global CMYK edge/texture extraction",
        "--remove-outer-line-band",
    ]
    for phrase in required_phrases:
        require(phrase in text, f"prompt_templates.md missing candidate-gate phrase: {phrase}", errors)
    require(
        "After generation, remove the background" not in text,
        "prompt_templates.md must not tell agents to remove background immediately after generation.",
        errors,
    )


def validate_intent_first_white_relief_rules(errors: list[str]) -> None:
    files_and_phrases = {
        "skills/uv-coin-cmyk-candidates/SKILL.md": [
            "Candidate-Time White Relief Intent",
            "white_relief_intent_manifest.json",
            "write_white_relief_intent_manifest.py",
            "approval should cover both the CMYK design and the relief intent summary",
        ],
        "skills/uv-coin-cmyk-candidates/agents/openai.yaml": [
            "white_relief_intent_manifest.json",
            "raised_white_build",
        ],
        "skills/uv-coin-cmyk-production/SKILL.md": [
            "white_relief_intent_manifest.json",
            "canvas_size",
            "canvas_center_px",
        ],
        "skills/uv-coin-white-relief/SKILL.md": [
            "Intent-first white relief gate",
            "Intent-First Contract",
            "white_relief_intent_manifest.json",
            "Never widen thresholds globally",
            "Do not use blind global edge extraction as a production mask",
            "prepare_ai_relief_linework_channel.py",
        ],
        "skills/uv-coin-white-relief/agents/openai.yaml": [
            "intent-first",
            "white_relief_intent_manifest.json",
            "Gemini same-canvas semantic mask",
            "Do not use blind global edge extraction",
        ],
        "skills/uv-coin-design/references/end_to_end_control_flow.md": [
            "Intent-first white relief gate",
            "white_relief_intent_manifest.json",
            "candidate-time",
            "Blind local CMYK extraction remains diagnostic only",
        ],
        "skills/uv-coin-design/references/fast_workflow.md": [
            "Intent-first white relief gate",
            "white_relief_intent_manifest.json",
            "write_white_relief_intent_manifest.py",
            "Generate from manifest-approved semantic regions",
        ],
        "skills/uv-coin-design/references/prompt_templates.md": [
            "Intent-first white relief gate",
            "white_relief_intent_manifest.json",
            "White relief intent pre-record",
            "Fallback local path",
        ],
        "skills/uv-coin-design/references/project_structure.md": [
            "White Relief Intent Metadata",
            "white_relief_intent_manifest.json",
            "metadata only",
        ],
        "skills/uv-coin-design/scripts/write_white_relief_intent_manifest.py": [
            "uv_coin_white_relief_intent_manifest_v1",
            "filled_raised_mass",
            "line_relief_texture",
            "black_non_relief",
            "recognition_hints",
        ],
    }
    for relative_path, phrases in files_and_phrases.items():
        path = PLUGIN_ROOT / relative_path
        require(path.is_file(), f"Missing intent-first white relief rule file: {relative_path}", errors)
        if not path.is_file():
            continue
        text = read_text(path)
        for phrase in phrases:
            require(phrase in text, f"{relative_path} missing intent-first relief phrase: {phrase}", errors)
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
        "stage0_material_reading_approval.json",
        "stage1_selected_concept.json",
        "stage3_cmyk_manual_approval.json",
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


def validate_border_prompt_rules(errors: list[str]) -> None:
    files_and_phrases = {
        "SKILL.md": [
            "generate only the pattern/artwork inside the commemorative coin's own metal border",
            "inner print-layer artwork crop",
            "Closed printed decorative rings are allowed",
        ],
        "references/fast_workflow.md": [
            "do not generate the commemorative coin's own metal border",
            "inner CMYK print-layer artwork crop",
            "Closed decorative rings are allowed when approved",
            "outermost CMYK printed ornament",
        ],
        "references/prompt_templates.md": [
            "生成图片时不包含纪念币本身自带的金属边框，只需要金属边框以内的图案",
            "do not generate the coin's built-in metal border",
            "A Greek-key ring may be complete",
            "outermost CMYK printed ornament",
        ],
    }
    for relative, phrases in files_and_phrases.items():
        path = SKILL_DIR / relative
        require(path.is_file(), f"Missing border prompt rule file: {relative}", errors)
        if not path.is_file():
            continue
        text = read_text(path)
        for phrase in phrases:
            require(phrase in text, f"{relative} missing border prompt phrase: {phrase}", errors)


def validate_generation_isolation_rules(errors: list[str]) -> None:
    files_and_phrases = {
        "SKILL.md": [
            "image generation request as independent",
            "Previous generated images are not references",
            "Rejected candidates are never references",
        ],
        "references/fast_workflow.md": [
            "Generation isolation for Stage 2",
            "Each image generation request is independent",
            "Previous generated images are not references",
            "Front and reverse prompts are one-side requests",
            "rejected candidates must not be used as references",
        ],
        "references/prompt_templates.md": [
            "Generation independence:",
            "This image generation request is independent.",
            "Previous generated images are not references",
            "Front and reverse prompts are one-side requests",
            "rejected candidates must not be used as references",
        ],
    }
    for relative, phrases in files_and_phrases.items():
        path = SKILL_DIR / relative
        require(path.is_file(), f"Missing generation isolation rule file: {relative}", errors)
        if not path.is_file():
            continue
        text = read_text(path)
        for phrase in phrases:
            require(phrase in text, f"{relative} missing generation isolation phrase: {phrase}", errors)


def validate_pixel_circle_geometry_rules(errors: list[str]) -> None:
    files_and_phrases = {
        "SKILL.md": [
            "full-radius ray-stretch",
            "The normalizer defaults to `ray-stretch`",
            "remove_uv_circular_line_rings.py",
            "--mode crop-edge-line",
            "--confirm-destructive-outer-crop",
            "0 mismatch pixels",
            "Stretch the whole radius for each not-round-enough angular ray",
            "whole-image global-affine only as an explicit user-approved exception",
        ],
        "references/fast_workflow.md": [
            "--trim-fit-mode circle-fit",
            "--edge-fit-mode ray-stretch",
            "this is also the script default",
            "Explicit ring-cleanup approval gate",
            "remove_uv_circular_line_rings.py",
            "--mode crop-edge-line",
            "--edge-line-crop-px",
            "--confirm-destructive-outer-crop",
            "--auto-outer-ring-count 1",
            "--auto-selection outermost",
            "--ring 0.965 5",
            "--ray-stretch-max-pixels 16",
            "--bleed-scale 1.0",
            "final_circle_alpha_mismatch_pixels: 0",
            "Use `--edge-fit-mode global-affine` only as an explicit exception",
            "If there is no explicit ring-cleanup request, skip ring cleanup",
            "--mode crop-outer",
            "Never use this mode for \"just the outermost line\" cleanup",
            "--crop-style bounds",
            "--crop-output-size 1244",
            "--proof-output",
            "front_outermost_line_crop_",
            "front_inner_diameter_crop_",
            "alpha_edge_line_crop_used: true",
            "destructive_inner_diameter_crop_used: false",
        ],
        "references/manufacturability_checklist.md": [
            "full-radius ray-stretch",
            "as the normalizer default",
            "remove_uv_circular_line_rings.py",
            "least destructive cleanup",
            "--mode crop-edge-line",
            "--edge-line-crop-px",
            "--confirm-destructive-outer-crop",
            "--mode crop-outer",
            "0 final alpha mismatch pixels",
            "Keep whole-image scale at 1.0",
            "whole-image global-affine x/y scaling only as an explicit user-approved exception",
        ],
        "references/prompt_templates.md": [
            "normalizer's default full-radius ray-stretch",
            "remove_uv_circular_line_rings.py",
            "--mode crop-edge-line",
            "--edge-line-crop-px",
            "--confirm-destructive-outer-crop",
            "--mode crop-outer",
            "0 final alpha mismatch pixels",
            "Do not use whole-image enlargement/crop",
            "after true-circle normalization",
            "preserve approved printed decorative rings",
            "whole-image global-affine only as an explicit user-approved exception",
        ],
        "scripts/normalize_uv_circle_png.py": [
            "choices=(\"ray-stretch\", \"edge-stretch\", \"global-affine\", \"radial-warp\", \"edge-bleed\", \"none\")",
            "--trim-fit-mode",
            "choices=(\"circle-fit\", \"bbox\")",
            "default=\"circle-fit\"",
            "default=\"ray-stretch\"",
            "def fit_circle_to_alpha_boundary",
            "def ray_stretch_to_circle",
            "final_circle_alpha_mismatch_pixels",
        ],
        "scripts/remove_uv_circular_line_rings.py": [
            "--ring",
            "--auto-outer-ring-count",
            "--auto-selection",
            "--edge-line-crop-px",
            "--confirm-destructive-outer-crop",
            "outermost_edge_line_alpha_crop",
            "pixel_level_circular_line_ring_removal",
            "post_normalization_circular_line_ring_inner_diameter_crop",
            "destructive_inner_diameter_crop_used",
            "--mode",
            "--crop-style",
            "--crop-output-size",
            "geometry_changed",
            "crop_or_scale_used",
        ],
        "scripts/remove_uv_outer_border_band.py": [
            "--inner-radius-ratio",
            "--remove-outer-percent",
            "inner_disk_radius_remap",
            "final_circle_alpha_mismatch_pixels",
            "Use only after explicit user approval",
        ],
        "scripts/write_cmyk_ai_manifest.py": [
            "default full-radius ray-stretch",
            "0 alpha mismatch pixels",
            "no whole-image enlargement/crop",
        ],
    }
    for relative_path, phrases in files_and_phrases.items():
        path = SKILL_DIR / relative_path
        require(path.is_file(), f"Missing geometry rule file: {relative_path}", errors)
        if not path.is_file():
            continue
        text = read_text(path)
        for phrase in phrases:
            require(phrase in text, f"{relative_path} missing pixel circle geometry phrase: {phrase}", errors)

    workflow_path = SKILL_DIR / "references" / "fast_workflow.md"
    if workflow_path.is_file():
        text = read_text(workflow_path)
        require(
            "--edge-fit-mode radial-warp" not in text,
            "fast_workflow.md must not use radial-warp in standard Stage 3 commands.",
            errors,
        )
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


def validate_stage_handoff_script(errors: list[str]) -> None:
    script_path = SKILL_DIR / "scripts" / "verify_stage_handoff.py"
    require(script_path.is_file(), f"Missing stage handoff verifier: {script_path}", errors)
    if not script_path.is_file():
        return

    text = read_text(script_path)
    required_phrases = [
        "stage0_material_reading_approval.json",
        "stage1_selected_concept.json",
        "approved_raw_cmyk_*",
        "stage3_cmyk_manual_approval.json",
        "stage4_white_channel_decision.json",
        "status='approved'",
        "--to-stage",
    ]
    for phrase in required_phrases:
        require(phrase in text, f"verify_stage_handoff.py missing required phrase: {phrase}", errors)


def validate_script_contracts(errors: list[str]) -> None:
    capture_path = SKILL_DIR / "scripts" / "capture_builtin_imagegen_outputs.py"
    require(capture_path.is_file(), f"Missing built-in image capture script: {capture_path}", errors)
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


def validate_no_obsolete_defaults(errors: list[str]) -> None:
    obsolete_phrases = [
        "Local-first white relief gate",
        "Use AI only when the user explicitly asks",
        "默认调用 Gemini API, 生成CMYK候选图",
        "Gemini-default image generation",
    ]
    paths = [p for p in PLUGIN_ROOT.rglob("*") if p.is_file() and p.suffix.lower() in {".md", ".yaml", ".json", ".py"}]
    for path in paths:
        text = read_text(path)
        for phrase in obsolete_phrases:
            require(phrase not in text, f"{path.relative_to(PLUGIN_ROOT)} contains obsolete workflow phrase: {phrase}", errors)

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
            "references/end_to_end_control_flow.md" in default_prompt,
            "plugin.json defaultPrompt must mention references/end_to_end_control_flow.md.",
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
            "references/end_to_end_control_flow.md" in text,
            "openai.yaml default_prompt must mention references/end_to_end_control_flow.md.",
            errors,
        )
        require(
            "candidate approval gate" in text.lower(),
            "openai.yaml default_prompt must mention the candidate approval gate.",
            errors,
        )


def main() -> None:
    errors: list[str] = []
    validate_packaging_contract(errors)
    validate_split_skill_entries(errors)
    validate_skill_agent_yaml(errors)
    validate_skill_entry(errors)
    validate_end_to_end_control_flow(errors)
    validate_stage_handoff_contract(errors)
    validate_fast_workflow(errors)
    validate_prompt_templates(errors)
    validate_intent_first_white_relief_rules(errors)
    validate_project_structure(errors)
    validate_uv_print_detail_and_dark_color_rules(errors)
    validate_border_prompt_rules(errors)
    validate_generation_isolation_rules(errors)
    validate_pixel_circle_geometry_rules(errors)
    validate_series_conversion_reference(errors)
    validate_required_files(errors)
    validate_stage_handoff_script(errors)
    validate_script_contracts(errors)
    validate_default_prompts(errors)

    if errors:
        print("Workflow validation failed:")
        for error in errors:
            print(f"- {error}")
        raise SystemExit(1)

    print("Workflow validation passed.")
    print("Plugin packaging validation passed without external PyYAML dependency.")


if __name__ == "__main__":
    main()










