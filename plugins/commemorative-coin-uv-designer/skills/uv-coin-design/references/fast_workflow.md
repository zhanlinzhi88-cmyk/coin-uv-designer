# Canonical UV Coin Workflow

This file owns stage order and approval logic. Do not duplicate or override it elsewhere.

<<<<<<< HEAD
## Stage 0: Material Reading Report

For a new theme, reference image, document, rough idea, or mixed source package, first identify what the provided material is for. Do not generate images or write concept proposals until the material has been read and summarized into a structured report.

Classify reference usage. A source can have multiple roles; state the primary role and any secondary roles:

- Core element: the material contains subject matter that should become part of the coin.
- Style reference: the material defines visual language, rendering style, mood, palette, ornament, or era.
- Composition reference: the material suggests layout, hierarchy, framing, or front/reverse relationship.
- Obverse reference: the material primarily guides the front side.
- Reverse reference: the material primarily guides the back side.
- Process reference: the material shows finish, plating, print, relief, or factory examples.

Confirm or record project basics:

- Production process: UV print, metal base, plating color, finish, and whether white ink is raised.
- Size and shape: round, shaped, cutout, curved, or other.
- Target market: Europe, North America, gift market, premium collector market, tourist market, event market, or brand client.
- Required text: exact spelling, dates, motto, edition text, legal text, and language.
- User preferences: style, subject, color direction, finish, and must-avoid elements.

Evidence discipline:

- Separate user-provided facts, visible source observations, design inferences, safe assumptions, and open questions.
- Do not present inferred theme, market, denomination, event, official affiliation, exact scripture, or required text as fact.
- Text visible in a reference image is candidate text until the user confirms exact required wording.
- If exact required text is missing, mark it as not provided and propose optional text candidates separately; missing text does not block Stage 1 unless the user says text is mandatory.
- If metal base, plating, finish, or market is not provided, label the recommendation as an assumption or suggestion, not a requirement.
- Risk means "needs design handling or disclosure"; it is not an automatic rejection. Pair each material risk with a mitigation or a note that it needs user confirmation.

Assess:

- Copyright, IP, portrait, brand, official emblem, coat-of-arms, sports logo, and government badge risk.
- Religious, political, racial, war, historical trauma, extremist symbol, and cultural risk.
- Visual hierarchy and viewing readability at the target size, especially 40 mm, 45 mm, and 50 mm coins. Assume modern UV can reproduce fine CMYK image detail; judge whether details still support the main read, contrast, and later white/raised-channel selection.
- UV color risk on the chosen metal base.
- Reference image design style: visual era, engraving/rendering style, lighting mood, palette, composition language, ornament style, and collector-market feeling.

Output a Material Reading Report before Stage 1:

```text
Material Reading Report

1. Evidence split
- User-provided facts:
- Visible source observations:
- Design inferences:
- Safe assumptions:
- Open questions:

2. Project identification
- Theme:
- Commemorative subject:
- Target market:
- Recommended coin type:
- Recommended production direction:

3. Source material interpretation
- Reference usage:
- Core visual elements:
- Elements to preserve:
- Elements to adapt:
- Elements not recommended for direct use:
- Candidate text seen or inferred from source:

4. Visual style reading
- Style keywords:
- Composition language:
- Color language:
- Collector-market feeling:

5. Coin-design feasibility
- Obverse design opportunities:
- Reverse design opportunities:
- Required text handling:
- Detail hierarchy / readability:
- UV color risk:
- Cultural/IP/official-symbol risk:

6. Design direction basis
- Selling points to strengthen:
- Problems to avoid:
- Basis for the Stage 1 concept proposals:
```

If critical information is missing, ask only for what blocks concept proposals. If a reasonable assumption is safe, state it in the report and proceed. The Material Reading Report and the three Stage 1 concepts may be returned in the same response, but the report must come first and Stage 1 must not overwrite the report's uncertainty labels.

## Stage 1: Three Concept Proposals

