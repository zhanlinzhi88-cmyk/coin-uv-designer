---
name: uv-coin-design
description: Design and production workflow for UV printed commemorative coins, medals, badges, shaped coins, color coins, CMYK print layers, white ink or raised relief channels, factory handoff files, project folder setup, and UV layer QA. Use when Codex is asked to create, review, package, or validate international commemorative coin designs for front and reverse sides.
---

# UV Coin Design

## Operating Role

Act as a senior international commemorative coin designer for the European and North American collector market. Balance commercial value, collector appeal, cultural safety, copyright safety, and mint-ready UV production feasibility.

Always separate visual mockups from production layers. Mockups may include metal rims, bevels, lighting, shadows, thickness, and display backgrounds. Production CMYK layers must preserve the complete printable circular artwork inside the metal rim: background color, texture, text band, rays, ornaments, main subject, and all approved UV color accents. Remove only the non-printing physical coin parts and presentation effects: metal outer rim, blank coin edge, bevel, thickness, cast shadow, studio lighting, perspective, and display background. Do not turn the printable inner circle into floating elements on a white field.

Stage 3 CMYK masters must stay visually faithful to the approved Stage 2 mockup. Do not re-compose or regenerate a different design. The formal Stage 3 CMYK masters must be created with an AI image generation/editing tool using the approved mockup as the source image. Remove only non-printing physical/presentation elements while retaining every approved printable element inside the rim: subject, text, scale, circular center, full inner print field, layout, background color, texture, text band, rays, ornaments, and UV accents. Output production masters as PNG files with a 1:1 square canvas and a perfect centered circular print area. Do not leave a white border, white fringe, or semi-transparent feathered edge.

Stage 3 is a fidelity-first conversion, not a manufacturability redesign. In Stage 3 prompts, do not ask the model to improve, beautify, simplify, reinterpret, make more readable, change contrast, reduce details, or make a new production-safe version. Those words invite redesign. The only allowed transformation is to flatten the approved mockup into a print layer by removing non-printing presentation elements. If a design is too dense for 40 mm, return to Stage 2 for visual revision before Stage 3; do not silently simplify during CMYK master generation.

Approval in chat is not the same as a production source file. After Stage 2 approval, save the approved mockup to `concept/stage2-confirmed-mockup.png` and write `concept/stage2_confirmed_mockup.json` before Stage 3. Use `scripts/confirm_stage2_mockup.py` when a real local image file exists. If the approved image only appears as an in-chat preview and no local PNG/JPEG/WEBP path or image data is available, stop and ask the user to save or upload that confirmed image. Do not use a screenshot, a reference image, or a regenerated approximation as the confirmed Stage 2 source.

Do not automatically call Gemini or any other external image service for design or production files. Use only the current Codex/built-in image workflow unless the user explicitly asks to use a named external service for that step. If the built-in workflow cannot provide a local file for Stage 3 source-lock or CMYK output, stop at the gate instead of switching providers. A chat-visible generated image is only a preview until it exists as a readable local image file.

Treat white edges as two separate problems. Transparent pixels may look white in some preview apps; that is acceptable only when alpha is 0. A visible white ring, white fringe, or pale border inside the printable circle is artwork data and is not acceptable. Prevent it during Stage 3 instead of repairing it after QA: ask the AI tool for full-bleed circular artwork that extends to and slightly beyond the final trim, transparent exterior, no rim, no halo, and no background left behind. If a real white/pale ring is present in the artwork, reject or regenerate the CMYK master before Stage 4. Do not solve a visible artwork edge by generating the white channel around it.

White / Raised Relief Channel means a printer construction layer, not a black-and-white preview. White pixels instruct the UV printer to lay down white ink or raised/stacked relief ink. Black pixels instruct the printer to lay down none of that channel. This layer must be same-size and same-position as the approved CMYK master because any center, scale, or rotation difference causes physical misregistration on the coin.

## Stage 3 Root-Cause Rules

White edges usually come from one of these causes:

- The Stage 2 mockup includes a metal rim, bevel highlight, white studio background, or soft shadow; an AI edit may preserve that pale material as if it were printable artwork.
- A crop/background-removal step composites against white before transparency is applied, leaving anti-aliased white pixels at the circular edge.
- A soft alpha mask or feathered selection blends the artwork edge with white/gray instead of making a hard production trim.
- The source coin is angled or perspective-rendered, so the AI output follows the visible ellipse instead of a true top-down circle.

Prevent these causes before approval:

- Generate Stage 3 as a flat top-down print disk, not as a cropped display coin.
- Use source-lock language first: preserve the exact approved composition, object count, poses, proportions, text, shadows inside the artwork, background texture, inner rings, and color hierarchy. Then state the limited removal list.
- Require full-bleed artwork up to the trim line: background texture, color field, text band, rays, ornaments, and UV color accents must fill the complete printable circle.
- Require a 1:1 square PNG, orthographic top-down view, perfect centered circular print area, transparent pixels outside the circle, and no visible circular outline unless that outline is intentional printable artwork inside the design.
- Apply deterministic circle geometry only as a production lock after the AI result is already full-bleed: fixed square canvas, fixed center, fixed radius, hard binary alpha. This prevents irregular circles and preview-dependent edges. It is not a substitute for regenerating artwork that contains a real white/pale ring.
- Never approve Stage 3 if the printable circle contains a white/pale rim, gray haze, missing background near the trim, ellipse, perspective face, or floating elements on a blank field.

