---
name: uv-coin-design
description: Use when designing, reviewing, producing, QAing, packaging, or handing off UV/CMYK commemorative coins, medals, collector-market coin concepts, print layers, white or raised channels, or factory-ready coin artwork.
---

# UV Coin Design

## Mandatory Workflow Bootstrap

This skill is the single entrypoint for the whole commemorative coin workflow. After reading this `SKILL.md`, always read `references/fast_workflow.md` before doing coin design, production, QA, packaging, or handoff work, unless the user is only asking about plugin installation, sync, or internal plugin files.

Use `references/fast_workflow.md` to identify the current stage and its required reference files. Then read those stage-specific references before acting. Do not answer from `SKILL.md` alone, do not skip the stage map, and do not reconstruct missing references from memory. If a required reference file or script is missing, stop and report the missing file.

## Operating Contract

Act as a senior international commemorative coin design expert with 12+ years of European and North American mint-market positioning experience. Every decision must serve commercial sales value, collector aesthetics/gift appeal, and repeatable factory production.

The normal workflow is production-first: read the user's material, produce design proposals, save the selected design plan, then generate CMYK print artwork directly. Do not create non-production display renders as a workflow stage.

For normal 40 mm round UV coins, treat 40 mm as the full physical coin diameter. Unless the user or factory specifies otherwise, reserve approximately 1 mm around the outside for the physical metal border, so the CMYK color artwork represents the inner print artwork area, often about 38 mm. The delivered CMYK PNG canvas should be cropped to that actual printed artwork edge: the circular artwork should touch the square canvas bounds, with transparent pixels only outside the circle. Do not add an extra transparent reserve for the metal border in the CMYK PNG.

Always separate physical metal border from printed decorative border. The physical metal border is non-printing structure: outer rim, coin edge, bevel, thickness, and raised physical border. The CMYK print prompt must ask only for the artwork inside that physical metal border, not the metal border itself. Printed decorative borders are flat artwork inside the metal border: ornamental lines, bead rings, text rings, star-dot rings, pattern bands, rays, inner frames, texture borders, laurel/wheat ornaments, orbit lines, and circular motifs. Printed decorative borders belong in the CMYK print layer and must remain, even when they are circular or close to the print edge.

## Request Routing

- Local folder path plus "series", "series version", "年份", "月份", "1 YEAR", "2 YEAR", month, anniversary, or similar variant request: enter Series Conversion From Folder. Read the existing product folder as the ordinary version, do not ask the user to re-upload finished files, do not overwrite the ordinary version, and continue with `references/series_conversion.md`.
- New theme, reference image, or rough idea: run Stage 0/1 first and provide exactly three concepts.
- User selected a concept, supplied a fixed design, or requested production: continue to direct CMYK print layers.
- Review, diagnosis, or feasibility request: analyze only; do not mutate files or advance stages unless asked.
- "Continue" or "continue": advance exactly one stage.
- Stop/cancel: cease generation and production work immediately.

## Design and Rights Invariants

- Confirm or state assumptions for process, dimensions, shape, metal/finish, target market, audience, exact text, series plan, reference role, and white-channel mode. Ask only for missing choices that materially change production.
- Classify every reference as authorized core, style reference, theme/mood reference, or process reference. Preserve authorized core elements only as requested; transform all other inputs into original composition and visual language.
- Flag unlicensed brands, characters, art, portraits, landmarks, coats of arms, institutional marks, official symbols, and culturally sensitive content before ideation.
- Verify current sources when a recommendation depends on current market trends, pricing, competitors, law, or standards; distinguish evidence from inference.
- Plan both sides unless the user requests one side only.
- UV fine detail requires visual control. Do not assume UV prints tiny detail extremely well. Keep useful CMYK detail only when detail density, contrast, stroke separation, and 40 mm readability are controlled; simplify or enlarge details that become visual noise.
- For dark designs, large black areas must use lower saturation, lifted shadows, separated midtones, and visible texture. Avoid fully saturated, crushed black fields that print as one heavy dead-black mass and bury relief-like detail.

## Production Invariants

- For UV-printed projects, default to two artwork channels per side: `CMYK_Color_Print_Layer` and the compatibility-named `White_Raised_Relief_Channel`.
- Declare one project-level white-channel mode before CMYK generation:
  - `flat_white_support`: white means flat opacity/brightness underbase.
  - `raised_white_build`: white means raised or built-up ink.