Use the Material Reading Report as the source of truth while preserving its labels for facts, observations, inferences, assumptions, and open questions. Provide 3 differentiated concepts, not one vague direction. Each concept must include:

- English name and Chinese name.
- Design style, based on the reference image's style language or a deliberate adaptation from it.
- Market positioning.
- Obverse design.
- Reverse design.
- UV color realization: dominant print colors, accent colors, color-on-metal feasibility, and colors that may need caution.
- Commercial selling points.
- Risk reminder and mitigation when relevant.

End Stage 1 with a recommended concept and why it is the strongest fit for the material, market, and production constraints. If the recommendation depends on an assumption, name that assumption.

Do not create images in this stage. Do not design line-level white channel, relief, crop, or CMYK production details in this stage. Stage 1 may mention broad production mood, but detailed implementation belongs to Stage 3 and Stage 4. Stop and ask the user to choose a concept or provide revisions.

## Stage 2: Visual Mockups

After concept selection, create front and reverse mockups only. Mockups may show:

- Physical metal rim, bevel, thickness, lighting, shadows, and display texture.
- Simulated relief and UV gloss for visual confirmation.

Stage 2 must explicitly define the border identity before the user approves the mockup:

- Finished coin size, for example 40 mm round.
- Physical metal border width, normally approximately 1 mm unless the user or factory specifies another value.
- Inner CMYK print area, normally approximately 38 mm for a 40 mm round coin with a 1 mm metal border.
- Physical metal border: non-printing structure such as outer rim, coin edge, bevel, thickness, and physical raised rim.
- Printed decorative border: artwork inside the metal border, such as ornamental rings, text bands, pattern bands, rays, inner frames, texture borders, and circular motifs.

Printed decorative borders must be designed as part of the inner CMYK print area and must be preserved in Stage 3. Do not approve a Stage 2 mockup if it is unclear which circular edge is physical metal and which circular edge is printed decoration.

Check spelling, crop, main visual clarity, detail hierarchy, viewing readability, cultural risk, and infringement risk. Stop for approval or visual revisions.

After approval, the confirmed visual mockup must become a real local project file before Stage 3. If the user approved a normal local image file, save it as `concept/stage2-confirmed-mockup.png` and write `concept/stage2_confirmed_mockup.json` with:
=======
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
>>>>>>> 050f76fa85d5f842d0e019682fdc47d7b698c718

```bash
python scripts/init_uv_coin_project.py <project-name> --size-mm <size> --shape <shape> --white-channel-mode <flat_white_support|raised_white_build>
python scripts/confirm_stage2_mockup.py <project-folder> --source <approved-local-mockup.png>
```

<<<<<<< HEAD
If the approved mockup was created by the built-in image workflow, recover the actual generated output from local generated files or session payloads. Stage it outside the product folder first, then approve only the user-confirmed candidate into `concept/`:

```bash
python scripts/capture_builtin_imagegen_outputs.py <project-folder> --after <timestamp> --prompt-contains "<project keyword>"
python scripts/capture_builtin_imagegen_outputs.py <project-folder> --after <timestamp> --prompt-contains "<project keyword>" --single-index <n> --single-output-name stage2-confirmed-mockup.candidate.png
python scripts/capture_builtin_imagegen_outputs.py <project-folder> --approve-candidate <candidate_manifest.json> --approve-single-to <project-folder>/concept/stage2-confirmed-mockup.png --write-stage2-record
```

If the listed candidate is not the exact approved mockup, reject and delete it:

```bash
python scripts/capture_builtin_imagegen_outputs.py <project-folder> --reject-candidate <candidate_manifest.json>
```

Do not use screenshots, the original reference image, regenerated approximations, Gemini, or another external image service as a substitute unless the user explicitly asks for that provider.

## Stage 3: Inner CMYK Print Layers and Raised Relief Strategy
=======
For standard/series pairs, use sibling names such as `<theme>-standard` and `<theme>-series`. Each package must lock and QA its own approved edition. If no readable local PNG/JPEG/WEBP exists, stop; do not substitute the original reference, a screenshot, or a regenerated approximation.

