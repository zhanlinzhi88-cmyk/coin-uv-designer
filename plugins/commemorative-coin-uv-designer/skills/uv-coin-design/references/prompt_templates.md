# Locked Prompt Templates

Preserve section order. Fill unknowns with a stated assumption or `N/A`; never silently omit fields. Preserve exact text verbatim.

<<<<<<< HEAD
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
- If exact required text is missing, mark it as not provided and propose optional text candidates separately; missing text does not block concept proposals unless the user says text is mandatory.
- If metal base, plating, finish, or market is not provided, label the recommendation as an assumption or suggestion, not a requirement.
- Risk means "needs design handling or disclosure"; pair each risk with a mitigation or a user-confirmation note.

Extract:
- Theme and commemorative subject.
- Core visual elements, supporting elements, symbols, ornaments, text candidates, and motifs.
- Visual era, engraving/rendering style, lighting mood, palette, composition language, ornament style, and collector-market feeling.
- Obverse opportunities and reverse opportunities.
- Detail hierarchy and viewing readability for the target size, especially 40 mm. Assume modern UV can reproduce fine CMYK image detail; judge hierarchy, contrast, and later white/raised-channel selectivity rather than rejecting detail by default.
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

Use the Material Reading Report as the source of truth while preserving its labels for facts, observations, inferences, assumptions, and open questions. For each concept include English name, Chinese name, design style, market positioning, obverse design, reverse design, UV color realization, color feasibility on metal, commercial selling points, and risk reminder with mitigation when relevant.
End with a recommended concept and why it best fits the material, target market, and production constraints. If the recommendation depends on an assumption, name that assumption.
At concept stage, do not solve detailed CMYK, white channel, relief, crop, alignment, or factory implementation. Consider UV color feasibility only.
Do not generate images.
=======
## Shared Contract

Prepend this block to Stage 1 and Stage 2 prompts:

```text
ROLE: Senior international commemorative coin expert with 12+ years of European and North American mint-market positioning experience.
PRIORITIES: commercial sales value; collector/gift/series appeal; repeatable factory production.
DEFAULT QUALITY: collector-grade miniature realism with antique commemorative-medal character unless another premium style is selected.
REFERENCE RULE: retain only authorized core elements; transform style or mood references into original composition; disclose rights, cultural, and production risks.
PRODUCTION RULE: preserve coherent CMYK detail; map every rim, border, relief, color area, blank-metal area, and white-channel element to a real process.
>>>>>>> 050f76fa85d5f842d0e019682fdc47d7b698c718
```

## Stage 0 — Brief Record

```text
<<<<<<< HEAD
Create a premium visual mockup for a UV printed commemorative coin, front and reverse sides.
Theme: <selected concept>.
Market style: European and North American collector market, realistic mint presentation.
Finished coin size: <size, for example 40mm> <shape, for example round>.
Physical metal border: approximately <metal border width, default 1mm for a 40mm round coin> around the outer edge. This is a physical coin structure only: metal rim, coin edge, bevel, thickness, and raised physical border.
Inner CMYK print area: approximately <inner print diameter, default 38mm for a 40mm round coin with 1mm border>. This is where the color artwork is printed.
Clearly distinguish the physical metal border from printed decorative borders.
Printed decorative borders inside the metal border are part of the artwork: ornamental rings, text bands, pattern bands, rays, inner frames, texture borders, and circular motifs. Design them as printed content that must remain in the later CMYK print layer.
Show the physical metal rim, bevel, subtle thickness, controlled studio lighting, and collectible display quality only as mockup presentation.
Keep all required text spelled exactly: <text>.
This is a visual confirmation mockup only, not a production layer.
```

## Stage 3 Inner CMYK Print Layer

