# Project Structure

Product project folders are local working folders, not part of the plugin repository.

```text
project/
  reference/    source files and user-provided references
  brief/        project metadata, material reading, approved design plan
  concept/      concept notes and selected-plan records
  production/   approved production layers only
  qa/           QA reports, capture records, transparency proofs
  delivery/     factory notes and handoff package
  series/       ordinary-version-derived variants
```

## Required Source Files

Direct-CMYK projects use:

```text
brief/project_meta.json
brief/brief.md
brief/approved_design_plan.md
production/stage2_cmyk_ai_prompt.md
production/cmyk_source_manifest.json
```

## Production Files

Approved production filenames are fixed:

```text
production/front_CMYK_Color_Print_Layer.png
production/front_White_Raised_Relief_Channel.png
production/reverse_CMYK_Color_Print_Layer.png
production/reverse_White_Raised_Relief_Channel.png
```

`production/ contains only final postprocessed production layers`. Do not place raw AI outputs, unapproved candidates, approved raw candidates, rejected candidates, screenshots, checkerboard proofs, or background-removal drafts in `production/`.

CMYK candidate storage uses these locations:

```text
qa/pending_cmyk_user_review_*/       raw candidates waiting for user design approval
qa/approved_raw_cmyk_*/              user-approved raw candidates before background removal
qa/rejected_cmyk_*/                  rejected candidates kept only for traceability
```

Temporary candidates recovered from built-in image generation may first be staged in the OS temp folder. After the user approves the raw candidate image, `capture_builtin_imagegen_outputs.py --approve-candidate` stores it in `qa/approved_raw_cmyk_*`. Only after background removal, actual artwork-edge crop, circle normalization, manifest writing, and CMYK QA may final files be written to the fixed `production/` names.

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
