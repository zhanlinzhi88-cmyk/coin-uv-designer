# Fast Workflow

This is the canonical production path. The workflow creates CMYK print artwork directly from the approved design plan.

## Stage 0: Material Reading

When the user provides source material, first extract usable design information instead of generating images.

Output:
- User-provided facts.
- Visible source observations.
- Design inferences.
- Assumptions and open questions.
- Core elements, supporting elements, candidate text, motifs, style, palette, and risks.
- 40 mm viewing hierarchy and UV color feasibility.

Modern UV can reproduce fine CMYK detail. Feasibility judgment is about hierarchy, contrast, text size, color risk, and white/raised-channel selectivity, not a blanket rejection of detail.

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

After the user selects a concept, save the selected design as `brief/approved_design_plan.md`, then generate CMYK production artwork directly.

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
- High fidelity to the approved design plan and authorized reference roles.

Do not include physical metal border width, 1 mm reserve, 38 mm print diameter, factory tolerance, or local crop math in the AI prompt. For normal 40 mm round coins, enforce this geometry after generation:

- The generated artwork represents only the print content inside the physical metal border.
- Remove the background, then crop the transparent PNG canvas to the actual circular artwork edge.
- The circular artwork should touch the square canvas bounds; there should be no extra transparent reserve around the print artwork.
- Use `normalize_uv_circle_png.py --trim-to-artwork-edge --edge-fit-mode radial-warp` for this final geometry lock.

If the AI output uses a flat color background for later removal, remove that background locally and verify that no chroma-key/color-field residue remains at the edge. Geometry locking may enforce exact square crop, radial circle normalization, center, and hard alpha only after the artwork is already full-bleed to the printed artwork edge.

When using built-in image generation:

```bash
python scripts/capture_builtin_imagegen_outputs.py <project-folder> --after <timestamp> --prompt-contains "<project keyword>"
python scripts/capture_builtin_imagegen_outputs.py <project-folder> --after <timestamp> --prompt-contains "<project keyword>" --front-index <n> --reverse-index <m>
```

Inspect the candidate pair. If it has the wrong composition, wrong alpha, baked checkerboard, white square, visible physical rim, missing background, deleted printed decorative border, color-field residue, or other defect, reject it:

```bash
python scripts/capture_builtin_imagegen_outputs.py <project-folder> --reject-candidate <candidate_manifest.json>
```

Only after user confirmation, approve it into `production/`:

```bash
python scripts/capture_builtin_imagegen_outputs.py <project-folder> --approve-candidate <candidate_manifest.json>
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

Create same-size black templates from approved CMYK masters:

```bash
python scripts/make_white_channel_template.py <project>/production/front_CMYK_Color_Print_Layer.png <project>/production/front_White_Raised_Relief_Channel.png
python scripts/make_white_channel_template.py <project>/production/reverse_CMYK_Color_Print_Layer.png <project>/production/reverse_White_Raised_Relief_Channel.png
```

Then create binary white-channel art using the approved strategy:

- White means print/apply the declared channel.
- Black means none.
- No gray, color, gradients, transparency, shadows, metal texture, trim edge, or background noise.
- Use the exact same canvas, circle center, scale, rotation, and text positions as the matching CMYK master.
- Select only approved CMYK elements; do not add new design elements.

Run full QA:

```bash
python scripts/qa_uv_layers.py <project-folder> --stage full --strict-png
```

Prepare bilingual delivery notes using `references/factory_delivery.md`. Do not call the package final when file format, color profile/RIP conversion, resolution, factory tolerance, rights risk, text spelling, layer alignment, or white-channel meaning is unknown.
