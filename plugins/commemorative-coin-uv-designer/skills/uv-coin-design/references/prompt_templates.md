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
Use the user-confirmed Stage 2 effect image as the strict source image in an AI image generation/editing tool. Generate a flat, top-down UV printer CMYK color print master for the <front/reverse> side only. Do not generate from text-only prompt.
This is an image-to-production conversion, not a new design. Preserve the approved subject, text, layout, proportions, pose, ornament placement, color accents, and overall visual identity from the mockup.
Crop/isolate the selected side from the reference and convert it into a clean flat print layer. Keep the complete printable circular area inside the metal rim filled with the approved artwork: colored background field, text band, rays, texture, ornaments, main subject, and UV color accents. Remove only non-printing presentation elements: metal outer coin rim, blank coin edge, bevel, 3D thickness, cast shadow, studio lighting, display background, perspective, registration mark, cutline, and external environment.
Do not redesign, recompose, replace the subject, change the text, change the pose, change the rim text path, invent new ornaments, or simplify into a different style.
Keep one side only, centered on a 1:1 square canvas, same circular artwork center, same apparent scale. The printable area must be a perfect centered circle, not an oval, perspective coin, or tilted circle. Output as PNG. The circular print area should be full-bleed color/artwork up to the trim line. Outside the circle must be transparent, not white. Do not leave a white border, white fringe, gray haze, or semi-transparent feathered edge.
Preserve exact text: <text>.
Use production-safe contrast for UV printing on <metal base>; preserve the mockup's color hierarchy while making small text and key silhouettes slightly clearer for 40mm UV printing.
Avoid: metal outer coin border, blank coin edge, bevel, mockup shadow, external background, floating isolated elements on white, missing inner background, missing text band, new composition, different art style, text changes, white border, white fringe, gray edge haze.
After saving the file, save this prompt in production/stage3_cmyk_ai_prompt.md and record the confirmed source image, AI generation method, prompt file, and output file in production/cmyk_source_manifest.json.
```

## Stage 4 White Raised Relief Channel

```text
Create a pure black and white White / Raised Relief Channel for the <front/reverse> UV print layer.
Base it strictly on the approved CMYK Color Print Layer.
Use the exact same canvas size, circle center, artwork scale, rotation, and text positions as the CMYK layer.
White areas: <strategy elements>.
Black areas: everything not printed in the white/raised channel.
Do not add new elements, recompose the design, use gray, gradients, color, shadows, transparency, metallic effects, or the coin rim.
Prioritize large readable shapes, key text, main outlines, and functional highlights.
```
