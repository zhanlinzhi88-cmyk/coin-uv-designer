# Fast Workflow

This is the canonical production path. The workflow creates CMYK print artwork directly from the approved design plan.

## Mandatory Stage Reference Map

After `SKILL.md` loads, this file is mandatory for every design, production, QA, package, and handoff request. Determine the stage first, then read the matching references before acting:

| Stage | User situation | Required references and scripts |
| --- | --- | --- |
| Stage 0/1 | New material, reference image, rough idea, concept planning, or feasibility | `references/prompt_templates.md` for material reading and concept proposal templates; `references/uv_color_risk_table.md` when judging UV color feasibility |
| Stage 2/3 | Selected concept, CMYK prompt, print PNG generation, raw candidate approval, background removal, normalization, print QA, or CMYK approval | `references/prompt_templates.md` for the direct CMYK template; `references/manufacturability_checklist.md`; relevant script help for `scripts/remove_uv_print_background.py`, `scripts/normalize_uv_circle_png.py`, `scripts/write_cmyk_ai_manifest.py`, and `scripts/qa_uv_layers.py` |
| Stage 4 | White/raised channel, final four-layer QA, factory package, or bilingual handoff | `references/factory_delivery.md`; `references/manufacturability_checklist.md`; relevant script help for `scripts/generate_white_relief_channel.py`, `scripts/make_white_channel_template.py`, and `scripts/qa_uv_layers.py` |
| Series Conversion From Folder | User provides a local product folder and asks for a series version, year/month variants, anniversary variants, `1 YEAR`, `2 YEAR`, or similar ordinary-to-series work | `references/series_conversion.md`; `references/project_structure.md`; relevant script help for `scripts/inspect_series_source.py`, `scripts/render_series_variant.py`, `scripts/validate_series_variants.py`, and `scripts/qa_uv_layers.py` |

If any required reference file or script is missing, stop and report the missing path. Do not continue from memory or only from `SKILL.md`.

## Stage 0: Material Reading

When the user provides source material, first extract usable design information instead of generating images.

Output:
- User-provided facts.
- Visible source observations.
- Design inferences.
- Assumptions and open questions.
- Core elements, supporting elements, candidate text, motifs, style, palette, and risks.
- 40 mm viewing hierarchy and UV color feasibility.

UV fine detail requires visual control. Feasibility judgment is about hierarchy, contrast, text size, detail density, color risk, 40 mm readability, and white/raised-channel selectivity, not a blanket rejection of all detail or a claim that unlimited micro-detail will print clearly. For dark concepts, large black areas need lower saturation, lifted shadows, separated midtones, and visible texture so the print does not become a single heavy black mass.

## Stage 1: Three Concepts

Provide exactly three front/reverse concepts. Each concept must include:

- Chinese and English name.
- Market positioning and sales appeal.
- Front design.
- Reverse design.
- CMYK color realization.
- Physical metal border versus printed decorative border definition.
- High-level white/raised-channel direction.
- Risk and mitigation.

Stop for the user's concept choice. Do not generate images in Stage 1.

## Stage 2: Direct CMYK Print Prompt And Generation

After the user selects a concept, save the selected design as `brief/approved_design_plan.md`, then generate raw CMYK candidate artwork directly from that approved plan.

Before writing the AI prompt, verify the approved local source:

```bash
python scripts/verify_cmyk_ready.py <project-folder>
```

The CMYK prompt must state:

- Finished size and shape.
- True circle, orthographic, flat production artwork.
- CMYK print image only.
- PNG with transparent exterior.
- Include only the printable artwork that belongs inside the coin's physical metal border.
- Do not include the physical metal border itself: no coin rim, coin blank edge, thick outer metal ring, raised rim, bevel, thickness, cast shadow, lighting, display background, crop guide, trim line, watermark, white fringe, chroma-key residue, or color-field residue.
- Preserve flat printed decorative content inside the omitted metal border: decorative lines, bead rings, text rings, text bands, pattern bands, star rings, rays, inner frames, texture borders, laurel/wheat ornaments, orbit lines, circular motifs, and approved UV accents.
- State that these decorative elements are flat CMYK print artwork, not metal border, raised rim, bevel, coin edge, or 3D frame.
- UV fine detail requires visual control: manage detail density, keep readable contrast, and protect 40 mm readability rather than packing the surface with micro-lines.
- For large black areas or dark backgrounds, request lower saturation, lifted shadows, retained texture, and separated midtones; do not ask for crushed solid black fields.
- High fidelity to the approved design plan and authorized reference roles.

Do not include physical metal border width, 1 mm reserve, 38 mm print diameter, factory tolerance, or local crop math in the AI prompt. For normal 40 mm round coins, enforce this geometry only after the raw CMYK candidate is approved:

- The generated artwork represents only the print content inside the physical metal border.
- Remove edge-connected preview background with `remove_uv_print_background.py`, then crop the transparent PNG canvas to the actual circular artwork edge.
- The circular artwork should touch the square canvas bounds; there should be no extra transparent reserve around the print artwork.
- Use `normalize_uv_circle_png.py --trim-to-artwork-edge --edge-fit-mode radial-warp` for this final geometry lock.

### CMYK Candidate Approval Gate

Before background removal or any production-file write, stop for user approval before background removal. Generated CMYK images are raw design candidates first.

Required sequence:

1. Generate front/reverse CMYK candidate images.
2. Capture or stage the raw candidates outside `production/`.
3. Show the raw candidate images to the user and ask whether the design image itself is approved.
4. If the user rejects the candidate, keep or move it to a rejected/pending record and regenerate from a corrected prompt.
5. If the user explicitly approves the candidate, approve/copy it only into `qa/approved_raw_cmyk_*` as the approved raw candidate.
6. From the approved raw candidate, remove background, crop to the actual circular artwork edge, normalize the circle, write final transparent PNG files into `production/`, write the manifest, and run CMYK QA.

Do not approve a candidate into `production/`, do not run `capture_builtin_imagegen_outputs.py --approve-candidate`, do not remove background, do not normalize, do not write `cmyk_source_manifest.json`, and do not run production QA until the user has explicitly approved the raw CMYK candidate image. After approval, `--approve-candidate` stores the approved raw candidate under `qa/approved_raw_cmyk_*`, not `production/`.

Use this listing/candidate capture step first:

```bash
python scripts/capture_builtin_imagegen_outputs.py <project-folder> --after <timestamp> --prompt-contains "<project keyword>"
```

Then show the selected raw candidate image pair to the user. Use approval only after the user says it passes; this records the approved raw candidate in `qa/approved_raw_cmyk_*`:

```bash
python scripts/capture_builtin_imagegen_outputs.py <project-folder> --approve-candidate <candidate_manifest.json>
```

If the AI output uses a transparent exterior, white exterior, black exterior, checkerboard preview, or flat color background, inspect alpha first. For an opaque preview background, remove only edge-connected exterior background locally with `remove_uv_print_background.py` and verify that no chroma-key/color-field residue remains at the edge. Geometry locking may enforce exact square crop, radial circle normalization, center, and hard alpha only after the artwork is already full-bleed to the printed artwork edge.

If a dark or pale rim appears after normalization, diagnose before changing the artwork:

- Check alpha first. Transparent exterior can preview as black, white, or checkerboard without being print content.
- If edge pixels are opaque and dark because hidden RGB was exposed, rerun normalization with `--edge-fit-mode radial-warp`; do not approve raw hard-alpha filling.
- If radial-warp makes the design visibly distorted, compare against the source candidate. Prefer the least disruptive full radial normalization that keeps the result acceptable; do not make outer-band correction the default if it introduces local warping.
- If neither normalization mode is visually acceptable, regenerate Stage 2 with a stricter prompt for a true round, full-bleed flat production disk. Do not solve a bad source by inventing a new decorative rim.

When using built-in image generation:

```bash
python scripts/capture_builtin_imagegen_outputs.py <project-folder> --after <timestamp> --prompt-contains "<project keyword>"
python scripts/capture_builtin_imagegen_outputs.py <project-folder> --after <timestamp> --prompt-contains "<project keyword>" --front-index <n> --reverse-index <m>
```

Inspect the candidate pair and show it to the user before background removal. If it has the wrong composition, wrong alpha, baked checkerboard, white square, visible physical rim, missing background, deleted printed decorative border, color-field residue, or other defect, reject it:

```bash
python scripts/capture_builtin_imagegen_outputs.py <project-folder> --reject-candidate <candidate_manifest.json>
```

Only after explicit user confirmation, approve it into approved raw QA staging:

```bash
python scripts/capture_builtin_imagegen_outputs.py <project-folder> --approve-candidate <candidate_manifest.json>
```

Then postprocess the approved raw candidate pair into production files:

```bash
python scripts/remove_uv_print_background.py <project-folder>/qa/approved_raw_cmyk_<timestamp>/front_CMYK_Color_Print_Layer.approved-raw.png <project-folder>/qa/approved_raw_cmyk_<timestamp>/front_CMYK_Color_Print_Layer.background-removed.png --report <project-folder>/qa/approved_raw_cmyk_<timestamp>/front_background_removal_report.json
python scripts/remove_uv_print_background.py <project-folder>/qa/approved_raw_cmyk_<timestamp>/reverse_CMYK_Color_Print_Layer.approved-raw.png <project-folder>/qa/approved_raw_cmyk_<timestamp>/reverse_CMYK_Color_Print_Layer.background-removed.png --report <project-folder>/qa/approved_raw_cmyk_<timestamp>/reverse_background_removal_report.json
python scripts/normalize_uv_circle_png.py <project-folder>/qa/approved_raw_cmyk_<timestamp>/front_CMYK_Color_Print_Layer.background-removed.png <project-folder>/production/front_CMYK_Color_Print_Layer.png --trim-to-artwork-edge --edge-fit-mode radial-warp
python scripts/normalize_uv_circle_png.py <project-folder>/qa/approved_raw_cmyk_<timestamp>/reverse_CMYK_Color_Print_Layer.background-removed.png <project-folder>/production/reverse_CMYK_Color_Print_Layer.png --trim-to-artwork-edge --edge-fit-mode radial-warp
```

Save the prompt as `production/stage2_cmyk_ai_prompt.md`. Record source and output provenance:

```bash
python scripts/write_cmyk_ai_manifest.py <project> --design-plan-file <project>/brief/approved_design_plan.md --front-output <project>/production/front_CMYK_Color_Print_Layer.png --reverse-output <project>/production/reverse_CMYK_Color_Print_Layer.png --prompt-file <project>/production/stage2_cmyk_ai_prompt.md
```

Run CMYK QA:

```bash
python scripts/qa_uv_layers.py <project-folder> --stage cmyk --strict-png
```

Do not proceed to white channel until CMYK QA passes and manual review confirms the CMYK layers match the approved design plan.

## Stage 3: CMYK Print Approval

Before asking the user to approve the print files, confirm:

- The image is a true round, front-facing, flat print image.
- The exterior is transparent.
- The physical metal border is absent from the CMYK layer.
- Flat printed decorative lines, text rings, star rings, pattern rings, and ornaments inside the metal border remain in the CMYK layer.
- Text and core motifs match the approved design plan.
- QA passed with `--stage cmyk --strict-png`.

## Stage 4: White / Raised Channel And Factory Handoff

Create same-size white/relief channels from approved CMYK masters. Use automatic extraction for a first production draft:

```bash
python scripts/generate_white_relief_channel.py <project>/production/front_CMYK_Color_Print_Layer.png <project>/production/front_White_Raised_Relief_Channel.png --white-channel-mode flat_white_support
python scripts/generate_white_relief_channel.py <project>/production/reverse_CMYK_Color_Print_Layer.png <project>/production/reverse_White_Raised_Relief_Channel.png --white-channel-mode flat_white_support
```

Use `--white-channel-mode raised_white_build` only when the declared mode is raised/built-up ink. Use `make_white_channel_template.py` only when a blank manual channel is needed.

Then manually review the binary white-channel art against the approved strategy:

- White means print/apply the declared channel.
- Black means none.
- No gray, color, gradients, transparency, shadows, metal texture, trim edge, or background noise.
- Use the exact same canvas, circle center, scale, rotation, and text positions as the matching CMYK master.
- Select only approved CMYK elements; do not add new design elements.
- Keep text, main numerals, central symbols, rays, large stars, ornament outlines, and functional highlights.
- Avoid turning full dark backgrounds, tiny dust texture, dense star fields, chroma-key residue, or accidental outer rims into white/raised ink.

Run full QA:

```bash
python scripts/qa_uv_layers.py <project-folder> --stage full --strict-png
```

Prepare bilingual delivery notes using `references/factory_delivery.md`. Do not call the package final when file format, color profile/RIP conversion, resolution, factory tolerance, rights risk, text spelling, layer alignment, or white-channel meaning is unknown.

## Series Conversion From Folder

Use this path when the user gives a finished product folder and asks to turn the ordinary version into a series version. The ordinary version is the source master and must remain read-only.

First inspect the source:

```bash
python scripts/inspect_series_source.py <project-folder>
```

If the folder is standard, use `brief/project_meta.json`, `brief/approved_design_plan.md`, and the approved files in `production/`. If it is not standard, list candidate PNG files and ask the user to confirm front/reverse mapping before production work.

Then read `references/series_conversion.md` and propose two or three variable-zone options. A variable zone is acceptable only when it can hold the year/month text without covering the main symbol, existing required text, printed decorative border, key ornament, or 40 mm readability hierarchy.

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

Do not redraw the complete coin for routine text variants. CMYK only changes inside the approved variable zone. If a white/raised channel exists, synchronize only the variable text region in that channel. If no suitable zone exists, stop and recommend creating a lightly adjusted series master before generating variants.
