# Fast Workflow

This is the canonical command-level production path. For plugin-level stage gates, source-of-truth rules, and contradiction handling, read `references/end_to_end_control_flow.md` first. This file creates direct CMYK print artwork from an approved design plan, not from display mockups.

## Operating Loop

For every request:

1. Classify the request into one route: Stage 0/1, Stage 2, Stage 3, Stage 4, Series Conversion From Folder, or analysis-only.
2. Read only the required references for that route.
3. Use the listed scripts for deterministic steps instead of ad hoc file handling.
4. Stop at the route's approval gate before advancing.
5. Record decisions in the project folder before generating or mutating production assets.
6. Before a downstream stage starts, verify the previous stage's approved handoff artifact. If the approved artifact exists only in chat, stop and write the approved file first.

If any required reference file or script is missing, stop and report the missing path. Do not continue from memory or only from `SKILL.md`.

## Mandatory Stage Reference Map

After `SKILL.md` loads, this file is mandatory for every design, production, QA, package, and handoff request. Determine the stage first, then read the matching references before acting:

| Stage | User situation | Required references and scripts |
| --- | --- | --- |
| Stage 0/1 | New material, reference image, rough idea, concept planning, or feasibility | `references/stage_handoff_contract.md`; `references/prompt_templates.md` for material reading and concept proposal templates; `references/uv_color_risk_table.md` when judging UV color feasibility; script help for `scripts/verify_stage_handoff.py` |
| Stage 2/3 | Selected concept, fixed design, CMYK prompt, print PNG generation, raw candidate approval, background removal, normalization, print QA, or CMYK approval | `references/stage_handoff_contract.md`; `references/prompt_templates.md` for the direct CMYK template; `references/manufacturability_checklist.md`; script help for `scripts/verify_stage_handoff.py`, `scripts/write_white_relief_intent_manifest.py`, `scripts/remove_uv_print_background.py`, `scripts/normalize_uv_circle_png.py`, `scripts/write_cmyk_ai_manifest.py`, and `scripts/qa_uv_layers.py` |
| Stage 4 | White/raised channel, final four-layer QA, factory package, or bilingual handoff | `references/stage_handoff_contract.md`; `references/factory_delivery.md`; `references/manufacturability_checklist.md`; script help for `scripts/verify_stage_handoff.py`, `scripts/write_white_relief_intent_manifest.py`, `scripts/suggest_relief_contours_from_cmyk.py`, `scripts/generate_white_relief_channel.py`, `scripts/prepare_ai_relief_linework_channel.py`, `scripts/make_white_channel_template.py`, and `scripts/qa_uv_layers.py` |
| Series Conversion From Folder | User provides a local product folder and asks for a series version, year/month variants, anniversary variants, `1 YEAR`, `2 YEAR`, or similar ordinary-to-series work | `references/stage_handoff_contract.md`; `references/series_conversion.md`; `references/project_structure.md`; script help for `scripts/verify_stage_handoff.py`, `scripts/inspect_series_source.py`, `scripts/render_series_variant.py`, `scripts/validate_series_variants.py`, and `scripts/qa_uv_layers.py` |

## Approved Handoff Summary

The workflow is an approved-artifact chain:

| Gate | Required approved input | Permitted output | Hard stop |
| --- | --- | --- | --- |
| Stage 0 | User material and references | `brief/stage0_material_reading.md` | Stop for material-reading approval |
| Stage 1 | `brief/stage0_material_reading.md` plus `brief/stage0_material_reading_approval.json` | `concept/stage1_three_concepts.md`; after user choice, `brief/stage1_selected_concept.json` | Stop for concept choice |
| Stage 1.5 | `brief/stage1_selected_concept.json` | `brief/approved_design_plan.md` | Stop if any approved-plan field exists only in chat |
| Stage 2 | `brief/approved_design_plan.md` verified from disk | `production/stage2_cmyk_ai_prompt.md` and raw CMYK candidates | Stop before background removal or production writes |
| Stage 3 | `qa/approved_raw_cmyk_*/approval_record.json` and approved raw PNGs | production CMYK PNGs, manifest, CMYK QA, and `qa/stage3_cmyk_manual_approval.json` | Stop before white channel |
| Stage 4 | `qa/stage3_cmyk_manual_approval.json` and passed CMYK QA | white/raised channels, full QA, and delivery notes | Stop if white-channel meaning or factory assumptions are unresolved |

