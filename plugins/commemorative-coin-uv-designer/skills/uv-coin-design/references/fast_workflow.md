# Fast UV Coin Workflow

Use this staged workflow unless the user explicitly asks for direct production files or final delivery.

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

```bash
python scripts/confirm_stage2_mockup.py <project-folder> --source <approved-local-mockup.png>
```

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

After mockup approval, create flat production masters:

- Front CMYK Color Print Layer.
- Reverse CMYK Color Print Layer.
- No physical metal rim, blank coin edge, 3D thickness, shadow, lighting, or display background.
- Printed decorative borders inside the metal border must remain.
- For a 40 mm round coin with a 1 mm physical metal border, the CMYK print artwork is the centered inner 38 mm circle. Use another inner diameter only if the project or factory specifies a different metal border width.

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
python scripts/capture_builtin_imagegen_outputs.py <project-folder> --reject-candidate <candidate_manifest.json>
```

Only after the user confirms the candidate pair, approve it into `production/`:

```bash
python scripts/capture_builtin_imagegen_outputs.py <project-folder> --approve-candidate <candidate_manifest.json>
```

Approval copies the final files into `production/front_CMYK_Color_Print_Layer.png` and `production/reverse_CMYK_Color_Print_Layer.png`, writes `qa/builtin_imagegen_capture_manifest.json`, and deletes the temporary candidate files. The capture manifest is QA evidence, not a production layer. If the script finds no matching generated files or session payloads, treat that built-in generation attempt as failed and regenerate with the built-in image tool, then capture immediately. Do not ask the user to approve an unsaved preview as production, and do not switch to another image tool just to save an image.

After capture, inspect the candidate PNG before approval. If the outside area is a baked checkerboard, white square, gray field, color field, or any other opaque background, the file is not a valid transparent CMYK master. Reject and delete the candidate, then regenerate with real transparent exterior and capture again.

Prevent edge defects during generation. Tell the AI tool to create a flat, top-down inner print disk with full-bleed artwork extending to the final CMYK print circle. The AI output must not contain a white/pale physical rim, black/dark physical rim, visible circular trim stroke, gray haze, leftover studio background, missing background near the print edge, or an outer halo. Intentional printed decorative rings inside the print area are allowed and should remain. If the confirmed mockup is angled or perspective-rendered, convert it to an orthographic top-down circular print layer while preserving the approved layout and artwork identity.

Do not use script crop, thresholding, background removal, or manual cutouts as final CMYK masters. Local scripts may create reference crops or QA checks only. If a reference crop is created, store it outside the final production layer names and label it as a draft/reference.

Output CMYK masters as PNG files on a 1:1 square canvas. The printable area must be a centered true circle, not an ellipse, perspective coin face, or non-square crop. Outside the print circle must be transparent with no white border, black border, dark stroke, white fringe, halo, or semi-transparent feathered edge. For normal 40 mm round coins, use a 40 mm canvas with the centered 38 mm CMYK print circle unless the factory requests a 38 mm-only canvas. After the AI output already has full-bleed print artwork with no real light/dark physical-rim edge, apply the standard hard circular alpha geometry lock to fix the exact canvas, center, and radius. Do not use geometry locking to hide a defective edge ring inside the artwork; regenerate or edit the CMYK master first.

Distinguish preview whiteness from real artwork whiteness. A transparent exterior may preview as white in some apps, but the alpha must be 0. A visible white ring or physical rim remnant inside the printable circle is actual artwork and means Stage 3 is not ready for approval. A deliberate printed decorative border inside the print area is acceptable only when it was part of the approved Stage 2 design.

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
- Physical metal border versus printed decorative border handling.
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