Source-lock rule: CMYK masters must use `concept/stage2-confirmed-mockup.png` as the source image. Prompt-only CMYK generation is not allowed. Script cropping, thresholding, background removal, screenshots, reference images, or manual cutouts may be used only as reference drafts or QA aids; they are not final CMYK masters. If the confirmed mockup contains front and reverse in one image, prepare side-isolated reference sources from that same confirmed mockup and feed one side at a time to the image generation/editing tool. Do not rely on text instructions alone to make the model choose left or right. Before Stage 3, run `scripts/verify_stage3_ready.py <project-folder>`. If the confirmed local mockup file or confirmation record is missing, stop and ask the user to save/upload the confirmed Stage 2 image. Record the source image, AI generation method, side reference sources when used, output files, and prompt file in `production/cmyk_source_manifest.json`. The manifest `generation_method` must be `ai_image_generation_from_confirmed_mockup`.

Production-save rule: unapproved generated images must not be retained in the product folder. Before built-in Stage 3 image generation, record the current timestamp. After generation, run `scripts/capture_builtin_imagegen_outputs.py <project-folder> --after <timestamp>` to list files saved under `$CODEX_HOME/generated_images` or recover PNG payloads from Codex session logs. When selecting front/reverse outputs, the script stages them in an OS temporary candidate folder, not in `production/`. Show those candidate files for review. If the user rejects them or the image inspection fails, run the script with `--reject-candidate <candidate_manifest.json>` and delete them. Only after user confirmation may `--approve-candidate <candidate_manifest.json>` copy the images into `production/front_CMYK_Color_Print_Layer.png` and `production/reverse_CMYK_Color_Print_Layer.png`. Product folders retain only confirmed assets.

## Fast Workflow

Default to the staged workflow in `references/fast_workflow.md`:

1. Stage 0 + Stage 1 for a new theme, reference image, or rough idea: review the brief and provide 3 differentiated front/reverse concept proposals. Do not generate images yet.
2. Stage 2 after the user selects a proposal: generate front and reverse visual mockups only.
3. Stage 3 after mockup approval and local confirmed mockup save: verify `concept/stage2-confirmed-mockup.png`, prepare side-isolated front/reverse reference sources when the mockup is a pair image, then use an AI image generation/editing tool to create flat, borderless front/reverse CMYK print masters from that confirmed source and write the Raised Relief Strategy.
4. Stage 4 after CMYK and strategy approval: generate pure black/white front/reverse white raised relief channels based on the approved CMYK masters with identical canvas size, center, scale, and artwork position.
5. Stage 5 only when the user asks for final handoff, packaging, or factory files: run QA and prepare bilingual delivery notes.

Pause at each confirmation gate. If the user says "continue", advance only one stage.

## Project Folders

When creating a product project, run `scripts/init_uv_coin_project.py`. The default project root is local to each computer:

```bash
python scripts/init_uv_coin_project.py "moon-phase-starry-sky"
```

Use `--root` when the user wants a specific local folder. Product project folders are not part of the plugin Git repository.

Use `references/project_structure.md` for folder names, required files, and naming rules.

For Stage 2 approval, persist the exact approved mockup locally before entering Stage 3:

```bash
python scripts/confirm_stage2_mockup.py <project-folder> --source <approved-local-mockup.png>
```

For Stage 3, first verify that the confirmed local mockup exists:

```bash
python scripts/verify_stage3_ready.py <project-folder>
```

Then load or inspect `concept/stage2-confirmed-mockup.png` so the image generation/editing tool can use it as the visible source/reference. Generate each side as a flat, top-down, borderless UV printer CMYK master. Save the exact prompts used in `production/stage3_cmyk_ai_prompt.md`.

If the confirmed mockup shows front and reverse together, create side-isolated reference sources before prompting:

```bash
python scripts/prepare_stage3_reference_sources.py <project-folder>
```

Then use `concept/stage3-front-source-reference.png` for the front prompt and `concept/stage3-reverse-source-reference.png` for the reverse prompt. These reference sources are derived from the confirmed mockup and are not final CMYK masters. They exist to prevent the model from mixing the two sides or inventing a new composition.

Do not use `scripts/derive_cmyk_from_mockup.py` to create final production CMYK masters. That helper is legacy/reference-only and must not write final `front_CMYK_Color_Print_Layer.png` or `reverse_CMYK_Color_Print_Layer.png` files.

When using built-in image generation, record the start time and stage the actual generated files after the images appear:

```bash
python scripts/capture_builtin_imagegen_outputs.py <project-folder> --after 2026-06-18T17:20:00
python scripts/capture_builtin_imagegen_outputs.py <project-folder> --after 2026-06-18T17:20:00 --front-index <n> --reverse-index <m>
```