Never let the next stage read unapproved drafts, rejected candidates, temporary files, or chat-only corrections as design input.

## Stage 0/1: Material Reading And Concept Choice

Use when the user provides new material, a reference image, a rough idea, or asks for concept planning.

Required output order:

1. Create or use one project folder for this coin.
2. Write Material Reading Report to `brief/stage0_material_reading.md`.
3. Stop for the user's material-reading approval.
4. After approval, write `brief/stage0_material_reading_approval.json`.
5. Verify Stage 1 handoff.
6. Generate exactly three front/reverse concepts from the approved material reading.
7. Save them to `concept/stage1_three_concepts.md`.
8. Recommend one concept with the assumption behind the recommendation.
9. Stop for the user's concept choice.
10. After selection, write `brief/stage1_selected_concept.json`, then build `brief/approved_design_plan.md`.

Material Reading Report must separate:

- User-provided facts.
- Visible source observations.
- Design inferences.
- Safe assumptions and open questions.
- Core elements, supporting elements, candidate text, motifs, style, palette, and risks.
- 40 mm hierarchy/readability and UV color feasibility.

Rules:

- Do not generate images in Stage 0/1.
- Do not turn reference-image text into required text until the user confirms exact wording.
- Do not solve CMYK geometry, white-channel pixels, crop, alignment, or factory file details at concept stage.
- Do not use chat memory as the source for Stage 1 concepts. Read the approved Stage 0 files from disk.
- UV fine detail requires visual control. Judge detail density, contrast, stroke separation, 40 mm readability, and later white/raised-channel selectivity.
- For large black areas, require lower saturation, lifted shadows, separated midtones, and visible texture.

Each concept must include Chinese and English name, market positioning, front design, reverse design, CMYK color realization, physical metal border versus printed decorative border definition, high-level white/raised-channel direction, and risk mitigation.

## Stage 2: Direct CMYK Candidate Generation

Use after the user selects a concept, supplies a fixed design, or explicitly requests production.

Required sequence:

1. Create or use a project folder with `scripts/init_uv_coin_project.py`.
2. Save the selected design as `brief/approved_design_plan.md`.
3. Verify readiness:

```bash
python scripts/verify_stage_handoff.py <project-folder> --to-stage stage2
python scripts/verify_cmyk_ready.py <project-folder>
```

4. Write the exact AI prompt to `production/stage2_cmyk_ai_prompt.md`.
5. For `raised_white_build`, write the candidate-time object intent metadata to `production/white_relief_intent_manifest.json` before or during candidate review; this is not a white-channel PNG.
6. Record the current timestamp before built-in image generation.
7. Generate front/reverse raw CMYK candidate images as separate one-side requests.
8. Capture or stage the candidates outside `production/`.
9. Show the raw candidates to the user with the relief intent summary.
10. Stop at the CMYK Candidate Approval Gate.

Generation isolation for Stage 2:

- Each image generation request is independent.
- Use only the approved design plan and explicitly listed reference roles.
- Previous generated images are not references unless explicitly named in the current prompt as approved raw candidates or approved CMYK layers.
- Do not use, copy, continue, remix, or inherit rejected candidates, prior visual artifacts, prior palettes, prior layouts, or prior style accidents from this conversation.
- Front and reverse prompts are one-side requests; the opposite side is not a visual reference unless explicitly listed.

The Stage 2 prompt must state:

