# Stage 2 Direct CMYK Manufacturability Gate

Judge the approved design plan and generated CMYK print layers at the requested physical size, not only enlarged on screen.

## 1. Process Map

- Label every visible area as physical rim/metal reserve, CMYK-only artwork, white channel, molded/recessed relief, or intentional blank metal.
- Reject any ring, border, texture, or highlight whose process is ambiguous.
- Keep the physical outer rim simple unless the brief specifies another construction.
- Treat an unspecified ornamental border as UV CMYK inside the printable field, not molded metal.
- Declare the white-channel mode: `flat_white_support` or `raised_white_build`; never mix meanings without factory approval.

## 2. Actual-Size Read

- View at the requested diameter or primary dimension, for example 40 mm for a 40 mm round coin.
- Require the main subject, hierarchy, exact text, and essential symbolism to read without zooming.
- Keep text, major silhouettes, thin appendages, and physical relief gaps visibly distinct.
- Preserve fine CMYK texture, natural gradients, painterly modeling, and secondary detail when they remain coherent.
- Simplify only visible noise, muddy color, unreadable text, merged physical relief, unstable raised structures, or repeating patterns that collapse.
- UV fine detail requires visual control: keep collector-grade CMYK detail only when detail density, contrast, readable separation, and 40 mm readability remain clear.
- For large black areas, require lower saturation, lifted shadows, separated midtones, and visible texture. Reject crushed solid black fields when they hide the subject, printed relief illusion, or decorative detail.

## 3. CMYK Print Geometry

- For normal 40 mm round coins, record the physical 40 mm coin and approximate 38 mm print artwork area in metadata, but deliver the CMYK PNG as a square transparent image cropped to the actual circular artwork edge unless the factory specifies otherwise.
- Outside the circular artwork must be transparent; the artwork circle should touch the square canvas bounds with no extra transparent reserve.
- The CMYK print edge must have no white fringe, black fringe, chroma-key/color-field residue, gray halo, missing background, or semi-transparent feathering.
- Printed decorative borders inside the physical metal border must remain in CMYK.
- Remove opaque preview backgrounds with `remove_uv_print_background.py` or an equivalent edge-connected background-removal method before circle normalization.
- If the AI-generated disk is not mathematically round, first decide whether the source is close enough to keep. Standard production uses alpha-boundary pixel circle-fit trim plus full-radius ray-stretch as the normalizer default, with hard circular alpha and 0 final alpha mismatch pixels. Keep whole-image scale at 1.0 when important border artwork would be cut; stretch the whole deficient angular radius proportionally to the target circle with a max-gap guard. Do not use global-affine, edge-only stretching, local radial warp, edge bleed, edge extension, or invented rim repair as a standard fix. Use whole-image global-affine x/y scaling only as an explicit user-approved exception for a visibly elliptical source; regenerate the CMYK source when any correction would visibly distort printed borders or text.
- If the design is approved but unwanted generated outer circular line rings remain, remove background and complete true-circle normalization first, then choose the least destructive cleanup. For a request to crop only the outermost line, use `remove_uv_circular_line_rings.py --mode crop-edge-line --edge-line-crop-px <small px>` and preserve approved printed decorative rings, bead rings, leaves, star rings, text bands, and intentional edge artwork. Use `--mode repair` for internal unwanted lines. Use destructive `--mode crop-outer --confirm-destructive-outer-crop` only when the user explicitly approves deleting the outer decorative/border area or cropping by detected ring inner diameter. Save the mask/proof/report and confirm the proof removes only the intended line or band. Use broad-band removal only when the unwanted border is a wide band, not a thin line ring.
- Diagnose dark edges by pixel state: transparent preview background, hidden RGB exposed by hard alpha, intentional dark printed artwork, or actual residue. Do not treat all black-looking preview edges as print defects.

## 4. Border and Detail Risk

- Avoid nested hairline rings, tight rope patterns, micro-bead rows, hairline filigree, and dense repeating raised relief unless factory minimum line/gap values are confirmed.
- Use selective white support for opacity/brightness; do not automatically raise an entire decorative border.
- Keep tiny repeated marks and background texture out of `raised_white_build`; CMYK may retain them when visually coherent.
- Generate the first white-channel draft from the approved CMYK master, not from a new AI interpretation. Confirm coverage is plausible for the declared mode and manually remove accidental dust, dense background texture, chroma-key residue, or unintended outer rim selections.
- For paired editions, confirm that the series milestone field is the only difference and that it does not require an unintended new mold or move shared artwork.

## 5. Approval

Do not approve Stage 2 CMYK until collector-grade quality, market hook, exact text, process map, border construction, UV color support, white-channel strategy, and PNG transparency geometry are feasible. Evaluate CMYK detail separately from physical or raised detail. Record unknown factory tolerances instead of inventing them.
