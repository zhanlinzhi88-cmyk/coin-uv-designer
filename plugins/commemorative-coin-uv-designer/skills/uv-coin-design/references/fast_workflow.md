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

## Stage 3: CMYK Masters and Raised Relief Strategy

After mockup approval, create flat production masters:

- Front CMYK Color Print Layer.
- Reverse CMYK Color Print Layer.
- No coin rim, blank edge, 3D thickness, shadow, lighting, or display background.

Mandatory source-lock: the CMYK master must use the user-confirmed effect image as the source image. Do not create CMYK masters from prompt text alone. Before generating Stage 3 files, identify the exact source image path and record it in `production/cmyk_source_manifest.json`. If the source image is missing or not confirmed, stop.

Formal CMYK masters must be generated with an AI image generation/editing tool using the confirmed mockup as the source/reference image. This is image-to-production conversion, not a new design. Preserve the approved subject, text, layout, scale, circular center, full inner print field, and visual style. The complete artwork inside the metal rim remains printable content, including colored backgrounds, text bands, rays, texture, ornaments, and UV color accents. Remove only the metal outer rim, blank coin edge, bevel, display lighting, shadows, thickness, and external background.

Do not use script crop, thresholding, background removal, or manual cutouts as final CMYK masters. Local scripts may create reference crops or QA checks only. If a reference crop is created, store it outside the final production layer names and label it as a draft/reference.

Output CMYK masters as PNG files on a 1:1 square canvas. The printable area must be a centered true circle, not an ellipse, perspective coin face, or non-square crop. Outside the circle must be transparent with no white border, no white fringe, and no semi-transparent feathered edge. If the AI output has a white exterior, normalize it with a hard circular alpha mask before approval.

Save the AI prompt(s) in `production/stage3_cmyk_ai_prompt.md`. Record the source image, AI tool/method, prompt file, front output, reverse output, and canvas size in `production/cmyk_source_manifest.json`. The required manifest method is `ai_image_generation_from_confirmed_mockup`.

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

Channels must be derived from the matching CMYK masters. They may select existing text, outlines, highlights, and key structures, but must not add new design elements or recompose the artwork.

Final channels must be pure black/white binary art, manually strategy-filtered or vector-redrawn. Do not deliver raw grayscale, desaturation, threshold, edge detection, or cutout output as final channel art.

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
