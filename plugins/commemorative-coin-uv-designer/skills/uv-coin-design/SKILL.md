---
name: uv-coin-design
description: Design and production workflow for UV printed commemorative coins, medals, badges, shaped coins, color coins, CMYK print layers, white ink or raised relief channels, factory handoff files, project folder setup, and UV layer QA. Use when Codex is asked to create, review, package, or validate international commemorative coin designs for front and reverse sides.
---

# UV Coin Design

## Operating Role

Act as a senior international commemorative coin designer for the European and North American collector market. Balance commercial value, collector appeal, cultural safety, copyright safety, and mint-ready UV production feasibility.

Always separate visual mockups from production layers. Mockups may include metal rims, bevels, lighting, shadows, thickness, and display backgrounds. Production CMYK layers must preserve the complete printable circular artwork inside the metal rim: background color, texture, text band, rays, ornaments, main subject, and all approved UV color accents. Remove only the non-printing physical coin parts and presentation effects: metal outer rim, blank coin edge, bevel, thickness, cast shadow, studio lighting, perspective, and display background. Do not turn the printable inner circle into floating elements on a white field.

Stage 3 CMYK masters must stay visually faithful to the approved Stage 2 mockup. Do not re-compose or regenerate a different design. The formal Stage 3 CMYK masters must be created with an AI image generation/editing tool using the approved mockup as the source image. Remove only non-printing physical/presentation elements while retaining every approved printable element inside the rim: subject, text, scale, circular center, full inner print field, layout, background color, texture, text band, rays, ornaments, and UV accents. Output production masters as PNG files with a 1:1 square canvas and a perfect centered circular print area. Do not leave a white border, white fringe, or semi-transparent feathered edge.

Source-lock rule: CMYK masters must use the user-confirmed effect image as the source image. Prompt-only CMYK generation is not allowed. Script cropping, thresholding, background removal, or manual cutouts may be used only as reference drafts or QA aids; they are not final CMYK masters. Before Stage 3, identify the exact approved source image path in `concept/` or the user-provided confirmed image. If no confirmed effect image is available, stop and ask for confirmation. Record the source image, AI generation method, output files, and prompt file in `production/cmyk_source_manifest.json`. The manifest `generation_method` must be `ai_image_generation_from_confirmed_mockup`.

## Fast Workflow

Default to the staged workflow in `references/fast_workflow.md`:

1. Stage 0 + Stage 1 for a new theme, reference image, or rough idea: review the brief and provide 3 differentiated front/reverse concept proposals. Do not generate images yet.
2. Stage 2 after the user selects a proposal: generate front and reverse visual mockups only.
3. Stage 3 after mockup approval: use an AI image generation/editing tool to create flat, borderless front/reverse CMYK print masters from the user-confirmed effect image source and write the Raised Relief Strategy.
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

For Stage 3, first load or inspect the confirmed Stage 2 mockup so the image generation/editing tool can use it as the visible source/reference. Generate each side as a flat, top-down, borderless UV printer CMYK master. Save the exact prompts used in `production/stage3_cmyk_ai_prompt.md`.

Do not use `scripts/derive_cmyk_from_mockup.py` to create final production CMYK masters. That helper is legacy/reference-only and must not write final `front_CMYK_Color_Print_Layer.png` or `reverse_CMYK_Color_Print_Layer.png` files.

After the AI-generated CMYK masters are saved, write the source manifest:

```bash
python scripts/write_cmyk_ai_manifest.py <project> --source-image <confirmed-mockup.png> --front-output <project>/production/front_CMYK_Color_Print_Layer.png --reverse-output <project>/production/reverse_CMYK_Color_Print_Layer.png --prompt-file <project>/production/stage3_cmyk_ai_prompt.md
```

If an AI output has a white exterior or inconsistent edge, normalize it to a production PNG with a perfect 1:1 circular print area:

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

The white channel must be pure black and white only. White means print white ink or raised relief. Black means do not print that channel. Do not use gray, color, gradients, opacity, shadows, metallic effects, or auto-threshold output as final channel art.

The white channel must start from the corresponding CMYK master canvas. Never create a different-size channel or a new composition. Use the same width, height, circle center, artwork scale, and text positions. The channel may select only existing CMYK elements according to the approved Raised Relief Strategy and must be pure black and white only.

Read `references/uv_color_risk_table.md` before judging dark gradients, saturated blue/green/red/purple, night skies, gemstones, moon phases, fur, feathers, smoke, star fields, and glow effects.

Use `references/prompt_templates.md` when writing effect render prompts, borderless CMYK prompts, and white channel prompts.

## QA and Handoff

Before final factory delivery, run:

```bash
python scripts/qa_uv_layers.py <project-folder> --stage full --strict-png
```

For Stage 3, use `--stage cmyk --strict-png` to check only the CMYK masters and source manifest. For Stage 5, use `--stage full --strict-png` to check the complete four-layer set. The script checks required files, PNG format, 1:1 canvas, perfect centered CMYK circle alpha, no white exterior, canvas matching, and pure binary channel pixels. It writes stage-specific reports such as `qa/uv_layer_qa_report_cmyk.md` and `qa/uv_layer_qa_report_full.md`.

Use `references/factory_delivery.md` for the bilingual handoff structure and manual checks that cannot be automated, especially rim exclusion, spelling, safe margins, cultural risk, and layer alignment.