- Finished size and shape.
- Explicit unified canvas geometry: default `1024 x 1024 px` square canvas, centered circle at `x=512, y=512`, explicit `1000 px` printable circular artwork diameter, same canvas/center/diameter for front and reverse. If project metadata declares another fixed pixel size, use that same fixed size for all sides and scale the diameter proportionally to about 97.7%.
- True circle, orthographic, flat production artwork.
- CMYK print image only.
- PNG with transparent exterior.
- Include only printable artwork inside the coin's physical metal border.
- State literally: do not generate the commemorative coin's own metal border; generate only the pattern inside that metal border.
- Treat the output as an inner CMYK print-layer artwork crop, not a finished coin, medal, minted object, or mockup.
- Exclude the physical metal border itself: no coin rim, blank edge, thick outer metal ring, raised rim, bevel, thickness, edge highlight, outer gold band, shadow ring, cast shadow, lighting, display background, crop guide, trim line, watermark, white fringe, chroma-key residue, or color-field residue.
- The exterior outside the printable circular artwork must not contain an extra non-printing metal band, blank reserve, bevel, rim highlight, or shadow ring.
- Preserve flat printed decorative content inside the omitted metal border: decorative lines, bead rings, text rings, text bands, pattern bands, star rings, rays, inner frames, texture borders, laurel/wheat ornaments, orbit lines, circular motifs, and approved UV accents.
- Closed decorative rings are allowed when approved. A Greek-key ring may be complete and may be the outermost CMYK printed ornament, as long as it is flat ink artwork and not rendered as a separate metal rim, bevel, edge band, or substitute metal border.
- State that those decorative elements are flat CMYK print artwork, not metal border, raised rim, bevel, coin edge, or 3D frame.
- UV fine detail requires visual control: manage detail density, readable contrast, stroke separation, and 40 mm readability.
- For large black areas or dark backgrounds, request lower saturation, lifted shadows, retained texture, and separated midtones.
- High fidelity to the approved design plan and authorized reference roles.
- Generation independence: this image generation request is independent.
- Previous generated images are not references unless explicitly named as approved raw candidates or approved CMYK layers.
- Front and reverse prompts are one-side requests; the opposite side is not a visual reference unless explicitly listed.

Do not include physical metal border width, 1 mm reserve, 38 mm print diameter, factory tolerance, crop math, canvas math, or local alpha-mask logic in the AI prompt.
Candidate-time relief intent command example for raised-white projects:

```bash
python scripts/write_white_relief_intent_manifest.py <project-folder> --intent-source-stage stage2_cmyk_candidate --front-filled-raised-mass "<front complete raised objects>" --front-line-relief-texture "<front internal raised texture>" --front-black-non-relief "<front excluded background/noise>" --reverse-filled-raised-mass "<reverse complete raised objects/text>" --reverse-line-relief-texture "<reverse bevel/ornament texture>" --reverse-black-non-relief "<reverse excluded background/noise>"
```

Use semicolons inside any value to list multiple items. Update this manifest after candidate review if the user approves a different relief hierarchy than the initial plan.

When using built-in image generation, capture or stage generated candidate outputs with:

```bash
python scripts/capture_builtin_imagegen_outputs.py <project-folder> --after <timestamp> --prompt-contains "<project keyword>"
python scripts/capture_builtin_imagegen_outputs.py <project-folder> --after <timestamp> --prompt-contains "<project keyword>" --front-index <n> --reverse-index <m>
```

Stage selected raw candidates in the OS temporary candidate folder or `qa/pending_cmyk_user_review_*`. Never write unapproved candidates to `production/`.

### CMYK Candidate Approval Gate

This gate requires user approval before background removal. Generated CMYK images are raw design candidates first.

Required sequence:

1. Show the generated front/reverse CMYK candidate images and the `white_relief_intent_manifest.json` side summary to the user.
2. Ask whether the design image itself is approved.
3. If rejected, keep or move the candidate to rejected/pending traceability and regenerate from a corrected prompt; rejected candidates must not be used as references for later generation.
4. If approved, approve/copy it only into `qa/approved_raw_cmyk_*` as the approved raw candidate and keep/update `production/white_relief_intent_manifest.json` as approval metadata.
5. Then advance to Stage 3.

