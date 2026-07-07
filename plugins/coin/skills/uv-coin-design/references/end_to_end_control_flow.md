# End-to-End Control Flow

This file is the plugin-level control layer from material reading to factory delivery. Use it to decide stage, ownership, approval gates, source of truth, and contradiction priority. Use `references/fast_workflow.md` for the exact command map after the route is clear.

Core rule: Do not continue from chat memory. The project folder and its approved files are the source of truth. If the chat, a draft image, and the project folder disagree, stop, state the mismatch, and update the project record only after explicit user confirmation. Read `references/stage_handoff_contract.md` whenever a request advances, resumes, or audits a stage.

## Approved Artifact Chain

Every stage is a small independent job:

1. Read only the required approved handoff artifact from the project folder.
2. Produce the smallest next artifact for user review.
3. Stop at the approval gate.
4. After explicit approval, write exactly the approved result and any required proof record.
5. Let the next stage read that approved file from disk.

Do not carry design facts forward from conversation memory. Do not let a later stage read raw drafts, rejected candidates, unapproved images, temporary screenshots, or informal notes as design input. If the user approves a chat correction, record that correction in the current stage's fixed artifact before continuing.

## Control Principles

- Route every request to the smallest matching skill first: concepts, CMYK candidates, CMYK production, white relief, series conversion, or analysis-only.
- Built-in image generation creates CMYK candidate drafts; Gemini creates white-channel approval drafts; local scripts create production files. Default new projects use the direct CMYK-first flow: generate CMYK candidates from the approved design plan, get user approval, then locally process background removal, true-circle normalization, optional explicit ring crop, CMYK QA, and only then create the white/raised channel.
- `production/ contains only approved final layers`. Raw AI output, rejected candidates, proofs, drafts, and reports stay in `qa/` or temporary staging.
- generation independence: each image-generation call is independent. Previous generated images are not references unless explicitly named as approved raw candidates or approved CMYK layers. Rejected candidates are never references.
- Approval gates are hard stops. Do not advance to the next stage because a later task sounds convenient.
- Every mutation that changes project assets must leave an artifact: approved plan, prompt file, candidate manifest, processing report, overlay proof, QA report, or delivery note.
- Run or apply `scripts/verify_stage_handoff.py` before starting a downstream stage. Missing approved artifacts are blockers, not prompts to reconstruct from memory.

## File Chain

The default controlled file chain for new projects is direct CMYK-first:

1. User material and reference images.
2. `brief/stage0_material_reading.md` created from the material reading.
3. `brief/stage0_material_reading_approval.json` written after the user approves the material reading.
4. `concept/stage1_three_concepts.md` created only from the approved material reading.
5. `brief/stage1_selected_concept.json` written after the user selects a concept.
6. `brief/approved_design_plan.md` created only from the approved selected concept and confirmed corrections.
7. `production/stage2_cmyk_ai_prompt.md` created from the approved design plan.
8. Raw CMYK candidates staged under `qa/pending_cmyk_user_review_*` or captured temporary output.
9. Candidate-time white relief intent recorded in `production/white_relief_intent_manifest.json` for `raised_white_build` projects; this is metadata, not a white-channel PNG.
10. Approved raw candidates stored under `qa/approved_raw_cmyk_*`.
11. CMYK production layers written to fixed `production/*_CMYK_Color_Print_Layer.png` names only after local processing and CMYK QA.
12. White/raised drafts stored under `qa/raised_white_*` or a dated QA draft folder.
13. Approved white/raised channels copied to fixed `production/*_White_Raised_Relief_Channel.png` names only after user approval.
14. `delivery/` notes and factory handoff created only after full QA passes.

## Material Reading Gate

Skill owner: `uv-coin-concepts`.

Purpose: read requirements, parse reference images, identify risks, and propose design directions.

Required controls:

- Separate user-provided facts, visible observations, design inferences, assumptions, and open questions.
- Extract diameter, shape, process, side count, exact text, language rules, retained elements, forbidden elements, target market, and output intent.
- Treat text visible in reference images as candidate text until the user confirms exact wording.
- Run a risk pass for copyright, portraits, official emblems, brands, religious, political, military, cultural, tiny text, thin rings, dense linework, and UV color limits.
- Stop before image generation, local PNG processing, white channel work, series conversion, or factory packaging.

Output: `brief/stage0_material_reading.md`. Stop for user approval before concepts. After approval, write `brief/stage0_material_reading_approval.json`.

Create or select the project folder at Stage 0 so the material reading and its approval can be used by a later thread without conversation memory.

## Concept Selection Gate

Skill owner: `uv-coin-concepts`.

