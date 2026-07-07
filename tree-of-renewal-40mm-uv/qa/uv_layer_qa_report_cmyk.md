# UV Layer QA Report

- Project folder: `F:\Users\zlz\Documents\Design\coin-uv-designer\tree-of-renewal-40mm-uv`
- Stage: `cmyk`
- White-channel mode: `flat_white_support`
- Geometry mode: `circular_uv`
- Print geometry: `{'cmyk_canvas_mode': 'trimmed_to_print_artwork', 'canvas_diameter_mm': 40.0, 'physical_metal_border_mm': 1.0, 'cmyk_inner_print_diameter_mm': 38.0}`
- Checked at: `2026-07-05T17:11:40`
- Status: **PASS**

## Errors

- None

## Warnings

- Manual check still required: no physical metal rim, blank coin edge, bevel, shadow, lighting, or display background.
- Manual check still required: printed decorative borders, text bands, pattern bands, rays, inner frames, and texture borders inside the physical metal border are preserved in CMYK.
- Manual check still required: CMYK print artwork is trimmed to the actual printed artwork edge when cmyk_canvas_mode=trimmed_to_print_artwork, with no extra transparent reserve.
- Manual check still required: CMYK and white channel centers, artwork scale, and text positions align.
- Manual check still required: spelling, safe margins, copyright/IP, and cultural risks.

## Layers

### front
- CMYK_Color_Print_Layer: [1254, 1254], mode RGBA, perfect circle alpha: True, no visible white edge: True, no visible chroma-key edge: True
### reverse
- CMYK_Color_Print_Layer: [1254, 1254], mode RGBA, perfect circle alpha: True, no visible white edge: True, no visible chroma-key edge: True