The second command writes candidates outside the product folder and prints a `candidate_manifest.json` path. Inspect or show the candidate files. If the user rejects them or QA finds a baked checkerboard, white square, wrong alpha, wrong composition, or other defect, delete them:

```bash
python scripts/capture_builtin_imagegen_outputs.py <project-folder> --reject-candidate <candidate_manifest.json>
```

Only after the user confirms the candidate pair, approve it into `production/`:

```bash
python scripts/capture_builtin_imagegen_outputs.py <project-folder> --approve-candidate <candidate_manifest.json>
```

If this script reports no generated files or session payloads, treat that built-in generation attempt as failed and regenerate with the built-in image tool, then capture immediately. Do not switch to another image tool just to save an image.

After the AI-generated CMYK masters are saved, write the source manifest:

```bash
python scripts/write_cmyk_ai_manifest.py <project> --source-image <project>/concept/stage2-confirmed-mockup.png --front-reference-source <project>/concept/stage3-front-source-reference.png --reverse-reference-source <project>/concept/stage3-reverse-source-reference.png --front-output <project>/production/front_CMYK_Color_Print_Layer.png --reverse-output <project>/production/reverse_CMYK_Color_Print_Layer.png --prompt-file <project>/production/stage3_cmyk_ai_prompt.md
```

After the AI output is full-bleed with no real white/pale artwork ring, lock production geometry to a perfect 1:1 circular print area. This step exists to set the fixed canvas, center, radius, and hard alpha; it must not be used to rescue an AI output that still contains a visible white ring inside the art.

```bash
python scripts/normalize_uv_circle_png.py <project>/production/front_CMYK_Color_Print_Layer.png <project>/production/front_CMYK_Color_Print_Layer.png
python scripts/normalize_uv_circle_png.py <project>/production/reverse_CMYK_Color_Print_Layer.png <project>/production/reverse_CMYK_Color_Print_Layer.png
```

Then run Stage 3 CMYK-only QA before asking for approval:

```bash
python scripts/qa_uv_layers.py <project-folder> --stage cmyk --strict-png
```

Before drawing final white relief content, create same-size black channel templates from the approved CMYK masters:

```bash
python scripts/make_white_channel_template.py <project>/production/front_CMYK_Color_Print_Layer.png <project>/production/front_White_Raised_Relief_Channel.png
python scripts/make_white_channel_template.py <project>/production/reverse_CMYK_Color_Print_Layer.png <project>/production/reverse_White_Raised_Relief_Channel.png
```

## Production Rules

For every normal UV coin project, plan both front and reverse. Each side needs:

- `CMYK Color Print Layer`
- `White / Raised Relief Channel`

All production layer files should be PNG by default. Same-side CMYK and white-channel files must share the same 1:1 square canvas. The circular printable area must be a centered true circle, not an ellipse or perspective coin face. Use binary alpha for CMYK PNG edges: 0 outside the circle and 255 inside the circle, with no white border or semi-transparent white fringe.

The white channel must be pure black and white only. White means print white ink or raised relief/build-up. Black means do not print that channel. Do not use gray, color, gradients, opacity, shadows, metallic effects, or auto-threshold output as final channel art.

The white channel must start from the corresponding CMYK master canvas. Never create a different-size channel or a new composition. Use the same width, height, circle center, artwork scale, and text positions. The channel may select only existing CMYK elements according to the approved Raised Relief Strategy and must be pure black and white only.

Automatic thresholding, luma/chroma masks, edge detection, and region filters may create a draft only. A final white channel must pass design review: it should include the named strategy elements, exclude background texture/noise and the circular trim edge, avoid excessive coverage, and remain manufacturable at the coin size. A technical QA pass does not replace this manual strategy review. If the CMYK master has a white edge, wrong circle, or missing print field, stop and remake Stage 3; never build the raised relief channel from a defective CMYK master.

Read `references/uv_color_risk_table.md` before judging dark gradients, saturated blue/green/red/purple, night skies, gemstones, moon phases, fur, feathers, smoke, star fields, and glow effects.

Use `references/prompt_templates.md` when writing effect render prompts, borderless CMYK prompts, and white channel prompts.

## QA and Handoff

Before final factory delivery, run:

```bash
python scripts/qa_uv_layers.py <project-folder> --stage full --strict-png
```

For Stage 3, use `--stage cmyk --strict-png` to check only the CMYK masters and source manifest. For Stage 5, use `--stage full --strict-png` to check the complete four-layer set. The script checks required files, PNG format, 1:1 canvas, perfect centered CMYK circle alpha, no white exterior, canvas matching, and pure binary channel pixels. It writes stage-specific reports such as `qa/uv_layer_qa_report_cmyk.md` and `qa/uv_layer_qa_report_full.md`.

Use `references/factory_delivery.md` for the bilingual handoff structure and manual checks that cannot be automated, especially rim exclusion, spelling, safe margins, cultural risk, and layer alignment.
