# Canonical UV Coin Workflow

This file owns stage order and approval logic. Do not duplicate or override it elsewhere.

## Stage 0/1 — Brief, Audit, Concepts

1. Complete the Stage 0 block in `prompt_templates.md`. State safe assumptions; ask only about blocking choices.
2. Audit each reference: role, retain/transform/exclude decision, rights/cultural risk, and size/process fit.
3. Declare the production route. For UV printing, declare `flat_white_support` or `raised_white_build`. For non-UV projects, record the factory-required channels instead of forcing UV layers.
4. If the request is ideation, provide exactly three concepts in the locked Stage 1 format. If a concept or fixed design is already selected, record it and continue without restarting ideation.
5. Stop for concept selection when concepts were offered. Do not generate images in Stage 0/1.

## Stage 2 — Visual Mockups

1. Use the locked Stage 2 prompt. Generate front and reverse mockups only; presentation may show physical metal, thickness, lighting, shadow, simulated relief, and UV gloss.
2. For sobriety paired editions, generate the standard edition first, then derive the series edition by adding only the blank milestone field. Do not independently regenerate both editions.
3. Inspect at the requested physical size and run `manufacturability_checklist.md`.
4. Check exact text, crop, hierarchy, market hook, reference originality, process mapping, UV support, rights/cultural safety, and factory feasibility.
5. Revise inside Stage 2 until the gate passes. Stop for user approval.

After approval, initialize one product folder per production edition and lock its exact local mockup:

```bash
python scripts/init_uv_coin_project.py <project-name> --size-mm <size> --shape <shape> --white-channel-mode <flat_white_support|raised_white_build>
python scripts/confirm_stage2_mockup.py <project-folder> --source <approved-local-mockup.png>
```

For standard/series pairs, use sibling names such as `<theme>-standard` and `<theme>-series`. Each package must lock and QA its own approved edition. If no readable local PNG/JPEG/WEBP exists, stop; do not substitute the original reference, a screenshot, or a regenerated approximation.

## Stage 3 — CMYK Masters and White-Channel Strategy

The commands below apply only to a centered circular UV print area. For shaped, pierced, curved, or other non-circular areas, stop until the factory provides its die/cutline/relief template and accepted file specification. For non-UV projects, use a factory-specific production plan instead of this Stage 3/4 layer pipeline.

### A. Verify and Isolate the Approved Source

```bash
python scripts/verify_stage3_ready.py <project-folder>
python scripts/prepare_stage3_reference_sources.py <project-folder>
```

Use the confirmed mockup and matching side-isolated source as visible inputs. Side crops are references only, never final artwork.

### B. Generate Flat CMYK Candidates

Use the locked Stage 3 prompt separately for front and reverse.

- Preserve the approved printable composition exactly.
- Remove only presentation elements: physical outer rim/edge, bevel, thickness, external shadow, lighting, perspective, and studio background.
- Produce a flat orthographic full-bleed print disk. Do not redesign or “improve” the approved concept.
- Before QA, require a 1:1 square PNG with a centered hard circular alpha, transparent exterior, full artwork to trim, and no pale ring or halo.
- Save exact prompts to `production/stage3_cmyk_ai_prompt.md`.

### C. Capture and Approve Candidates

```bash
python scripts/capture_builtin_imagegen_outputs.py <project-folder> --after <timestamp>
python scripts/capture_builtin_imagegen_outputs.py <project-folder> --after <timestamp> --front-index <n> --reverse-index <m>
python scripts/capture_builtin_imagegen_outputs.py <project-folder> --reject-candidate <candidate_manifest.json>
python scripts/capture_builtin_imagegen_outputs.py <project-folder> --approve-candidate <candidate_manifest.json>
```

Only user-approved candidates enter `production/`. If no output is discoverable, regenerate with the built-in image tool and capture immediately; do not silently switch providers.

### D. Normalize, Record, Check

Normalize only after confirming the artwork itself is full-bleed and has no real pale rim:

```bash
python scripts/normalize_uv_circle_png.py <project>/production/front_CMYK_Color_Print_Layer.png <project>/production/front_CMYK_Color_Print_Layer.png
python scripts/normalize_uv_circle_png.py <project>/production/reverse_CMYK_Color_Print_Layer.png <project>/production/reverse_CMYK_Color_Print_Layer.png
```

Record provenance and run CMYK QA:

```bash
python scripts/write_cmyk_ai_manifest.py <project> --source-image <project>/concept/stage2-confirmed-mockup.png --front-reference-source <project>/concept/stage3-front-source-reference.png --reverse-reference-source <project>/concept/stage3-reverse-source-reference.png --front-output <project>/production/front_CMYK_Color_Print_Layer.png --reverse-output <project>/production/reverse_CMYK_Color_Print_Layer.png --prompt-file <project>/production/stage3_cmyk_ai_prompt.md
python scripts/qa_uv_layers.py <project-folder> --stage cmyk --strict-png
```

Write `delivery/white_channel_strategy.md` with the declared mode, included/excluded elements, colors needing support, coverage risk, and any factory questions. Stop for approval.

## Stage 4 — White Channel

Create same-size black templates:

```bash
python scripts/make_white_channel_template.py <project>/production/front_CMYK_Color_Print_Layer.png <project>/production/front_White_Raised_Relief_Channel.png
python scripts/make_white_channel_template.py <project>/production/reverse_CMYK_Color_Print_Layer.png <project>/production/reverse_White_Raised_Relief_Channel.png
```

Fill white only for elements approved in `white_channel_strategy.md`:

- `flat_white_support`: white is flat underbase for opacity/brightness.
- `raised_white_build`: white is raised/built-up ink.
- Black means none. Use no gray, color, gradient, semi-transparency, trim edge, background noise, or invented elements.
- Match the CMYK canvas, center, scale, rotation, text, and artwork positions exactly.

Stop for approval.

## Stage 5 — QA and Factory Handoff

```bash
python scripts/qa_uv_layers.py <project-folder> --stage full --strict-png
```

Use `factory_delivery.md`. Confirm the factory’s file format, device color profile/RIP conversion, resolution, bleed, minimum line/gap, white-channel interpretation, and tolerance. Report unknowns as open issues; never label an unresolved package final.
