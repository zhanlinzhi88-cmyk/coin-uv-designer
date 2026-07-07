---
name: uv-coin-white-relief
description: Use when CMYK print layers are approved and Codex needs flat white support, AI semantic raised-relief masks, local mask alignment, unwanted outer white-line removal, user approval proofs, full four-layer QA, or factory handoff files.
---

# UV Coin White Relief

Use this skill for Stage 4 after CMYK production layers are approved. For `raised_white_build`, 浮雕打印 means 根据图片里那些突起的纹路和应整体凸起的区域进行白墨堆叠. Intent-first white relief gate: read `production/white_relief_intent_manifest.json` first, then generate a Gemini same-canvas semantic white-relief mask from the approved CMYK source pixels and the recorded subject/text/ornament intent. Gemini is the default white-channel generator; local semantic redraw is a fallback only when Gemini is unavailable, rejected, or the user explicitly asks for local processing. Do not use blind global edge extraction as a production mask.

## Required Resources

Read these shared resources from `../uv-coin-design/` as needed:

- `references/end_to_end_control_flow.md` when the request crosses stages, hits an approval gate, or needs contradiction/source-of-truth handling.
- `references/stage_handoff_contract.md` when verifying that CMYK production was approved before white/relief work.
- `references/factory_delivery.md` for factory package requirements.
- `references/manufacturability_checklist.md` for white/relief feasibility.
- `references/prompt_templates.md` for the Stage 4 AI semantic area-mask prompt.
- Script help for `scripts/verify_stage_handoff.py`, `scripts/write_white_relief_intent_manifest.py`, `scripts/generate_gemini_white_relief_test.py`, `scripts/prepare_ai_relief_linework_channel.py`, `scripts/suggest_relief_contours_from_cmyk.py`, `scripts/generate_white_relief_channel.py`, `scripts/make_white_channel_template.py`, and `scripts/qa_uv_layers.py`.

## Input Gate

Before any white/relief draft, verify the approved CMYK handoff:

```bash
python scripts/verify_stage_handoff.py <project-folder> --to-stage stage4
```

Read only the approved CMYK production files, `production/cmyk_source_manifest.json`,
`qa/uv_layer_qa_report_cmyk.json`, and `qa/stage3_cmyk_manual_approval.json`.
Do not use chat memory, unapproved CMYK drafts, rejected candidates, or QA
diagnostics as the Stage 4 design source.

## Lessons From Failed Attempts

- Pure local edge/texture extraction grabs background grain, light beams, architecture edges, and other non-relief details because pixels do not understand which object should rise.
- Splitting AI extraction into multiple layers can improve semantics, but small layer-to-layer drift makes final composition less accurate.
- Pure linework prompts over-outline everything: they draw visible edges that should remain black/non-relief and miss areas that should be filled raised mass.
- The default usable method is Gemini same-canvas semantic mask generation, followed by deterministic binary cleanup, CMYK-alpha clipping, overlay proofing, user approval, and full QA. Local same-canvas semantic redraw remains the fallback for Gemini failure/rejection or explicit local-only requests. Blind global CMYK edge extraction remains diagnostic only.

## Intent-First Contract

For new `raised_white_build` projects, `production/white_relief_intent_manifest.json` is the semantic source of truth. It is created during Stage 2 candidate approval and refreshed during Stage 3 after CMYK canvas lock. It is not a binary mask and not a factory layer.

Before drawing any local mask:

1. Read `production/white_relief_intent_manifest.json` and `production/cmyk_source_manifest.json`.
2. Verify the intent manifest `canvas_size` and `canvas_center_px` are absent only before Stage 3, or match the final CMYK manifest after Stage 3.
3. Use the manifest categories exactly:
   - `filled_raised_mass` = objects/typography/ornaments that should be filled white build.
   - `line_relief_texture` = only internal raised texture inside approved objects.
   - `black_non_relief` = background, broad dark bands, random grain, accidental rims, and non-relief visible edges to keep black.
   - `recognition_hints` = side-specific recovery rules, such as completing shaded letter halves or including outer canopy leaves connected to branches.
4. If the file is missing in a legacy project, create a `legacy_backfill` manifest with `scripts/write_white_relief_intent_manifest.py`, show the relief intent summary to the user, and stop for approval before drawing the mask.
5. Never widen thresholds globally to compensate for missing intent. Add pixels only when they belong to a manifest-approved object, text group, ornament, or texture family.

## Channel Meaning

