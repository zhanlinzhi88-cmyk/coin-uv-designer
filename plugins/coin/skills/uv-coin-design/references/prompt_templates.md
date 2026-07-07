# Locked Prompt Templates

Preserve section order. Fill unknowns with a stated assumption or `N/A`; never silently omit fields. Preserve exact text verbatim.

## Stage 0 Material Reading Report

```text
Read the provided commemorative coin source material before proposing any design.

Project basics:
Production process: <UV print / metal base / plating / finish / raised white ink if known>.
Coin size and shape: <size and shape>.
Target market: <Europe/North America/premium collectors/gift market/tourist/event/brand>.
Required text: <exact text, dates, motto, edition text, language if user provided; otherwise "not provided">.
User preferences or must-avoid elements: <preferences>.

Classify the source material usage:
- Core element, style reference, composition reference, obverse reference, reverse reference, or process reference.
- A source can have multiple roles; state the primary role and any secondary roles.

Evidence discipline:
- Separate user-provided facts, visible source observations, design inferences, safe assumptions, and open questions.
- Do not present inferred theme, market, denomination, event, official affiliation, exact scripture, or required text as fact.
- Text visible in a reference image is candidate text until the user confirms exact required wording.
- If exact required text is missing, mark it as not provided and propose optional text candidates separately.
- If metal base, plating, finish, or market is not provided, label the recommendation as an assumption or suggestion.
- Risk means "needs design handling or disclosure"; pair each risk with a mitigation or user-confirmation note.

Extract:
- Theme and commemorative subject.
- Core visual elements, supporting elements, symbols, ornaments, text candidates, and motifs.
- Visual era, engraving/rendering style, lighting mood, palette, composition language, ornament style, and collector-market feeling.
- Obverse opportunities and reverse opportunities.
- Detail hierarchy and viewing readability for the target size, especially 40 mm. UV fine detail requires visual control: judge detail density, contrast, stroke separation, 40 mm readability, and later white/raised-channel selectivity instead of rejecting all detail or keeping unlimited micro-detail.
- UV color feasibility on the chosen metal base.
- Copyright, portrait, brand, official emblem, religious, political, military, and cultural risks.

Output a Material Reading Report with:
1. Evidence split.
2. Project identification.
3. Source material interpretation.
4. Visual style reading.
5. Coin-design feasibility.
6. Design direction basis.

Do not generate images. Do not propose final CMYK layers. Do not design the white/raised relief channel. Do not treat the reference image as a final production source.
```

## Stage 1 Concept Proposal

```text
Create three differentiated international commemorative coin concepts for a UV printed coin.
Target market: <Europe/North America/premium collectors/gift market>.
Coin size and shape: <size and shape>.
Production: UV CMYK color print plus white raised relief/white ink support.
Reference usage: <core element/style/mood/process>.
Required text: <exact text if user provided; otherwise "not provided" and keep any source text as candidate text only>.
Material Reading Report: <paste or summarize the Stage 0 report>.

Use the Material Reading Report as the source of truth while preserving its labels for facts, observations, inferences, assumptions, and open questions.

For each concept include:
1. Chinese name and English name.
2. Market positioning and sales appeal.
3. Front design.
4. Reverse design.
5. CMYK color realization.
6. Border identity: physical metal border versus printed decorative border.
7. White/raised-channel direction at a high level only, split into filled raised mass, line relief texture, and black/non-relief exclusions.
8. Risk reminder and mitigation.

End with a recommended concept and why it best fits the material, target market, and production constraints. If the recommendation depends on an assumption, name that assumption.

At concept stage, do not solve detailed CMYK file geometry, white-channel pixels, crop, alignment, or factory implementation. Do not generate images.
```

## Approved Design Plan Record

Save this in `brief/approved_design_plan.md` after the user selects a concept.

