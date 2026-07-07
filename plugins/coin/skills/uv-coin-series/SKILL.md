---
name: uv-coin-series
description: Use when converting a finished UV coin product folder into series, year, month, anniversary, membership, 1 YEAR, 2 YEAR, or similar variants without redrawing the ordinary master.
---

# UV Coin Series

Use this skill for Series Conversion From Folder.

## Required Resources

Read these shared resources from `../uv-coin-design/` as needed:

- `references/end_to_end_control_flow.md` when the request crosses stages, hits an approval gate, or needs contradiction/source-of-truth handling.

- `references/series_conversion.md` for the full conversion contract.
- `references/project_structure.md` for source and variant folder layout.
- Script help for `scripts/inspect_series_source.py`, `scripts/render_series_variant.py`, `scripts/validate_series_variants.py`, and `scripts/qa_uv_layers.py`.

## Workflow

1. Inspect the provided finished product folder with `inspect_series_source.py`.
2. Treat the ordinary master as read-only.
3. If the folder is non-standard, ask the user to confirm front/reverse mapping.
4. Propose two or three variable-zone options that do not cover the main symbol, required text, printed decorative border, or 40mm readability hierarchy.
5. After zone approval, render local-overlay variants only inside the approved variable zone.
6. Synchronize the white channel only in the variable text region when a matching white channel exists.
7. Validate each variant and run full QA.

Do not redraw the complete coin for routine variants and do not overwrite the ordinary version.