Do not approve a candidate into `production/`, do not run `capture_builtin_imagegen_outputs.py --approve-candidate`, do not remove the background, do not normalize, do not write `cmyk_source_manifest.json`, and do not run production QA until the user explicitly approves the raw CMYK candidate image.
If the user says the design itself is approved but the raw candidate contains unwanted generated circular line rings, ask for or infer only from explicit user wording a local-removal approval such as "图案通过，只裁掉最外一条线". Interpret ambiguous words such as "裁环" or "去外环" conservatively: confirm whether the user means only the outermost thin line or the whole decorative/border band. After thin-line approval, do not keep regenerating just to fight the border. In Stage 3, first complete true-circle normalization, then use `scripts/remove_uv_circular_line_rings.py --mode crop-edge-line` for an outermost line or `--mode repair` for internal unwanted lines. Use `scripts/remove_uv_circular_line_rings.py --mode crop-outer --confirm-destructive-outer-crop` only when the user explicitly approves deleting the outer decorative/border area or cropping by detected ring inner diameter. Use `scripts/remove_uv_outer_border_band.py` only for a broad unwanted band.

Approval command after explicit user confirmation:

```bash
python scripts/capture_builtin_imagegen_outputs.py <project-folder> --approve-candidate <candidate_manifest.json>
```

Reject command when the candidate is defective or the user rejects it:

```bash
python scripts/capture_builtin_imagegen_outputs.py <project-folder> --reject-candidate <candidate_manifest.json>
```

## Stage 3: CMYK Production Lock And Print Approval

Use only after the raw CMYK candidate has explicit user approval and exists under `qa/approved_raw_cmyk_*`.

Verify the approved raw handoff first:

```bash
python scripts/verify_stage_handoff.py <project-folder> --to-stage stage3
```

Required sequence:

1. Remove only edge-connected preview/background pixels:

```bash
python scripts/remove_uv_print_background.py <project-folder>/qa/approved_raw_cmyk_<timestamp>/front_CMYK_Color_Print_Layer.approved-raw.png <project-folder>/qa/approved_raw_cmyk_<timestamp>/front_CMYK_Color_Print_Layer.background-removed.png --report <project-folder>/qa/approved_raw_cmyk_<timestamp>/front_background_removal_report.json
python scripts/remove_uv_print_background.py <project-folder>/qa/approved_raw_cmyk_<timestamp>/reverse_CMYK_Color_Print_Layer.approved-raw.png <project-folder>/qa/approved_raw_cmyk_<timestamp>/reverse_CMYK_Color_Print_Layer.background-removed.png --report <project-folder>/qa/approved_raw_cmyk_<timestamp>/reverse_background_removal_report.json
```

2. Normalize to true circular artwork without adding an extra transparent reserve.
Use pixel-level circle fitting plus full-radius ray-stretch as the standard path:

- First use `--trim-fit-mode circle-fit` so the trim center/radius comes from alpha boundary pixels, not only the alpha bbox extremes.
- Use `--edge-fit-mode ray-stretch` for normal production when some angles do not reach the target circle; this is also the script default. For each deficient angular ray, the whole radius is proportionally stretched to the target circle; angular rays that already reach the circle remain unscaled.
- Keep `--bleed-scale 1.0` unless the user explicitly approves whole-image scale. Do not use scale/crop to hide deficient edges when important border artwork would be cut.
- Set a guard such as `--ray-stretch-max-pixels 16`; if the gap exceeds the guard, reject the source and regenerate or rebuild the outer ring.
- Write a `--roundness-report` for each side and require `final_circle_alpha_mismatch_pixels: 0` before print approval.
- Use `--edge-fit-mode none` only when the source already reaches the circle cleanly. Use `--edge-fit-mode global-affine` only as an explicit exception when the source is visibly elliptical and the user accepts whole-image x/y deformation. Do not use edge-only stretching, radial-warp, edge-bleed, edge extension, or border repair as a standard production fix.
- If no explicit ring-crop request exists, the normalized files may be written directly to `production/`. If explicit ring crop is requested, write normalized files under `qa/approved_raw_cmyk_<timestamp>/` as working files first, then run crop-outer before final `production/` output.

