# Project Structure

Each coin product must have its own folder. Do not mix different products in one folder.

Default local root on each computer:

```text
%USERPROFILE%\Documents\Product Design\projects
```

Recommended product folder name:

```text
<theme-or-client>-<year-or-series>
```

Example:

```text
moon-phase-starry-sky-coin
america-250th-anniversary-eagle-of-liberty
custom-brand-commemorative-medal
```

## Folder Layout

```text
product-folder/
  reference/
  brief/
  concept/
  production/
  delivery/
  qa/
```

Use folders this way:

- `reference/`: user images, theme references, element references, process references.
- `brief/`: requirements, risk review, concept choice, revision records.
- `concept/`: visual mockups with metal rim or display styling.
- `production/`: user-approved flat production layers only; no coin rim, shadows, bevel, display background, or unapproved candidates.
- `delivery/`: bilingual factory handoff, raised relief strategy, final notes.
- `qa/`: automated QA reports and manual acceptance records.

## Default Production Files

For UV printed front and reverse coins, `production/` should contain exactly these standard layer families unless the factory asks for more:

```text
front_CMYK_Color_Print_Layer.png
front_White_Raised_Relief_Channel.png
reverse_CMYK_Color_Print_Layer.png
reverse_White_Raised_Relief_Channel.png
cmyk_source_manifest.json
```

Do not default to Gloss UV, Matte, Cutline, Registration Mark, or extra channels.

Do not store rejected or unapproved generated image candidates in the product folder. Built-in image generation candidates must be staged in the OS temporary candidate folder by `capture_builtin_imagegen_outputs.py`. If the user rejects a candidate, delete it with `--reject-candidate`. Only a user-approved candidate may be copied into `production/` with `--approve-candidate`.

`concept/` must contain these Stage 2 approval files before Stage 3 starts:

```text
stage2-confirmed-mockup.png
stage2_confirmed_mockup.json
```

The confirmed mockup must be a real local image file copied from the user-approved Stage 2 result. A chat-only preview is not a file source. Do not replace it with a screenshot, original reference image, regenerated approximation, or external-service output unless the user explicitly approves that exact source.

CMYK masters in `production/` must be AI-generated or AI-edited from `concept/stage2-confirmed-mockup.png` by removing only the non-printing coin presentation elements. They should preserve the complete printable circular artwork inside the metal rim, not become isolated floating elements. Stage 3 must prevent edge defects at generation time: the artwork must be full-bleed to the circular trim, with no pale rim, white background residue, gray halo, missing background, or perspective ellipse. Script crops, thresholding, background removal, and manual cutouts are reference drafts only and must not be named as final CMYK production layers. White raised relief channels must be built from the matching approved CMYK master canvas so same-side files have identical dimensions, center, scale, and artwork positions.

Production layers should use PNG files by default. CMYK masters and matching white raised relief channels must use a 1:1 square canvas with a centered true circular print area. CMYK PNG files must have transparent pixels outside the circle with no white border, no white exterior, no white fringe, and no semi-transparent feathered edge. Geometry locking should use a fixed center, radius, and hard binary alpha only after the CMYK artwork is already full-bleed; it cannot make a defective inner white ring acceptable.

`cmyk_source_manifest.json` is required. It records the user-confirmed effect image source for the CMYK masters, the AI generation method, prompt file, output files, and canvas size. Do not mark production layers final if this source record is missing or if the generation method is a script crop.

## Git Policy

The plugin repository is for plugin source only. Do not commit product folders, customer references, generated artwork, delivery packages, or production images into the plugin repository.