Final `*_White_Raised_Relief_Channel.png` files must be pure binary black/white PNGs:

- White `255` = print/apply the declared white-channel mode. For `raised_white_build`, this means 白墨堆叠.
- Black `0` = no white/raised ink.
- White can be a filled raised mass or a line relief texture. Do not assume every visible source edge should become white.
- No gray, color, gradients, transparency, shadows, overlays, or height-map shading unless the factory explicitly asks for another format.

## Default Gemini Raised-White Path

Use this Gemini path by default for approved CMYK layers. The user does not need to specially request Gemini. Continue to follow system/runtime approval controls for external upload and never expose `GEMINI_API_KEY`.

1. Confirm CMYK is approved and same-canvas final source exists. Read `production/cmyk_source_manifest.json`, `production/white_relief_intent_manifest.json`, and the matching approved CMYK PNG; the manifest `canvas_size` must match the actual CMYK layer size.
2. Write the relief intention summary from `white_relief_intent_manifest.json` before drawing:
   - filled raised mass: main subject body, typography, flames, ornaments, feathers, leaves, dots, hands, cup body, bread body, or other clearly raised forms.
   - line relief texture: feather ridges, hair/robe/detail strokes, decorative grooves, typography bevels, cup ridges, bread scoring, tablecloth ornament, architectural grooves.
   - black/non-relief: flat dark background, empty bands, broad glow, light beams, random grain, smoky texture, wall/tabletop flats, unwanted circular guide lines, and accidental outer border lines.
3. Generate the Gemini semantic mask on the exact CMYK canvas from the approved intent categories. Preserve `width x height`, alpha clipping, center, side name, and coin shape. Reject outputs that resize, recenter, warp, drift, or redraw the artwork.
4. Prompt Gemini with explicit semantic regions plus source-lock constraints:
   - text: strong color/brightness seeds plus weaker same-color support so shaded serif/bevel strokes are included and letters such as `N` do not become half-extracted.
   - subject/body: bounded ROIs around the actual source object, then include color families that belong to raised mass, such as red/orange/gold flame or feather pixels.
   - texture: local contrast/ridge detail only inside the approved subject ROI; do not let background grain or smoke become white.
   - rings: remove high-occupancy radial guide lines while preserving intended text, dots, ornaments, and approved inner decorative rims.
5. Output QA drafts first: binary draft mask, red overlay proof, selection debug layers, optional added/removed comparison when iterating, and JSON report with source path, output path, size, unique values, white coverage, and same-canvas result.
6. Show the Gemini binary mask and overlay proof to the user. If the user approves the Gemini draft as the semantic mask, clip it to the matching CMYK alpha, enforce pure `0/255`, preserve same canvas, then write `production/<side>_White_Raised_Relief_Channel.png` and run full QA.
7. Run `qa_uv_layers.py --stage full --strict-png` after all required sides have approved white channels.

## Fallback Local Mask Path

Use local same-canvas semantic redraw only when Gemini is unavailable, rejected after retries, blocked by missing credentials/approval, or the user explicitly asks for local processing. Local fallback must still follow the same intent manifest, same-canvas lock, binary cleanup, overlay proof, user approval, and full QA gates.

### Gemini API Default Path

Use this path by default after CMYK approval. The user does not need to specially request Gemini/API-key generation. Continue to obey system/runtime approval controls for external upload of approved CMYK PNGs. Never print or expose `GEMINI_API_KEY`.

Controls:

1. Confirm CMYK layers are approved and `production/cmyk_source_manifest.json` matches the actual CMYK PNG sizes. If CMYK is already known to be rejected or deformed, state that Gemini output is only a test draft.
2. Require `GEMINI_API_KEY` in the environment and run the script with `--approved-external-upload`; without that flag, the script must not upload images.
3. Default model: `gemini-3.1-flash-lite-image`, unless the user names another Gemini image-capable model.
4. Upload one side per request: `front_CMYK_Color_Print_Layer.png` and/or `reverse_CMYK_Color_Print_Layer.png`.
5. Output approval drafts under `qa/gemini_white_relief_test_*`: raw Gemini mask, binary `0/255` mask, overlay proof, response JSON, and summary JSON.
6. Do not write Gemini output directly to `production/`. It becomes a production white channel only after user approval, binary/same-canvas QA, CMYK-alpha clipping, optional cleanup, and full QA.
7. Reject or regenerate Gemini masks that are wrong size, shifted, redesigned, non-binary after preparation, broad full-surface fills, rim-heavy, or missing approved subject/text masses.