```bash
python scripts/normalize_uv_circle_png.py <project-folder>/qa/approved_raw_cmyk_<timestamp>/front_CMYK_Color_Print_Layer.background-removed.png <project-folder>/qa/approved_raw_cmyk_<timestamp>/front_CMYK_Color_Print_Layer.normalized.png --size 1244 --trim-to-artwork-edge --trim-fit-mode circle-fit --edge-fit-mode ray-stretch --ray-stretch-max-pixels 16 --bleed-scale 1.0 --roundness-report <project-folder>/qa/approved_raw_cmyk_<timestamp>/front_roundness_report.json
python scripts/normalize_uv_circle_png.py <project-folder>/qa/approved_raw_cmyk_<timestamp>/reverse_CMYK_Color_Print_Layer.background-removed.png <project-folder>/qa/approved_raw_cmyk_<timestamp>/reverse_CMYK_Color_Print_Layer.normalized.png --size 1244 --trim-to-artwork-edge --trim-fit-mode circle-fit --edge-fit-mode ray-stretch --ray-stretch-max-pixels 16 --bleed-scale 1.0 --roundness-report <project-folder>/qa/approved_raw_cmyk_<timestamp>/reverse_roundness_report.json
```

3. Explicit ring-cleanup approval gate.

Explicit ring-cleanup approval gate: use this step only when the user clearly asks for line/ring cleanup. If there is no explicit ring-cleanup request, skip ring cleanup. Do not infer cleanup approval from a generic candidate approval such as "通过". If the user says "裁环", "去外环", or similar ambiguous wording, ask whether they mean only the outermost thin line or the whole decorative/border band.

For a thin outermost line request such as "只裁掉最外一条线", preserve approved printed decorative rings, bead rings, text bands, wheat rings, star rings, leaf ornaments, and intentional edge artwork. First complete true-circle normalization, then clear only a small outer alpha band:

```bash
python scripts/remove_uv_circular_line_rings.py <project-folder>/qa/approved_raw_cmyk_<timestamp>/front_CMYK_Color_Print_Layer.normalized.png <project-folder>/qa/approved_raw_cmyk_<timestamp>/front_outermost_line_cropped.png --mode crop-edge-line --edge-line-crop-px 8 --mask-output <project-folder>/qa/approved_raw_cmyk_<timestamp>/front_outermost_line_crop_mask.png --proof-output <project-folder>/qa/approved_raw_cmyk_<timestamp>/front_outermost_line_crop_checker_proof.png --report <project-folder>/qa/approved_raw_cmyk_<timestamp>/front_outermost_line_crop_report.json
python scripts/normalize_uv_circle_png.py <project-folder>/qa/approved_raw_cmyk_<timestamp>/front_outermost_line_cropped.png <project-folder>/production/front_CMYK_Color_Print_Layer.png --size 1244 --trim-to-artwork-edge --trim-fit-mode circle-fit --edge-fit-mode ray-stretch --ray-stretch-max-pixels 16 --bleed-scale 1.0 --roundness-report <project-folder>/qa/approved_raw_cmyk_<timestamp>/front_final_roundness_report.json
```

Use `--edge-line-crop-px` only for a narrow line. If the required value would exceed the script's safe-width guard, stop and ask whether the user intends destructive band removal instead. For internal unwanted rings, use pixel repair:

```bash
python scripts/remove_uv_circular_line_rings.py <project-folder>/qa/approved_raw_cmyk_<timestamp>/front_CMYK_Color_Print_Layer.normalized.png <project-folder>/qa/approved_raw_cmyk_<timestamp>/front_internal_line_repaired.png --mode repair --auto-outer-ring-count 1 --auto-selection outermost --auto-ring-width-px 5 --mask-output <project-folder>/qa/approved_raw_cmyk_<timestamp>/front_line_repair_mask.png --proof-output <project-folder>/qa/approved_raw_cmyk_<timestamp>/front_line_repair_checker_proof.png --report <project-folder>/qa/approved_raw_cmyk_<timestamp>/front_line_repair_report.json
```

Use destructive ring-inner-diameter crop only when the user explicitly approves deleting the outer decorative/border area or cropping by detected ring inner diameter. It must include the confirmation flag:

```bash
python scripts/remove_uv_circular_line_rings.py <project-folder>/qa/approved_raw_cmyk_<timestamp>/front_CMYK_Color_Print_Layer.normalized.png <project-folder>/production/front_CMYK_Color_Print_Layer.png --mode crop-outer --confirm-destructive-outer-crop --auto-outer-ring-count 1 --auto-selection outermost --auto-ring-width-px 5 --crop-style bounds --crop-output-size 1244 --mask-output <project-folder>/qa/approved_raw_cmyk_<timestamp>/front_inner_diameter_crop_mask.png --proof-output <project-folder>/qa/approved_raw_cmyk_<timestamp>/front_inner_diameter_crop_checker_proof.png --report <project-folder>/qa/approved_raw_cmyk_<timestamp>/front_inner_diameter_crop_report.json
```

For maximum control, replace auto detection with explicit rings such as `--ring 0.965 5`. In destructive crop mode, the crop boundary is the inner diameter of the innermost selected unwanted line ring; everything outside that inner diameter is cut away. Never use this mode for "just the outermost line" cleanup. Do not crop approved printed decorative rings, text bands, wheat rings, star rings, leaf ornaments, or intentional edge artwork. Use `remove_uv_outer_border_band.py` only when the unwanted border is a broad band, not a thin line ring.

After any cleanup, write proof/report evidence. For `crop-edge-line`, verify `method: outermost_edge_line_alpha_crop`, `alpha_edge_line_crop_used: true`, and `destructive_inner_diameter_crop_used: false`. For destructive crop, verify `destructive_outer_crop_confirmed: true`, `final_alpha_bbox_touches_canvas: true`, `partial_alpha_pixel_count: 0`, and that only the explicitly approved band was removed. Then run final hard-circle calibration if QA reports any centered-circle alpha mismatch. If there is no explicit ring-cleanup request, skip ring cleanup and copy or write the normalized files to `production/front_CMYK_Color_Print_Layer.png` and `production/reverse_CMYK_Color_Print_Layer.png` before continuing.

4. Record source and output provenance:

```bash
python scripts/write_cmyk_ai_manifest.py <project-folder> --design-plan-file <project-folder>/brief/approved_design_plan.md --front-output <project-folder>/production/front_CMYK_Color_Print_Layer.png --reverse-output <project-folder>/production/reverse_CMYK_Color_Print_Layer.png --prompt-file <project-folder>/production/stage2_cmyk_ai_prompt.md
```

Refresh the relief intent manifest with final CMYK canvas metadata:

```bash
python scripts/write_white_relief_intent_manifest.py <project-folder> --intent-source-stage stage3_cmyk_production
```

5. Run CMYK QA:

```bash
python scripts/qa_uv_layers.py <project-folder> --stage cmyk --strict-png
```

6. Manually confirm before asking for print approval:

- The image is a true round, front-facing, flat print image.
- The exterior is transparent.
- The physical metal border is absent from the CMYK layer.
- Flat printed decorative lines, text rings, star rings, pattern rings, and ornaments inside the metal border remain in the CMYK layer.
- Text and core motifs match the approved design plan.
- QA passed with `--stage cmyk --strict-png`.

Transparent PNGs may appear on black, white, or checkerboard backgrounds depending on the viewer. Do not judge transparency from chat display alone. Inspect alpha and use proof images when useful.

If a dark or pale rim appears after normalization, diagnose before changing artwork: transparent viewer background, hidden RGB exposed by hard alpha, intentional dark printed artwork, or true residue. Prefer pixel-level circle-fit plus full-radius ray-stretch. If ray-stretch would exceed the max-gap guard or visibly damages the border, compare against the source candidate and regenerate Stage 2 or rebuild the outer ring instead of using whole-image enlargement/crop, global-affine, edge-only stretch, local radial warp, edge bleed, or invented rim repair.

Do not proceed to white channel until CMYK QA passes and manual review confirms the CMYK layers match the approved design plan.

## Stage 4: White / Raised Channel And Factory Handoff

Use after CMYK production layers are approved.

First verify the approved CMYK handoff and confirm the declared `white_channel_mode` in `brief/project_meta.json` and `delivery/white_channel_strategy.md`.

```bash
python scripts/verify_stage_handoff.py <project-folder> --to-stage stage4
```

### Binary Channel Format

The final `*_White_Raised_Relief_Channel.png` files are pure binary black/white PNGs:

