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
7. White/raised-channel direction at a high level only.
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
- After the raw CMYK candidate is approved by the user, remove edge-connected exterior background, crop the transparent PNG canvas to the actual circular artwork edge, and normalize the circle. Do not add a transparent reserve and do not shrink or crop away a ring of artwork.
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

Hard AI image requirements:
1. Size and shape: <size, for example 40mm> <shape, for example round> UV commemorative coin.
2. Generate a CMYK print image only.
3. The image must be a true round, front-facing, flat orthographic production artwork.
4. Include only the printable artwork that belongs inside the coin's physical metal border.
5. Output as PNG with transparent exterior.
6. Do not include the physical metal border itself: no coin rim, coin blank edge, thick outer metal ring, raised rim, bevel, thickness, cast shadow, lighting, display background, crop guide, safe-area line, trim line, halo, watermark, or white fringe.
7. Do not create an accidental dark rim, pale rim, shadow rim, or outline that reads as a physical coin edge. Any outer decorative line must be flat printed artwork from the approved design.

Design content:
Front/reverse side: <paste the approved side design>.
Exact text, if any: <verbatim text or "none">.
Color and texture: <approved palette, engraving texture, background field>.
Fine-detail handling: UV fine detail requires visual control; manage detail density, readable contrast, stroke separation, and 40 mm readability instead of filling the print with uncontrolled micro-texture.
Dark-area handling: if the side contains large black areas, use lower saturation, lifted shadows, separated midtones, and visible surface texture so UV print does not become flat dead black.
Printed decorative borders: <rings/bands/ornaments that must remain in CMYK>.

Important border distinction:
Do not include the coin's physical metal border. Do not include a coin rim, blank coin edge, thick outer metal ring, raised rim, bevel, thickness, physical bead rim, shadow, lighting, or display background.
Do preserve flat printed decorative elements inside the omitted metal border: decorative lines, ornamental rings, printed bead rings, text rings, text bands, pattern bands, rays, inner frames, texture borders, circular motifs, star rings, laurel/wheat ornaments, orbit lines, and approved UV accents.
These decorative elements are allowed because they are CMYK print content inside the metal border. They must look like flat printed artwork, not a metal border, raised rim, bevel, coin edge, or 3D frame.

Do not redesign, simplify, beautify, add elements, remove approved elements, change text, or reinterpret the design. If the design itself needs correction, stop and return to the design plan instead of changing it during CMYK generation.

Avoid: physical outer coin border, metal rim, blank coin edge, thick outer metal ring, raised rim, bevel, rim highlight, accidental black rim, accidental pale rim, shadow, external background, white square background, chroma-key edge residue, floating isolated elements on white, missing inner background, missing printed decorative border, white border, white fringe, gray edge haze, elliptical or perspective circle, watermark, labels.
```

Authoring check before sending the prompt: the final AI image prompt must not contain the physical border reserve, inner print diameter, factory tolerance, crop math, canvas math, or local alpha mask math.

Candidate gate after generation:
- The generated image is a raw CMYK candidate, not a production file.
- Stop for user approval before background removal.
- Do not remove the background, crop, normalize, write `production/`, write the source manifest, or run CMYK QA until the user explicitly approves the raw candidate image.
- In plain terms: do not remove the background before user approval.
- If approved, store it as an approved raw candidate, then remove background, crop the transparent PNG canvas to the actual circular artwork edge, and lock hard circular alpha without cutting away a ring of artwork.

## Stage 3 White Channel

```text
Create a pure binary black/white White / Raised Relief Channel for the <front/reverse> UV print layer.
Base it strictly on the approved CMYK Color Print Layer.
Use the exact same canvas size, circle center, artwork scale, rotation, and text positions as the CMYK layer.
Declared mode: <flat_white_support / raised_white_build>.
White areas: <strategy elements>.
Black areas: everything not printed in the white/raised channel.

This is the UV printer's white ink / raised relief construction map, not a grayscale preview or black-and-white artwork.
Do not add new elements, recompose the design, use gray, gradients, color, shadows, transparency, metallic effects, the physical coin rim, the CMYK print edge, or background texture noise.
A printed decorative border may be selected only if the approved strategy explicitly names it.
Prioritize large readable shapes, key text, main outlines, functional highlights, and required color support. Keep coverage controlled for 40mm production.
```
