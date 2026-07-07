---
name: uv-coin-cmyk-production
description: Use when a raw UV coin CMYK candidate is approved and needs background removal, pixel-level circular normalization, narrow outer-line cleanup, explicitly approved destructive ring/band removal, source manifest writing, or CMYK production QA.
---

# UV Coin CMYK Production

Use this skill for Stage 3 only, after explicit raw candidate approval. Keep it
scoped to background removal, true-circle calibration, narrow outer-line
cleanup, explicitly approved destructive ring/band removal, source manifest
writing, and CMYK print-art QA.

## Required Resources

Read these shared resources from `../uv-coin-design/` as needed:

- `references/end_to_end_control_flow.md` when the request crosses stages,
  hits an approval gate, or needs contradiction/source-of-truth handling.
- `references/stage_handoff_contract.md` when verifying approved raw candidate
  handoff records before production processing.
- `references/manufacturability_checklist.md` for production geometry and
  border decisions.
- `references/project_structure.md` for approved raw and production file
  locations.
- Script help for `scripts/verify_stage_handoff.py`,
  `scripts/remove_uv_print_background.py`, `scripts/normalize_uv_circle_png.py`,
  `scripts/remove_uv_circular_line_rings.py`,
  `scripts/remove_uv_outer_border_band.py`, `scripts/write_cmyk_ai_manifest.py`,
  `scripts/write_white_relief_intent_manifest.py`, and
  `scripts/qa_uv_layers.py`.

## Input Gate

Start only from the approved Stage 2 handoff:

```bash
python scripts/verify_stage_handoff.py <project-folder> --to-stage stage3
```

Read only these approved sources:

- `brief/approved_design_plan.md`
- `production/stage2_cmyk_ai_prompt.md`
- the newest approved raw candidate folder under `qa/approved_raw_cmyk_*`
- its `approval_record.json`
- its approved raw PNGs

Do not use chat memory, rejected candidates, pending candidates, temporary
screenshots, or unapproved generated images as production input.

## Workflow

1. Confirm or copy approved raw candidates in `qa/approved_raw_cmyk_*`.
2. Remove only edge-connected preview/background pixels.
3. Normalize to a true centered circle using pixel-level circle-fit trim plus
   full-radius ray-stretch.
4. Use one shared production pixel size for both sides. If
   `brief/project_meta.json` or the user declares `production_pixel_size_px`,
   use it as `normalize_uv_circle_png.py --size`; otherwise choose one shared
   size from the approved raw candidates and apply it to both sides.
5. Require `final_circle_alpha_mismatch_pixels: 0` before CMYK approval.
6. Run the explicit ring-cleanup approval gate only when the user clearly asks
   for cleanup. If the user says "裁环", "去外环", "remove outer ring", or
   similar ambiguous wording, ask whether they mean only the outermost thin line
   or the whole decorative/border band.
7. For a thin edge-line request such as "只裁掉最外一条线", use
   `remove_uv_circular_line_rings.py --mode crop-edge-line --edge-line-crop-px
   <small px>` after normalization. Preserve approved printed decorative rings,
   leaves, bead rings, star rings, text bands, wheat/laurel rings, and
   intentional edge artwork.
8. Use `--mode repair` for internal unwanted line rings.
9. Use destructive `--mode crop-outer --confirm-destructive-outer-crop` only
   when the user explicitly approves deleting the outer decorative/border area
   or cropping by detected ring inner diameter.
10. If there is no explicit ring-cleanup request, skip ring cleanup and write
   the normalized CMYK PNGs directly to `production/`.
11. Write final CMYK PNGs to
   `production/front_CMYK_Color_Print_Layer.png` and
   `production/reverse_CMYK_Color_Print_Layer.png`.
12. Write `production/cmyk_source_manifest.json`. It must record `canvas_size`,
   `canvas_width_px`, `canvas_height_px`, `canvas_center_px`, and side-specific
   output sizes. This manifest is the pixel-size source for Stage 4
   white/raised mask prompts.
13. If `production/white_relief_intent_manifest.json` exists, update or
   validate it with `scripts/write_white_relief_intent_manifest.py
   --intent-source-stage stage3_cmyk_production` so it records the final
   `canvas_size` and `canvas_center_px`.
14. If `production/white_relief_intent_manifest.json` is missing on a
   `raised_white_build` project, create a legacy/backfill intent manifest from
   the approved design plan and stop for user approval before Stage 4 mask
   drawing.
15. Run `qa_uv_layers.py --stage cmyk --strict-png`; QA must fail if manifest
   `canvas_size` and actual CMYK PNG sizes differ, or if front/reverse CMYK
   sizes differ.
16. After QA and manual review pass, write
   `qa/stage3_cmyk_manual_approval.json`.

Do not use whole-image enlargement/crop to hide deficient edges. Do not treat a
printed decorative ring as a physical rim to remove. Use whole-image
global-affine only as an explicit user-approved exception for visibly
elliptical sources. Do not proceed to white/relief channels until CMYK QA
passes and the Stage 3 manual approval record exists.