## Stage 3 — CMYK Masters and White-Channel Strategy
>>>>>>> 050f76fa85d5f842d0e019682fdc47d7b698c718

The commands below apply only to a centered circular UV print area. For shaped, pierced, curved, or other non-circular areas, stop until the factory provides its die/cutline/relief template and accepted file specification. For non-UV projects, use a factory-specific production plan instead of this Stage 3/4 layer pipeline.

<<<<<<< HEAD
- Front CMYK Color Print Layer.
- Reverse CMYK Color Print Layer.
- No physical metal rim, blank coin edge, 3D thickness, shadow, lighting, or display background.
- Printed decorative borders inside the metal border must remain.
- For a 40 mm round coin with a 1 mm physical metal border, the CMYK print artwork is the centered inner 38 mm circle. Use another inner diameter only if the project or factory specifies a different metal border width.

Mandatory source-lock: the CMYK master must use `concept/stage2-confirmed-mockup.png` as the source image. Do not create CMYK masters from prompt text alone. Before generating Stage 3 files, run:
=======
### A. Verify and Isolate the Approved Source
>>>>>>> 050f76fa85d5f842d0e019682fdc47d7b698c718

```bash
python scripts/verify_stage3_ready.py <project-folder>
python scripts/prepare_stage3_reference_sources.py <project-folder>
```

Use the confirmed mockup and matching side-isolated source as visible inputs. Side crops are references only, never final artwork.

<<<<<<< HEAD
Formal CMYK masters must be generated with an AI image generation/editing tool using the confirmed mockup, and the side reference source when used, as the source/reference image. This is fidelity-first image-to-production conversion, not a new design. Preserve the approved subject count, object count, poses, proportions, text, typography path, layout, scale, circular center, full inner print field, background texture, relief shading, and visual style. The complete artwork inside the physical metal border remains printable content, including colored backgrounds, printed decorative borders, text bands, rays, texture, ornaments, and UV color accents. Remove only the physical metal outer rim, blank coin edge, bevel, display lighting, shadows, thickness, and external background. Do not remove printed decorative rings or pattern bands merely because they are circular. Do not improve, beautify, simplify, reinterpret, redraw, replace, rebalance, make more readable, change contrast, reduce detail, add detail, or create a new production-safe version during Stage 3.

Stage 3 generated images must be captured as local files before approval. A chat-visible image is only a preview until the plugin captures the actual PNG. Unapproved generated images must stay outside the product folder. Before using built-in image generation, record the current timestamp. After generation, list only the relevant outputs by filtering with project words from the prompt:

```bash
python scripts/capture_builtin_imagegen_outputs.py <project-folder> --after <timestamp> --prompt-contains "<project keyword>"
```

The capture script checks both `$CODEX_HOME/generated_images` and Codex session logs. If the listed files include the selected front and reverse outputs, stage them as temporary candidates:

```bash
python scripts/capture_builtin_imagegen_outputs.py <project-folder> --after <timestamp> --prompt-contains "<project keyword>" --front-index <n> --reverse-index <m>
```

The staging command prints a `candidate_manifest.json` path and candidate image paths in the OS temp folder. Show or inspect those candidate images. Do not copy them into `production/` yet.

Transparent PNGs may appear on a black, white, or checkerboard background depending on the viewer. Do not use the chat preview alone as transparency proof. After staging candidates and after any geometry lock, generate proof previews:

```bash
python scripts/capture_builtin_imagegen_outputs.py <project-folder> --make-transparency-proof <candidate_manifest.json>
```

Show the generated proof previews with the candidate images. The proof preview composites the candidate over a colored checkerboard and writes alpha data into the candidate manifest. The proof is QA evidence only, not a production layer. If the proof does not show the checkerboard outside the circular print area, or if the alpha report shows non-transparent corners, reject and delete the candidate.

If the user rejects the candidate pair, or if inspection finds a baked checkerboard, white square, wrong alpha, wrong composition, white edge, black/dark physical rim, visible circular trim stroke, halo, deleted printed decorative border, or other defect, delete the candidate files:

```bash
=======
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
>>>>>>> 050f76fa85d5f842d0e019682fdc47d7b698c718
python scripts/capture_builtin_imagegen_outputs.py <project-folder> --reject-candidate <candidate_manifest.json>
python scripts/capture_builtin_imagegen_outputs.py <project-folder> --approve-candidate <candidate_manifest.json>
```

<<<<<<< HEAD
Approval copies the final files into `production/front_CMYK_Color_Print_Layer.png` and `production/reverse_CMYK_Color_Print_Layer.png`, writes `qa/builtin_imagegen_capture_manifest.json`, and deletes the temporary candidate files. The capture manifest is QA evidence, not a production layer. If the script finds no matching generated files or session payloads, treat that built-in generation attempt as failed and regenerate with the built-in image tool, then capture immediately. Do not ask the user to approve an unsaved preview as production, and do not switch to another image tool just to save an image.

After capture, inspect the candidate PNG before approval. If the outside area is a baked checkerboard, white square, gray field, color field, or any other opaque background, the file is not a valid transparent CMYK master. Reject and delete the candidate, then regenerate with real transparent exterior and capture again.

Prevent edge defects during generation. Tell the AI tool to create a flat, top-down inner print disk with full-bleed artwork extending to the final CMYK print circle. The AI output must not contain a white/pale physical rim, black/dark physical rim, visible circular trim stroke, gray haze, leftover studio background, missing background near the print edge, or an outer halo. Intentional printed decorative rings inside the print area are allowed and should remain. If the confirmed mockup is angled or perspective-rendered, convert it to an orthographic top-down circular print layer while preserving the approved layout and artwork identity.

Do not use script crop, thresholding, background removal, or manual cutouts as final CMYK masters. Local scripts may create reference crops or QA checks only. If a reference crop is created, store it outside the final production layer names and label it as a draft/reference.

Output CMYK masters as PNG files on a 1:1 square canvas. The printable area must be a centered true circle, not an ellipse, perspective coin face, or non-square crop. Outside the print circle must be transparent with no white border, black border, dark stroke, white fringe, halo, or semi-transparent feathered edge. For normal 40 mm round coins, use a 40 mm canvas with the centered 38 mm CMYK print circle unless the factory requests a 38 mm-only canvas. After the AI output already has full-bleed print artwork with no real light/dark physical-rim edge, apply the standard hard circular alpha geometry lock to fix the exact canvas, center, and radius. Do not use geometry locking to hide a defective edge ring inside the artwork; regenerate or edit the CMYK master first.

Distinguish preview whiteness from real artwork whiteness. A transparent exterior may preview as white in some apps, but the alpha must be 0. A visible white ring or physical rim remnant inside the printable circle is actual artwork and means Stage 3 is not ready for approval. A deliberate printed decorative border inside the print area is acceptable only when it was part of the approved Stage 2 design.

Save the AI prompt(s) in `production/stage3_cmyk_ai_prompt.md`. Record the source image, side reference source paths when used, AI tool/method, prompt file, front output, reverse output, and canvas size in `production/cmyk_source_manifest.json`. The required manifest method is `ai_image_generation_from_confirmed_mockup`, and the source image should be `concept/stage2-confirmed-mockup.png`.

Run Stage 3 CMYK-only QA before asking for approval:
=======
Only user-approved candidates enter `production/`. If no output is discoverable, regenerate with the built-in image tool and capture immediately; do not silently switch providers.

### D. Normalize, Record, Check

Normalize only after confirming the artwork itself is full-bleed and has no real pale rim:
>>>>>>> 050f76fa85d5f842d0e019682fdc47d7b698c718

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

<<<<<<< HEAD
- Elements entering the channel.
- Elements excluded from the channel.
- Colors needing white support.
- Physical metal border versus printed decorative border handling.
- Production risks and simplification notes.
=======
Create same-size black templates:
>>>>>>> 050f76fa85d5f842d0e019682fdc47d7b698c718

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