```text
# Approved Design Plan

Project:
Approved concept:
Date/user confirmation:
Finished size and shape:
Physical metal border:
CMYK print area:
White-channel mode:
Target market:
Reference roles and allowed use:
Exact required text:

Front CMYK design:
- Main subject:
- Supporting elements:
- Printed decorative borders or rings:
- Background/texture:
- Color palette:
- Text placement:

Reverse CMYK design:
- Main subject:
- Supporting elements:
- Printed decorative borders or rings:
- Background/texture:
- Color palette:
- Text placement:

Production constraints:
- Generate direct CMYK transparent PNG print layers from this plan.
- Preserve printed decorative borders inside the physical metal border.
- Exclude physical rim, blank coin edge, bevel, thickness, shadow, lighting, and display background.
- UV fine detail requires visual control; preserve only useful CMYK detail whose detail density, contrast, and 40 mm readability remain clear.
- For large black areas or dark backgrounds, use lower saturation, lifted shadows, separated midtones, and visible texture instead of crushed solid black.
- After the raw CMYK candidate is approved by the user, remove edge-connected exterior background, crop with alpha-boundary pixel circle-fit, and use the normalizer's default full-radius ray-stretch to reach the final circular alpha when needed. Require 0 final alpha mismatch pixels. Do not use whole-image enlargement/crop, edge-only stretching, local radial warp, edge bleed, or rim repair as the standard fix. Use whole-image global-affine only as an explicit user-approved exception for a visibly elliptical source. Do not add a transparent reserve and do not shrink or crop away a ring of artwork.
- Do not put physical border width, print diameter, or crop math in the AI prompt; enforce trimming locally after generation.

Open assumptions / user confirmations:
```

## Stage 2 Direct CMYK Print Layer

Use this template once per side.

```text
Use case: production artwork / UV commemorative coin CMYK print layer.
Asset type: direct CMYK production print artwork, <front/reverse> side.

Source lock:
Use the approved design plan in brief/approved_design_plan.md as the strict design source.
Use only authorized reference images in their declared roles: <reference roles>.
This is direct production artwork generation, not a conversion from a 3D coin render.

Generation independence:
This image generation request is independent.
Use only the approved design plan and explicitly listed reference roles.
Do not use, copy, continue, remix, or inherit any previous generated image, rejected candidate, prior style accident, prior palette, prior layout, or prior visual artifact from this conversation.
Previous generated images are not references unless explicitly named in this prompt as approved raw candidates or approved CMYK layers.
Front and reverse prompts are one-side requests; the opposite side is not a visual reference unless explicitly listed.

Hard AI image requirements:
1. Size and shape: <size, for example 40mm> <shape, for example round> UV commemorative coin.
1a. Canvas geometry lock: declare one explicit square pixel canvas for every side in the project. Default is `1024 x 1024 px` unless project metadata declares another fixed size. For default 1024 px output, the circular printable artwork must be centered at `x=512, y=512` with explicit `1000 px` circle diameter, occupying about `97.7%` of the canvas width/height. Front and reverse must use the same canvas size, same center, and same circular artwork diameter. Do not leave large outer margins, shift the circle, or crop the edge.
2. Generate a CMYK print image only.
3. The image must be a true round, front-facing, flat orthographic production artwork.
4. Include only the printable artwork that belongs inside the coin's physical metal border.
5. Literal production boundary: 生成图片时不包含纪念币本身自带的金属边框，只需要金属边框以内的图案。 English: generate only the artwork/pattern inside the commemorative coin's own metal border; do not generate the coin's built-in metal border.
6. Treat the image as an inner CMYK print-layer artwork crop, not a finished coin, medal, minted object, or mockup.
7. Output as PNG with transparent exterior.
8. Do not include the physical metal border itself: no coin rim, coin blank edge, thick outer metal ring, raised rim, raised outer frame, bevel, thickness, edge highlight, outer gold band, shadow ring, cast shadow, lighting, display background, crop guide, safe-area line, trim line, halo, watermark, or white fringe.
9. Do not create an accidental dark rim, pale rim, shadow rim, outline, gold band, blank reserve, or decorative substitute that reads as a physical coin edge.
10. Closed decorative rings are allowed when approved. A Greek-key ring may be complete and may be the outermost CMYK printed ornament, but it must read as flat printed ink artwork inside the metal border, not as a separate metal rim, bevel, edge band, or physical frame.

Design content:
Front/reverse side: <paste the approved side design>.
Exact text, if any: <verbatim text or "none">.
Color and texture: <approved palette, engraving texture, background field>.
Fine-detail handling: UV fine detail requires visual control; manage detail density, readable contrast, stroke separation, and 40 mm readability instead of filling the print with uncontrolled micro-texture.
Dark-area handling: if the side contains large black areas, use lower saturation, lifted shadows, separated midtones, and visible surface texture so UV print does not become flat dead black.
Printed decorative borders: <rings/bands/ornaments that must remain in CMYK>.

White relief intent pre-record for this side, not a mask prompt:
- filled raised mass: <complete subject/text/ornaments that should later become raised white build>.
- line relief texture: <internal ridges/veins/bevels/grooves that should become raised line texture>.
- black/non-relief: <background, broad dark bands, glow, random grain, accidental rims, and visible non-relief edges to keep black>.
- recognition hints: <side-specific notes such as complete shaded letter halves, include outer canopy leaves connected to branches, or preserve approved ornament only>.
Record these values in `production/white_relief_intent_manifest.json` with `scripts/write_white_relief_intent_manifest.py` during candidate approval. Do not ask the image generator for a white-channel PNG in Stage 2.

Important border distinction:
Do not include the coin's physical metal border. Do not include a coin rim, blank coin edge, thick outer metal ring, raised rim, raised outer frame, bevel, thickness, physical bead rim, edge highlight, outer gold band, shadow ring, shadow, lighting, or display background.
Generate only the design that would be printed inside the coin's own metal border, as if the metal rim has been removed before generation.
Do preserve flat printed decorative elements inside the omitted metal border: decorative lines, ornamental rings, printed bead rings, text rings, text bands, pattern bands, rays, inner frames, texture borders, circular motifs, star rings, laurel/wheat ornaments, orbit lines, and approved UV accents.
These decorative elements are allowed because they are CMYK print content inside the metal border. They must look like flat printed artwork, not a metal border, raised rim, bevel, coin edge, or 3D frame. Closed decorative rings are allowed when approved; they may sit near the print edge or act as the outermost printed ornament, but they must not be shaded, materialed, or framed as a separate physical metal rim.

Do not redesign, simplify, beautify, add elements, remove approved elements, change text, or reinterpret the design. If the design itself needs correction, stop and return to the design plan instead of changing it during CMYK generation.

Avoid: physical outer coin border, metal rim, blank coin edge, thick outer metal ring, raised rim, bevel, rim highlight, accidental black rim, accidental pale rim, shadow, external background, white square background, chroma-key edge residue, floating isolated elements on white, missing inner background, missing printed decorative border, white border, white fringe, gray edge haze, elliptical or perspective circle, watermark, labels.
```

