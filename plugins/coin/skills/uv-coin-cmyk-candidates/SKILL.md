---
name: uv-coin-cmyk-candidates
description: Use when an approved UV coin design plan already has an existing project folder from uv-coin-concepts and is ready to become raw CMYK candidate images for user approval before local background removal, circle normalization, ring cropping, white/relief channels, or factory production output.
---

# UV Coin CMYK Candidates

Use this skill for Stage 2 only: 根据设计方案生成提示词, 默认调用内置生图工具, 生成CMYK候选图, and 候选审批. Stop before any local production processing.

## Required Resources

Read these shared resources from `../uv-coin-design/` as needed:

- `references/end_to_end_control_flow.md` when the request crosses stages, hits an approval gate, or needs contradiction/source-of-truth handling.
- `references/stage_handoff_contract.md` when verifying that the selected concept and approved design plan are valid handoff inputs.
- `references/prompt_templates.md` for direct CMYK prompt wording and negative prompt constraints.
- `references/manufacturability_checklist.md` for printed border, detail-density, tiny text, and 40mm readability checks.
- Script help for `scripts/verify_stage_handoff.py`, `scripts/verify_cmyk_ready.py`, `scripts/capture_builtin_imagegen_outputs.py`, and `scripts/write_white_relief_intent_manifest.py` when saving/checking prompts, staged raw candidates, and candidate-time white relief intent.

## Input Gate

Start only when there is an existing project folder created by `uv-coin-concepts`, `brief/stage1_selected_concept.json` has `status: approved`, and the selected plan is saved as `brief/approved_design_plan.md`. If the user only provides a theme, rough reference, unresolved design choice, or approved plan without a project folder, route back to `uv-coin-concepts` first for Stage 0/1 approval and project setup.

Do not create a new project folder in this skill. Reuse the existing project folder and approved design plan.

Verify the approved handoff before writing prompts:

```bash
python scripts/verify_stage_handoff.py <project-folder> --to-stage stage2
```

Do not use chat memory, unapproved concepts, or rejected/generated drafts as input. If the approved plan needs a correction, update `brief/approved_design_plan.md` after explicit user confirmation before generating.

Before generating, extract and confirm:

- side count: front only, reverse only, or both sides;
- exact text to keep, remove, or avoid;
- approved composition, subject, color style, border/ring style, and forbidden changes;
- production facts such as 40mm, round shape, UV process, and CMYK print intent.

## Prompt Rules

Create one direct CMYK image prompt per side. The prompt must be derived from the approved design plan, not from memory of previous generations.

Each prompt must state:

- output is the inner CMYK print-layer artwork crop for UV printing;
- generate only the printable artwork inside the commemorative coin's physical metal border;
- do not generate the coin rim, blank metal edge, bevel, thickness, shadow ring, display background, crop guide, trim line, watermark, or outer physical metal band;
- printed decorative rings, text bands, pattern bands, rays, wheat/laurel ornaments, and inner frames are allowed only when they are flat CMYK artwork inside the omitted physical border;
- preserve approved text exactly, or avoid text if text is not confirmed;
- keep detail readable at 40mm and avoid overly thin rings, tiny text, dense micro-lines, large dead black areas, and low-contrast dark shadows.
- canvas geometry must be explicit and identical for all sides in the same project: default raw candidate canvas is `1024 x 1024 px` unless `brief/project_meta.json` declares `production_pixel_size_px`;
- circular artwork must be centered on the canvas; for the default 1024 px canvas, the circle center is exactly `x=512, y=512`;
- printable circular artwork diameter must be explicit; for the default 1024 px canvas, use `1000 px` diameter, meaning the circle occupies about `97.7%` of canvas width/height with equal margins on all four sides;
- front and reverse candidate prompts must use the same declared canvas size, same center, and same circular artwork diameter;
- do not leave a large outer margin, do not shift the circle off center, and do not crop the circular artwork edge.

Treat every image generation request as independent. Previous generated images are not references unless explicitly named as approved sources. Rejected candidates are never references.
## Candidate-Time White Relief Intent

For projects with `white_channel_mode: raised_white_build`, Stage 2 must also create a semantic intent record while the design is still being approved. This is not a white-channel mask and it must not be copied to production as a PNG. It is the object map that prevents Stage 4 from guessing from pixels later.

Record, per side:

- `filled_raised_mass`: complete objects that should rise as filled white build, such as the main subject, complete typography, large symbols, leaves, roots, branches, ornaments, dots, or approved background engraving.
- `line_relief_texture`: internal raised texture such as branch ridges, leaf veins, typography bevels, hair/feather grooves, cup ridges, bread scoring, engraved cuts, or decorative linework.
- `black_non_relief`: flat background, broad dark bands, glow, random grain, tiny dust, accidental rims, crop guides, and visible edges that should not become raised.
- `recognition_hints`: side-specific cues for Stage 4, such as "complete center quote letters including dark bevel halves" or "include outer canopy leaves connected to branches."

Save this as `production/white_relief_intent_manifest.json` with `scripts/write_white_relief_intent_manifest.py`. The file is allowed in `production/` as metadata only; it is not a final layer. If the raw candidate approval changes the relief intent, update the manifest before Stage 3 begins.

## Workflow

1. Read `brief/approved_design_plan.md` from the existing project folder and any selected reference images.
2. Run `verify_cmyk_ready.py` against the existing project folder when checking readiness.
3. Write or present `production/stage2_cmyk_ai_prompt.md` with front/reverse prompts and negative constraints.
4. For `raised_white_build`, write or update `production/white_relief_intent_manifest.json` from the approved design plan before image generation, then refine it after candidate review if the generated design changes object placement or relief priorities.
5. Record a timestamp before using the built-in image generation tool for CMYK candidate generation.
6. 默认调用内置生图工具 with one side per request; do not combine front and reverse in one image unless the user explicitly asks for a side-by-side preview.
7. Capture or stage raw candidates outside final `production/` output when files are available.
8. Show the generated CMYK candidate images with candidate IDs, side labels, prompt summary, visible risks, and the side-specific relief intent summary.
9. Stop for 候选审批. Ask the user to approve, reject, select one, or provide revision notes; for raised-white projects, approval should cover both the CMYK design and the relief intent summary.

## Approval Gate

Raw candidate approval is mandatory before production work. Do not remove background, normalize to a circle, crop rings, convert/finalize CMYK production PNGs, or create white/relief channels until the user explicitly approves a raw candidate image.

For each candidate, report:

- whether it follows the approved design plan;
- whether the physical metal border is omitted;
- whether printed decorative rings are acceptable for UV printing;
- whether text and key subject details are readable;
- whether color and contrast are likely workable for CMYK/UV.

## Output Shape

Use concise sections in this order unless the user asks otherwise:

- `设计方案提取`
- `CMYK生图提示词`
- `候选图生成`
- `候选图检查`
- `候选审批`
- `下一步`

Do not create project folders, perform local background removal, circle correction, ring crop, CMYK production export, white channel creation, relief channel creation, or factory packaging in this skill.