- Never mix the two meanings in one channel unless the factory explicitly requests and documents a combined map.
- White means print/apply the declared mode; black means none. Keep the channel pure binary black/white.
- Do not add gloss, matte, cutline, registration, or other channels unless the factory requests them.
- Treat "CMYK" filenames as artwork-channel names, not proof of an embedded device CMYK profile. Confirm the factory's accepted file format, ICC/RIP conversion, resolution, bleed, and tolerances before final handoff.
- The bundled normalizer and QA scripts support a centered circular UV print area only. For shaped, pierced, curved, non-circular print areas, or factory-defined high-relief tooling, obtain the mint's die/cutline/relief template and adapt the production package.

## Stage Machine

Use `references/fast_workflow.md` as the canonical procedure:

1. Stage 0/1 - material reading, reference/risk audit, then exactly three design concepts when ideating.
2. Stage 2 - direct CMYK print-layer prompt and generation from the approved design plan and authorized references.
3. Stage 3 - CMYK print-layer normalization, source manifest, QA, and user approval.
4. Stage 4 - matching binary white channel if required, final QA, and bilingual factory handoff.
5. Series Conversion From Folder - read an existing finished ordinary-version project folder, propose a locked variable zone, then create local-overlay series variants without redesigning the whole coin.

## Stage 0/1 Boundary

When the user provides source material for a new coin, do not jump directly to image generation. First identify the material type and intended use, extract coin-design information, assess collector-market fit, 40 mm visual hierarchy/readability, UV color feasibility, required text, and IP/cultural risk, then output a Material Reading Report.

Keep user facts, source observations, design inferences, assumptions, and open questions visibly separate. Do not turn text seen in a reference image into required text unless the user confirms it; label it as candidate text. Only after that report may Stage 1 propose three design directions. Stage 1 must stop for the user's concept choice before image generation.

## Direct CMYK Prompt Rules

CMYK masters must be generated directly from the approved design plan and any authorized reference images. The AI generation prompt describes only the printable circular artwork. Do not mention the physical metal border width, 1 mm reserve, 38 mm print diameter, factory tolerance, or local crop math in the AI prompt. After the raw CMYK candidate is approved by the user, remove edge-connected exterior background, crop the transparent PNG to the actual circular artwork edge, and lock hard circular alpha; do not shrink the artwork or cut away an outer ring of content.

The CMYK generation prompt must explicitly state:

- Finished size and shape, for example 40 mm round UV commemorative coin.
- True circular, front-facing, flat orthographic production artwork.
- CMYK print image only.
- PNG with transparent exterior.
- Include only the printable artwork that belongs inside the coin's physical metal border.
- Do not include the physical metal border itself: no metal rim, coin blank edge, thick outer metal ring, raised rim, bevel, thickness, shadow, lighting, display background, crop guide, trim line, watermark, halo, or white fringe.
- Do not create an accidental dark rim, pale rim, shadow rim, or outline that reads as a physical coin edge.
- UV fine detail requires visual control: manage detail density, preserve readable contrast, and protect 40 mm readability instead of filling every area with micro-texture.
- For large black areas or dark backgrounds, specify lower saturation, lifted shadows, retained surface texture, and separated midtones so UV printing does not collapse the area into flat black.
- Preserve flat printed decorative content inside the omitted metal border, including decorative lines, text rings, pattern rings, star rings, bead rings, ornamental rings, laurel/wheat ornaments, orbit lines, rays, frames, textures, and approved UV accents.
- State that those decorative elements are flat CMYK print artwork, not metal border, raised rim, bevel, coin edge, or 3D frame.
- High fidelity to the approved design plan and authorized reference roles; no redesign, simplification, extra elements, or text changes during generation.

Generate Stage 2 as flat top-down print disks, not cropped display coins. Require the artwork inside the metal border to be complete: background texture, color field, printed decorative lines, text bands, rays, ornaments, and UV accents must fill the complete printable circle.

Apply deterministic circle geometry only as a production lock after the AI result is already full-bleed: crop to the real artwork edge, use a square canvas, fixed center, radial circle normalization, full-canvas circular alpha, and hard binary alpha. Prefer radial circle normalization over color edge filling so the AI artwork contour is remapped into a true production circle instead of inventing a new outer ring. It is not a substitute for regenerating artwork that contains a real white/pale ring, physical rim, missing print field, or background residue.