Authoring check before sending the prompt: the final AI image prompt must not contain the physical border reserve, inner print diameter, factory tolerance, crop math, canvas math, or local alpha mask math.

Candidate gate after generation:
- The generated image is a raw CMYK candidate, not a production file.
- Stop for user approval before background removal.
- Do not remove the background, crop, normalize, write `production/`, write the source manifest, or run CMYK QA until the user explicitly approves the raw candidate image.
- In plain terms: do not remove the background before user approval.
- If rejected, keep or move the raw candidate to rejected/pending traceability; rejected candidates must not be used as references for later generation.
- If approved, store it as an approved raw candidate. Then remove background, crop with alpha-boundary pixel circle-fit, and use the normalizer's default full-radius ray-stretch only on angular rays that fall short of the target circle. Require a roundness report with 0 final alpha mismatch pixels. If the user explicitly says the design is approved but unwanted outer circular line rings should be removed locally, interpret the request conservatively: for "only the outermost line", run `remove_uv_circular_line_rings.py --mode crop-edge-line --edge-line-crop-px <small px>` after true-circle normalization and preserve approved printed decorative rings; for internal line cleanup, use `--mode repair`; for destructive band/inner-diameter crop, require `--mode crop-outer --confirm-destructive-outer-crop` and explicit user approval to delete the outer decorative/border area. Save mask/proof/report evidence. Use `remove_uv_outer_border_band.py` only for a broad unwanted border band. Do not use whole-image enlargement/crop to hide deficient edges. Use whole-image global-affine only as an explicit user-approved exception; otherwise regenerate instead of over-stretching or edge repair.

## Stage 4 White / Raised Channel

Default path: intent-first Gemini same-canvas semantic mask generation. Use this checklist before building a white/raised mask from an approved CMYK layer.

