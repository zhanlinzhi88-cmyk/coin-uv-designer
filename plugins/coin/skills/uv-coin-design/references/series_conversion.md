# Series Conversion From Folder

Use this reference when a finished ordinary version needs year, month, anniversary, membership, batch, or milestone variants. The goal is visual continuity: keep the product style stable and add only the approved variable field.

## Entry Trigger

Enter Series Conversion From Folder when the user provides a local folder path and asks for a series version, year/month version, `1 YEAR`, `2 YEAR`, anniversary, monthly set, numbered set, or similar ordinary-to-series work.

The ordinary version is the master source. Treat all original files as read-only and do not overwrite them. Outputs must go under `series/<variant>/production/`.

## Required Source Read

For a standard project folder, read:

- `brief/project_meta.json`
- `brief/approved_design_plan.md`
- `production/front_CMYK_Color_Print_Layer.png`
- `production/reverse_CMYK_Color_Print_Layer.png`
- `production/front_White_Raised_Relief_Channel.png` when present
- `production/reverse_White_Raised_Relief_Channel.png` when present
- `production/cmyk_source_manifest.json` when present
- latest QA report in `qa/` when present

Start with:

```bash
python scripts/inspect_series_source.py <project-folder>
```

If the folder is not standard, scan candidate PNG files, report the candidates, and ask the user to confirm front/reverse mapping before rendering. Do not guess which side is front or reverse when filenames are ambiguous.

## Variable Zone Rules

A variable zone is the only area allowed to change across variants. Propose two or three options before rendering.

Each option must state:

- Side: front or reverse.
- Position: describe the visual location and provide a rough percent box.
- Capacity: expected text length such as `1 YEAR`, `12 MONTH`, `JAN`, `2026`.
- Readability at 40 mm.
- Occlusion risk for main symbol, original text, decorative border, ornaments, and edge detail.
- White channel effect: whether the variable text should be added to the white channel.

Acceptable zones are usually:

- A quiet bottom or upper field with texture but no required text.
- A small plaque, ribbon, cartouche, sun disk, empty band, or inner label area.
- A balanced gap inside an ornament ring.
- A secondary field that does not change the identity of the ordinary version.

Unacceptable zones:

- Main character, main numerals, central emblem, face, logo, or hero symbol.
- Existing required text or readable motto.
- Printed decorative border that defines the product.
- A zone too close to the circular edge to survive production tolerance.
- Any placement that makes the ordinary version look redesigned instead of serialized.

If no acceptable variable zone exists, stop. Recommend creating a lightly adjusted series master with a planned plaque or label area, then generate variants from that master.

## Rendering Rule

Default rendering is local overlay, not AI redraw.

CMYK only changes inside the variable zone. Everything outside the approved variable zone must remain pixel-identical to the ordinary version. If a matching white channel exists, add or update only the variable text region in that white channel. Preserve size, circular alpha, center, scale, and filenames.

Use:

```bash
python scripts/render_series_variant.py <project-folder> --variant "1 YEAR" --side reverse --bbox-pct 0.34,0.66,0.66,0.74
```

For batches, call the same command once per variant text. Use concise variant labels such as `1 YEAR`, `2 YEAR`, `JAN`, `FEB`, `2026`, or confirmed user text.

## Output Contract

Each variant folder must look like a mini production project:

```text
series/<variant>/
  brief/
    project_meta.json
    approved_design_plan.md
    series_variant.json
  production/
    front_CMYK_Color_Print_Layer.png
    front_White_Raised_Relief_Channel.png
    reverse_CMYK_Color_Print_Layer.png
    reverse_White_Raised_Relief_Channel.png
    cmyk_source_manifest.json
  qa/
    series_variant_qa_report.json
    series_variant_qa_report.md
```

White-channel files are required only when the source has them. If the source lacks a white channel, report that the variant needs white-channel generation or factory confirmation before final handoff.

## QA Requirements

Run:

```bash
python scripts/validate_series_variants.py <source-project> <source-project>/series/1-year
python scripts/qa_uv_layers.py <source-project>/series/1-year --stage full --strict-png
```

The series validator must confirm:

- The ordinary version source files still match the hashes captured when the variant was rendered.
- Variant dimensions match the source.
- CMYK alpha is unchanged.
- CMYK only changes inside the variable zone.
- White channel only changes inside the variable zone when present.
- White channel remains pure black/white.

Manual review must still confirm text spelling, actual-size readability, style continuity, and that the series label does not compete with the main design.