Example:

```bash
python scripts/generate_gemini_white_relief_test.py <project-folder> --model gemini-3.1-flash-lite-image --sides front,reverse --approved-external-upload
```
## Local Redraw Rules

Use local same-canvas redraw only as a fallback for white relief masks, guided first by `white_relief_intent_manifest.json`. This is not automatic CMYK edge extraction. Treat it as a semantic mask drawn from the approved CMYK source pixels and the approved intent record, with proof and approval before production. Do not choose local over Gemini unless Gemini is unavailable/rejected/blocked or the user explicitly asks for local processing.

Required controls:

1. Read the approved CMYK PNG plus `production/white_relief_intent_manifest.json`; preserve the exact `width x height`, alpha, center, and side name.
2. Write a relief intention summary before drawing:
   - filled raised mass: main subject body, typography, flames, ornaments, feathers, leaves, dots, or other clearly raised visual forms.
   - line relief texture: feather ridges, hair/robe/detail strokes, decorative grooves, typography bevels.
   - black/non-relief: flat dark background, empty bands, random grain, smoky texture, unwanted circular guide lines, and accidental outer border lines.
3. Build a local mask from explicit semantic regions and source-pixel constraints, not from global edges:
   - text: use strong color/brightness seeds plus weaker same-color support so shaded serif or bevel strokes are included; this avoids half letters such as an incomplete `N`.
   - subject/body: use bounded ROIs around the actual source object, then include color families that belong to raised mass, such as red/orange/gold flame or feather pixels.
   - texture: add only local contrast/ridge detail inside the approved subject ROI; do not let background grain or smoke become white.
   - rings: remove high-occupancy radial lines that behave like guide circles, while preserving approved text, dots, ornaments, and inner decorative rims when intended.
4. Output only QA drafts first:
   - `qa/<draft>/<side>_White_Raised_Relief_Channel.local-drawn-diagnostic-*.png`
   - red overlay proof on the matching CMYK layer
   - selection debug layers for text, subject/body, flames/ornaments, and removed/added changes when iterating
   - JSON report with source path, output path, size, unique values, white coverage, and same-canvas result
5. Verify the draft is pure binary `0/255`, same size as CMYK, and does not change image shape. Show the mask and overlay proof to the user.
6. If the user approves the local redraw draft as the semantic mask, run `prepare_ai_relief_linework_channel.py` against that approved draft and the matching CMYK layer, then write `production/<side>_White_Raised_Relief_Channel.png`.
7. Run `qa_uv_layers.py --stage full --strict-png` after all required sides have approved white channels.

Do not present local redraw drafts as factory-ready before user approval. Do not copy a diagnostic draft directly into `production/` without the preparation step and QA report.
## Local Diagnostics Only

Do not use blind local CMYK edge/texture extraction as a production white relief candidate. `suggest_relief_contours_from_cmyk.py` and `generate_white_relief_channel.py` global extraction outputs are diagnostics only: they can expose texture density, coverage risk, or manual-edit guidance, but they are not factory channels by themselves.

Local scripts may create a semantic redraw draft, prepare, align, clean, proof, or QA it when it is built from explicit subject/text/ornament intent and same-canvas source-pixel constraints. Do not copy blind extraction diagnostics to `production/`; only a user-approved local semantic redraw draft can be prepared into `production/<side>_White_Raised_Relief_Channel.png`.

## Approval And Finalization

1. Create the approval draft from Gemini same-canvas semantic mask generation by default. Use local same-canvas semantic redraw only as fallback or when explicitly requested. Blind CMYK extraction diagnostics cannot become the approval draft.
2. Create overlay proof on the matching CMYK layer.
3. Stop for user approval.
4. Only after approval, copy approved channels to `production/*_White_Raised_Relief_Channel.png`.
5. Run `qa_uv_layers.py --stage full --strict-png`.
6. Prepare factory handoff only after full QA passes.

Do not write unapproved white/relief drafts directly into `production/`. Do not accept masks with gray pixels, color pixels, alpha-only marks, mismatched canvas size, shifted center, broad brightness fill, accidental outer white circular lines, or visible non-relief edges that were outlined only because they existed in CMYK.

## Output Shape

Use concise sections in this order unless the user asks otherwise:

- `CMYK确认状态`
- `浮雕意图判断`
- `Gemini语义Mask`
- `Gemini对齐与误线清除`
- `叠加预览与风险`
- `用户审批`
- `最终通道与QA`







