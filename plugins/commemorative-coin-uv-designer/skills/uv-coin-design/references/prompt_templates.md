# Prompt Templates

Adapt these prompts to the current theme, size, metal base, and market. Preserve exact user-required text.

## Stage 1 Concept Proposal

```text
Create three differentiated international commemorative coin concepts for a UV printed coin.
Target market: <Europe/North America/premium collectors/gift market>.
Coin size and shape: <size and shape>.
Production: UV CMYK color print plus white raised relief/white ink support.
Reference usage: <core element/style/mood/process>.
Required text: <exact text>.

For each concept include English name, Chinese name, market positioning, obverse design, reverse design, UV color risk, white raised relief strategy direction, and commercial selling points.
Do not generate images.
```

## Stage 2 Visual Mockup

```text
Create a premium visual mockup for a UV printed commemorative coin, front and reverse sides.
Theme: <selected concept>.
Market style: European and North American collector market, realistic mint presentation.
Show metal rim, bevel, subtle thickness, controlled studio lighting, and collectible display quality.
Keep all required text spelled exactly: <text>.
This is a visual confirmation mockup only, not a production layer.
```

## Stage 3 Borderless CMYK Master

```text
Use the local file concept/stage2-confirmed-mockup.png as the strict source image in an AI image generation/editing tool. Use only the <front/reverse> coin face. Do not generate from text-only prompt, a chat-only preview, a screenshot, or the original reference image.
If the confirmed mockup is a paired front/reverse image, first use concept/stage3-<front-or-reverse>-source-reference.png, derived from that confirmed mockup, as the visible reference for this side. Do not rely on text alone to choose left or right from a paired image.
This is a fidelity-first image-to-production conversion, not a redesign. High reference fidelity is the primary objective. Preserve the exact approved composition from the side reference: subject count, object count, poses, proportions, placement, text, typography path, inner rings, background texture, relief shading inside the artwork, color hierarchy, and all approved UV color accents.
The prompt text describes what must be preserved; it is not permission to redesign those elements. Do not improve, beautify, simplify, reinterpret, redraw, replace, rebalance, make more readable, change contrast, reduce detail, add detail, or create a new production-safe version. If readability or density is a problem, stop and return to Stage 2 instead of changing the design in Stage 3.
Remove only non-printing presentation elements: metal outer coin rim, blank coin edge, bevel, 3D thickness, cast shadow outside the coin, studio lighting glare, display background, perspective, registration mark, cutline, and external environment. Preserve all printable artwork inside the metal rim, including background field, text band, rays, texture, ornaments, subject, and UV accents.
Convert the selected side into a clean flat print disk. The output artwork must be full-bleed up to and slightly beyond the final circular trim. Do not preserve any pale rim highlight, white studio background, gray halo, blank coin edge, bevel edge, or anti-aliased white fringe from the mockup. Do not composite the print layer over a white square. If the source coin is angled, correct only the viewpoint to an orthographic top-down circle while preserving the approved design identity.
Keep one side only, centered on a 1:1 square canvas, same circular artwork center, same apparent scale. The printable area must be a perfect centered circle, not an oval, perspective coin, or tilted circle. Output as PNG. Outside the circle must be real transparent alpha if supported; if true alpha is not supported, use one perfectly flat solid #ff00ff chroma-key outside the circle only. Never draw a checkerboard transparency preview, white square, gray field, studio background, or textured background outside the circle. Use a clean hard production edge; do not leave a white border, white fringe, gray haze, missing background near the trim, or semi-transparent feathered edge.
Preserve exact text: <text>.
Avoid: new composition, different art style, text changes, missing text, changed poses, changed object count, simplified figures, new ornaments, model-invented corrections, metal outer coin border, blank coin edge, bevel, rim highlight, mockup shadow outside the coin, external background, white square background, floating isolated elements on white, missing inner background, missing text band, white border, white fringe, gray edge haze, elliptical or perspective circle.
After saving the file, save this prompt in production/stage3_cmyk_ai_prompt.md and record concept/stage2-confirmed-mockup.png, side reference source when used, AI generation method, prompt file, and output file in production/cmyk_source_manifest.json.
```

## Stage 4 White Raised Relief Channel

```text
Create a pure black and white White / Raised Relief Channel for the <front/reverse> UV print layer.
Base it strictly on the approved CMYK Color Print Layer.
Use the exact same canvas size, circle center, artwork scale, rotation, and text positions as the CMYK layer.
White areas: <strategy elements>.
Black areas: everything not printed in the white/raised channel.
This is the UV printer's raised relief / white ink construction map, not a grayscale preview or black-and-white artwork.
Do not add new elements, recompose the design, use gray, gradients, color, shadows, transparency, metallic effects, the coin rim, the circular trim edge, or background texture noise.
Prioritize large readable shapes, key text, main outlines, functional highlights, and required color support. Keep coverage controlled for 40mm production.
```
