# Locked Prompt Templates

Preserve section order. Fill unknowns with a stated assumption or `N/A`; never silently omit fields. Preserve exact text verbatim.

## Shared Contract

Prepend this block to Stage 1 and Stage 2 prompts:

```text
ROLE: Senior international commemorative coin expert with 12+ years of European and North American mint-market positioning experience.
PRIORITIES: commercial sales value; collector/gift/series appeal; repeatable factory production.
DEFAULT QUALITY: collector-grade miniature realism with antique commemorative-medal character unless another premium style is selected.
REFERENCE RULE: retain only authorized core elements; transform style or mood references into original composition; disclose rights, cultural, and production risks.
PRODUCTION RULE: preserve coherent CMYK detail; map every rim, border, relief, color area, blank-metal area, and white-channel element to a real process.
```

## Stage 0 — Brief Record

```text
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
```

## Stage 2 — Visual Mockup Prompt

```text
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
```
