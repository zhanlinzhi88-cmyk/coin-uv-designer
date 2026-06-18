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
- `production/`: flat production layers only; no coin rim, shadows, bevel, or display background.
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

CMYK masters in `production/` must be AI-generated or AI-edited from the approved mockup source image by removing only the non-printing coin presentation elements. They should preserve the complete printable circular artwork inside the metal rim, not become isolated floating elements. Script crops, thresholding, background removal, and manual cutouts are reference drafts only and must not be named as final CMYK production layers. White raised relief channels must be built from the matching CMYK master canvas so same-side files have identical dimensions, center, scale, and artwork positions.

Production layers should use PNG files by default. CMYK masters and matching white raised relief channels must use a 1:1 square canvas with a centered true circular print area. CMYK PNG files must have transparent pixels outside the circle with no white border, no white exterior, no white fringe, and no semi-transparent feathered edge.

`cmyk_source_manifest.json` is required. It records the user-confirmed effect image source for the CMYK masters, the AI generation method, prompt file, output files, and canvas size. Do not mark production layers final if this source record is missing or if the generation method is a script crop.

## Git Policy

The plugin repository is for plugin source only. Do not commit product folders, customer references, generated artwork, delivery packages, or production images into the plugin repository.
