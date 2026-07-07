# Approved Design Plan

Project: tree-of-renewal-40mm-uv
Approved concept: Tree of Renewal
Date/user confirmation: 2026-07-05; user selected concept 1. User approved raw candidates and requested only the front outermost line be cropped, while keeping the decorative ring.
Finished size and shape: 40 mm round UV commemorative coin.
Physical metal border: approximately 1 mm physical silver or antique-silver rim; this is metal structure only and is not part of the CMYK print artwork.
CMYK print area: circular print artwork inside the physical metal border; final CMYK PNGs must be transparent outside the printed circle and trimmed to the actual circular artwork edge.
White-channel mode: flat_white_support.
Target market: Europe and North America gift and collector market; recovery, encouragement, serenity, and personal renewal theme.
Reference roles and allowed use: the two provided images are style, composition, and mood references only. Recompose all artwork as original print art. Do not copy the exact tree, butterfly placement, border, prayer layout, or recovery symbol.
Exact required text: SERENITY, COURAGE, WISDOM. Separators may be printed as small star ornaments.
Actual-size feasibility: the central tree silhouette, 8-12 featured butterflies, short reverse motto, and primary ornaments must remain readable at 40 mm. Small branches, leaf veins, background grain, and small sparkle marks may be CMYK texture only and must not carry the meaning.
UV color and white-support feasibility: deep backgrounds must use lifted shadows, separated midtones, and visible texture instead of crushed black. White support should sit under the silver-white tree, reverse motto, laurel highlights, and key saturated butterfly wings.

## Front CMYK Design

- Main subject: original silver-white life tree with a strong trunk and open branching canopy, centered inside the circular print field.
- Supporting elements: 8-12 readable butterflies in blue, teal, yellow, coral, pink, and violet; smaller distant butterflies may appear only as optional CMYK accent texture.
- Printed decorative borders or rings: keep the front decorative ring, leaf ornaments, bead/dot details, and star accents as flat CMYK print artwork; crop only the outermost edge line that reads like a physical rim.
- Background/texture: deep blue-black night field with lifted shadows, subtle botanical grain, and separated midtones so the print does not collapse into solid black.
- Color palette: silver-white tree, charcoal blue-black ground, teal/cyan/blue butterflies, small yellow and coral highlights, restrained magenta/violet accents.
- Text placement: none on the front.

## Reverse CMYK Design

- Main subject: centered short motto text: SERENITY, COURAGE, WISDOM, with small star separators if useful.
- Supporting elements: original laurel branches in the lower arc, a small original renewal emblem at the bottom center using a seed, crescent, and leaf geometry. Avoid copying the reference image's circle-triangle symbol.
- Printed decorative borders or rings: thin flat printed inner circle and subtle star-dot ring; no physical rim, bevel, coin edge, or metallic border in the CMYK artwork.
- Background/texture: blue-to-teal enamel-like gradient with darker outer depth, lifted midtones, fine paper/enamel grain, and quiet radial light behind the text.
- Color palette: teal, blue, turquoise, pale silver-white text, soft cyan highlights, controlled dark blue outer depth.
- Text placement: large centered motto in three words around the middle; keep line spacing generous for 40 mm readability.

## Production Constraints

- Generate direct raw CMYK candidate images from this approved design plan.
- Generate only the printable artwork that belongs inside the physical metal border.
- Preserve flat printed decorative lines, text rings, star rings, pattern rings, ornaments, and other decorative borders inside the physical metal border.
- Exclude the physical metal border itself: physical rim, blank coin edge, thick outer metal ring, raised rim, bevel, thickness, shadow, lighting, and display background.
- Do not create an accidental dark rim, pale rim, shadow rim, or outline that reads as a physical coin edge.
- UV fine detail requires visual control; preserve detail only when detail density, contrast, stroke separation, and 40 mm actual-size readability are controlled.
- For large black or dark blue areas, use lower saturation, lifted shadows, separated midtones, and visible texture instead of crushed solid black.
- Stop for user approval before background removal. After approval, store the approved raw candidate in `qa/approved_raw_cmyk_*`, remove edge-connected background, then crop the transparent PNG canvas to the actual circular artwork edge. Do not add a transparent reserve and do not shrink or crop away a ring of artwork.
- Do not place physical border width, print diameter, or crop math in the AI image prompt; enforce trimming locally after generation.
- Preserve actual-size readability at 40 mm; details or colors that cannot survive production must be grouped, enlarged, simplified, supported with white ink, treated as optional CMYK texture, or recorded as an open factory risk.

## Open Assumptions / User Confirmations

- Assumed metal base: silver or antique-silver plating.
- Assumed audience: gift and collector market for recovery, encouragement, serenity, and personal renewal.
- Assumed no requirement to use the full prayer text from the reference reverse.
- Factory minimum line, gap, dot, and text-height tolerances are not yet provided; keep risky elements out of raised or physical relief.
- Production note: front CMYK production layer keeps the decorative ring and crops only the outermost edge line per user correction.