```text
Intent-first white relief gate: read `production/white_relief_intent_manifest.json`, then generate a Gemini same-canvas semantic mask from the approved CMYK source pixels and the recorded object/text/ornament intent. Gemini is the default; local same-canvas redraw is fallback only when Gemini is unavailable, rejected, blocked, or explicitly requested. Do not use blind global CMYK edge/texture extraction as a production mask.

Source lock:
- Approved CMYK side: <front/reverse>.
- Relief intent source: `production/white_relief_intent_manifest.json`, with side-specific filled raised mass, line relief texture, black/non-relief exclusions, and recognition hints.
- Required canvas size: exactly <CMYK width> x <CMYK height> px from `production/cmyk_source_manifest.json` and verified against the approved CMYK PNG.
- Preserve the same circular artwork size, center point x=<canvas_center_px[0]>, y=<canvas_center_px[1]>, scale, rotation, crop, alpha clipping, and text positions.
- Do not resize, recenter, warp, reinterpret, redraw, redesign, recompose, or stylize the artwork.

White meaning:
- White `255` means raised white ink / 白墨堆叠.
- Black `0` means no white ink.
- White can be filled raised mass or line relief texture.

Relief intention map from `white_relief_intent_manifest.json`:
- filled raised mass: <main subject/body/typography/flames/ornaments/feathers/leaves/dots/hands/cup/bread/approved outer ornaments>.
- line relief texture: <feather ridges/hair groups/robe folds/cup ridges/bread scoring/tablecloth ornament/architectural grooves/typography bevels/approved engraved detail>.
- black/non-relief: <flat dark background/empty bands/broad glow/light beams/random grain/smoke/wall surfaces/tabletop flats/tiny facial noise/accidental outer guide lines/visible non-relief edges>.

Gemini generation and cleanup rules:
- Text: use strong color/brightness seeds plus weaker same-color support so shaded serif or bevel strokes are included; avoid half-extracted letters such as `N`.
- Subject/body: use bounded ROIs around manifest-approved objects, then include color families that belong to raised mass.
- Texture: add local contrast/ridge detail only inside approved subject/object ROIs.
- Rings: remove high-occupancy radial guide lines while preserving intended text, dots, ornaments, and approved inner decorative rims.
- Output QA drafts first: binary mask, red overlay proof, selection debug layers, optional added/removed comparison, and JSON report. If the intent manifest is missing, create a `legacy_backfill` manifest and stop for user approval before drawing.

Before production copy:
- Confirm pure binary `0/255` values, same canvas, same center, transparent-area clipping, and white-channel meaning.
- Show the mask and overlay proof to the user.
- After approval, enforce pure `0/255`, clip white pixels to the matching CMYK alpha, preserve same canvas, then write `production/<side>_White_Raised_Relief_Channel.png`.
- If a narrow unwanted outer white circular line remains, use `--remove-outer-line-band <inner_px>,<outer_px>` only for that band; preserve approved inner ornament relief.
- Run `qa_uv_layers.py --stage full --strict-png` after required sides exist.
```

Fallback local path: use local same-canvas semantic redraw only when Gemini is unavailable, rejected, blocked, or explicitly requested. Reject shifted, redesigned, non-binary, non-square, or wrong-size outputs before production preparation.



## Stage 4 Gemini White Relief Mask Test

Use by default after CMYK approval. The output is an approval draft first, not a production channel. Continue to follow system/runtime approval controls for external upload of approved CMYK PNGs.

```text
You are creating a UV printer raised white ink relief channel from the provided CMYK coin print image.
Output ONE image only: a pure black and white PNG-style mask.
Canvas and registration requirements are strict:
- Keep the same square canvas, same circle center, same artwork size, same scale, same rotation, same crop as the input image.
- Do not resize, recenter, redraw, reinterpret, stylize, or redesign the coin.
- Do not change text positions or object silhouettes.
- White 255 means raised white ink / UV white ink build.
- Black 0 means no white ink.
- No gray, no color, no gradient, no shadow, no metallic texture, no transparency.
- Include complete raised masses first, then internal relief texture.
- Do not outline every visible edge.
- Do not select flat dark background, random grain, fabric/photo texture, display background, shadows, glow, or accidental outer rim.
- The output must be a production mask draft, not a mockup, explanatory diagram, or line-art poster.

Side: <front/reverse>.
Relief intent from production/white_relief_intent_manifest.json:
- White filled raised mass: <filled_raised_mass>.
- White line relief texture: <line_relief_texture>.
- Black/non-relief: <black_non_relief>.
- Recognition hints: <recognition_hints>.

Return only the black/white mask image.
```