- White (`255`) means print/apply the declared white-channel mode.
- Black (`0`) means no white/raised ink.
- Do not use gray, gradients, colored marks, transparency, shadows, preview backgrounds, or height-map shading unless the factory explicitly asks for a different file type.

### `flat_white_support`

Use this only when white means flat opacity/brightness underbase. It may be generated from approved CMYK brightness/color support:

```bash
python scripts/generate_white_relief_channel.py <project-folder>/production/front_CMYK_Color_Print_Layer.png <project-folder>/production/front_White_Raised_Relief_Channel.png --white-channel-mode flat_white_support
python scripts/generate_white_relief_channel.py <project-folder>/production/reverse_CMYK_Color_Print_Layer.png <project-folder>/production/reverse_White_Raised_Relief_Channel.png --white-channel-mode flat_white_support
```

### `raised_white_build`

Use this when white means raised/built-up ink relief. In this mode, white pixels mean 根据图片里那些突起的纹路和应整体凸起的区域进行白墨堆叠. Do not generate raised relief from brightness alone.

Intent-first white relief gate:

For `raised_white_build`, read `production/white_relief_intent_manifest.json` before mask generation, then create a Gemini same-canvas semantic mask from the approved CMYK layer and the approved object intent by default. Do not use blind local CMYK edge/texture extraction as a production mask. Use local redraw only when Gemini is unavailable, rejected, blocked, or explicitly requested.

Default Gemini raised-white path:

Gemini same-canvas semantic mask generation is the default raised-white method.

Before making a raised channel, read or backfill `production/white_relief_intent_manifest.json` and show its relief intention map:

- `filled raised mass`: subject/object regions that should rise as controlled filled white areas, such as central subject masses, typography, flames, hands, cup body, bread body, plate/cup rims, dots, feathers, leaves, and approved outer ornaments.
- `line relief texture`: feather ridges, hair strand groups, beard/hair groups, hand contour accents, cup ridges, bread scoring, tablecloth border ornament, architectural grooves, typography bevels, and approved engraved detail.
- `black/non-relief`: flat dark background, broad glow, light beams, random grain, smoke, wall/tabletop flats, tiny facial noise, diffuse shadows, accidental outer white circular lines, and visible non-relief edges.

Gemini generation and cleanup direction:

- Preserve the approved CMYK canvas size, alpha clipping, center, circular artwork size, scale, rotation, crop, and text positions.
- Generate from manifest-approved semantic regions plus source-pixel constraints, not global edges or global threshold widening.
- Use strong color/brightness seeds plus weaker same-color support for typography so shaded serif/bevel strokes are included.
- Use bounded ROIs around subjects/objects, then include source color families that belong to raised mass.
- Add local contrast/ridge texture only inside approved subject/object regions.
- Remove high-occupancy radial guide lines while preserving intended text, dots, ornaments, and approved inner decorative rims.
- Do not output gray, color, overlays, gradients, height maps, or redesigned artwork.

Write QA drafts first: binary draft mask, red overlay proof, selection debug layers, optional added/removed comparison when iterating, and JSON report with source path, output path, size, unique values, white coverage, and same-canvas result. Show the mask and overlay proof to the user before production copy.

After the user approves the Gemini draft, prepare the production channel:

```bash
python scripts/prepare_ai_relief_linework_channel.py <approved-gemini-semantic-mask.png> <project-folder>/production/front_CMYK_Color_Print_Layer.png <project-folder>/production/front_White_Raised_Relief_Channel.png --threshold 132 --exclude-outer-radius-ratio 1.0 --overlay-proof <project-folder>/qa/<draft>/front_overlay_proof.png --report <project-folder>/qa/<draft>/front_white_prepare_report.json
```

If a narrow unwanted outer white circular line remains, remove only that radial band and preserve the approved inner ornament relief:

```bash
python scripts/prepare_ai_relief_linework_channel.py <approved-gemini-semantic-mask.png> <project-folder>/production/front_CMYK_Color_Print_Layer.png <project-folder>/production/front_White_Raised_Relief_Channel.png --threshold 132 --exclude-outer-radius-ratio 1.0 --remove-outer-line-band 616.5,622.5 --removed-line-proof <project-folder>/qa/<draft>/front_outer_line_removed_proof.png --overlay-proof <project-folder>/qa/<draft>/front_overlay_proof.png --report <project-folder>/qa/<draft>/front_white_prepare_report.json
```

