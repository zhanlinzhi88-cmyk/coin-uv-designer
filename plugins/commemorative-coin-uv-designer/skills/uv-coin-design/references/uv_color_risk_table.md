# UV Color Risk Table

Use this table when judging feasibility for UV printing on metal. Modern UV can reproduce fine CMYK image detail; these risks are about color shift, metal-base contrast, viewing readability, and white/raised-channel selectivity, not a blanket inability to print detailed artwork.

Preserve collector-grade CMYK detail by default. UV risk is primarily about color, opacity, substrate influence, and white support; do not convert realistic artwork into flat vector shapes as a blanket precaution. Apply stronger simplification only to physical relief, `raised_white_build`, unreadable text, or details proven unstable by a factory test.

| Color or effect | Risk | Production guidance |
| --- | --- | --- |
| Dark navy, black-blue, night sky | High | Raise midtones, increase contrast, avoid large muddy dark areas, use selective white support for main focal areas. |
| High saturation blue or cyan | Medium | Check metal base influence; add white support under key luminous areas. |
| Emerald, teal, green glow | Medium | Avoid thin low-contrast gradients; use white support for gemstones and glow centers. |
| Saturated red | Medium | Can shift on warm metal; keep highlights clean and avoid dark red shadows. |
| Purple and magenta glow | Medium to high | Use sparingly on gold/bronze bases; support with white under important color. |
| Pale moon, ivory, silver highlight | Medium | Use white ink/raised channel where clean brightness matters. |
<<<<<<< HEAD
| Fur, feathers, fine hair | Medium for CMYK, high for relief | Preserve fine texture in CMYK when it supports the design; keep only main structure and large highlight groups in relief. |
| Smoke, mist, nebula, star dust | High for relief | Keep atmospheric particles as CMYK only; exclude most particles from relief channel. |
| Small stars and sparkles | High for relief | Fine CMYK dots can be retained when useful; avoid relief for tiny dots and reserve raised detail for fewer, larger highlights. |
=======
| Fur, feathers, fine hair | High | Preserve useful CMYK texture; reduce only noisy or low-contrast micro-lines. Keep physical relief and `raised_white_build` to main structure and large highlight groups. |
| Smoke, mist, nebula, star dust | High | Keep as CMYK only; exclude most particles from relief channel. |
| Small stars and sparkles | High | Avoid relief for tiny dots; keep fewer, larger stars if they must print. |
>>>>>>> 050f76fa85d5f842d0e019682fdc47d7b698c718
| Gemstones and crystals | Medium | Use white support under facets and rim highlights; avoid overly tiny facet lines. |
| Metallic-looking paint effects | Medium | Do not simulate metal with dense muddy gradients; use the actual metal base when possible. |
| Large solid white areas | Medium | Risk of uneven ink build; keep white channel purposeful and avoid heavy full-surface white. |

<<<<<<< HEAD
For 40 mm round UV coins, keep CMYK artwork detailed when it benefits the design, but use "less but precise" relief. Prioritize title text, main silhouette, key structure lines, eye/highlight details, gemstone edges, moon edges, and selected color support for the white/raised channel.
=======
For typical 35–40 mm UV coins, use “less but precise” physical or raised relief while retaining collector-grade CMYK artwork. Prioritize title text, main silhouette, key structure lines, selected highlights, and approved color support in the white channel.
>>>>>>> 050f76fa85d5f842d0e019682fdc47d7b698c718
