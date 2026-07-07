---
name: uv-coin-concepts
description: Use when a UV/CMYK commemorative coin request needs material reading, reference analysis, concept planning, selected-plan approval, project setup, or production constraints before image generation, CMYK processing, white/relief channels, or series conversion.
---

# UV Coin Concepts

Use this skill for Stage 0, Stage 1, and Stage 1.5 only. It reads user
materials, records approved material understanding, creates three concepts from
that approved record, and writes the approved design plan. Stop before image
generation, local PNG processing, CMYK output, white/relief channel production,
or series conversion.

## Required Resources

Read these shared resources from `../uv-coin-design/` as needed:

- `references/end_to_end_control_flow.md` when the request crosses stages,
  hits an approval gate, or needs contradiction/source-of-truth handling.
- `references/stage_handoff_contract.md` whenever starting Stage 1 from a
  material reading, recording approval, or creating a selected plan.
- `references/prompt_templates.md` for material reading and concept/design-plan
  structure.
- `references/uv_color_risk_table.md` when judging UV color feasibility.
- `references/manufacturability_checklist.md` when 40 mm readability, relief
  risk, borders, text, or line density is unclear.
- `references/project_structure.md` before creating or updating the project
  folder.
- Script help for `scripts/init_uv_coin_project.py` and
  `scripts/verify_stage_handoff.py` when initializing the project folder and
  checking approved handoff files.

## Stage 0: Material Reading

1. Create or select one project folder for the coin, using
   `scripts/init_uv_coin_project.py` when available. Store user references under
   `reference/`.
2. Extract diameter, shape, process, side count, exact text, language rules,
   theme, target buyer, style preference, required retained elements, forbidden
   changes, output intent, and missing information.
3. Classify every reference image by role and describe visible subjects,
   layout, composition, text, borders/rings, decorative motifs, color style,
   material cues, depth cues, print risks, and elements to retain or avoid.
   Mark whether each observation is directly visible or inferred.
4. Run a risk and feasibility pass: unlicensed brands, characters, official
   marks, portraits, landmarks, institutional symbols, coats of arms, religious
   content, political content, military identifiers, tiny text, thin rings,
   dense linework, large dark areas, and UV color/contrast risks.
5. Save only the material reading to `brief/stage0_material_reading.md`.
6. Stop for user approval. Do not provide concepts in the same step unless
   `brief/stage0_material_reading_approval.json` already exists.
7. After the user approves or corrects the material reading, update
   `brief/stage0_material_reading.md` if needed, then write
   `brief/stage0_material_reading_approval.json`.

## Stage 1: Three Concepts

Start only from the approved Stage 0 files:

```bash
python scripts/verify_stage_handoff.py <project-folder> --to-stage stage1
```

Then read only `brief/stage0_material_reading.md` and
`brief/stage0_material_reading_approval.json` from disk. Do not reconstruct
requirements from chat memory.

Provide exactly three design plans unless the user explicitly asks for a
different count. Each plan should include:

- Chinese and English name.
- Design intent and market positioning.
- Front-side plan.
- Reverse-side plan when applicable.
- Composition and color style.
- Printed decorative border guidance.
- Physical metal border exclusion.
- High-level white/raised-channel idea without declaring the final mode.
- 40 mm manufacturability notes.
- Risk mitigation.

Save the three concepts to `concept/stage1_three_concepts.md`, recommend the
strongest plan only after comparing fit, print feasibility, visual impact, and
risk, then stop for the user's concept choice.

## Stage 1.5: Approved Design Plan

After the user selects or approves a plan:

1. Write `brief/stage1_selected_concept.json` with `status: approved`.
2. Save the complete selected plan as `brief/approved_design_plan.md`.
3. Include confirmed user requirements, reference-image roles, exact text
   rules, sensitive-topic decisions, physical metal border handling, printed
   decorative border guidance, UV/CMYK feasibility notes, and unresolved
   questions.
4. Report the project folder path and stop. The next skill should be
   `uv-coin-cmyk-candidates`.

## Project Folder Rules

Create a project folder at Stage 0 so the material reading, its approval,
concepts, selected concept, and approved plan can be carried by files instead
of conversation memory.

Each coin project gets its own folder. Use a short stable project name from the
design theme plus date/sequence when needed. Keep this handoff chain:

```text
brief/stage0_material_reading.md
brief/stage0_material_reading_approval.json
concept/stage1_three_concepts.md
brief/stage1_selected_concept.json
brief/approved_design_plan.md
```

Later skills must read the latest approved file instead of reconstructing the
design from chat memory.

## Sensitive Topic Rules

Default to avoiding religious, political, and military content unless the user
explicitly requests it and confirms intended use, sales region, exact wording,
source/authorization, and acceptable substitutions.

- Religious: avoid sacred figures, deities, clergy, scripture, prayers, sacred
  objects, sect marks, parody, or decorative misuse unless explicitly approved.
- Political: avoid political leaders, parties, campaign slogans, government
  emblems, official seals, disputed maps, activist or extremist symbols, and
  current-event propaganda unless explicitly approved.
- Military: avoid real unit insignia, ranks, medal copies, weapon
  glorification, battlefield propaganda, aggressive slogans, and real
  organization identifiers unless explicitly approved.

Prefer safer alternatives: symbolic themes, abstract geometry, nature, heritage
patterns, neutral memorial wording, or user-owned custom emblems. Record
unresolved sensitive issues in the material reading and approved design plan.

## Output Shape

Use concise sections in this order unless the user asks otherwise:

- `需求分析`
- `参考图分析`
- `设计风险与工艺判断`
- `待核准素材读取`
- `设计方案` only after Stage 0 approval
- `推荐方案`
- `待确认事项`
- `项目文件夹`

Do not generate images, solve PNG geometry, remove backgrounds, crop rings,
output CMYK print files, or produce white/relief channels in this skill.