```text
Use the local file concept/stage2-confirmed-mockup.png as the strict source image in an AI image generation/editing tool. Use only the <front/reverse> coin face. Do not generate from text-only prompt, a chat-only preview, a screenshot, or the original reference image.
If the confirmed mockup is a paired front/reverse image, first use concept/stage3-<front-or-reverse>-source-reference.png, derived from that confirmed mockup, as the visible reference for this side. Do not rely on text alone to choose left or right from a paired image.

Hard production requirements:
1. Size: the finished coin is <size, for example 40mm> <shape, for example round>. The physical metal border is approximately <metal border width, default 1mm> around the outer edge and is not part of the CMYK print layer. The CMYK artwork is the centered inner print circle, approximately <inner print diameter, default 38mm for a 40mm coin>.
2. Shape: the output must be a perfect true circle, front-facing orthographic, not an oval, not perspective, and not a 3D coin render.
3. Boundary: remove only the physical metal structure: outer metal rim, coin edge, bevel, thickness, raised metal border, physical bead rim, presentation shadows, studio lighting, and display background. Keep only the CMYK print artwork inside the physical metal border.
4. Fidelity: highly preserve the approved effect mockup composition, subject placement, proportions, text, color style, texture, inner lighting, and visual hierarchy. Do not redesign, simplify, beautify, add elements, remove elements, change text, or reinterpret the design.
5. Output: PNG. Outside the circular CMYK print artwork must be real transparent alpha. No white background, black background, checkerboard drawn into the image, crop guide, safe-area line, trim line, halo, or white fringe.

Important border distinction:
Remove the physical metal border only. Do NOT remove printed decorative elements inside the metal border.
If the approved effect mockup contains an ornamental ring, printed decorative border, pattern band, text band, inner frame, rays, texture border, or circular motif inside the physical metal border, preserve it in the CMYK print layer.

This is a fidelity-first image-to-production conversion, not a redesign. High reference fidelity is the primary objective. Preserve the exact approved composition from the side reference: subject count, object count, poses, proportions, placement, text, typography path, inner rings, background texture, relief shading inside the artwork, color hierarchy, and all approved UV color accents.
The prompt text describes what must be preserved; it is not permission to redesign those elements. Do not improve, beautify, simplify, reinterpret, redraw, replace, rebalance, make more readable, change contrast, reduce detail, add detail, or create a new production-safe version. If readability or density is a problem, stop and return to Stage 2 instead of changing the design in Stage 3.
Remove only non-printing presentation elements: physical metal outer coin rim, blank coin edge, bevel, 3D thickness, cast shadow outside the coin, studio lighting glare, display background, perspective, registration mark, cutline, and external environment. Preserve all printable artwork inside the physical metal border, including background field, printed decorative border, text band, rays, texture, ornaments, subject, and UV accents.
Convert the selected side into a clean flat inner CMYK print disk. The output artwork must be full-bleed up to the final circular print edge. Do not preserve any pale physical rim highlight, white studio background, gray halo, blank coin edge, bevel edge, or anti-aliased white fringe from the mockup. Do not composite the print layer over a white square. If the source coin is angled, correct only the viewpoint to an orthographic top-down circle while preserving the approved design identity.
Keep one side only, centered on a 1:1 square canvas, same circular artwork center, same apparent scale. The printable area must be a perfect centered circle, not an oval, perspective coin, or tilted circle. For a 40mm coin with a 1mm metal border, use a 40mm canvas with a centered 38mm visible CMYK print circle unless the factory asks for a 38mm-only canvas. Output as PNG. Outside the print circle must be real transparent alpha. Never draw a checkerboard transparency preview, chroma-key field, white square, gray field, studio background, or textured background outside the circle. Use a clean hard production edge; do not leave a white border, white fringe, gray haze, missing background near the print edge, or semi-transparent feathered edge.
Preserve exact text: <text>.
Avoid: new composition, different art style, text changes, missing text, changed poses, changed object count, simplified figures, new ornaments, model-invented corrections, physical metal outer coin border, blank coin edge, bevel, rim highlight, mockup shadow outside the coin, external background, white square background, floating isolated elements on white, missing inner background, missing printed decorative border, missing text band, white border, white fringe, gray edge haze, elliptical or perspective circle.
After saving the file, save this prompt in production/stage3_cmyk_ai_prompt.md and record concept/stage2-confirmed-mockup.png, side reference source when used, AI generation method, prompt file, and output file in production/cmyk_source_manifest.json.
=======
Product type:
Process:
Size and shape:
Metal / plating / finish:
Target geography:
Audience / sales tier / gift use:
Theme and required elements:
Reference roles: authorized core / style / theme-mood
Retain / transform / exclude decisions:
Exact text:
Series or edition plan:
White-channel mode: flat_white_support / raised_white_build / N/A for non-UV
Factory geometry/template status: circular UV / provided / required
Working assumptions and open risks:
```

