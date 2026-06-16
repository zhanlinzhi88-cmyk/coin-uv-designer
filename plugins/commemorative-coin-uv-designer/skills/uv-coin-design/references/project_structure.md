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
```

Do not default to Gloss UV, Matte, Cutline, Registration Mark, or extra channels.

## Git Policy

The plugin repository is for plugin source only. Do not commit product folders, customer references, generated artwork, delivery packages, or production images into the plugin repository.