Purpose: turn one selected concept into a controlled project folder.

Required controls:

- Start only from `brief/stage0_material_reading.md` plus `brief/stage0_material_reading_approval.json`.
- Create exactly three concepts in `concept/stage1_three_concepts.md`.
- Stop for the user's concept choice.
- Write `brief/stage1_selected_concept.json` after the user selects one concept.
- Save the selected plan to `brief/approved_design_plan.md`.
- Record confirmed facts, reference roles, exact text rules, physical metal border handling, printed decorative border guidance, sensitive-topic decisions, UV feasibility notes, and unresolved questions.
- Later skills must read this file instead of reconstructing the design from chat memory.

Stop after reporting the project path. The next stage is CMYK candidate generation.

## CMYK Candidate Approval Gate


Skill owner: `uv-coin-cmyk-candidates`.

Purpose: generate raw candidate artwork from the approved plan and get user design approval.

Required controls:

- Start only from an existing project folder with `brief/approved_design_plan.md`.
- Create one prompt per side. Front and reverse are one-side requests unless the user explicitly asks for a preview layout.
- The prompt must ask for the inner CMYK print-layer artwork crop, not a finished coin, medal, mockup, or physical object.
- The prompt must exclude the physical metal border: no coin rim, blank edge, bevel, thickness, shadow ring, display background, trim line, or substitute outer metal band.
- The prompt must preserve approved flat printed decorative border elements when they are part of the design. Closed rings, Greek-key rings, text bands, star rings, rays, laurel, wheat, and inner frames are allowed as flat CMYK art inside the omitted physical border.
- For `raised_white_build`, record candidate-time relief intent in `production/white_relief_intent_manifest.json`: filled raised mass, line relief texture, black/non-relief exclusions, and recognition hints per side. This is metadata, not a white-channel PNG.
- Show candidates with side labels, candidate IDs, prompt summary, risks, and side-specific relief intent summary.
- Stop for user approval before any background removal, circle correction, ring crop, production PNG writing, CMYK QA, or white-channel mask work. The relief intent manifest may be created/updated as approval metadata, but it must not be treated as a final white channel.

If the candidate is rejected, keep it only for traceability and do not use it as a future reference. If the candidate is approved but contains unwanted generated outer rings, record the user-approved local cleanup instruction and handle it in CMYK production.

## CMYK Print Approval Gate

Skill owner: `uv-coin-cmyk-production`.

Purpose: convert approved raw candidates into production CMYK PNG layers.

Required controls:

- Start only after explicit raw candidate approval.
- Remove edge-connected preview/background pixels first so the real circular alpha boundary is measurable.
- Normalize to a true centered circle with pixel-level circle-fit trim plus full-radius ray-stretch. The normal path is not whole-image enlargement followed by crop.
- Use full-radius ray-stretch only for angular rays that fall short of the target circle. Preserve angles already reaching the target radius.
- Use whole-image global-affine only as an explicit user-approved exception for a visibly elliptical source.
- Explicit ring-cleanup approval gate: after true-circle normalization, interpret ambiguous wording conservatively. If the user says "裁环", "去外环", "remove outer ring", or similar wording, ask whether they mean only the outermost thin line or the whole decorative/border band. For thin outer-line requests, run `remove_uv_circular_line_rings.py --mode crop-edge-line` or `--mode repair` and preserve approved printed decorative rings. Run destructive `remove_uv_circular_line_rings.py --mode crop-outer --confirm-destructive-outer-crop` only when the user explicitly approves deleting the outer decorative/border area or cropping by detected ring inner diameter. If there is no explicit ring-cleanup request, skip ring cleanup and keep the normalized CMYK files as the production output. Do not infer ring cleanup from generic candidate approval.
- Do not remove approved printed decorative border content, text bands, ornaments, or intentional edge artwork.
- Require `final_circle_alpha_mismatch_pixels: 0`, transparent exterior, and CMYK QA before asking for print approval.

After writing `cmyk_source_manifest.json`, refresh `production/white_relief_intent_manifest.json` with the final `canvas_size` and `canvas_center_px` when it exists. If it is missing for a `raised_white_build` project, backfill it from the approved design plan and stop for user approval before Stage 4. Stop before white relief until the CMYK production layers are approved.

## White Relief Approval Gate

Skill owner: `uv-coin-white-relief`.

Purpose: produce flat white support or raised white relief channels after CMYK print approval.

Required controls:

- Confirm `white_channel_mode`: `flat_white_support` or `raised_white_build`.
- Final white channels are binary black/white PNGs. White means apply the declared white channel; black means no white ink.
- Intent-first white relief gate: for `raised_white_build`, read `production/white_relief_intent_manifest.json` before mask drawing. Use that approved subject/text/ornament intent plus source-pixel constraints to build a Gemini same-canvas semantic mask generation mask; use AI only when the user explicitly asks. Do not use blind brightness, pure global edge extraction, pure line-art redraw, or multi-layer AI compositing as the default path.
- For raised relief, white may be filled raised mass or line relief texture. Identify person/object contours first, then decide what rises as a whole and what becomes texture.
- Keep broad background glow, soft light, random grain, tiny facial noise, flat surfaces, accidental outer circular lines, and visible non-relief edges black unless the user explicitly approves them as relief.
- Align every draft to the approved CMYK layer on the same canvas, same center, same scale, same rotation, and same text positions.
- Run `prepare_ai_relief_linework_channel.py` for binary cleanup, transparent-area clipping, overlay proof, and report.
- If AI creates an unwanted outer white circular line, remove only that narrow radius band with `--remove-outer-line-band`; do not delete approved inner ornament relief.
- Store drafts in `qa/`, show channel plus overlay proof, and stop for user approval before copying to `production/`.

## Factory Handoff Gate

Skill owner: `uv-coin-white-relief` for full package handoff, or `uv-coin-series` for derived variants.

Purpose: deliver only verified production files.

Required controls:

- Full QA must pass with matching CMYK and white-channel canvas size, center, scale, and alpha behavior.
- Delivery notes must state size, process, front/reverse design, exact text, material assumptions, CMYK instructions, white-channel mode, relief hierarchy, border process, color profile/RIP open issues, QA result, and unresolved risks.
- Do not call the package final when file format, resolution, ICC/device profile, RIP conversion, factory tolerance, text spelling, rights risk, sensitive-content risk, layer alignment, or white-channel meaning is unknown.

## Series Conversion Gate

Skill owner: `uv-coin-series`.

Purpose: create variants from a finished ordinary master without redrawing the whole coin.

Required controls:

- Treat the ordinary master as read-only.
- Inspect the folder and confirm front/reverse mapping when non-standard.
- Create a variable zone that avoids main symbols, required text, printed decorative border, key ornaments, and the 40 mm readability hierarchy.
- Render local overlays only inside the approved zone.
- If a white channel exists, synchronize only the variable text region.
- Validate that pixels outside the variable zone remain unchanged.

## Contradiction Resolution

When rules conflict, resolve them in this order:

1. Safety, legality, rights, and sensitive-content handling outrank aesthetics and speed.
2. Explicit latest user approval outranks previous assumptions, but only after recording the changed decision in the project file or QA note.
3. Approved project files outrank chat memory. Do not continue from chat memory.
4. Stage gates outrank convenience. Candidate approval is required before production processing; CMYK print approval is required before white relief; full QA is required before factory handoff.
5. AI generation is for visual CMYK candidates and optional AI semantic masks only when explicitly requested. For raised white, candidate-time `white_relief_intent_manifest.json` is the semantic source of truth; Gemini same-canvas semantic mask generation may add pixels only from that approved subject/text/ornament intent and source-pixel constraints, then handle binary cleanup, QA, and provenance. Blind local CMYK extraction remains diagnostic only.
6. Preserve the distinction between physical metal border and printed decorative border. The physical border is excluded from CMYK generation; approved printed decorative borders remain as flat artwork.
7. If a generated physical-looking border remains, first correct the prompt for the next generation. If the artwork is otherwise approved, use local thin-line cleanup for explicitly approved unwanted edge lines. Use destructive crop-outer cleanup only after the user explicitly approves removing the outer decorative/border area.
8. For circle correction, do background removal before true-circle calibration, then use circle-fit trim plus full-radius ray-stretch. Do not solve non-roundness by whole-image enlargement and crop.
9. For white relief, semantic intent outranks raw edge detection. Use the Gemini-default intent-first white relief gate: filled subject masses, object relief, approved background texture, and printed outer decorations may be selected through a Gemini same-canvas semantic mask; visible non-relief edges should stay black. Local semantic redraw is fallback only when Gemini is unavailable, rejected, blocked, or explicitly requested.
10. If required evidence is missing, stop and report the missing path, approval, prompt, source image, or QA artifact.

## Fast Controlled Loop

Use this loop for efficient operation:

1. Classify the stage and skill owner.
2. Read this file for control rules and `references/fast_workflow.md` for commands when production work is needed.
3. Read only the route-specific references.
4. Verify the input gate before editing or generating.
5. Produce the smallest next artifact.
6. Stop at the next approval gate.
7. After approval, advance one stage and record the decision.