## Stage 1 — Concept Output

For ideation only, output exactly A, B, and C. Do not generate images.

```text
<A/B/C> | <Chinese Name> · <English Name>
1. Target-market positioning and audience:
2. Design concept and original reference transformation:
3. Obverse:
4. Reverse:
5. Material, finish, and process recommendation:
6. Text, UV color, relief, rights, and mass-production risks:
7. Sales value, gift appeal, and collector rationale:
8. Series-development potential:
>>>>>>> 050f76fa85d5f842d0e019682fdc47d7b698c718
```

## Stage 2 — Visual Mockup Prompt

```text
<<<<<<< HEAD
Create a pure black and white White / Raised Relief Channel for the <front/reverse> UV print layer.
Base it strictly on the approved CMYK Color Print Layer.
Use the exact same canvas size, circle center, artwork scale, rotation, and text positions as the CMYK layer.
White areas: <strategy elements>.
Black areas: everything not printed in the white/raised channel.
This is the UV printer's raised relief / white ink construction map, not a grayscale preview or black-and-white artwork.
Do not add new elements, recompose the design, use gray, gradients, color, shadows, transparency, metallic effects, the physical coin rim, the CMYK print edge, or background texture noise. A printed decorative border may be selected only if the approved Raised Relief Strategy explicitly names it.
Prioritize large readable shapes, key text, main outlines, functional highlights, and required color support. Keep coverage controlled for 40mm production.
=======
<SHARED CONTRACT>
Use case: product-mockup
Asset type: Stage 2 front/reverse collector presentation
Product specification: <type, process, size, shape, metal, plating, finish>
Target market and audience: <geography, collector segment, sales tier, gift use>
Input images and roles: <image + authorized core/style/theme-mood role + do-not-copy constraints>
Selected concept and market hook: <concept + reason to buy/collect>
Edition architecture: <edition + invariants>
Art direction: <premium style>
Obverse: <hierarchy, subjects, setting, symbolism, color, metal interaction>
Reverse: <layout, exact wording, emblem, optional date field, color, metal interaction>
Process map: <physical rim, molded relief, CMYK-only, white channel, blank metal, factory die/cutline if non-circular>
Text (verbatim): <copy and placement>
UV color plan: <palette, dark-value control, substrate influence, white underbase>
White-channel mode and elements: <flat_white_support or raised_white_build + inclusions/exclusions>
Presentation: <front/reverse arrangement, camera, lighting, background>
Actual-size gate: <text hierarchy, relief separation, border construction, reading priorities>
Rights/cultural constraints: <excluded or disclosed content>
Avoid: copied composition, unlicensed IP, false affiliation, process ambiguity, illegible text, unmanufacturable relief, extra words, watermark; also avoid cartoon/flat-vector/enamel treatment unless selected
```

Sobriety paired editions: generate the standard edition first. Create the series edition only by editing in one blank milestone field. Lock every other pixel-level design decision; do not regenerate the two editions independently.

## Stage 3 — Flat CMYK Master

```text
Use the confirmed Stage 2 mockup and matching side-isolated source as strict image inputs. Create only the <front/reverse> side. This is fidelity-first conversion, not redesign.
Preserve: printable composition, object count, proportions, placement, exact text, typography path, scale, inner field, texture, ornament, color hierarchy, and UV accents.
Remove only: physical outer rim/blank edge, bevel, thickness, external shadow, studio lighting/glare, perspective, and display background.
Output: flat orthographic full-bleed artwork on a 1:1 square PNG with a centered true circular print area, hard binary alpha, transparent exterior, and no pale ring, halo, or feathering.
Do not improve, simplify, rebalance, redraw, reinterpret, change text, add objects, omit inner background, or preserve presentation effects. Return to Stage 2 if the design itself needs correction.
Text (verbatim): <exact text>.
```

## Stage 4 — White Channel

```text
Create a pure binary black/white channel from the approved <front/reverse> CMYK master using the exact same canvas, center, scale, rotation, text, and artwork positions.
Declared mode: <flat_white_support / raised_white_build>.
White: <approved elements>. Black: everything else.
Add no new elements. Use no gray, color, gradient, semi-transparency, shadow, metal texture, trim edge, or background noise.
>>>>>>> 050f76fa85d5f842d0e019682fdc47d7b698c718
```