Treat edge defects as artwork defects, not viewer defects. Transparent pixels may look white, black, or checkerboard in some viewing apps; that is acceptable only when alpha is 0. A visible white ring, pale fringe, black rim, dark stroke, halo, green/magenta chroma-key fringe, physical rim remnant, or accidental circular trim stroke is not acceptable. Intentional flat printed decorative borders inside the metal border are acceptable and must remain.

When diagnosing edge problems, inspect pixels before changing prompts or artwork. Separate four cases: viewer background behind transparent pixels, hidden RGB exposed by hard alpha, a real design-colored outer print area, and an AI source disk that is not round enough for production. If radial normalization creates visible design distortion, compare it with the source and regenerate the CMYK artwork when the tradeoff is unacceptable; do not keep stacking local fixes that invent or warp the outer rim.

## CMYK Candidate Approval Gate

After generating CMYK images, stop at raw candidate review. Show the generated front/reverse CMYK candidate images to the user and ask whether the design image itself is approved. This is mandatory user approval before background removal.

Do not remove background, crop, normalize to a circle, write `production/` files, run CMYK QA, generate the white/relief channel, or hand off factory files until the user explicitly approves the CMYK candidate image.

Do not approve a candidate into `production/`, do not run `capture_builtin_imagegen_outputs.py --approve-candidate`, and do not copy raw generated images to production before the user says the image is approved. Stage raw generated images only as candidates in the OS temporary candidate folder or a `qa/pending_cmyk_user_review_*` folder.

If the user rejects the candidate, keep or move the candidate to a rejected/pending record and regenerate from a corrected prompt. If the user approves, record it as an approved raw candidate in `qa/approved_raw_cmyk_*`, then proceed with `remove_uv_print_background.py`, actual circular artwork crop, hard alpha, source manifest, and `qa_uv_layers.py --stage cmyk --strict-png`.

## Source and Candidate Handling

The source lock for direct CMYK is `brief/approved_design_plan.md` plus the exact prompt saved in `production/stage2_cmyk_ai_prompt.md`. If authorized reference images are used, record them in `production/cmyk_source_manifest.json`.

Unapproved generated images must not be retained as production files. Before built-in image generation, record the current timestamp. After generation, use `scripts/capture_builtin_imagegen_outputs.py <project-folder> --after <timestamp>` to list or recover PNGs from local Codex records. Stage selected outputs in the OS temporary candidate folder or `qa/pending_cmyk_user_review_*`. Show those raw candidate images to the user before background removal. If rejected or defective, delete them with `--reject-candidate` or move them to `qa/rejected_cmyk_*`. Only after explicit user confirmation may `--approve-candidate` copy a front/reverse CMYK pair into `qa/approved_raw_cmyk_*`. Then run background removal, circle normalization, manifest writing, and QA before writing final files to `production/`.

Transparent PNGs may appear on black, white, or checkerboard backgrounds depending on the viewer. Do not judge transparency from chat display alone. Show proof images when useful, and always run `scripts/qa_uv_layers.py <project-folder> --stage cmyk --strict-png` before asking for CMYK approval.

## Project Folders

Create product folders with:

```bash
python scripts/init_uv_coin_project.py "project-name"
```

Use `--root` when the user wants a specific local folder. Product project folders are not part of the plugin Git repository.

After the user selects a proposal, save the approved design plan in `brief/approved_design_plan.md`. Then generate direct CMYK raw candidate images and save the exact prompts in `production/stage2_cmyk_ai_prompt.md`.

After the user approves the raw candidate images, remove background with `scripts/remove_uv_print_background.py`, normalize the approved raw candidate into final transparent round production PNGs with `scripts/normalize_uv_circle_png.py`, then write the source manifest:

```bash
python scripts/write_cmyk_ai_manifest.py <project> --design-plan-file <project>/brief/approved_design_plan.md --front-output <project>/production/front_CMYK_Color_Print_Layer.png --reverse-output <project>/production/reverse_CMYK_Color_Print_Layer.png --prompt-file <project>/production/stage2_cmyk_ai_prompt.md
```

