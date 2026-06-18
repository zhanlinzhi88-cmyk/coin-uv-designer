# Fast UV Coin Workflow

Use this staged workflow unless the user explicitly asks for direct production files or final delivery.

## Stage 0: Brief Review

Confirm or record:

- Production process: UV print, metal base, plating color, finish, and whether white ink is raised.
- Size and shape: round, shaped, cutout, curved, or other.
- Reference usage: core element, style reference, mood reference, front reference, reverse reference, or process reference.
- Target market: Europe, North America, gift market, premium collector market, tourist market, event market, or brand client.
- Required text: exact spelling, dates, motto, edition text, legal text, and language.
- User preferences: style, subject, color direction, finish, and must-avoid elements.

Assess:

- Copyright, IP, portrait, brand, official emblem, coat-of-arms, sports logo, and government badge risk.
- Religious, political, racial, war, historical trauma, extremist symbol, and cultural risk.
- Detail capacity at the target size, especially 40 mm, 45 mm, and 50 mm coins.
- UV color risk on the chosen metal base.

## Stage 1: Three Concept Proposals

Provide 3 differentiated concepts. Each concept must include:

- English name and Chinese name.
- Market positioning.
- Obverse design.
- Reverse design.
- UV color risk.
- White raised relief strategy direction.
- Commercial selling points.

Do not create images in this stage. Stop and ask the user to choose a concept or provide revisions.

## Stage 2: Visual Mockups

After concept selection, create front and reverse mockups only. Mockups may show:

- Metal rim, bevel, thickness, lighting, shadows, and display texture.
- Simulated relief and UV gloss for visual confirmation.

Check spelling, crop, main visual clarity, detail density, cultural risk, and infringement risk. Stop for approval or visual revisions.

After approval, the confirmed visual mockup must become a real local project file before Stage 3. Save it as `concept/stage2-confirmed-mockup.png` and write `concept/stage2_confirmed_mockup.json` with:

```bash
python scripts/confirm_stage2_mockup.py <project-folder> --source <approved-local-mockup.png>
```

If the approved mockup only exists as an in-chat preview and no local image file is available, stop and ask the user to save or upload that exact confirmed mockup. Do not use screenshots, the original reference image, regenerated approximations, Gemini, or another external image service as a substitute unless the user explicitly asks for that provider.

## Stage 3: CMYK Masters and Raised Relief Strategy

After mockup approval, create flat production masters:

- Front CMYK Color Print Layer.
- Reverse CMYK Color Print Layer.
- No coin rim, blank edge, 3D thickness, shadow, lighting, or display background.

Mandatory source-lock: the CMYK master must use `concept/stage2-confirmed-mockup.png` as the source image. Do not create CMYK masters from prompt text alone. Before generating Stage 3 files, run:

```bash
python scripts/verify_stage3_ready.py <project-folder>
```

If the confirmed local mockup file or confirmation record is missing, stop. Do not switch to another image provider or external service to work around the missing file.

If the confirmed mockup shows front and reverse together, first create side-isolated reference sources:

```bash
python scripts/prepare_stage3_reference_sources.py <project-folder>
```

Use `concept/stage3-front-source-reference.png` as the image input for the front CMYK prompt and `concept/stage3-reverse-source-reference.png` as the image input for the reverse CMYK prompt. These files are derived from the confirmed mockup and are reference inputs only, not final CMYK masters. Do not rely on prompt text alone to make the model choose left or right from a paired image.

Formal CMYK masters must be generated with an AI image generation/editing tool using the confirmed mockup, and the side reference source when used, as the source/reference image. This is fidelity-first image-to-production conversion, not a new design. Preserve the approved subject count, object count, poses, proportions, text, typography path, layout, scale, circular center, full inner print field, background texture, relief shading, and visual style. The complete artwork inside the metal rim remains printable content, including colored backgrounds, text bands, rays, texture, ornaments, and UV color accents. Remove only the metal outer rim, blank coin edge, bevel, display lighting, shadows, thickness, and external background. Do not improve, beautify, simplify, reinterpret, redraw, replace, rebalance, make more readable, change contrast, reduce detail, add detail, or create a new production-safe version during Stage 3.

Stage 3 generated images must be captured as local files before approval. A chat-visible image is only a preview until the plugin captures the actual PNG. Unapproved generated images must stay outside the product folder. Before using built-in image generation, record the current timestamp. After generation, run:

```bash
python scripts/capture_builtin_imagegen_outputs.py <project-folder> --after <timestamp>
```

The capture script checks both `$CODEX_HOME/generated_images` and Codex session logs. If the listed files include the selected front and reverse outputs, stage them as temporary candidates:

```bash
python scripts/capture_builtin_imagegen_outputs.py <project-folder> --after <timestamp> --front-index <n> --reverse-index <m>
```

The staging command prints a `candidate_manifest.json` path and candidate image paths in the OS temp folder. Show or inspect those candidate images. Do not copy them into `production/` yet.

If the user rejects the candidate pair, or if inspection finds a baked checkerboard, white square, wrong alpha, wrong composition, white edge, or other defect, delete the candidate files:

```bash
python scripts/capture_builtin_imagegen_outputs.py <project-folder> --reject-candidate <candidate_manifest.json>
```

Only after the user confirms the candidate pair, approve it into `production/`:

```bash
python scripts/capture_builtin_imagegen_outputs.py <project-folder> --approve-candidate <candidate_manifest.json>
```

Approval copies the final files into `production/front_CMYK_Color_Print_Layer.png` and `production/reverse_CMYK_Color_Print_Layer.png`, writes the capture manifest, and deletes the temporary candidate files. If the script finds no generated files or session payloads, treat that built-in generation attempt as failed and regenerate with the built-in image tool, then capture immediately. Do not ask the user to approve an unsaved preview as production, and do not switch to another image tool just to save an image.

After capture, inspect the candidate PNG before approval. If the outside area is a baked checkerboard, white square, gray field, or any other opaque background, the file is not a valid transparent CMYK master. Reject and delete the candidate, then regenerate with a flat removable chroma-key exterior or real transparent exterior and capture again.

Prevent edge defects during generation. Tell the AI tool to create a flat, top-down print disk with full-bleed artwork extending to and slightly beyond the final circular trim. The AI output must not contain a white/pale ring, gray haze, leftover studio background, missing background near the trim, or a visible outer halo. If the confirmed mockup is angled or perspective-rendered, convert it to an orthographic top-down circular print layer while preserving the approved layout and artwork identity.

Do not use script crop, thresholding, background removal, or manual cutouts as final CMYK masters. Local scripts may create reference crops or QA checks only. If a reference crop is created, store it outside the final production layer names and label it as a draft/reference.

Output CMYK masters as PNG files on a 1:1 square canvas. The printable area must be a centered true circle, not an ellipse, perspective coin face, or non-square crop. Outside the circle must be transparent with no white border, no white fringe, and no semi-transparent feathered edge. After the AI output already has full-bleed artwork with no real white/pale artwork ring, apply the standard hard circular alpha geometry lock to fix the exact canvas, center, and radius. Do not use geometry locking to hide a defective white ring inside the artwork; regenerate or edit the CMYK master first.

Distinguish preview whiteness from real artwork whiteness. A transparent exterior may preview as white in some apps, but the alpha must be 0. A visible white ring inside the printable circle is actual artwork and means Stage 3 is not ready for approval.

Save the AI prompt(s) in `production/stage3_cmyk_ai_prompt.md`. Record the source image, side reference source paths when used, AI tool/method, prompt file, front output, reverse output, and canvas size in `production/cmyk_source_manifest.json`. The required manifest method is `ai_image_generation_from_confirmed_mockup`, and the source image should be `concept/stage2-confirmed-mockup.png`.

Run Stage 3 CMYK-only QA before asking for approval:

```bash
python scripts/qa_uv_layers.py <project-folder> --stage cmyk --strict-png
```

This writes `qa/uv_layer_qa_report_cmyk.md`.

Write the Raised Relief Strategy before creating final white channels. Specify:

- Elements entering the channel.
- Elements excluded from the channel.
- Colors needing white support.
- Production risks and simplification notes.

Stop for approval or production-layer revisions.

## Stage 4: White Raised Relief Channels

After CMYK and strategy approval, create:

- Front White / Raised Relief Channel.
- Reverse White / Raised Relief Channel.

Channels must be derived from the matching approved CMYK masters. They may select existing text, outlines, highlights, and key structures, but must not add new design elements or recompose the artwork. If the CMYK master still has white edge, wrong circle, missing background, or layout defects, stop and remake Stage 3 before creating the channel.

Final channels must be pure black/white binary art, manually strategy-filtered or vector-redrawn. This is a raised relief/white ink construction map, not a black-and-white version of the artwork. White means the UV printer lays down white/raised ink; black means no white/raised ink. Do not deliver raw grayscale, desaturation, threshold, edge detection, or cutout output as final channel art.

Automated extraction is a draft only. Before approval, visually check that the channel follows the Raised Relief Strategy: named text and main structures are present, background texture and tiny particles are excluded, the circular edge/rim is not selected, and the white coverage is neither too sparse to function nor too broad for stable UV build-up.

Create each white channel on the exact same canvas as its CMYK master. Same side CMYK and channel must share width, height, center point, scale, rotation, text position, and artwork position. White means print white ink / raised relief; black means no channel. No gray, color, gradient, semi-transparency, shadow, metallic texture, or re-rendered composition is allowed.

## Stage 5: QA and Factory Handoff

Run the UV layer QA script when local image tools are available:

```bash
python scripts/qa_uv_layers.py <project-folder> --stage full --strict-png
```

This writes `qa/uv_layer_qa_report_full.md`.

Prepare bilingual factory notes with:

- Project name.
- Market positioning.
- Design concept.
- Obverse and reverse design descriptions.
- Material and process recommendations.
- UV channel instructions.
- Production notes.
- Commercial value and collectability.
- QA result and unresolved manual risks.
- Confirmed CMYK source image path and AI generation method from `production/cmyk_source_manifest.json`.
