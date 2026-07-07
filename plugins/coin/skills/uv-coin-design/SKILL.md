---
name: uv-coin-design
description: Use when routing any UV/CMYK commemorative coin, medal, collector coin, print-layer, white/raised-channel, series variant, QA, packaging, or factory handoff request to the correct coin skill.
---

# UV Coin Design Router

## Mandatory Workflow Bootstrap

Use this skill as the entrypoint for coin work. Do not answer from `SKILL.md` alone. Route to the smallest matching sub-skill, then read only that skill's required references and scripts.

Read `references/end_to_end_control_flow.md` when the request spans multiple stages, involves handoff/contradiction diagnosis, or needs the full lifecycle from materials to delivery. Use `references/fast_workflow.md` as the shared command map after the route is clear.

## Route Map

- New theme, reference image, rough idea, market/risk reading, concept choice, selected-plan approval, or project setup: use `$uv-coin-concepts`.
- Existing project folder with `brief/approved_design_plan.md`, direct CMYK prompt, built-in image generation, raw CMYK candidate images, or candidate approval: use `$uv-coin-cmyk-candidates`.
- Approved raw CMYK candidate, background removal, circle normalization, unwanted ring crop, CMYK manifest, or CMYK QA: use `$uv-coin-cmyk-production`.
- White support, raised white build, AI semantic area mask, unwanted outer white-line cleanup, manual relief editing, full QA, or factory delivery: use `$uv-coin-white-relief`.
- Finished folder plus series/year/month/anniversary/1 YEAR/2 YEAR variants: use `$uv-coin-series` and enter Series Conversion From Folder.
- Review, diagnosis, feasibility, or critique: analyze only; do not mutate files or advance stages unless explicitly asked.
- Stop or cancel: stop generation and production work immediately.

## Shared Production Boundaries

- Separate physical metal border from printed decorative border.
- Prompt CMYK candidates to generate only the pattern/artwork inside the commemorative coin's own metal border; do not generate the coin's built-in metal border.
- The CMYK candidate must read as an inner print-layer artwork crop, not a finished coin, medal, minted object, or mockup.
- Closed printed decorative rings are allowed when approved, including Greek-key rings, as flat CMYK artwork inside the omitted physical metal border.
- CMYK Candidate Approval Gate: raw candidate images require user approval before background removal.
- Do not remove background, normalize, crop, write production PNGs, or generate white/relief channels before raw candidate approval.

## Shared Invariants

- Treat the workflow as an approved-artifact chain. A downstream stage may read
  only the previous stage's approved files from the project folder, not chat
  memory, draft notes, rejected candidates, or unapproved generated images.
- Read `references/stage_handoff_contract.md` whenever a request advances a
  stage, resumes a project, diagnoses a contradiction, or asks how the workflow
  preserves state.
- Before advancing, run or mentally apply `scripts/verify_stage_handoff.py` for
  the target stage. If the approved handoff artifact is missing, stale, blank,
  or only exists in chat, stop and record the user-approved result first.
- Treat every image generation request as independent.
- Previous generated images are not references unless explicitly named as approved sources.
- Rejected candidates are never references.
- UV fine detail requires visual control: judge detail density, stroke separation, contrast, and 40 mm readability.
- For large black areas, require lower saturation, lifted shadows, separated midtones, and visible texture.
- Normal circular production uses pixel-level circle-fit trim plus full-radius ray-stretch. The normalizer defaults to `ray-stretch`.
- Stretch the whole radius for each not-round-enough angular ray; do not use whole-image enlargement/crop to hide deficient edges.
- Use whole-image global-affine only as an explicit user-approved exception for visibly elliptical sources.
- If approved artwork contains unwanted outer line rings, normalize first and interpret cleanup wording conservatively. For "裁掉最外一条线" or other thin-edge requests, use `remove_uv_circular_line_rings.py --mode crop-edge-line` or `--mode repair` and preserve approved printed decorative rings. Use destructive `--mode crop-outer --confirm-destructive-outer-crop` only when the user explicitly approves deleting the outer decorative/border area or cropping by detected ring inner diameter; require final circular alpha with 0 mismatch pixels.

## Channel Summary

- `flat_white_support`: white means flat opacity/brightness underbase.
- `raised_white_build`: white means raised/built-up ink relief.
- White/relief channels are binary black/white PNGs. White means apply the declared channel; black means none.
- Raised relief must pass the Gemini-default intent-first white relief gate: read `production/white_relief_intent_manifest.json`, generate a Gemini same-canvas semantic mask by default, then binary-clean, CMYK-alpha clip, overlay-proof, get user approval, and run full QA. Local semantic redraw is fallback only when Gemini is unavailable, rejected, blocked, or explicitly requested. White may be filled raised mass or line relief texture; black means no white ink. Do not use blind global edge/texture extraction, brightness alone, flat tonal fill, or accidental outer white circular lines as production relief.