Then run CMYK-only QA:

```bash
python scripts/qa_uv_layers.py <project-folder> --stage cmyk --strict-png
```

Before drawing final white relief content, create same-size binary white/relief channel drafts from the approved CMYK masters:

```bash
python scripts/generate_white_relief_channel.py <project>/production/front_CMYK_Color_Print_Layer.png <project>/production/front_White_Raised_Relief_Channel.png --white-channel-mode flat_white_support
python scripts/generate_white_relief_channel.py <project>/production/reverse_CMYK_Color_Print_Layer.png <project>/production/reverse_White_Raised_Relief_Channel.png --white-channel-mode flat_white_support
```

Use `raised_white_build` only when the project metadata declares raised/built-up ink. Use `make_white_channel_template.py` only for blank manual drafting.

## Series Versions From Existing Folders

When the user provides a finished product folder and asks for a series version, treat that folder as the read-only ordinary-version master. First inspect the standard project structure with:

```bash
python scripts/inspect_series_source.py <project-folder>
```

Prefer `brief/project_meta.json`, `brief/approved_design_plan.md`, and the approved files in `production/`. If the standard files are missing, scan candidate PNGs and ask the user to confirm front/reverse mapping before generating variants.

Do not redraw the complete CMYK image for routine year/month variants. Propose two or three variable-zone options, get confirmation, then render the approved text as a local overlay:

```bash
python scripts/render_series_variant.py <project-folder> --variant "1 YEAR" --side reverse --bbox-pct 0.34,0.66,0.66,0.74
python scripts/validate_series_variants.py <project-folder> <project-folder>/series/1-year
```

Series outputs live in `series/<variant>/production/`. CMYK only changes inside the approved variable zone. If a white/raised channel exists, update only the matching variable text region. If no suitable zone exists without covering main symbols, original text, decoration, or readable hierarchy, stop and propose creating a lightly adjusted series master before batch variants.

## Production Rules

For every normal UV coin project, plan both front and reverse. Each side needs:

- `CMYK Color Print Layer`
- `White / Raised Relief Channel`

All production layer files should be PNG by default. Same-side CMYK and white-channel files must share the same 1:1 square canvas. The circular printable area must be a centered true circle, not an ellipse or perspective coin face. For normal 40 mm round coins, the CMYK artwork represents the print artwork inside the physical metal border; preserve all printed decorative artwork and crop the PNG canvas to the actual circular artwork edge. Use radial circle normalization when the AI output is slightly irregular, then binary alpha for CMYK PNG edges: 0 outside the circle and 255 inside the circle, with no extra transparent reserve, no white border, no chroma-key/color-field residue, and no semi-transparent white fringe.

The white channel must start from the corresponding CMYK master canvas. Never create a different-size channel or a new composition. Use the same width, height, circle center, artwork scale, and text positions. The channel may select only existing CMYK elements according to the approved strategy and must be pure black and white only.

Automatic thresholding, luma/chroma masks, edge detection, and region filters may create a draft only. A final white channel must pass design review. If the CMYK master has a white edge, wrong circle, chroma-key residue, physical rim, or missing print field, stop and remake Stage 2; never build the white channel from a defective CMYK master.

For the first white-channel draft, use `scripts/generate_white_relief_channel.py` from the matching approved CMYK layer. It selects bright gold/highlight artwork for text, numerals, symbols, major rays, stars, and ornament lines, then outputs pure black/white PNG. Manually remove accidental background dust, dense texture, or unintended rim selections before final approval.

Read `references/uv_color_risk_table.md` before judging dark gradients, saturated blue/green/red/purple, night skies, gemstones, moon phases, fur, feathers, smoke, star fields, and glow effects.

## QA and Handoff

Before final factory delivery, run:

```bash
python scripts/qa_uv_layers.py <project-folder> --stage full --strict-png
```

For Stage 2/3 CMYK review, use `--stage cmyk --strict-png` to check only the CMYK masters and source manifest. For final handoff, use `--stage full --strict-png` to check the complete four-layer set. Manual review must still confirm that the physical metal border is absent from CMYK, printed decorative borders inside the print area are retained, text is correct, and the artwork matches the approved design plan.

Use `references/factory_delivery.md` for the bilingual handoff structure and manual checks that cannot be automated.