The `--remove-outer-line-band` values are centered pixel radii on the final CMYK canvas. Measure or infer the narrow unwanted white line band first; do not use this option to remove approved printed decorative rings, leaves, scrollwork, text bands, or other intended relief.

Local diagnostics only:

Blind global extraction outputs from `scripts/suggest_relief_contours_from_cmyk.py` and `scripts/generate_white_relief_channel.py` are diagnostics only: use them only to inspect texture density, compare coverage risk, or guide manual semantic redraw. They are not factory channels by themselves.

Do not write blind extraction diagnostics directly into `production/`. Only a user-approved Gemini semantic mask, or approved local fallback mask, prepared through alignment/cleanup can move toward approval and final copy.
Manual white-channel review must confirm:

- White means print/apply the declared channel; black means none.
- No gray, color, gradients, transparency, shadows, metal texture, trim edge, or background noise.
- Same canvas, circle center, scale, rotation, and text positions as matching CMYK.
- Only approved CMYK elements are selected; no new design elements are added.
- For `flat_white_support`, required opacity/brightness areas are supported without excessive full-surface fill.
- For `raised_white_build`, raised areas are intentional image-based protruding regions for 白墨堆叠: first object/person contour, then decide filled raised mass versus inner line texture, plus approved background texture and printed outer decorative border/ring detail when requested. Do not outline visible edges that should remain non-relief, and do not use broad brightness, flat color, or accidental fill.
- Text, main numerals, central symbols, rays, large stars, ornament outlines, functional highlights, and required color support are prioritized only when they match the declared mode.
- Full dark backgrounds, tiny dust texture, chroma-key residue, accidental outer rims, and non-design noise are excluded unless explicitly approved. Approved star fields, background engraving, and printed outer ornament may be raised when they contain visible raised/protruding texture lines.

Run full QA only after the white/raised drafts are approved and copied to `production/`:

```bash
python scripts/qa_uv_layers.py <project-folder> --stage full --strict-png
```

Prepare bilingual delivery notes using `references/factory_delivery.md`. Do not call the package final when file format, color profile/RIP conversion, resolution, factory tolerance, rights risk, text spelling, layer alignment, or white-channel meaning is unknown.

## Series Conversion From Folder

Use this path when the user gives a finished product folder and asks for a series version, year/month version, anniversary version, membership version, `1 YEAR`, `2 YEAR`, or similar ordinary-to-series work. The ordinary version is read-only.

First inspect the source:

```bash
python scripts/inspect_series_source.py <project-folder>
```

If the folder is standard, use `brief/project_meta.json`, `brief/approved_design_plan.md`, and approved files in `production/`. If it is not standard, list candidate PNGs and ask the user to confirm front/reverse mapping before production work.

Then read `references/series_conversion.md` and propose two or three variable-zone options. A variable zone is acceptable only when it can hold the variant text without covering the main symbol, existing required text, printed decorative border, key ornament, or 40 mm readability hierarchy.

After the user confirms one variable zone, render variants with local overlay:

```bash
python scripts/render_series_variant.py <project-folder> --variant "1 YEAR" --side reverse --bbox-pct 0.34,0.66,0.66,0.74
python scripts/render_series_variant.py <project-folder> --variant "2 YEAR" --side reverse --bbox-pct 0.34,0.66,0.66,0.74
```

Validate each variant:

```bash
python scripts/validate_series_variants.py <project-folder> <project-folder>/series/1-year <project-folder>/series/2-year
python scripts/qa_uv_layers.py <project-folder>/series/1-year --stage full --strict-png
python scripts/qa_uv_layers.py <project-folder>/series/2-year --stage full --strict-png
```

Do not redraw the complete coin for routine text variants. CMYK only changes inside the variable zone. If a white channel exists, synchronize only the variable text region. If no suitable zone exists, stop and recommend creating a lightly adjusted series master before variants.













