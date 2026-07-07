# Project Structure

Product project folders are local working folders, not part of the plugin repository.

```text
project/
  reference/    source files and user-provided references
  brief/        project metadata, material reading, approved design plan
  concept/      concept notes and selected-plan records
  production/   approved production layers and required production metadata
  qa/           QA reports, capture records, transparency proofs, draft masks
  delivery/     factory notes and handoff package
  series/       ordinary-version-derived variants
```

## Required Source Files

Direct-CMYK projects use:

```text
brief/project_meta.json
brief/brief.md
brief/stage0_material_reading.md
brief/stage0_material_reading_approval.json
concept/stage1_three_concepts.md
brief/stage1_selected_concept.json
brief/approved_design_plan.md
production/stage2_cmyk_ai_prompt.md
production/cmyk_source_manifest.json
production/white_relief_intent_manifest.json   # raised_white_build metadata only, not a PNG channel
```

`production/white_relief_intent_manifest.json` is required for `raised_white_build` projects. It is optional for `flat_white_support` projects.

## Approved Stage Handoff Files

The workflow is restartable from approved files on disk:

- Stage 1 concepts read `brief/stage0_material_reading.md` plus `brief/stage0_material_reading_approval.json`.
- Stage 2 CMYK candidates read `brief/stage1_selected_concept.json` and `brief/approved_design_plan.md`.
- Stage 3 production reads `qa/approved_raw_cmyk_*/approval_record.json` plus approved raw PNGs.
- Stage 4 white/relief reads `production/cmyk_source_manifest.json`, `qa/uv_layer_qa_report_cmyk.json`, and `qa/stage3_cmyk_manual_approval.json`.

Drafts, rejected candidates, pending candidates, screenshots, temporary files,
and chat-only corrections are not handoff inputs. If a correction is approved in
chat, update the relevant handoff file before continuing.

## Production Files

Approved production filenames are fixed:

```text
production/front_CMYK_Color_Print_Layer.png
production/front_White_Raised_Relief_Channel.png
production/reverse_CMYK_Color_Print_Layer.png
production/reverse_White_Raised_Relief_Channel.png
```

`production/ contains only final postprocessed production layers plus required metadata`. Do not place raw AI outputs, unapproved candidates, approved raw candidates, rejected candidates, screenshots, checkerboard proofs, background-removal drafts, white-channel drafts, or overlay proofs in `production/`.

CMYK candidate storage uses these locations:

```text
qa/pending_cmyk_user_review_*/       raw candidates waiting for user design approval
qa/approved_raw_cmyk_*/              user-approved raw candidates before background removal
qa/rejected_cmyk_*/                  rejected candidates kept only for traceability
```

Temporary candidates recovered from built-in image generation may first be staged in the OS temp folder. After the user approves the raw candidate image, `capture_builtin_imagegen_outputs.py --approve-candidate` stores it in `qa/approved_raw_cmyk_*`. Only after background removal, actual artwork-edge crop, circle normalization, manifest writing, and CMYK QA may final PNG layer files be written to the fixed `production/` names.

## White Relief Intent Metadata

For `raised_white_build`, create `production/white_relief_intent_manifest.json` during Stage 2 candidate approval and refresh it during Stage 3 after `cmyk_source_manifest.json` records the final canvas. This file records side-specific `filled_raised_mass`, `line_relief_texture`, `black_non_relief`, and `recognition_hints` so Stage 4 does not infer relief intent from pixels alone.

This manifest is metadata only. It is not a binary white-channel PNG, not an overlay proof, and not a factory layer. Draft masks and overlay proofs still belong in `qa/`; approved binary white channels still use the fixed `production/*_White_Raised_Relief_Channel.png` names.

## Series Variant Folders

Folder-driven series conversion keeps the ordinary version untouched. Each variant is written as a mini project:

```text
project/
  series/
    1-year/
      brief/
        project_meta.json
        approved_design_plan.md
        series_variant.json
      production/
        front_CMYK_Color_Print_Layer.png
        front_White_Raised_Relief_Channel.png
        reverse_CMYK_Color_Print_Layer.png
        reverse_White_Raised_Relief_Channel.png
        cmyk_source_manifest.json
      qa/
        series_variant_qa_report.json
        series_variant_qa_report.md
```

If the source project has no white/raised channel, the variant may omit the white-channel PNGs until they are generated or confirmed by the factory. For local-overlay variants, `production/cmyk_source_manifest.json` uses `generation_method: series_local_overlay_from_approved_master`.

The approved variable zone is recorded in `brief/series_variant.json`. QA uses that zone to prove pixels outside the zone stayed unchanged.

## Geometry

For normal 40 mm round UV coins:

- `project_meta.json` should record `canvas_diameter_mm: 40`.
- `physical_metal_border_mm` should usually be `1`.
- `cmyk_inner_print_diameter_mm` should usually be `38`.
- `cmyk_canvas_mode` should be `trimmed_to_print_artwork`.
- CMYK PNG files should use a 1:1 square canvas cropped to the actual circular print artwork edge, with transparent pixels only outside the circle. Do not add an extra transparent reserve for the physical metal border.

This geometry is local production metadata and QA logic. Do not put the 1 mm reserve or 38 mm print diameter in the AI image prompt. Use local trimming after background removal.

Printed decorative borders inside the physical metal border are production artwork and should remain in CMYK. The physical rim, blank coin edge, bevel, thickness, shadow, lighting, and display background are not production artwork.

## Pixel Size Contract

CMYK production creates the source pixel contract for all later layers.

- Final front and reverse CMYK PNGs must use the same 1:1 pixel canvas.
- `production/cmyk_source_manifest.json` must record `canvas_size`, `canvas_width_px`, `canvas_height_px`, `canvas_center_px`, `front_output_info.size`, and `reverse_output_info.size`.
- For `raised_white_build`, `production/white_relief_intent_manifest.json` must be refreshed after CMYK production so it records the same `canvas_size` and `canvas_center_px`.
- `qa_uv_layers.py --stage cmyk --strict-png` must fail if the manifest `canvas_size` does not match the actual CMYK PNG size, or if front/reverse CMYK sizes differ.
- Stage 4 white/raised masks must read this recorded size and center before any AI or local mask work. Local preparation must align the mask back to the matching CMYK layer.
- If `brief/project_meta.json` or the user declares a fixed `production_pixel_size_px`, Stage 3 normalization should use that value for both sides. Otherwise Stage 3 chooses one shared production size from the approved raw candidates and records it in the manifest.

## Source Provenance

CMYK masters in `production/` must be AI-generated or AI-edited from the approved design plan and any authorized references. Record the design plan, optional source images, AI generation method, prompt file, front output, reverse output, canvas size, canvas mode, and normalization method in `production/cmyk_source_manifest.json`.

Direct-CMYK manifest method:

```text
ai_image_generation_from_approved_design_plan
```

Script crops, thresholding, background removal, and manual cutouts may create reference drafts or QA aids only. They must not be named as final CMYK production layers unless the source was AI-generated/edited according to the approved design plan and then locally normalized for geometry, alpha, and edge cleanup.

## QA

CMYK-only QA writes:

```text
qa/uv_layer_qa_report_cmyk.json
qa/uv_layer_qa_report_cmyk.md
```

Full package QA writes:

```text
qa/uv_layer_qa_report_full.json
qa/uv_layer_qa_report_full.md
```

Manual review must still confirm design fidelity, text correctness, rights risk, border identity, white-channel intent, and factory tolerances.


